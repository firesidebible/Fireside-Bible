#!/usr/bin/env python3
"""Resolve claude/chrono/order-*.txt against fsb-content.json.

Writes fsb-chrono.json (the reading order the web reader and the print build use)
and checks that every verse of the chosen books is read exactly once, and that every
passage that starts or ends inside a chapter does so at one of the text's own headings.

Usage: python3 claude/chrono/build_order.py [order files...]
"""
import json, re, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
content = json.load(open(os.path.join(ROOT, 'fsb-content.json')))
BOOKS = {}
TESTAMENT = {}
for t in content['testaments']:
    for b in t['books']:
        BOOKS[b['name']] = b
        TESTAMENT[b['name']] = t['name']

def verse_count(book, ch):
    c = BOOKS[book]['chapters'][ch - 1]
    assert c['number'] == ch, (book, ch)
    return max(v[2] for v in c['verses'])

def heading_starts(book, ch):
    """Verse numbers at which a heading in this chapter begins its range."""
    c = BOOKS[book]['chapters'][ch - 1]
    out = set()
    for p, k in zip(c['paragraphs'], c['kinds']):
        if k == 'heading':
            m = re.search(r'·\s*(\d+):(\d+)', p)
            if m and int(m.group(1)) == ch:
                out.add(int(m.group(2)))
    return out

LINE = re.compile(r'^(.+?) (\d+)(?::(\d+))?(?:-(\d+)(?::(\d+))?)?$')

def parse(path):
    parts, cur = [], None
    for raw in open(path, encoding='utf-8'):
        line = raw.rstrip('\n')
        if not line.strip() or line.startswith('# '):
            continue
        if line.startswith('## '):
            cur = {'title': line[3:].strip(), 'passages': []}
            parts.append(cur)
            continue
        ref = line.split(' | ')[0].strip()
        m = LINE.match(ref)
        if not m:
            sys.exit(f'bad line: {line}')
        book, c1, v1, c2, v2 = m.groups()
        if book not in BOOKS:
            sys.exit(f'unknown book: {book}')
        c1 = int(c1)
        if c2 is None:
            c2 = c1
            v2 = v2  # None
            if v1 is not None:
                sys.exit(f'single verse passages are not used: {line}')
        c2 = int(c2)
        if v1 is None and v2 is not None:   # "Book 3-4:7" not used
            sys.exit(f'bad range: {line}')
        if v1 is not None and v2 is None:   # "Book 3:5-7" means 3:5-3:7
            v2, c2 = c2, c1
        v1 = int(v1) if v1 else 1
        v2 = int(v2) if v2 else verse_count(book, c2)
        cur['passages'].append({'book': book, 'from': [c1, v1], 'to': [c2, v2]})
    return parts

def main():
    files = sys.argv[1:] or [os.path.join(ROOT, 'claude/chrono/order-ot.txt')]
    parts = []
    for f in files:
        parts += parse(f)
    seen = {}
    problems = []
    for part in parts:
        for p in part['passages']:
            b = p['book']; (c1, v1), (c2, v2) = p['from'], p['to']
            if v1 != 1 and v1 not in heading_starts(b, c1):
                problems.append(f'{b} {c1}:{v1} starts inside a section')
            if v2 != verse_count(b, c2) and (v2 + 1) not in heading_starts(b, c2):
                problems.append(f'{b} {c2}:{v2} ends inside a section')
            for ch in range(c1, c2 + 1):
                lo = v1 if ch == c1 else 1
                hi = v2 if ch == c2 else verse_count(b, ch)
                for v in range(lo, hi + 1):
                    k = (b, ch, v)
                    if k in seen:
                        problems.append(f'{b} {ch}:{v} read twice ({seen[k]} and {part["title"]})')
                    seen[k] = part['title']
    books = sorted({p['book'] for part in parts for p in part['passages']},
                   key=list(BOOKS).index)
    for b in BOOKS:
        if b not in books and TESTAMENT[b] != ('New Testament' if 'order-ot' in ' '.join(files) and len(files) == 1 else 'Apocrypha'):
            pass
    for b in books:
        for ch in range(1, len(BOOKS[b]['chapters']) + 1):
            for v in range(1, verse_count(b, ch) + 1):
                if (b, ch, v) not in seen:
                    problems.append(f'{b} {ch}:{v} missing')
    # books of the chosen testaments that never appear
    tests = {TESTAMENT[b] for b in books}
    for b, t in TESTAMENT.items():
        if t in tests and b not in books:
            problems.append(f'{b} is never read')
    # collapse runs of "missing" lines
    out, last = [], None
    for pr in problems:
        key = pr.rsplit(':', 1)[0] if pr.endswith('missing') else None
        if key and key == last:
            continue
        out.append(pr); last = key
    n = sum(len(p['passages']) for p in parts)
    print(f'{len(parts)} parts, {n} passages, {len(seen)} verses')
    for pr in out:
        print('  ', pr)
    if '--write' in os.environ.get('CHRONO', '') or not out:
        json.dump({'parts': parts}, open(os.path.join(ROOT, 'fsb-chrono.json'), 'w', encoding='utf-8'),
                  ensure_ascii=False, separators=(',', ':'))
        print('wrote fsb-chrono.json')
    return 1 if out else 0

if __name__ == '__main__':
    sys.exit(main())
