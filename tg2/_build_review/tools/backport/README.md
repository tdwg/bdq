# Backport the bdqtest source of truth to the Test issues

The Tests of the BDQ draft standard were developed in Markdown tables in the tdwg/bdq
issues (see the BDQ Supplement, section 5.3). The source of truth for the Tests is now
the `bdqtest` release inputs on the `bdq-source` branch of
[tdwg/rs.tdwg.org](https://github.com/tdwg/rs.tdwg.org). These scripts bring the
Markdown tables in the issues of the SingleRecord Tests up to date with it, reading the
values, for convenience, from the current Tests as assembled from those inputs in
`bdqtest/bdqtest.csv` on the `bdq` branch. The MultiRecord Measures have no issues of
their own.

They were first used on 2026-12-14, after release 2026-12-16, to update all 110 issues
(see the deployment plan, `tg2/_make_review/deployment_rs_tdwg_org.md`, Section 8.7).
After a later release, run them for the issues of the Tests that the release changed.

## What the tables look like

- The tables keep their TestFields, in order (`common.FIELDS`). GUID and Label are not
  changed, and are checked against the Test with the issue's number; Term-Actions is the
  Label without its Test type (e.g. `TAXON_UNAMBIGUOUS`). The other values come from the
  `bdqtest.csv` columns in `common.COLUMNS`.
- Lists take one value per row: the first on the field's row, the others on rows with an
  empty TestField (`| | value |`). The Information Elements and Parameter(s) are split at
  commas, Source Authority before each further `bdqval:` authority, and Examples between
  `],[`. [bdq_issue_to_csv](https://github.com/kurator-org/bdq_issue_to_csv), which reads
  the tables, joins such rows back with commas, giving the source value.
- A `|` in a value is written `\|` (bdq_issue_to_csv keeps it from 2026-12-14,
  kurator-org/bdq_issue_to_csv `7104089`).
- The separator row stays `| ----- | ----- |`, which bdq_issue_to_csv expects.

## Use

Requires Python 3 with pandas, and the GitHub CLI (`gh`), logged in with permission to
edit tdwg/bdq issues for the last step. Run from this directory; `$CSV` is
`bdqtest/bdqtest.csv` in a checkout of rs.tdwg.org's `bdq` branch. Keep the downloaded
issues: they are the originals, and the record of the bodies before the edit.

```
python3 fetch_issues.py --bdqtest $CSV --out issues/ [--issues 20 42]
python3 make_tables.py  --bdqtest $CSV --issues issues/ --out tables/
python3 check_tables.py --bdqtest $CSV --tables tables/
python3 apply_tables.py --issues issues/ --tables tables/ --dry-run
python3 apply_tables.py --issues issues/ --tables tables/ --only 20   # one example first
python3 apply_tables.py --issues issues/ --tables tables/
```

- `fetch_issues.py` downloads the issues (number, title, state, body) as JSON. Read-only.
- `make_tables.py` writes the new body of each issue to `tables/<n>.md`, and reports each
  issue as changed or unchanged. It skips, and reports, an issue whose GUID or Label does
  not match, that has text outside the table, or that has a TestField it does not know.
  It adds a missing Parameter(s) row.
- `check_tables.py` parses each new table as bdq_issue_to_csv does and compares every
  field with the source; it exits non-zero on any mismatch.
- `apply_tables.py` replaces the bodies with `gh issue edit`. It skips an issue whose
  body changed since the download, or whose body already is the table. After each edit
  it reads the body back and checks it, and that the issue's open or closed state is
  unchanged. Editing a body notifies no one.

Compare a table with its issue before applying, e.g. for the date in Specification Last
Updated: an issue's date later than the source's needs a look at what changed in the
issue and in the implementations. Post one comment summarizing the update (on
2026-12-14, on #309) rather than a comment on each issue.
