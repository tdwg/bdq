#!/usr/bin/env python3
"""Check the tables written by make_tables.py: parse each as bdq_issue_to_csv does
(continuation rows joined with ',') and compare every field with the source of truth.
Exits non-zero on any mismatch.

    python3 check_tables.py --bdqtest .../bdqtest/bdqtest.csv --tables tables/
"""
import argparse, glob, os, sys
from common import COLUMNS, load_tests, parse_table, term_actions

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--bdqtest', required=True)
ap.add_argument('--tables', required=True)
a = ap.parse_args()
tests = load_tests(a.bdqtest)
bad = checked = 0
for path in glob.glob(os.path.join(a.tables, '*.md')):
    n = os.path.basename(path)[:-3]
    t, values = tests.loc[n], parse_table(open(path).read())
    checked += 1
    for field, column in COLUMNS.items():
        if values.get(field) != t[column]:
            bad += 1
            print(f'#{n} {field}: table {values.get(field)!r:.80} source {t[column]!r:.80}')
    if values.get('Term-Actions') != term_actions(t.label):
        bad += 1
        print(f'#{n} Term-Actions: {values.get("Term-Actions")!r}')
print(f'{checked} tables checked, {bad} mismatches')
sys.exit(1 if bad else 0)
