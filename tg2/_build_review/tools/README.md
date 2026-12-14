# Utility scripts for quality control of the BDQ build files

## Scripts to check the bdqtest: source files

* check_citation_guids_resolve.sh - check whether citation GUID URLs have a live landing page

`bash check_citation_guids_resolve.sh -h` for usage instructions

## Scripts to check the bdqtest: RDF representations

* bdq_usecase_test_labels_Version4.py List BDQ Tests by Use Case from bdqtest.ttl, excluding `MultiRecord` `Measures`

`python3 bdq_usecase_test_labels_Version4.py -h` for usage instructions

* validate_sparql_in_templates.py - check whether SPARQL queries in templates are valid and return results when executed against the bdqtest RDF data. **Must Pass for Build to Succeed**

`python3 validate_sparql_in_templates.py -h` for usage instructions

* audit_bdqffdq_vs_bdqtest.py - compare the BDQ FFDQ and BDQ Test RDF files to identify differences in use cases, tests, and information elements.  **Must Pass for Build to Succeed**

```
python3 audit_bdqffdq_vs_bdqtest.py --owl ../_review/dist/bdqffdq.ttl --ttl ../_review/dist/bdqtest.ttl
```

* audit_bdqtest_vocab_usage.py - analyze the usage of vocabulary terms in the BDQ Test RDF file to identify any inconsistencies or missing terms. **Must Pass for Build to Succeed**

```
python3 tools/audit_bdqtest_vocab_usage.py --bdqtest _review/dist/bdqtest.ttl --bdqval _review/dist/bdqval.xml --bdqcrit _review/dist/bdqcrit.xml --bdqdim _review/dist/bdqdim.xml --bdqenh _review/dist/bdqenh.xml
```

* find_current_tests_in_csv_missing_from_rdf.py - compare the list of tests in the current CSV file with the tests represented in the RDF data to identify any missing tests.

* validate_bdqtest_against_shacl.py - Validates a bdqtest.ttl RDF file against bdqffdq: SHACL constraints.

Loads the primary data graph, an optional ontology for RDFS inference, an optional Use Case vocabulary file, and any number of additional supplementary vocabulary files, then runs pyshacl and reports results.

Default paths are set relative to the expected location of this script inside the tg2/_build_review/tools/ directory of the BDQ repository:
```
    --data    ../../_review/dist/bdqtest.ttl
    --shapes  ../../core/bdqffdq_SHACL_constraints.ttl
    --ont     ../../_review/dist/bdqffdq.ttl
    --usecase ../../_review/dist/bdquc.xml
```

## Scripts to backport the bdqtest source of truth to the Test issues

* backport/ - bring the Markdown tables in the tdwg/bdq issues of the SingleRecord Tests up to date with the source of truth for the Tests (rs.tdwg.org `bdq-source`, read from the assembled `bdqtest/bdqtest.csv` on `bdq`): `fetch_issues.py`, `make_tables.py`, `check_tables.py`, `apply_tables.py`. See [backport/README.md](backport/README.md).

## Scripts to check templates and assembled documents

* check_template_relative_links_Version13.py - check whether relative links in templates correctly produce links to anchors in generated documents.

`python3 check_template_relative_links_Version13.py -h` for usage instructions

* scan_bdq_templates_term_reference_sections_v15_Version3.sh - scan the templates for consistency in sections 1.7 Referring to Terms and 2 Use of Terms.

`bash scan_bdq_templates_term_reference_sections_v15_Version3.sh` to execute, expects to run from this directory.

* grep_for_spelling.sh - scan the templates for common misspellings and typos.

* check_namespace_abbreviations.py  Validate namespace abbreviation tables in Markdown files.

* check_potential_namespace_errors.py - Check for potential namespace errors in Markdown files, such as missing or incorrect namespace prefixes.


## Query the RDF data to generate lists of use cases, tests, and information elements

* list_multirecord_measures_for_usecase_tests.py - list the `MultiRecord` `Measures` that are associated with each use case and test in the RDF data.
* list_unique_acted_upon_information_elements.py - list the unique `InformationElements` that are acted upon by `Tests` in the RDF data by use case.
* get_one_test.py - extract the subgraph of a single Test, by its label, from bdqtest.ttl and serialize it as ordered Turtle, RDF/XML, or JSON-LD.
* list_use_cases_and_tests_to_csv.py - generate a CSV file listing the use cases and tests represented in the RDF data, along with their associated information elements and other relevant details.

## Other scripts

* use_case_information_elements_value_requirement.py - Query bdqtest.ttl and determine, for each Use Case, which acted-upon Information Elements occur in Validation Tests, how many Tests in that Use Case involve each Information Element, and whether those Information Elements require a value.

* temporary/ - a directory for working files that carried out some cleanup step, not for long term use. They edit `bdqtest_term_versions.csv`, which since 2026-11-14 is exported from rs.tdwg.org and must not be edited here; such changes are now made in rs.tdwg.org.
  * add_aggregatesResponsesFrom_to_bdqtest_term_versions.py - adds `bdqtest:aggregatesResponsesFrom` property to bdqtest for multirecord measures that aggregate responses from other tests, with the value being a list of the test versions that are aggregated. 
  * add_bdqtest_definitions.py - adds a constructed definition column to bdqtest term versions 
  * rewrite_ie_guid_labels_for_aggregated_responses.py - Rewrite legacy information_element_guids.csv labels for MultiRecord aggregated-response ActedUpon IEs from the pseudo-term form.
  * sync_usecase_in_bdqtest_term_versions.py - Sync a single Use Case value across BDQ test rows in bdqtest_term_versions.csv.

