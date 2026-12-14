#!/usr/bin/env python3
"""Download the tdwg/bdq issues of the SingleRecord Tests (number, title, state, body) as
JSON, one file per issue, with the GitHub CLI (gh). Read-only.

    python3 fetch_issues.py --bdqtest ../../../../rs.tdwg.org/bdqtest/bdqtest.csv --out issues/ [--issues 20 42]
"""
import argparse, json, os, subprocess
from common import load_tests

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--bdqtest', required=True, help="rs.tdwg.org bdqtest/bdqtest.csv (bdq branch)")
ap.add_argument('--out', required=True, help='directory for the issue JSON files')
ap.add_argument('--issues', nargs='*', help='only these issue numbers (default: all SingleRecord Tests)')
ap.add_argument('--repo', default='tdwg/bdq')
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
numbers = a.issues or list(load_tests(a.bdqtest).index)
for n in numbers:
    out = subprocess.run(['gh', 'issue', 'view', str(n), '-R', a.repo, '--json', 'number,title,state,body'],
                         capture_output=True, text=True, check=True).stdout
    with open(os.path.join(a.out, f'{n}.json'), 'w') as f:
        f.write(out)
print(f'{len(numbers)} issues written to {a.out}')
