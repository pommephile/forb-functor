#!/usr/bin/env python3
"""Forb series: check every OP status mention against data/op_status.json.

Checks (all must pass; exit 1 otherwise):
  1. canonical file and all 28 expected HTML files (English + Japanese) exist;
  2. every OP status table row agrees with the canonical status, and an
     unknown/empty status cell is an error (not ignored);
  3. bracket tags "OPn ... [WORD ...]" agree;
  4. prose claims of the form "OPn ... is/are/was/were/has been/= STATUS" agree
     (case-insensitive on the status word);
  5. the locality-horizon problem is numbered OP12 (not OP4);
  6. Survey and Survey News each carry 12 OP rows.

Run before every commit.
"""
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANON = os.path.join(BASE, 'data', 'op_status.json')

PAPERS = ['Forbidden_Pattern_Functor.html', 'Forb_Survey.html', 'OP11_Categorical_Unification.html',
          'Forb_Topological_Grammar.html', 'Forb_Functor_Tower.html', 'Forb_PA_Godel.html',
          'Forb_LLM_Constrained_Decoding.html']
NEWS = ['Forb_News_Fundamental.html', 'Forb_News_LLM.html', 'Forb_News_PA_Encoding.html',
        'Forb_News_Survey.html', 'Forb_News_Topology.html', 'Forb_News_Tower.html',
        'Forb_News_Unification.html']
FILES = (PAPERS + ['News/' + n for n in NEWS]
         + ['ja/' + p for p in PAPERS] + ['ja/News/' + n for n in NEWS])
SURVEYS = ('Forb_Survey.html', 'News/Forb_News_Survey.html',
           'ja/Forb_Survey.html', 'ja/News/Forb_News_Survey.html')

STATUSES = ('Withdrawn', 'Conjectural', 'Partial', 'Unimplemented', 'Resolved', 'Open')
STATUS_RE = re.compile(r'\b(' + '|'.join(STATUSES) + r')\b')
RETIRED_TAGS = ('UNRESOLVED', 'CLOSED', 'SOLVED', 'SETTLED', 'DONE', 'FIXED')
JA_STATUS = {'解決済み': 'Resolved', '解決': 'Resolved', '撤回済み': 'Withdrawn', '撤回': 'Withdrawn',
             '予想': 'Conjectural', '未実装': 'Unimplemented', '未解決': None}


def strip_tags(s):
    return re.sub(r'<[^>]+>', ' ', s)


def classify(text):
    """Return the first status word (word-boundary match), or None."""
    m = STATUS_RE.search(strip_tags(text))
    return m.group(1) if m else None


def main():
    if not os.path.exists(CANON):
        print('❌ missing canonical OP status file: data/op_status.json')
        sys.exit(1)
    J = json.load(open(CANON, encoding='utf-8'))['open_problems']
    allowed = {k: v['status'] for k, v in J.items()}
    errors, checked = [], 0

    for rel in FILES:
        if not os.path.exists(os.path.join(BASE, rel)):
            errors.append(f'missing HTML file: {rel}')

    for rel in FILES:
        p = os.path.join(BASE, rel)
        if not os.path.exists(p):
            continue
        t = open(p, encoding='utf-8').read()

        # (a) status table rows
        rows = 0
        for row in re.findall(r'<tr[^>]*>.*?</tr>', t, flags=re.S):
            cells = re.findall(r'<td[^>]*>(.*?)</td>', row, flags=re.S)
            if len(cells) < 2:
                continue
            m = re.match(r'\s*OP(\d+)\b', strip_tags(cells[0]))
            if not m:
                continue
            op = 'OP' + m.group(1)
            rows += 1
            cell_text = strip_tags(cells[-1])
            found = STATUS_RE.findall(cell_text)
            if len(found) != 1:
                errors.append(f'{rel}: OP table row for {op} has {len(found)} status words in its status cell: {cell_text.strip()[:60]!r} (need exactly one)')
                continue
            st = found[0]
            checked += 1
            if op not in allowed:
                errors.append(f'{rel}: unknown OP {op} in the status table')
            elif st != allowed[op]:
                errors.append(f'{rel}: table says {op} = {st}, canonical = {allowed[op]}')
        if rel in SURVEYS and rows != 12:
            errors.append(f'{rel}: expected 12 OP table rows, found {rows}')

        # (b) bracket tags: "OPn ... [WORD"
        for m in re.finditer(r'(?<!PA-)OP(\d+)(?:(?!OP\d|</div)[^\[\]]){0,200}\[\s*([A-Z][A-Z ]{2,14})', t):
            op, word = 'OP' + m.group(1), m.group(2).strip().title()
            st = classify(word)
            if st is None:
                if word.upper() in RETIRED_TAGS:
                    errors.append(f'{rel}: unknown/retired status tag [{word}] near {op}')
                continue
            checked += 1
            if op in allowed and st != allowed[op]:
                errors.append(f'{rel}: tag [{word}] says {op} = {st}, canonical = {allowed[op]}')

        # (c) prose "OPn ... is/are/= STATUS"
        plain = re.sub(r'<[^>]+>', ' ', t)
        prose = re.sub(r'<tr[^>]*>.*?</tr>', ' ', t, flags=re.S)
        plain_prose = re.sub(r'<[^>]+>', ' ', prose)
        pat = (r'(?<!PA-)OP(\d+)(?:(?!OP\d)[^.<]){0,80}?'
               r'(?:(?<![A-Za-z])(?:is|are|was|were|=|has been|have been|remains|remained)\s*|:\s*|\s*\(\s*)'
               r'(?:now\s+)?(' + '|'.join(STATUSES) + r')\b')
        for m in re.finditer(pat, plain_prose, flags=re.I):
            op, st = 'OP' + m.group(1), m.group(2).capitalize()
            checked += 1
            if op in allowed and st != allowed[op]:
                errors.append(f'{rel}: prose says {op} is {st}, canonical = {allowed[op]}')
        # retired / unknown English status words in prose
        ret = (r'(?<!PA-)OP(\d+)(?:(?!OP\d)[^.<]){0,60}?(?:is|are|was|were|remains|remained)\s+'
               r'(?:now\s+)?(' + '|'.join(RETIRED_TAGS) + r')\b')
        for m in re.finditer(ret, plain_prose, flags=re.I):
            errors.append(f'{rel}: retired/unknown status word {m.group(2)!r} in prose for OP{m.group(1)}')

        # (c2) Japanese prose "OPn は/が STATUS" (English status word or Japanese word)
        ja_words = '|'.join(JA_STATUS)
        for m in re.finditer(r'(?<!PA-)OP(\d+)[^。<.]{0,40}?(?:は|が)\s*(' + '|'.join(STATUSES) + r')\b', plain_prose):
            op, st = 'OP' + m.group(1), m.group(2)
            checked += 1
            if op in allowed and st != allowed[op]:
                errors.append(f'{rel}: prose says {op} is {st}, canonical = {allowed[op]}')
        for m in re.finditer(r'(?<!PA-)OP(\d+)[^。<.]{0,40}?(?:は|が)\s*(' + ja_words + r')', plain_prose):
            op, word = 'OP' + m.group(1), m.group(2)
            st = JA_STATUS[word]
            if st is None:
                errors.append(f'{rel}: unknown/ambiguous Japanese status word {word!r} for {op} (write the canonical status word)')
                continue
            checked += 1
            if op in allowed and st != allowed[op]:
                errors.append(f'{rel}: prose says {op} is {st} ({word}), canonical = {allowed[op]}')

        # (d) locality still numbered OP4
        for row in re.findall(r'<tr[^>]*>.*?</tr>', t, flags=re.S):
            if 'ocality' in row and re.search(r'OP4\b', row):
                errors.append(f'{rel}: locality row still numbered OP4 (use OP12): ...{row[:90]}...')
        for m in re.finditer(r'OP4[^.]{0,50}[Ll]ocality|[Ll]ocality[^.]{0,50}OP4', t):
            errors.append(f'{rel}: locality horizon still numbered OP4 (use OP12): ...{m.group(0)[:70]}...')

    if checked == 0:
        errors.append('no OP status mention was checked at all')

    if errors:
        print('❌ OP STATUS MISMATCH:')
        for e in errors:
            print('  ' + e)
        print(f'\n{checked} status mentions checked across {len(FILES)} files')
        sys.exit(1)
    print(f'✅ OP statuses consistent across {len(FILES)} files ({checked} status mentions checked)')


if __name__ == '__main__':
    main()
