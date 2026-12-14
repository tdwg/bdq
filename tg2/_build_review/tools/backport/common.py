"""Shared definitions for the scripts that backport the bdqtest source of truth to the
Markdown tables in the tdwg/bdq issues of the SingleRecord Tests (see README.md)."""
import re
import pandas as pd

# The TestFields of the issue tables, in order, and the bdqtest.csv column for each.
# GUID, Label and Term-Actions are handled separately: GUID and Label are kept from the
# issue (after checking that they match), and Term-Actions is the Label without its
# Test type.
FIELDS = ['GUID', 'Label', 'Description', 'TestType', 'Darwin Core Class',
          'Information Elements ActedUpon', 'Information Elements Consulted',
          'Expected Response', 'Data Quality Dimension', 'Term-Actions', 'Parameter(s)',
          'Source Authority', 'Specification Last Updated', 'Examples', 'Source',
          'References', 'Example Implementations (Mechanisms)',
          'Link to Specification Source Code', 'Notes']
COLUMNS = {
    'GUID': 'term_localName',
    'Label': 'label',
    'Description': 'description',
    'TestType': 'testType',
    'Darwin Core Class': 'ieClass',
    'Information Elements ActedUpon': 'informationElementActedUpon',
    'Information Elements Consulted': 'informationElementConsulted',
    'Expected Response': 'expectedResponse',
    'Data Quality Dimension': 'dimension',
    'Parameter(s)': 'parameters',
    'Source Authority': 'authoritiesDefaults',
    'Specification Last Updated': 'dateLastUpdated',
    'Examples': 'examples',
    'Source': 'source',
    'References': 'references',
    'Example Implementations (Mechanisms)': 'exampleImplementations',
    'Link to Specification Source Code': 'specificationSourceCode',
    'Notes': 'notes',
}
TEST_TYPE_PREFIX = re.compile(r'^(VALIDATION|AMENDMENT|MEASURE|ISSUE)_')


def term_actions(label):
    """The Label without its Test type, e.g. TAXON_UNAMBIGUOUS for VALIDATION_TAXON_UNAMBIGUOUS."""
    return TEST_TYPE_PREFIX.sub('', label)


def load_tests(csv_path):
    """The current SingleRecord Tests of rs.tdwg.org's bdqtest/bdqtest.csv, indexed by issue number."""
    d = pd.read_csv(csv_path, dtype=str).fillna('')
    return d[d.resourceType == 'SingleRecord'].set_index('issueNumber')


def split_value(field, value):
    """The values for a field's rows: the first goes on the field's row, the others on
    continuation rows. Joined with ',' (as bdq_issue_to_csv joins continuation rows)
    they give back the value."""
    if not value:
        return ['']
    if field in ('Information Elements ActedUpon', 'Information Elements Consulted', 'Parameter(s)'):
        parts = value.split(',')
    elif field == 'Source Authority':
        # Each authority starts with bdqval:; the authorities themselves contain commas.
        parts = re.split(r',(?=bdqval:)', value)
    elif field == 'Examples':
        parts = re.split(r'(?<=\]),(?=\[)', value)
    else:
        parts = [value]
    assert ','.join(parts) == value, (field, value)
    return parts


def cell(value):
    """A value as a Markdown table cell: a | in the value is escaped as \\|."""
    assert '\n' not in value and '\r' not in value, value
    return value.replace('|', '\\|')


def parse_table(text):
    """Parse an issue table as bdq_issue_to_csv's BDQConvert does: a row with an empty
    TestField continues the previous field, and continuation values are joined with ','.
    Cells are split only on unescaped pipes, and \\| is unescaped."""
    values, last, acc = {}, '', []
    for line in text.replace('\r\n', '\n').split('\n'):
        line = line.strip()
        if not line.startswith('|'):
            continue
        line = line.replace('|', '', 1).strip()
        cells = [c.replace('\\|', '|') for c in re.split(r'(?<!\\)\|', line)]
        header = cells[0].replace('*', '').strip()
        value = cells[1].strip() if len(cells) > 1 else ''
        if header in ('-----', 'TestField'):
            last = header
            continue
        if not header:
            header = last
            acc.append(value)
        else:
            acc = [value]
        values[header] = ','.join(acc)
        last = header
    return values
