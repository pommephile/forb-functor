#!/usr/bin/env python3
"""Forb series: check every OP status mention against data/op_status.json.

Checks (all must pass; exit 1 otherwise):
  1. canonical file and all 28 expected HTML files exist (7 papers + 7 News,
     English + ja/);
  2. every OP status table row agrees with the canonical status, and its status
     cell holds exactly one status word (case-insensitive; retired words are an
     error);
  3. status-tag spans <span class="status-tag status-X">WORD</span> agree;
  4. bracket tags "OPn ... [WORD ...]" agree; unknown, retired, mixed-case or
     non-ASCII tag words are an error;
  5. prose claims "OPn ... CONNECTOR STATUS" agree, with CONNECTOR covering
     is/are/was/were/has been/have been/remains/remained/considered/fully/= /:
     /( and ->; retired words (unresolved, unsolved, closed, solved, settled,
     done, fixed) after OPn are an error; Japanese prose "OPn は/が/を/も/の状態：
     STATUS" is checked too, with Japanese status words mapped (未解決/閉じた
     rejected; quotations ending in と印づけ/と書/と記/と主張/と扱/とみな are
     skipped as reported history);
  6. the locality-horizon problem is numbered OP12 (not OP4);
  7. Survey and Survey News (English and ja/) each carry 12 OP rows.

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
STATUS_RE_I = re.compile(r'\b(' + '|'.join(STATUSES) + r')\b', re.I)
RETIRED_WORDS = ('UNRESOLVED', 'UNSOLVED', 'CLOSED', 'SOLVED', 'SETTLED', 'DONE', 'FIXED')
RETIRED_TAGS = RETIRED_WORDS
RETIRED_RE_I = re.compile(r'\b(' + '|'.join(RETIRED_WORDS) + r')\b', re.I)
JA_STATUS = {'解決済み': 'Resolved', '解決': 'Resolved', '撤回済み': 'Withdrawn', '撤回': 'Withdrawn',
             '予想': 'Conjectural', '未実装': 'Unimplemented', '未解決': None, '閉じた': None}


def strip_tags(s):
    return re.sub(r'<[^>]+>', ' ', s)


def classify(text):
    """Return the first status word (word-boundary match), or None."""
    m = STATUS_RE.search(strip_tags(text))
    return m.group(1) if m else None


def classify_ci(text):
    """Case-insensitive status classification (returns canonical capitalisation)."""
    m = STATUS_RE_I.search(strip_tags(text))
    return m.group(1).capitalize() if m else None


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

        # (a) status table rows: exactly one status word (case-insensitive), no retired word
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
            found = [w.capitalize() for w in STATUS_RE_I.findall(cell_text)]
            retired = RETIRED_RE_I.findall(cell_text)
            if len(found) != 1 or retired:
                errors.append(f'{rel}: OP table row for {op} status cell must hold one status word: {cell_text.strip()[:60]!r} (found {found + retired})')
                continue
            st = found[0]
            checked += 1
            if op not in allowed:
                errors.append(f'{rel}: unknown OP {op} in the status table')
            elif st != allowed[op]:
                errors.append(f'{rel}: table says {op} = {st}, canonical = {allowed[op]}')
        if rel in SURVEYS and rows != 12:
            errors.append(f'{rel}: expected 12 OP table rows, found {rows}')

        # (a2) status-tag spans: <span class="status-tag status-X">WORD</span>
        for m in re.finditer(r'<span class="status-tag status-([A-Za-z]+)">([^<]*)</span>', t):
            cls, txt = m.group(1), m.group(2).strip()
            st_txt = classify_ci(txt)
            if cls in STATUSES and st_txt != cls:
                errors.append(f'{rel}: status-tag span says status-{cls} but text is {txt!r}')

        # (b) bracket tags: "OPn ... [WORD" (case-insensitive; any non-status word is an error)
        for m in re.finditer(r'(?<!PA-)OP(\d+)(?:(?!OP\d|</div)[^\[\]]){0,200}\[\s*([A-Za-z][A-Za-z ]{2,14})', t):
            op, word = 'OP' + m.group(1), m.group(2).strip()
            st = classify_ci(word)
            if st is None:
                errors.append(f'{rel}: unknown/retired status tag [{word}] near {op}')
                continue
            checked += 1
            if op in allowed and st != allowed[op]:
                errors.append(f'{rel}: tag [{word}] says {op} = {st}, canonical = {allowed[op]}')
        for m in re.finditer(r'(?<!PA-)OP(\d+)(?:(?!OP\d|</div)[^\[\]]){0,200}\[\s*([^\x00-\x7F][^\]]{0,10})', t):
            errors.append(f'{rel}: non-ASCII status tag [{m.group(2).strip()}] near OP{m.group(1)}')

        # (c) prose "OPn ... CONNECTOR STATUS" (English, case-insensitive status word)
        prose = re.sub(r'<tr[^>]*>.*?</tr>', ' ', t, flags=re.S)
        plain_prose = re.sub(r'<[^>]+>', ' ', prose)
        CONN = r'(?:is|are|was|were|has been|have been|remains|remained|considered|fully|=|→|:\s*|\(\s*)'
        st_alt = '|'.join(STATUSES)
        pat = (r'(?<!PA-)OP(\d+)(?:(?!OP\d)[^.<]){0,80}?(?<![A-Za-z])' + CONN +
               r'\s*(?:now\s+)?(' + st_alt + r')\b')
        for m in re.finditer(pat, plain_prose, flags=re.I):
            op, st = 'OP' + m.group(1), m.group(2).capitalize()
            checked += 1
            if op in allowed and st != allowed[op]:
                errors.append(f'{rel}: prose says {op} is {st}, canonical = {allowed[op]}')
        # retired / unknown English status words in prose, with any connector
        ret = (r'(?<!PA-)OP(\d+)(?:(?!OP\d)[^.<]){0,60}?(?<![A-Za-z])' + CONN +
               r'\s*(?:now\s+)?(' + '|'.join(RETIRED_WORDS) + r')\b')
        for m in re.finditer(ret, plain_prose, flags=re.I):
            errors.append(f'{rel}: retired/unknown status word {m.group(2)!r} in prose for OP{m.group(1)}')

        # (c2) Japanese prose: OPn + particle/conjunction + status (English word or Japanese word)
        ja_alt = '|'.join(JA_STATUS)
        jpat = (r'(?<!PA-)OP(\d+)(?:(?!OP\d)[^。<.\n]){0,40}?(?:は|が|を|も|の状態[:：]|＝)\s*[「『]?\s*'
                r'(?:部分的に|既に|すでに|完全に)?\s*(?:(' + st_alt + r')\b|(' + ja_alt + r'))')
        for m in re.finditer(jpat, plain_prose, flags=re.I):
            op = 'OP' + m.group(1)
            tail = plain_prose[m.end():m.end() + 24]
            if any(mk in tail for mk in ('と印づけ', 'と書', 'と記', 'と主張', 'と扱', 'とみな')):
                continue  # reported (past) claim quoted as history
            if m.group(2):
                st, word = m.group(2).capitalize(), m.group(2)
                checked += 1
                if op in allowed and st != allowed[op]:
                    errors.append(f'{rel}: prose says {op} is {st}, canonical = {allowed[op]}')
            else:
                word = m.group(3)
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
