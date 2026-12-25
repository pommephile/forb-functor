#!/usr/bin/env python3
"""Forb series: check every OP status mention against data/op_status.json.

Checks (all must pass; exit 1 otherwise):
  1. canonical file and all 28 expected HTML files exist (7 papers + 7 News,
     English + ja/);
  2. every OP status table row agrees with the canonical status; its status
     cell must hold exactly one status word (case-insensitive), must not contain
     NOT, and must not contain a retired word;
  3. status-tag spans (any attribute order): a span with class status-tag and a
     status-* class must have matching text; when the span sits in an OP heading
     (div.num/div.label starting with "OPn") the status must match op_status.json;
     a status word in a span whose class is not a status class is an error;
  4. bracket tags "OPn ... [WORD ...]" must be a single UPPERCASE canonical word
     without NOT; unknown, retired, mixed-case, negated or non-ASCII tags are
     errors, and full-width / 【】 brackets after OPn are always errors;
  5. prose is checked block by block (paragraph/li/td/h/div), for:
     - English: "OPn ... CONNECTOR STATUS", CONNECTOR = is/are/was/were/has been/
       has now been/have been/remains/remained/considered/fully/marked/listed
       as/becomes/became/got/→/=/—/–/-/, /: /( ; optional "now", "partially"
       (→ Partial), a negation ("is not Open" is an error), and curly quotes;
       the form "STATUS: OPn" as well; retired words (unresolved, unsolved,
       closed, solved, settled, done, fixed, completed, finished) after any
       connector are errors; "OP 12" with a space is normalised;
     - Japanese: "OPn は/が/を/も/で/、/の状態：/：/＝/（ STATUS" with Japanese
       status words mapped (解決/解決済み→Resolved, 撤回/撤回済み→Withdrawn, 予想,
       未実装; 未解決/閉じた/保留/完了/決着 rejected), "部分的に解決"→Partial;
       Japanese particles followed by an English retired word are errors; a
       history marker (…と印づけていた etc.) skips its own clause but any status
       claimed after it in the same sentence is still checked; an unrecognised
       hiragana predicate after は/が is an error;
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
UPPER_STATUS = {s.upper() for s in STATUSES}
STATUS_RE = re.compile(r'\b(' + '|'.join(STATUSES) + r')\b')
STATUS_RE_I = re.compile(r'\b(' + '|'.join(STATUSES) + r')\b', re.I)
RETIRED_WORDS = ('UNRESOLVED', 'UNSOLVED', 'CLOSED', 'SOLVED', 'SETTLED', 'DONE', 'FIXED', 'COMPLETED', 'FINISHED')
RETIRED_TAGS = RETIRED_WORDS
RETIRED_RE_I = re.compile(r'\b(' + '|'.join(RETIRED_WORDS) + r')\b', re.I)
JA_STATUS = {'解決済み': 'Resolved', '解決': 'Resolved', '撤回済み': 'Withdrawn', '撤回': 'Withdrawn',
             '予想': 'Conjectural', '未実装': 'Unimplemented', '未解決': None, '閉じた': None,
             '保留': None, '完了': None, '完了した': None, '決着': None, '決着した': None}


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
            if len(found) != 1 or retired or re.search(r'\bNOT\b', cell_text, flags=re.I):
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

        # (a2) status-tag spans (any attribute order): class suffix and text must agree,
        # and when the span sits in an OP heading the status must match the canonical one
        for m in re.finditer(r'<span([^>]*)>([^<]*)</span>', t):
            cm = re.search(r'class="([^"]*)"', m.group(1))
            if not cm or 'status-tag' not in cm.group(1).split():
                continue
            classes = cm.group(1).split()
            sufs = [c[len('status-'):] for c in classes if c.startswith('status-') and c != 'status-tag']
            txt = m.group(2).strip()
            st_txt = classify_ci(txt)
            if not sufs:
                if st_txt is not None:
                    errors.append(f'{rel}: status-tag span has no status-* class but text {txt!r}')
                continue
            cls = sufs[0]
            if cls.upper() not in UPPER_STATUS:
                if st_txt is not None:
                    errors.append(f'{rel}: status-tag span class status-{cls} is not a status but text is {txt!r}')
                continue
            norm = cls.capitalize()
            if st_txt != norm:
                errors.append(f'{rel}: status-tag span says status-{cls} but text is {txt!r}')
                continue
            head = t[max(0, m.start() - 400):m.start()]
            cut = max(head.rfind('<div class="label"'), head.rfind('<div class="num"'))
            if cut >= 0:
                head = head[cut:]
            mm = re.match(r'\s*OP(\d+)\b', strip_tags(head))
            op = 'OP' + mm.group(1) if mm else None
            checked += 1
            if op and op in allowed and norm != allowed[op]:
                errors.append(f'{rel}: status-tag span near {op} says {norm}, canonical = {allowed[op]}')

        # (b) bracket tags: "OPn ... [WORD" — one canonical UPPERCASE word, no NOT, ASCII brackets only
        for m in re.finditer(r'(?<!PA-)OP(\d+)(?:(?!OP\d|</div)[^\[\]]){0,200}\[\s*([A-Za-z]{2,15})', t):
            op, word = 'OP' + m.group(1), m.group(2).strip()
            st = classify_ci(word)
            if st is None:
                errors.append(f'{rel}: unknown/retired status tag [{word}] near {op}')
                continue
            if word.upper() != word or re.search(r'\bNOT\b', word.upper()):
                errors.append(f'{rel}: malformed status tag [{word}] near {op} (use UPPERCASE, no NOT)')
                continue
            checked += 1
            if op in allowed and st != allowed[op]:
                errors.append(f'{rel}: tag [{word}] says {op} = {st}, canonical = {allowed[op]}')
        for m in re.finditer(r'(?<!PA-)OP(\d+)(?:(?!OP\d|</div)[^\[\]［］【】]){0,200}[［【]\s*([^］】]{1,14})', t):
            errors.append(f'{rel}: full-width / 【】 status tag [{m.group(2).strip()}] near OP{m.group(1)}')

        # (c) prose, checked block by block (paragraph / list item / cell / heading)
        blocks = re.split(r'(?is)</(?:p|li|td|th|h\d|div|tr)>', t)
        CONN = (r'(?:is|are|was|were|has been|has now been|have been|remains|remained|considered|fully|marked|'
                r'listed as|becomes|became|got|→|=|—|–|-|,\s*|:\s*|\(\s*)')
        st_alt = '|'.join(STATUSES)
        for blk in [b for b in blocks if '<tr' not in b]:
            plain_prose = re.sub(r'<[^>]+>', ' ', blk)
            if 'OP' not in plain_prose:
                continue
            plain_prose = re.sub(r'(?<!PA-)OP\s+(\d+)', r'OP\1', plain_prose)
            raw_prose = plain_prose
            plain_prose = re.sub(r'OP\d+[^。<]{0,40}(?:と印づけていた|と書いていた|と記していた|と主張していた|と扱っていた|とみなしていた)', ' ', plain_prose)
            # status written before the OP number ("Resolved: OP8")
            for m in re.finditer(r'(?<![A-Za-z])(' + st_alt + r')\s*:\s*(?<!PA-)OP(\d+)', plain_prose, flags=re.I):
                op, st = 'OP' + m.group(2), m.group(1).capitalize()
                checked += 1
                if op in allowed and st != allowed[op]:
                    errors.append(f'{rel}: prose says {op} is {st}, canonical = {allowed[op]}')
            W = r'(?:(?!OP\d|\.\s+(?=[A-Z])).){0,100}?'
            pat = (r'(?<!PA-)OP(\d+)' + W + r'(?<![A-Za-z])' + CONN +
                   r'\s*(?:,\s*now\s+|now\s+)?(not\s+)?[“"\'’‘]?((?:partially\s+)?(?:' + st_alt + r'))\b')
            for m in re.finditer(pat, plain_prose, flags=re.I):
                op = 'OP' + m.group(1)
                if m.group(2):
                    errors.append(f'{rel}: negated status for {op}: {m.group(0)[-40:]!r}')
                    continue
                st = 'Partial' if m.group(3).lower().startswith('partially') else m.group(3).capitalize()
                checked += 1
                if op in allowed and st != allowed[op]:
                    errors.append(f'{rel}: prose says {op} is {st}, canonical = {allowed[op]}')
            ret = (r'(?<!PA-)OP(\d+)' + W + r'(?<![A-Za-z])' + CONN +
                   r'\s*(?:now\s+)?(?:not\s+)?(' + '|'.join(RETIRED_WORDS) + r')\b')
            for m in re.finditer(ret, plain_prose, flags=re.I):
                errors.append(f'{rel}: retired/unknown status word {m.group(2)!r} in prose for OP{m.group(1)}')

            # (c2) Japanese prose
            ja_alt = '|'.join(JA_STATUS)
            jpat = (r'(?<!PA-)OP(\d+)(?:(?!OP\d)[^。<.\n]){0,40}?(?:は|が|を|も|で|の状態[:：]|：|＝|（|、)\s*[「『]?\s*'
                    r'(?:部分的に|既に|すでに|完全に)?\s*(?:(' + st_alt + r')\b|(' + '|'.join(RETIRED_WORDS) + r')\b|(' + ja_alt + r'))')
            for m in re.finditer(jpat, plain_prose, flags=re.I):
                op = 'OP' + m.group(1)
                word = m.group(2) or m.group(3) or m.group(4)
                is_partial = '部分的に' in plain_prose[max(0, m.start()):m.end()]
                if m.group(2):
                    st = 'Partial' if is_partial else word.capitalize()
                elif m.group(3):
                    errors.append(f'{rel}: retired/unknown status word {word!r} in Japanese prose for {op}')
                    continue
                else:
                    st = 'Partial' if is_partial and word in ('解決', '解決済み') else JA_STATUS[word]
                    if st is None:
                        errors.append(f'{rel}: unknown/ambiguous Japanese status word {word!r} for {op} (write the canonical status word)')
                        continue
                checked += 1
                if op in allowed and st != allowed[op]:
                    errors.append(f'{rel}: prose says {op} is {st} ({word}), canonical = {allowed[op]}')

            # Japanese sentence with a history marker: check any status claimed after the marker
            for m in re.finditer(r'OP(\d+)[^。]{0,60}?と(?:印づけていた|書いていた|記していた|主張していた|扱っていた|みなしていた)[^。]{0,15}?[がけけれど、][^。]{0,30}?((?:部分的に)?(?:' + '|'.join(JA_STATUS) + r'))', raw_prose):
                op, word = 'OP' + m.group(1), m.group(2)
                st = JA_STATUS[word]
                checked += 1
                if st is not None and op in allowed and st != allowed[op]:
                    errors.append(f'{rel}: prose says {op} is {st} ({word}) after a historical note, canonical = {allowed[op]}')
            # unknown Japanese status-like predicate after the topic particle (e.g. は解けた)
            for m in re.finditer(r'OP(\d+)[^。]{0,20}?(?:は|が)[^。]{0,6}?([ぁ-ん]{1,4}[ただ])(?=[。、）])', plain_prose):
                w = m.group(2)
                if w in ('すべて', 'もとの', 'ためだ', 'ことだ'):
                    continue
                errors.append(f'{rel}: unrecognised Japanese status-like word {w!r} for OP{m.group(1)} (write the canonical status word)')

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
