#!/usr/bin/env python3
"""Rebuild the Markdown table of each downloaded Test issue from the source of truth.

Writes OUT/<n>.md (the new issue body). An issue is skipped, and reported, if its GUID
or Label does not match the Test with its issue number, if it has text outside the
table, or if it has a TestField not in common.FIELDS. The fields keep their order; a
missing Parameter(s) row is added. Nothing is sent to GitHub.

    python3 make_tables.py --bdqtest .../bdqtest/bdqtest.csv --issues issues/ --out tables/
"""
import argparse, glob, json, os, re
from common import FIELDS, COLUMNS, load_tests, split_value, cell, term_actions

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--bdqtest', required=True)
ap.add_argument('--issues', required=True, help='directory of issue JSON files from fetch_issues.py')
ap.add_argument('--out', required=True)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
tests = load_tests(a.bdqtest)


def field_names(body):
    return [m.group(1) for m in (re.match(r'^\s*\|\s*\*\*(.*?)\*\*\s*\|', l) for l in body.split('\n')) if m]


for path in sorted(glob.glob(os.path.join(a.issues, '*.json')), key=lambda p: int(os.path.basename(p)[:-5])):
    issue = json.load(open(path))
    n, body = str(issue['number']), issue['body'].replace('\r\n', '\n')
    if n not in tests.index:
        print(f'#{n} SKIPPED: no SingleRecord Test with this issue number')
        continue
    t = tests.loc[n]
    guid = re.search(r'\*\*GUID\*\*\s*\|\s*([^|\s]+)', body)
    label = re.search(r'\*\*Label\*\*\s*\|\s*([^|\s]+)', body)
    if not guid or not label or guid.group(1) != t.term_localName or label.group(1) != t.label:
        print(f'#{n} SKIPPED: GUID or Label does not match {t.term_localName} {t.label}')
        continue
    lines = body.split('\n')
    start = next(i for i, l in enumerate(lines) if l.strip().startswith('|'))
    end = start
    while end < len(lines) and lines[end].strip().startswith('|'):
        end += 1
    if any(l.strip() for l in lines[:start] + lines[end:]):
        print(f'#{n} SKIPPED: text outside the table')
        continue
    names = field_names(body)
    unknown = [x for x in names if x not in FIELDS]
    if unknown:
        print(f'#{n} SKIPPED: unexpected TestFields {unknown}')
        continue
    fields = [f for f in FIELDS if f in names or f == 'Parameter(s)']
    notes = []
    if 'Parameter(s)' not in names:
        notes.append('Parameter(s) row added')
    if [x for x in names if x in FIELDS] != [f for f in FIELDS if f in names]:
        notes.append('TestFields reordered')
    out = ['| TestField | Value |', '| ----- | ----- |']
    for f in fields:
        if f == 'Term-Actions':
            values = [term_actions(t.label)]
        else:
            values = split_value(f, t[COLUMNS[f]])
        out.append(f'| **{f}** | {cell(values[0])} |')
        out += [f'| | {cell(v)} |' for v in values[1:]]
    new = '\n'.join(out) + '\n'
    with open(os.path.join(a.out, f'{n}.md'), 'w') as fh:
        fh.write(new)
    unchanged = new.rstrip('\n') == body.rstrip('\n')
    print(f'#{n} {t.label}: ' + ('unchanged' if unchanged else 'changed') + ('; ' + '; '.join(notes) if notes else ''))
