#!/usr/bin/env python3
"""Forb series: check every OP status mention against data/op_status.json.

Fails (exit 1) if:
  * the canonical status file is missing;
  * any HTML file is missing;
  * a table row / status tag for OPn contradicts the canonical status;
  * a file still numbers the locality-horizon problem as OP4 (must be OP12;
    OP4 is the Chomsky-hierarchy question).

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
FILES = [f for f in PAPERS if os.path.exists(os.path.join(BASE, f))]
NEWS_DIR = os.path.join(BASE, 'News')
FILES += sorted('News/' + f for f in os.listdir(NEWS_DIR) if f.endswith('.html'))

CLASSES = [('Withdrawn', ('withdrawn',)),
           ('Conjectural', ('conjectural',)),
           ('Partial', ('partial',)),
           ('Unimplemented', ('unimplemented', 'designed')),
           ('Resolved', ('resolved',)),
           ('Open', ('open',))]


def classify(text):
    low = text.lower()
    for status, words in CLASSES:
        for w in words:
            if w in low:
                return status
    return None


def main():
    if not os.path.exists(CANON):
        print('❌ missing canonical OP status file: data/op_status.json')
        sys.exit(1)
    J = json.load(open(CANON, encoding='utf-8'))['open_problems']
    allowed = {k: v['status'] for k, v in J.items()}
    errors, checked = [], 0

    for p in PAPERS:
        if not os.path.exists(os.path.join(BASE, p)):
            errors.append(f'missing HTML file: {p}')

    for rel in FILES:
        t = open(os.path.join(BASE, rel), encoding='utf-8').read()

        # (a) status table rows: <tr> containing an OP cell; last cell = status
        for row in re.findall(r'<tr[^>]*>.*?</tr>', t, flags=re.S):
            m = re.search(r'<t[dh][^>]*>\s*(?:<strong>|</?em>)?\s*OP(\d+)', row)
            if not m:
                continue
            op = 'OP' + m.group(1)
            cells = re.findall(r'<td[^>]*>(.*?)</td>', row, flags=re.S)
            if not cells:
                continue
            st = classify(cells[-1])
            if st is None:
                continue
            checked += 1
            if op not in allowed:
                errors.append(f'{rel}: unknown OP {op} in the status table')
            elif st != allowed[op]:
                errors.append(f'{rel}: table says {op} = {st}, canonical = {allowed[op]}')

        # (b) bracket tags: "OPn ... [RESOLVED ...]"
        for m in re.finditer(r'(?<!PA-)OP(\d+)[^\[\]]{0,200}\[\s*([A-Z][A-Z ]{2,14})', t):
            op, word = 'OP' + m.group(1), m.group(2).strip().title()
            st = classify(word)
            if st is None or st not in ('Resolved', 'Open', 'Partial', 'Conjectural', 'Withdrawn'):
                continue
            checked += 1
            if op in allowed and st != allowed[op]:
                errors.append(f'{rel}: tag [{word}] says {op} = {st}, canonical = {allowed[op]}')

        # (c) locality still numbered OP4 (within one table row or one sentence)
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
