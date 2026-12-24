#!/usr/bin/env python3
"""Recompute and check the numbers quoted in the Topology paper (revised 2026-12-24).

Usage:
    python3 scripts/recompute_topology.py [path/to/cmudict.dict] [--check]

If no path is given, cmudict.dict is downloaded from
https://raw.githubusercontent.com/cmusphinx/cmudict/master/cmudict.dict
(cached in data/cmudict.dict; no commit hash is pinned — run `git log -1`
on the cmudict repository yourself if you need one).

The printed counts are always compared with the hard-coded expected values
below (which match data/CANONICAL_DATA.md): words, phonemes, tokens, bigram
types, forbidden bigrams, simple-graph edges, simple-graph cycle rank and the
beta0 sequence.  A mismatch exits 1; --check is accepted for compatibility
and has no effect.  |E_k|, beta1 and the beta1/|V| column are not checked.  The BOC row is an arithmetic recount of the published 17-vector
list (not a database query); the atomic/Standard Model/nuclear rows of the
paper are not computed here.

Conventions:
  * 39 ARPAbet phonemes; stress digits stripped; "(n)" variant markers stripped
    from word spellings; only the first pronunciation of each spelling is used.
  * Bigram graph: vertices = 39 phonemes, undirected non-loop edges = distinct
    adjacent phoneme pairs observed.
  * Simple-graph cycle rank: |E| - |V| + (number of connected components).
  * de Bruijn graph G_k (k = 2..6): vertices = all distinct (k-1)-grams
    occurring in the corpus; edges = all distinct k-grams (undirected for
    connectivity).  beta0 = number of connected components; beta1 = E - V + beta0.
  * BOC cycle count: Q7 has V = 128, E = 7*64 = 448, beta1 = 321.  The observed
    111 r-vectors with 362 allowed edges give beta1 = 362 - 111 + 1 = 252, so 69
    of the 321 cycles of Q7 are lost.
"""
import os
import sys
import urllib.request

URL = 'https://raw.githubusercontent.com/cmusphinx/cmudict/master/cmudict.dict'
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(HERE, 'data', 'cmudict.dict')
VALID = set('AA AE AH AO AW AY B CH D DH EH ER EY F G HH IH IY JH K L M N NG OW OY P R S SH T TH UH UW V W Y Z ZH'.split())

EXPECT = dict(words=126038, phonemes=39, tokens=800114, bigram_types=1271,
              forbidden=250, simple_edges=700, simple_beta1=662,
              beta0=(1, 1, 260, 5358, 25362))


def load(path):
    """Read cmudict; return {spelling: tuple of phonemes}.

    Inline '#' comments are stripped.  For each spelling the first line with a
    pronunciation consisting only of valid ARPAbet phonemes is kept.
    """
    words = {}
    for raw in open(path, encoding='utf-8', errors='replace'):
        line = raw.split('#', 1)[0].strip()
        if not line or line.startswith(';;;'):
            continue
        parts = line.split()
        if len(parts) < 2:
            continue
        w = parts[0].split('(')[0].lower()
        ps = tuple(p.rstrip('012') for p in parts[1:])
        if ps and set(ps) <= VALID:
            words.setdefault(w, ps)
    return words


def debruijn_stats(words, k):
    V, E = set(), set()
    for ps in words.values():
        for i in range(len(ps) - k + 2):
            V.add(ps[i:i + k - 1])
        for i in range(len(ps) - k + 1):
            E.add(ps[i:i + k])
    parent = {v: v for v in V}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for e in E:
        a, b = find(e[:-1]), find(e[1:])
        if a != b:
            parent[a] = b
    b0 = len({find(v) for v in V})
    return len(V), len(E), b0, len(E) - len(V) + b0 if V else 0


def components(nodes, edges):
    """Number of connected components of the undirected graph (nodes, edges)."""
    parent = {v: v for v in nodes}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, bb in edges:
        ra, rb = find(a), find(bb)
        if ra != rb:
            parent[ra] = rb
    return len({find(v) for v in nodes})


def main():
    args = [a for a in sys.argv[1:] if a != '--check']
    path = args[0] if args else CACHE
    if args and not os.path.exists(path):
        print(f'input file not found: {path} (no download is attempted for an explicit path)')
        sys.exit(2)
    if not os.path.exists(path):
        print('downloading cmudict ...', flush=True)
        urllib.request.urlretrieve(URL, path)
    words = load(path)
    toks = sum(len(v) for v in words.values())
    ph = sorted({x for v in words.values() for x in v})
    big = {tuple(ps[i:i + 2]) for ps in words.values() for i in range(len(ps) - 1)}
    und = {frozenset(b) for b in big if b[0] != b[1]}
    loops = {b for b in big if b[0] == b[1]}
    n_comp = components(ph, [tuple(e) for e in und]) if ph else 0
    simple_beta1 = len(und) - len(ph) + n_comp if ph else 0
    got = dict(words=len(words), phonemes=len(ph), tokens=toks,
               bigram_types=len(big), forbidden=len(ph) ** 2 - len(big),
               simple_edges=len(und), simple_beta1=simple_beta1)
    print(f"words={got['words']} phonemes={got['phonemes']} tokens={got['tokens']}")
    pct = f"{100 * got['forbidden'] / len(ph) ** 2:.1f}%" if ph else "n/a"
    print(f"bigram types={got['bigram_types']} forbidden={got['forbidden']} ({pct})")
    print(f"simple graph: |V|={len(ph)} |E|={len(und)} loops={len(loops)} "
          f"components={n_comp} cycle_rank={simple_beta1}")
    prev = None
    b0s = []
    for k in (2, 3, 4, 5, 6):
        V, E, b0, b1 = debruijn_stats(words, k)
        b0s.append(b0)
        ratio = '' if prev is None else (f'{b0 / prev:.2f}' if prev else 'n/a')
        density = f'{b1 / V:.2f}' if V else 'n/a'
        print(f'G{k}: |V|={V} |E|={E} beta0={b0} beta1={b1} beta1/|V|={density} '
              f'beta0_ratio={ratio}')
        prev = b0
    print(f'BOC (recount, not computed from data): Q7 V=128 E=448 beta1={7 * 64 - 128 + 1}; '
          f'observed V=111 E=362 beta1={362 - 111 + 1}; lost cycles={7 * 64 - 128 + 1 - (362 - 111 + 1)}')
    bad = [k for k in ('words', 'phonemes', 'tokens', 'bigram_types', 'forbidden',
                       'simple_edges', 'simple_beta1') if got[k] != EXPECT[k]]
    if tuple(b0s) != EXPECT['beta0']:
        bad.append(f"beta0={tuple(b0s)} != {EXPECT['beta0']}")
    if bad:
        print('CANONICAL MISMATCH:', bad)
        sys.exit(1)
    print('canonical check OK')


if __name__ == '__main__':
    main()
