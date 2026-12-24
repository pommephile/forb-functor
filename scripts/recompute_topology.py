#!/usr/bin/env python3
"""Recompute the numbers quoted in the Topology paper (revised 2026-12-24).

Usage:
    python3 scripts/recompute_topology.py [path/to/cmudict.dict]

If no path is given, cmudict.dict is downloaded from
https://raw.githubusercontent.com/cmusphinx/cmudict/master/cmudict.dict
(cached in data/cmudict.dict).

Conventions (all stated in the paper):
  * 39 ARPAbet phonemes; stress digits stripped; "(n)" variant markers stripped
    from word spellings; only the first pronunciation of each spelling is used.
  * Bigram graph: vertices = 39 phonemes, edges = distinct adjacent phoneme
    pairs observed in the corpus (counts do not matter here).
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


def load(path):
    words = {}
    for line in open(path, encoding='utf-8', errors='replace'):
        if line.startswith(';;;') or not line.strip():
            continue
        parts = line.split()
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
    return len(V), len(E), b0, len(E) - len(V) + b0


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else CACHE
    if not os.path.exists(path):
        print('downloading cmudict ...', flush=True)
        urllib.request.urlretrieve(URL, path)
    words = load(path)
    toks = sum(len(v) for v in words.values())
    ph = sorted({x for v in words.values() for x in v})
    print(f'words={len(words)} phonemes={len(ph)} tokens={toks}')
    # bigram graph
    big = {tuple(ps[i:i + 2]) for ps in words.values() for i in range(len(ps) - 1)}
    print(f'bigram types={len(big)} forbidden={len(ph) ** 2 - len(big)} '
          f'({100 * (len(ph) ** 2 - len(big)) / len(ph) ** 2:.1f}%)')
    prev = None
    for k in (2, 3, 4, 5, 6):
        V, E, b0, b1 = debruijn_stats(words, k)
        ratio = '' if prev is None else f'{b0 / prev:.2f}'
        print(f'G{k}: |V|={V} |E|={E} beta0={b0} beta1={b1} beta1/|V|={b1 / V:.2f} '
              f'beta0_ratio={ratio}')
        prev = b0
    print(f'BOC: Q7 V=128 E=448 beta1={7 * 64 - 128 + 1}; '
          f'observed V=111 E=362 beta1={362 - 111 + 1}; lost cycles={7 * 64 - 128 + 1 - (362 - 111 + 1)}')


if __name__ == '__main__':
    main()
