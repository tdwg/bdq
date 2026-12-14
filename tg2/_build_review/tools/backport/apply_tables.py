#!/usr/bin/env python3
"""Replace the bodies of the Test issues with the tables written by make_tables.py,
with the GitHub CLI (gh issue edit). Editing a body notifies no one and does not change
the issue's open or closed state.

For each table: the issue is skipped if its body changed since fetch_issues.py
downloaded it, or if the table is the same as the body; otherwise the body is replaced,
read back, and checked (body equal to the table, state unchanged). Pauses between edits.

    python3 apply_tables.py --issues issues/ --tables tables/ [--only 20] [--dry-run]
"""
import argparse, glob, json, os, subprocess, sys, time

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--issues', required=True, help='directory of issue JSON files from fetch_issues.py (the originals)')
ap.add_argument('--tables', required=True)
ap.add_argument('--only', nargs='*', help='only these issue numbers')
ap.add_argument('--repo', default='tdwg/bdq')
ap.add_argument('--pause', type=float, default=2.0, help='seconds between edits')
ap.add_argument('--dry-run', action='store_true', help='report what would be edited; edit nothing')
a = ap.parse_args()


def view(n):
    out = subprocess.run(['gh', 'issue', 'view', n, '-R', a.repo, '--json', 'body,state'],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


failed = False
for path in sorted(glob.glob(os.path.join(a.tables, '*.md')), key=lambda p: int(os.path.basename(p)[:-3])):
    n = os.path.basename(path)[:-3]
    if a.only and n not in a.only:
        continue
    original = json.load(open(os.path.join(a.issues, f'{n}.json')))
    new = open(path).read()
    current = view(n)
    if current['body'].rstrip('\n') != original['body'].rstrip('\n'):
        print(f'#{n} SKIPPED: body changed since download', flush=True)
        continue
    if current['body'].replace('\r\n', '\n').rstrip('\n') == new.rstrip('\n'):
        print(f'#{n} unchanged', flush=True)
        continue
    if a.dry_run:
        print(f'#{n} would be edited', flush=True)
        continue
    subprocess.run(['gh', 'issue', 'edit', n, '-R', a.repo, '--body-file', path],
                   capture_output=True, text=True, check=True)
    after = view(n)
    ok = after['body'].rstrip('\n') == new.rstrip('\n') and after['state'] == original['state']
    failed |= not ok
    print(f'#{n} ' + ('edited' if ok else f'CHECK FAILED (state {original["state"]} -> {after["state"]})'), flush=True)
    time.sleep(a.pause)
sys.exit(1 if failed else 0)
