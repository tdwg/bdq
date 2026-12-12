# Deploying BDQ content to rs.tdwg.org

This document describes work within the scope of [tdwg/bdq issue #340](https://github.com/tdwg/bdq/issues/340), "BDQ Review - Deploy BDQ Documentation from GitHub to TDWG web site": deploying the BDQ vocabularies to `rs.tdwg.org`, initially to the `bdq` branch of the `tdwg/rs.tdwg.org` repository (deployed at `bdq-public-review.rs.tdwg.org`), such that files in `rs.tdwg.org` become the source of truth for BDQ vocabulary metadata, rather than the files in the `tdwg/bdq` repository.

## Source of this document

This is an analysis originally produced by GitHub Copilot of the friction produced by the bdqffdq.owl ontology and the multiplicity of terms in the bdqtest vocabulary for deployment on rs.tdwg.org and how this friction might be approached.

The revisions of this document are listed, with their dates, in the [Revision history](#revision-history) at the end.

## Table of contents

- [Scope and source context](#scope-and-source-context)
- [Summary for the TDWG Technical Architecture Group and rs.tdwg.org maintainers](#summary-for-the-tdwg-technical-architecture-group-and-rstdwgorg-maintainers)
- [Summary for the review manager: changes to BDQ made in deploying it to rs.tdwg.org](#summary-for-the-review-manager-changes-to-bdq-made-in-deploying-it-to-rstdwgorg)
- [1. Current rs.tdwg.org architecture](#1-current-rstdwgorg-architecture)
  - [1.1 Input and generated metadata](#11-input-and-generated-metadata)
  - [1.2 BaseX loading and runtime publication](#12-basex-loading-and-runtime-publication)
  - [1.3 Routing of IRIs to databases](#13-routing-of-iris-to-databases)
  - [1.4 Deployment](#14-deployment)
  - [1.5 Validation currently in rs.tdwg.org](#15-validation-currently-in-rstdwgorg)
- [2. What the current rs.tdwg.org data model assumes](#2-what-the-current-rstdwgorg-data-model-assumes)
  - [2.1 One column maps to one property occurrence](#21-one-column-maps-to-one-property-occurrence)
  - [2.2 Bounded repetition is handled by repeated columns](#22-bounded-repetition-is-handled-by-repeated-columns)
  - [2.3 Unbounded multiplicity is handled by linked tables](#23-unbounded-multiplicity-is-handled-by-linked-tables)
  - [2.4 Repeatability metadata does not change serialization](#24-repeatability-metadata-does-not-change-serialization)
- [3. Why `bdqffdq.owl` does not fit the ordinary term-list model unchanged](#3-why-bdqffdqowl-does-not-fit-the-ordinary-term-list-model-unchanged)
  - [3.1 `bdqffdq.owl` is an ontology, not just a term list](#31-bdqffdqowl-is-an-ontology-not-just-a-term-list)
  - [3.2 Its structure](#32-its-structure)
  - [3.3 Must these nodes be blank?](#33-must-these-nodes-be-blank)
  - [3.4 Consequence](#34-consequence)
- [4. Why `bdqtest` does not fit a single-table current-term model](#4-why-bdqtest-does-not-fit-a-single-table-current-term-model)
  - [4.1 The source data contains repeated and structured relationships](#41-the-source-data-contains-repeated-and-structured-relationships)
  - [4.2 BDQ already requires custom parsing logic](#42-bdq-already-requires-custom-parsing-logic)
  - [4.3 How BDQ models information elements and arguments](#43-how-bdq-models-information-elements-and-arguments)
  - [4.4 Consequence](#44-consequence)
- [5. Using `linked-classes.csv` for BDQ multiplicity](#5-using-linked-classescsv-for-bdq-multiplicity)
  - [5.1 What linked classes can represent for a Test](#51-what-linked-classes-can-represent-for-a-test)
  - [5.2 What linked classes cannot represent](#52-what-linked-classes-cannot-represent)
- [6. Source of truth](#6-source-of-truth)
  - [6.1 Target](#61-target)
  - [6.2 Feasibility per vocabulary](#62-feasibility-per-vocabulary)
  - [6.3 What stays in `tdwg/bdq`](#63-what-stays-in-tdwgbdq)
  - [6.4 Whole-vocabulary serializations](#64-whole-vocabulary-serializations)
- [7. `https` as the canonical protocol for BDQ IRIs](#7-https-as-the-canonical-protocol-for-bdq-iris)
  - [7.1 What already works](#71-what-already-works)
  - [7.2 What needed changing](#72-what-needed-changing)
  - [7.3 Governance](#73-governance)
  - [7.4 Making the protocol a per-vocabulary choice](#74-making-the-protocol-a-per-vocabulary-choice)
- [8. Deploying the simple vocabularies (`bdqdim`, `bdqenh`, `bdqcrit`, `bdquc`, `bdqval`)](#8-deploying-the-simple-vocabularies-bdqdim-bdqenh-bdqcrit-bdquc-bdqval)
  - [8.1 Structure in the TDWG hierarchy](#81-structure-in-the-tdwg-hierarchy)
  - [8.2 Processing run](#82-processing-run)
  - [8.2.1 First run: bootstrapping the BDQ standard record](#821-first-run-bootstrapping-the-bdq-standard-record)
  - [8.3 Column conversion](#83-column-conversion)
  - [8.4 Data problems to fix before import](#84-data-problems-to-fix-before-import)
  - [8.5 Version dates](#85-version-dates)
  - [8.6 Redirects for HTML](#86-redirects-for-html)
  - [8.7 Branch workflow](#87-branch-workflow)
- [9. Options for `bdqffdq`](#9-options-for-bdqffdq)
  - [9.1 Option A: ABCD-style redirect to a file published from this repository](#91-option-a-abcd-style-redirect-to-a-file-published-from-this-repository)
  - [9.2 Option B: the whole ontology file stored in rs.tdwg.org](#92-option-b-the-whole-ontology-file-stored-in-rstdwgorg)
  - [9.3 Option C (decided): hybrid, term list CSV plus axioms file](#93-option-c-decided-hybrid-term-list-csv-plus-axioms-file)
  - [9.4 Option C without an axioms file: a blank-node-free ontology](#94-option-c-without-an-axioms-file-a-blank-node-free-ontology)
  - [9.5 Decision: Option C, with the ontology generated in rs.tdwg.org](#95-decision-option-c-with-the-ontology-generated-in-rstdwgorg)
  - [9.6 The extension term list in rs.tdwg.org](#96-the-extension-term-list-in-rstdwgorg)
- [10. Options for `bdqtest`](#10-options-for-bdqtest)
  - [10.1 What has to move](#101-what-has-to-move)
  - [10.2 Option T1: flat term list in rs.tdwg.org; whole-vocabulary RDF built from it](#102-option-t1-flat-term-list-in-rstdwgorg-whole-vocabulary-rdf-built-from-it)
  - [10.3 Option T2: normalized linked-class tables served by the generic serializer](#103-option-t2-normalized-linked-class-tables-served-by-the-generic-serializer)
  - [10.4 Option T3: generated per-Test RDF files served by rs.tdwg.org](#104-option-t3-generated-per-test-rdf-files-served-by-rstdwgorg)
  - [10.5 Option T4: extend rs.tdwg.org for nested linked classes](#105-option-t4-extend-rstdwgorg-for-nested-linked-classes)
  - [10.6 Resolvable IRIs for the structural nodes](#106-resolvable-iris-for-the-structural-nodes)
  - [10.7 Recommendation for `bdqtest`](#107-recommendation-for-bdqtest)
  - [10.8 Generated CSV lists and documents](#108-generated-csv-lists-and-documents)
  - [10.9 T3 design (implemented 2026-11-13; current and versioned graphs 2026-11-14)](#109-t3-design-implemented-2026-11-13-current-and-versioned-graphs-2026-11-14)
- [11. Metadata records for the human-readable documents](#11-metadata-records-for-the-human-readable-documents)
  - [11.1 What a document record consists of](#111-what-a-document-record-consists-of)
  - [11.2 What BDQ already has](#112-what-bdq-already-has)
  - [11.3 Document IRIs](#113-document-iris)
  - [11.4 Processing steps](#114-processing-steps)
- [12. Concrete change list per file in rs.tdwg.org](#12-concrete-change-list-per-file-in-rstdwgorg)
  - [12.1 Created by `process.py` for the BDQ term lists](#121-created-by-processpy-for-the-bdq-term-lists)
  - [12.2 Hand-edited inputs](#122-hand-edited-inputs)
  - [12.3 `process/process.py` and new modules](#123-processprocesspy-and-new-modules)
  - [12.4 `html/restxq.xqm` and `html/html.xqm`](#124-htmlrestxqxqm-and-htmlhtmlxqm)
  - [12.5 `index/dereferencing-test.py`](#125-indexdereferencing-testpy)
  - [12.6 Documentation in rs.tdwg.org](#126-documentation-in-rstdwgorg)
  - [12.7 No change needed](#127-no-change-needed)
- [13. Changes needed in `tdwg/bdq`](#13-changes-needed-in-tdwgbdq)
  - [13.1 Maintenance and future draft revisions](#131-maintenance-and-future-draft-revisions)
  - [13.2 After ratification](#132-after-ratification)
- [14. Recommended implementation approach](#14-recommended-implementation-approach)
- [15. Open questions for maintainers](#15-open-questions-for-maintainers)
- [16. Final conclusion](#16-final-conclusion)
- [Superseded analysis](#superseded-analysis)
  - [S1. From Sections 3.1 and 3.2 (the draft `bdqffdq.owl` before 2026-11-09)](#s1-from-sections-31-and-32-the-draft-bdqffdqowl-before-2026-11-09)
  - [S2. From Section 8.2 (the BDQ standard as one release)](#s2-from-section-82-the-bdq-standard-as-one-release)
  - [S3. From Section 8.5 (version dates, before the decision)](#s3-from-section-85-version-dates-before-the-decision)
  - [S4. From Section 9.3, items 2–5 (axioms file, merge step, serving, ontology version IRI, as first designed)](#s4-from-section-93-items-25-axioms-file-merge-step-serving-ontology-version-iri-as-first-designed)
  - [S5. From Section 10.6 (the decision of 2026-11-10 to keep `urn:uuid:`)](#s5-from-section-106-the-decision-of-2026-11-10-to-keep-urnuuid)
  - [S6. From Section 10.9.1 (the generation of `dist/bdqtest` by kurator-ffdq, as of 2026-11-10)](#s6-from-section-1091-the-generation-of-distbdqtest-by-kurator-ffdq-as-of-2026-11-10)
  - [S7. From Section 10.9.4 (findings of 2026-11-10: the generation and documents before the work)](#s7-from-section-1094-findings-of-2026-11-10-the-generation-and-documents-before-the-work)
  - [S8. From Section 10.9.5 (findings of 2026-11-10: the version identifiers in the implementations)](#s8-from-section-1095-findings-of-2026-11-10-the-version-identifiers-in-the-implementations)
  - [S9. From Section 12 (the change list per file as planned in Sept 2026)](#s9-from-section-12-the-change-list-per-file-as-planned-in-sept-2026)
  - [S10. From Section 14 (the recommended implementation approach, Sept 2026)](#s10-from-section-14-the-recommended-implementation-approach-sept-2026)
  - [S11. From Section 16 (the final conclusion, Sept 2026)](#s11-from-section-16-the-final-conclusion-sept-2026)
- [Revision history](#revision-history)


## Scope and source context

This note describes how the `tdwg/rs.tdwg.org` repository stores source metadata and generates/publishes machine-readable and human-readable representations of TDWG standards components, the changes made to make it the home of the source of truth for all seven BDQ vocabularies, and what remains. The seven vocabularies, with the files in `tdwg/bdq` that were their source before the deployment:

| Prefix | Source in `tdwg/bdq` before the deployment (now a generated copy) | Character |
|---|---|---|
| `bdqdim:` | `tg2/_review/vocabulary/bdqdim_term_versions.csv` | flat list of `bdqffdq:DataQualityDimension` individuals |
| `bdqenh:` | `tg2/_review/vocabulary/bdqenh_term_versions.csv` | flat list of `bdqffdq:Enhancement` individuals |
| `bdqcrit:` | `tg2/_review/vocabulary/bdqcrit_term_versions.csv` | flat list of `bdqffdq:Criterion` individuals |
| `bdquc:` | `tg2/_review/vocabulary/bdquc_term_versions.csv` | flat list of `bdqffdq:UseCase` individuals, with extra columns |
| `bdqval:` | `tg2/_review/vocabulary/bdqval_term_versions.csv` | flat, mixed list (Parameters, AbstractInformationElements, SKOS concepts) |
| `bdqffdq:` | `tg2/_review/vocabulary/bdqffdq.owl` (Turtle, despite the extension; since 2026-11-09 generated by rs.tdwg.org's `process/build_ontology.py`) | OWL ontology |
| `bdqtest:` | `tg2/_review/vocabulary/bdqtest_term_versions.csv` plus GUID tables in `tg2/core/` | graph-rich Test descriptions |

*Status 2026-11-15:* the source of truth for all seven is rs.tdwg.org, the release directories `process/bdq-revisions/bdq-revisions-<date>/` on `bdq-source`, processed onto `bdq`. The files above are generated, read-only copies, regenerated from a pinned rs.tdwg.org commit by `tg2/_make_review/export_rs_baseline.py`, and checked against rs.tdwg.org's `bdq` branch in the site build (Section 13.1).

Two decisions frame the rest of this document:

1. **Source of truth.** Files in `rs.tdwg.org` are to be the source of truth for every BDQ vocabulary. Consistent with the normal rs.tdwg.org workflow, as @tucotuco noted in #340, term-version files are a *product* of `rs.tdwg.org` processing (which governs `status`, `issued`, and version IRIs), not an input. The `*_term_versions.csv` files in this repository are therefore no longer edited here (they are generated copies since 2026-11-14); see [Creating a vocabulary spreadsheet](https://github.com/tdwg/rs.tdwg.org/blob/master/process/create-vocabulary.md) for what the inputs look like.
2. **Canonical protocol.** All BDQ-minted IRIs (terms, term lists, vocabularies, all versions, and BDQ document IRIs) use `https://rs.tdwg.org/` as their canonical form. The standard IRI keeps the TDWG form `http://www.tdwg.org/standards/NNN`.

The BDQ build system includes generation, audit, and validation scripts under `tg2/_build_review` and `tg2/_make_review`: `tg2/_make_review/export_rs_baseline.py` (the baseline export from rs.tdwg.org), `tg2/_make_review/copy_files.sh`, `tg2/_make_review/do_build.sh`, and `.github/workflows/pages.yml` (which runs `export_rs_baseline.py --ref bdq --check` and fails if the generated copies differ from rs.tdwg.org).

---

*Expected process, not issues for the TAG.* As for Darwin Core and Audiovisual Core, the files in rs.tdwg.org are the source of truth for the BDQ vocabularies and for the metadata of its documents. On the BDQ branches, all seven vocabularies (`bdqdim`, `bdqenh`, `bdqcrit`, `bdquc`, `bdqval`, `bdqffdq`, `bdqtest`) are processed by `process.py` as a sequence of draft releases (Sections 8, 8.5), with the placeholder standard IRI `http://www.tdwg.org/standards/YYY` until a number is assigned (Section 8.2.1); the 17 documents (an ontology document, its Vocabulary Extension, five guides, a supplement, a tutorial, the Quick Reference Guide, and seven Lists of Terms) have document records declared in the release `config.yaml` (Section 11), and the BDQ build takes the documents' metadata and versions from rs.tdwg.org and exports its copies of the vocabularies from a pinned rs.tdwg.org commit (Sections 11.4, 13.1). The fixes this needed in shared code are general, not BDQ-specific: same-release reruns in `process.py` (question 12), releases that version only Documents (tdwg/rs.tdwg.org#622, question 17), and the JSON-LD serializer (tdwg/rs.tdwg.org#621, question 11).

GitHub issue [#340](https://github.com/tdwg/bdq/issues/340) tracks  deployment of the components of the BDQ standard, which is implemented on the [`bdq`](https://github.com/tdwg/rs.tdwg.org/tree/bdq) (deployed) and [`bdq-source`](https://github.com/tdwg/rs.tdwg.org/tree/bdq-source) (inputs) branches of rs.tdwg.org and served at <https://bdq-public-review.rs.tdwg.org/>, so everything below can be evaluated there before anything is merged to `master`.

## Summary for the TDWG Technical Architecture Group and rs.tdwg.org maintainers

See https://github.com/tdwg/bdq/issues/348

The draft BDQ standard is published for review at <https://bdq.tdwg.org/draft/>; This includes a proof of concept deployment of the vocabularies and ontology into rs.tdwg.org served at <https://bdq-public-review.rs.tdwg.org/>.  `rs.tdwg.org` is fundamentally a **CSV/YAML-driven metadata publishing system**, not a general RDF graph host. Hand-edited CSV/YAML inputs are processed by `process/process.py` into current-term, version, hierarchy, redirect, and index CSV tables; these are loaded into BaseX as XML when the Docker image is built, and XQuery generates RDF and HTML for one resource at a time through content negotiation (Section 1).  The draft BDQ standard contains technical elements particularly the bdqffdq.owl ontology and the multiplicity of terms in the bdqtest vocabulary that do not simply deploy onto rs.tdwg.org.

BDQ raises four challenges that need consideration by the TAG and the rs.tdwg.org maintainers:

**1. An OWL ontology (`bdqffdq`).** TDWG standards are expected to include ontologies; BDQ tests the ability of rs.tdwg.org to support one, delivering RDF and metadata for each term and the full ontology document. The Fitness For Use Framework ontology ([guide](https://bdq.tdwg.org/draft/docs/guide/bdqffdq/index.html), [list of terms](https://bdq.tdwg.org/draft/docs/list/bdqffdq/)) has 51 classes, 43 object and datatype properties, and 15 named individuals.
- *As implemented (Option C, Sections 9.5, 9.6):* the terms are an ordinary rs.tdwg.org term list, with normal versions and dereferencing. The statements that cannot be rows of a term list are the vocabulary extension term list `https://rs.tdwg.org/bdqffdq/extension/` (SDS 4.4.2.2): an axioms file processed by `process.py` (`process/extension_lists.py`), with versions, members, and distributions, and served with its axioms appended to its RDF. A general, documented generator (`process/build_ontology.py`, `process/process-ontology.md`) produces the whole ontology, OWL 2 DL, from the two; rs.tdwg.org keeps `rdf:value` (SDS 4.5.4) and the OWL serializations use `skos:notation`.
- *The boundary of the additional axioms.* What belongs in the extension list rather than the term list: at present the axioms that need blank nodes, while the entailment-producing properties (`rdfs:subClassOf`, `rdfs:subPropertyOf`, `rdfs:range`) stay in the term list, which SDS 4.5 could be read to put in the extension list (question 14). The existing TDWG vocabularies on rs.tdwg.org are not consistent on this boundary: Darwin Core asserts no entailment-producing properties at all (its terms carry `rdf:type`, and `tdwgutility:organizedInClass` instead of `rdfs:domain`), while Audubon Core's borrowed-term lists put `rdfs:subPropertyOf`, and the `taxonConcept` dataset `rdfs:domain` and `rdfs:range`, in their basic term lists; none has a vocabulary extension term list.
- *Blank nodes.* The axioms are 16 `owl:allValuesFrom` restrictions, 2 `owl:AllDisjointClasses`, and 2 `owl:AllDifferent` axioms (115 triples, 40 blank nodes), which OWL 2 DL requires to be blank nodes (Section 3.3). rs.tdwg.org's tables describe only named resources, so they live in the axioms file, outside the tables; whether rs.tdwg.org should support class expressions in general is open (question 8).
- *Needs agreement:* the extension term list and its processing (question 15), and where the full ontology document is served (item 3).

**2. A graph-rich vocabulary (`bdqtest`).** Each of the 254 Tests is described by a nested graph: the Test, its Method and Specification, Arguments and Parameters, information elements composed of several terms, citations, and the Policies that include it, each identified by a UUID (a [diagram](https://bdq.tdwg.org/draft/docs/guide/bdqtest/index.html#211-conceptual-map-how-bdq-uses-the-term-test-non-normative); an [example](https://bdq.tdwg.org/draft/docs/guide/bdqffdq/index.html#26-example-representation-of-a-bdq-test-non-normative)). The rs.tdwg.org serializer emits one value per cell and links child tables one level deep, so it cannot produce that graph from its tables (Sections 2, 4, 5), and a Test's IRI must deliver the whole graph (Section 10, requirement). Since 2026-11-14 the structural nodes (Methods, Specifications, Arguments, information elements, Policies) also have resolvable IRIs, as term lists of `bdqtest` (`https://rs.tdwg.org/bdqtest/method/<uuid>`, …), each `owl:sameAs` its former `urn:uuid:` (Sections 10.6, 10.9.9).
- *As implemented (T3, Sections 10.9, 10.9.2, 10.9.9):* `bdqtest` is a flat, versioned term list processed by `process.py`, with its GUID tables as release inputs, plus five element term lists derived from the Test rows and GUID tables (`bdqtest_elements_to_rs.py`); a BDQ-specific step after processing (`process/bdq-revisions/bdqtest_graphs.py`) writes the current graph of each Test, returned for its term IRI, and the graph of each Test version, written once and returned for the version IRI, and `html/restxq.xqm` appends them to the table-derived RDF. Each Test has a version on its `DateLastUpdated`, which implementations cite, and one on its `issued` date (Section 10.9.3).
- *Version IRIs.* SDS 2.3.2 forms a version IRI as `…/terms/<local name>-<date>`, which rs.tdwg.org does not serve; rs.tdwg.org's form `…/terms/version/<local name>-<date>` is canonical, with an opt-in redirect from the SDS form for the BDQ term lists (Section 10.9.6, question 16).
- *Needs agreement:* a vocabulary-specific processing step and appending generated files to RDF, or instead a general extension of the loader and serializer to nested tables (T4) (question 2); the element term lists, their IRI pattern, and processing several term lists of one vocabulary in a release (questions 5, 19).

**3. Serving files, continuous integration, and who delivers what.** rs.tdwg.org has not served file content before (the ABCD handlers only redirect); items 1 and 2 add files appended to RDF. The responsibilities as implemented for the review:

| Deliverable | Delivered by |
|---|---|
| Human-readable documents | the BDQ repository's build, published at bdq.tdwg.org; their IRIs dereference through rs.tdwg.org (`browserRedirectUri`) |
| Document metadata and versions | rs.tdwg.org, from the release `config.yaml` |
| RDF and HTML for individual terms, term lists, vocabularies, and their versions | rs.tdwg.org, generated on the fly, with the `bdqtest` graphs and the `bdqffdq` axioms appended from files generated in rs.tdwg.org |
| RDF for complete documents: the whole vocabularies, the full ontology | the BDQ build (`tg2/_review/dist/`), generated from a pinned rs.tdwg.org commit; not stored or served by rs.tdwg.org (Section 6.4) |
| Semantic validation (SHACL, SPARQL competency questions) | the BDQ build, for now; rs.tdwg.org CI could run it (question 9) |

The current system can deliver either per-resource RDF or HTML generated on the fly, or full static documents generated beforehand. A triple store with SPARQL, loaded from the same rs.tdwg.org files, would let a standard deliver views on demand: for example an RDF or HTML document of the set of Tests in one Use Case, or the Tests acting on a given Darwin Core term (Section 10.9.8). *For consideration:* whether rs.tdwg.org should serve files (questions 2, 15), which party delivers complete documents, and whether a triple store is a direction for TDWG.

**4. `https` as the canonical protocol, per standard.** BDQ's IRIs use `https://rs.tdwg.org/`; every existing TDWG vocabulary uses `http://rs.tdwg.org/`, and those IRIs must remain as they are. *As implemented (Section 7.4):* the protocol is a property of each vocabulary, determined by the IRIs recorded in the rs.tdwg.org tables (`process.py` takes it from the `namespace_uri` in `config.yaml`; `restxq.xqm` and `html.xqm` resolve a path under both schemes to whichever IRI is recorded), with no new configuration; existing standards keep `http` with no change to their data or behavior, as checked with the dereferencing test (Sections 12.3 to 12.6). *Decision needed:* does the TAG accept `https` as the canonical protocol for new TDWG standards, chosen per standard, and do the rs.tdwg.org maintainers accept the patches (question 1)?

---

## Summary for the review manager: changes to BDQ made in deploying it to rs.tdwg.org

See https://github.com/tdwg/bdq/issues/306

*Added 2026-11-15.* Deploying the BDQ vocabularies and document metadata to rs.tdwg.org (for the review, at <https://bdq-public-review.rs.tdwg.org/>) led to changes in the substance of the standard. This section lists them, with the reason for each; the sections cited give the details. It leaves out what is expected of any rs.tdwg.org deployment (resolvable `https` IRIs for terms, versions, and documents; rs.tdwg.org's version IRI form) and changes to how the standard is built and maintained.

**1. Test elements: from `urn:uuid:` identifiers to resolvable, versioned IRIs** (Sections 10.6, 10.9.9; decided 2026-11-14).
- *Before:* the Methods, Specifications, Arguments, information elements, and Policies that make up each Test were identified only by `urn:uuid:` IRIs, which cannot be looked up, and had no versions. A Test had one graph, shared by all its versions.
- *Now:* each element is a term in one of five term lists of `bdqtest`, with its UUID as the local name, its own versions, and `owl:sameAs` its former `urn:uuid:<uuid>`, so data and implementations that recorded the UUIDs still match:

  | Element | Prefix | Namespace (term IRI = namespace + UUID) | Version IRI | Terms |
  |---|---|---|---|---|
  | Test (unchanged) | `bdqtest` | `https://rs.tdwg.org/bdqtest/terms/` | `https://rs.tdwg.org/bdqtest/terms/version/<uuid>-<date>` | 254 |
  | Method | `bdqtestmethod` | `https://rs.tdwg.org/bdqtest/method/` | `https://rs.tdwg.org/bdqtest/method/version/<uuid>-<date>` | 254 |
  | Specification | `bdqtestspecification` | `https://rs.tdwg.org/bdqtest/specification/` | `https://rs.tdwg.org/bdqtest/specification/version/<uuid>-<date>` | 254 |
  | Argument | `bdqtestargument` | `https://rs.tdwg.org/bdqtest/argument/` | `https://rs.tdwg.org/bdqtest/argument/version/<uuid>-<date>` | 63 |
  | Information element | `bdqtestinformationelement` | `https://rs.tdwg.org/bdqtest/informationelement/` | `https://rs.tdwg.org/bdqtest/informationelement/version/<uuid>-<date>` | 148 |
  | Policy | `bdqtestpolicy` | `https://rs.tdwg.org/bdqtest/policy/` | `https://rs.tdwg.org/bdqtest/policy/version/<uuid>-<date>` | 16 |

  A Test's term IRI returns its current graph, linking the current elements; each Test version IRI returns the graph as it was in that version, linking the element versions.
- *Why:* a change to a Test can be confined to one element, for example its Specification, so a Test version must be able to say what that element was in that version. With one `urn:uuid:` per element shared by all versions, two versions of a Test would state different things about the same node, and their union would be wrong. The elements therefore needed versioned identifiers; minting a new `urn:uuid:` for each element version was the alternative. Resolvable IRIs were chosen because the TDWG Standards Documentation Specification (SDS) expects TDWG-minted resources to be described where they are identified, and because identifiers can only be changed before ratification. The earlier decision (2026-11-10) to keep the `urn:uuid:` identifiers is recorded in [Superseded analysis](#superseded-analysis), item S5. *For the rs.tdwg.org maintainers:* the IRI pattern and the extra term lists (Section 15, questions 5 and 19).

**2. The ontology (`bdqffdq`): corrected axioms** (Section 9.5; decided 2026-11-09). The labels, definitions, and other annotations of all 109 terms, their types, superclasses, superproperties, named ranges, and the two `owl:AllDisjointClasses` axioms are unchanged.
- *Restriction ranges.* The 15 ranges of the form `P rdfs:range [ owl:onProperty P ; owl:someValuesFrom C ]` became 16 restrictions on the subject classes, `S rdfs:subClassOf [ owl:onProperty P ; owl:allValuesFrom C ]` (for example, every `hasCriterion` of a `Validation` is a `Criterion`; `hasCriterion` has two subject classes, hence 16). *Why:* the old form says that every value of P itself has a value of P that is a C. Applied to the 864 uses of these properties in `bdqtest` and the controlled vocabularies, it entails false statements (that `bdqcrit:Found` has a `hasCriterion` of its own, and so on without end) and does not entail what was intended, that the value is a C. The new form is the restriction that the Concepts and Use guide describes. The axiom for `improvedBy` also had the wrong class (`Amendment`); it is now every `improvedBy` of an `Amendment` is an `ImprovementTarget`, as the property's note and the guide's example query say. The guide's 11 sentences about these properties were corrected to match, and its `MeasureMethod` to `MeasurementMethod`.
- *Distinct response codes.* The 8 pairwise `owl:differentFrom` statements between response codes (e.g. `COMPLIANT`/`NOT_COMPLIANT`) were replaced by one `owl:AllDifferent` axiom for the 6 `ResponseStatus` values and one for the 7 `ResponseResult` values. *Why:* the pairwise statements covered only 8 of the 36 pairs, and OWL has no unique names assumption, so the other codes could be inferred to be the same individual. `ResourceType` (`SingleRecord`, `MultiRecord`) gets no such axiom, "record" being fuzzy enough a concept. "One status and one result per Response" is a constraint on data, so it is in the SHACL shapes (at most one `hasResponseResult`, at most one `hasResponseResultValue`, not both), not in OWL; the severities of the 14 SPARQL-based shapes, which were ignored where they had been placed, now apply, so SHOULD rules are reported as Warnings.
- *`skos:notation`.* Controlled value strings are given as `skos:notation` as well as `rdf:value`; the OWL serializations use only `skos:notation`. *Why:* the SDS (4.5.4) uses `rdf:value` for controlled value strings, but `rdf:value` cannot be an annotation property in OWL 2 DL, so the ontology was not OWL 2 DL. `skos:notation` keeps the string, and lets the ontology and the per-term RDF from rs.tdwg.org share one property.

**3. The four single-record Measures that count Test outcomes** (Section 10.9.7; done 2026-11-12). `MEASURE_VALIDATIONTESTS_COMPLIANT`, `MEASURE_VALIDATIONTESTS_NOTCOMPLIANT`, `MEASURE_VALIDATIONTESTS_PREREQUISITESNOTMET`, and `MEASURE_AMENDMENTS_PROPOSED`:
- *Modeled:* each acts upon the set of responses of the counted Tests run on the record, `bdqval:AllValidationTestsRunOnSingleRecord` or `bdqval:AllAmendmentTestsRunOnSingleRecord`, with IE Class `bdqffdq:ValidationResponse` or `bdqffdq:AmendmentResponse`, nothing Consulted, and no `aggregatesResponsesFrom`. An existing information element node was retyped to ActedUpon, and two unused duplicates were removed. The definitions of the two `bdqval` terms were aligned.
- *Fixed:* their Descriptions, Expected Responses, definitions, and Examples were made consistent with each other and with `bdqffdq`: RUN_HAS_RESULT with the count, no INTERNAL_PREREQUISITES_NOT_MET clause (there are no prerequisites to fail), and a note that the result is 0 when no Tests of that type were run.
- *Included:* `MEASURE_AMENDMENTS_PROPOSED` is now in `bdqtest` and its RDF (the build had excluded it), with an information element node of its own.
- *Why:* unlike every other Test, none of the four had an ActedUpon information element (they had only Consulted ones); `MEASURE_AMENDMENTS_PROPOSED` had none defined, so the build left it out of `bdqtest`; and their texts disagreed about what they return. Processing `bdqtest` into rs.tdwg.org makes the Test graphs the published definition of each Test, so these had to be modeled first. These Measures remain oddities that may need more careful modeling; the aggregating multi-record Measures (ActedUpon `bdqval:AggregatedTestResponseOutcomes` with `aggregatesResponsesFrom`) are one pattern to consider.

**4. Corrected data** (Sections 8.4, 10.9.9).
- The Method and Specification UUIDs of 144 multi-record Measures, in the Test rows, were those of the single-record Test each aggregates, so the same UUIDs appeared on three Tests; they now come from the GUID table, where each is unique (the RDF already used the table). *Why:* these UUIDs became the local names of the element terms (item 1), so they had to be right in every place they are given.
- The `bdqenh` and `bdqcrit` version IRIs lacked `/version/` (`…/bdqenh/terms/AssumedDefault-2024-09-30`), and the term IRIs of `bdquc:SDM-Trees` (now `bdquc:Species-Distribution-Modeling-Trees`, below) and `bdqval:AggregatedTestResponseOutcomes` contained it. *Why:* they did not follow the pattern of the vocabularies' own IRIs, and did not resolve.
- `bdquc:SDM-Trees` is renamed `bdquc:Species-Distribution-Modeling-Trees`, with the label and preferred label "Species Distribution Modeling: Trees"; its controlled value string, "Species-Distribution-Modeling-Trees", is unchanged (decided 2026-11-15). *Why:* the term's own fitness requirements began "Data are fit for the use case bdquc:Species-Distribution-Modeling-Trees", naming a term that did not exist, and the local names of the other three Use Cases follow their controlled values. Because the draft versions are placeholders (item 5), the term is renamed throughout the review site's history, from the release that first added it (2026-04-26), rather than deprecated and replaced: the Use Cases of the Tests that include it, its four Policies, the policy GUID table, the Supplement, and the BDQ Tests guide now use the new name. The 24 unused rows of the policy GUID table, which named legacy `bdqval:` Use Cases (among them `bdqval:SDM-Trees`) or duplicated a Policy under a miscased name, were removed (`bdq-source` `c0958257`). Outside this repository, `bdq_usecase_builder`'s `bdquc` catalog is regenerated (`cda432f`), and `kurator-ffdq`'s local, untracked `data/TG2_tests.csv` is a fresh copy of `bdqtest_term_versions.csv`; `event_date_qc` had the old name only in build output.

**5. Version dates** (Section 8.5; decided 2026-11-09, noted 2026-11-15). On the review site, the dates of BDQ's draft revisions are term versions, produced by a sequence of draft releases (54 as of 2026-11-15), so that the review site demonstrates versioning working: new and modified versions, superseded versions, each Test's versions on its `DateLastUpdated` and `issued` dates, element versions, and documents versioned on their own. These versions are placeholders. On ratification the standard is expected to go to production as a single release: every BDQ term, term list, vocabulary, and document version is then dated on the ratification date, and rs.tdwg.org holds no history of the dates before it. *Why:* the SDS dates a version by when TDWG issued it, and TDWG never issued the drafts.

---

## 1. Current rs.tdwg.org architecture

*Note on citations:* line numbers cited in this document for rs.tdwg.org's shared code (`process/process.py`, `process/process-vocabulary.md`, `html/restxq.xqm`, `html/html.xqm`, `index/dereferencing-test.py`) are as of the pre-merge commit `b5e3c680` (Sept 2026), before the merges of `master` from 2026-11-09 rewrote these files; they are stale. Locate the code by content. This section describes rs.tdwg.org as on `master`; the BDQ branches' changes are in Sections 7.4 and 12.

### 1.1 Input and generated metadata

The rs.tdwg.org workflow assumes that hand-edited CSV plus YAML configuration are combined to generate the authoritative CSV files used to build both machine-readable and human-readable outputs (`process/process-vocabulary.md:41-67`). As Steve Baskauf explains in [Understanding TDWG standards documentation](https://baskauf.blogspot.com/2019/10/understanding-standards-documentation.html), the CSV files in the rs.tdwg.org repository are the authoritative source of standards metadata; List of Terms documents are built from them by Maintenance Group scripts, and RDF is generated from them on the fly.

The main processing script is `process/process.py`. It:

- creates mapping and configuration files for new term lists (`process/process.py:76-189`);
- generates term-version metadata (`process/process.py:232-333`);
- generates or updates current term metadata, and updates term-list, index, and redirect tables (`process/process.py:336-675`; the `index/index-datasets.csv` and `term-lists/term-lists.csv` rows at `490-545`, `html/redirects.csv` at `632-673`);
- propagates changes up to vocabulary and standard metadata (`process/process.py:738-1215`);
- loops over the namespaces given in `config.yaml` (`process/process.py:1218-1319`).

Version IRIs are generated by appending the `date_issued` from `config.yaml` to the term local name under `<namespace>version/`, and replacement links are generated automatically (`process/process.py:280-296`; see also `process/process-vocabulary.md:208-215`). Every version created in one run gets the same `date_issued`.

### 1.2 BaseX loading and runtime publication

The repository does not store RDF. CSV files are loaded into BaseX as XML:

- `docker/initialize-database.sh:23-32` starts BaseX and runs the loader; it runs at Docker image build time.
- The Dockerfile invokes the loader against the **local checkout copied into the image**, not against GitHub. `index/load-db-from-github.py` reads local files unless the path begins with `http` (`index/load-db-from-github.py:101-115`). Loading from GitHub happens only in the loader's GUI, which hard-codes the `master` branch (`44`, `86`).
- `index/load-db-from-github.py:208-252` loads `constants.csv`, auxiliary CSVs, core metadata, and linked metadata. Each dataset is named by column index 1 of `index/index-datasets.csv` (`192`), which is both the database name and the directory name.
- CSV headers become XML element names, with only spaces replaced (`index/load-db-from-github.py:128`). Headers containing `:`, `(`, or `)` produce invalid XML.

At runtime, XQuery in `html/restxq.xqm` performs dereferencing and serialization:

- dataset dumps: `html/restxq.xqm:29-74` (the `.htm` link hard-codes GitHub `tree/master`, line 47)
- representation selection and response generation: `html/restxq.xqm:1054-1100`
- 303 content-negotiation redirects: `html/restxq.xqm:1178-1192`
- record and linked-resource RDF generation: `html/restxq.xqm:1688-1809`
- per-column property emission: `html/restxq.xqm:1961-2003`

`restxq.xqm` also reads some CSVs directly from `/usr/src/rs.tdwg.org` at request time: `index/index-datasets.csv` (`76-84`), `term-lists/term-lists.csv` (`364-376`), `html/redirects.csv` (`1105`), and `docs/docs.csv`.

HTML term pages advertise alternate serializations via `.htm`, `.ttl`, `.rdf`, and `.json` links (`html/html.xqm:395-403`).

### 1.3 Routing of IRIs to databases

There is no hard-coded list of vocabularies for generic terms. The handler for `/{vocab}/{ns}/{local-id}` looks up `list_localName = "{vocab}/{ns}/"` in `term-lists/term-lists.csv` and uses that row's `database` column (`html/restxq.xqm:360-379`). The term-version handler uses `database || "-versions"` (`396`), so the `versions_database` column is ignored and the versions database must be named `<database>-versions`. Records are found by the `baseIriColumn` value (the local name) only (`find-db`, `1589-1603`).

Handlers for vocabularies, term lists, term list versions, vocabulary versions, and documents build lookup strings with a hard-coded `http://rs.tdwg.org/` (`html/restxq.xqm:111-137`, `246-256`, `280-284`, `302-306`, `324-328`) on `master`; on the BDQ branches they resolve to whichever scheme is recorded (`page:canonical-iri`, Section 7.4). Hard-coded special cases also exist for Darwin Core, `/dwc/terms/attributes`, docs, decisions, the index, ABCD, TAPIR, and others (`88-630`, `640-1040`).

### 1.4 Deployment

Per `DEPLOYMENT.md`, the GBIF build system:

- rebuilds and deploys the `master` branch to `http://test.rs.tdwg.org/`;
- deploys GitHub releases to `http://rs.tdwg.org/`;
- deploys specific tracked branches for public reviews. **The `bdq` branch is already enabled and deployed at `http://bdq-public-review.rs.tdwg.org/`** (`https` is also supported; a request for `https://bdq-public-review.rs.tdwg.org/dwc/terms/recordedBy` with `Accept: text/turtle` returns a 303 as expected).

Because the image is built from the checked-out branch, whatever CSVs are committed on `bdq` are what `bdq-public-review.rs.tdwg.org` serves.

### 1.5 Validation currently in rs.tdwg.org

Existing validation focuses on dereferencing and content negotiation rather than ontology semantics or SHACL validation. The dereferencing test probes multiple Accept headers for example URLs from each database and from document IRIs (`index/dereferencing-test.py:7`, `26-60`, `63-148`). On `master` it skips any example URL that does not begin with `http://rs.tdwg.org/` (`94`), so it would skip every BDQ IRI; on the BDQ branches it accepts `https://rs.tdwg.org/` too (Section 7.4), and it tests the first row of every dataset in `index/index-datasets.csv` and every document in `docs/docs.csv`, BDQ's included.

---

## 2. What the current rs.tdwg.org data model assumes

### 2.1 One column maps to one property occurrence

The basic mapping model is explicit in the standard term mapping template:

`header,predicate,type,value,attribute,subject_id`
(`process/files_for_new/current_terms/simple-vocabulary-column-mappings.csv:1-19`)

At serialization time, `html/restxq.xqm` iterates over columns and mapping rows, and if a cell is non-empty, emits exactly one literal or IRI value for that mapped property (`html/restxq.xqm:1975-1991`). There is no splitting of cell values anywhere: no `tokenize` or delimiter split in `restxq.xqm`, `load-db-from-github.py`, or `process.py` (the splits in `process.py` all split IRIs on `/` or version names on `-`). The loader turns each cell into one XML element, escaping only `&`, `<`, and `>` (`index/load-db-from-github.py:118-143`).

This means that, by default, the system assumes:

- one relevant value per populated cell;
- one mapping row per emitted property occurrence;
- no splitting of comma-separated, bracketed, or otherwise compound cell content into multiple RDF assertions.

### 2.2 Bounded repetition is handled by repeated columns

The existing workaround for a small, bounded number of values is a set of fixed, repeated columns mapped to the same predicate: `replaces_term`, `replaces1_term`, and `replaces2_term` all map to `dcterms:replaces` (`process/files_for_new/current_terms/simple-vocabulary-column-mappings.csv:7-9`). This is sufficient for the bounded multiplicity in the simple BDQ vocabularies and most of `bdqffdq` (Sections 8 and 9.3).

### 2.3 Unbounded multiplicity is handled by linked tables

rs.tdwg.org has a mechanism for one-to-many relationships using:

- a root dataset;
- auxiliary child CSV tables;
- `linked-classes.csv` to describe how those child tables link to the root;
- XQuery that walks those linked child resources and emits both backward and (optionally) forward RDF links.

Examples: documents link to authors, formats, and versions (`docs/linked-classes.csv:1-4`); term lists link to versions and members (`term-lists/linked-classes.csv:1-3`); linked-resource generation is in `html/restxq.xqm:1739-1800`; linked metadata is built by `index/load-db-from-github.py:145-175` and loaded at `247-252`.

How it works (`index/load-db-from-github.py:156-167`, `html/restxq.xqm:1749-1771`):

- The header is `link_column,link_property,suffix1,link_characters,suffix2,filename,forward_link`. For each linked file, the loader also requires `<fileroot>-classes.csv` and `<fileroot>-column-mappings.csv`.
- A child row joins its root by `domainRoot || child[link_column]` (`1754`): children link only to the root record.
- The child IRI is a blank node if `suffix1` starts with `_:` (`1759`); taken from the child column named by `suffix1` if `link_characters` is `http` (`1763`); otherwise `rootIRI#<suffix1><link_characters><suffix2>`. All 158 rows before BDQ use the `http` mode.
- `link_property` is the child-to-root link; `forward_link`, if not empty, is the root-to-child link (`1749`). On the BDQ branches, a `link_property` of `null` emits the forward link only (used by the `bdqtest` element term lists, Section 10.9.9).

Limitations relevant to BDQ:

- **Linking is one level deep.** A child cannot have its own children, so nesting such as Test → Specification → Argument → Parameter, or an information element node with `bdqffdq:composedOf` members, cannot be expressed in one dataset.
- **Extra classes on the same row** are built by `construct-iri` (`html/restxq.xqm:2019-2035`) as `baseIRI+suffix` or a blank node; an IRI cannot be taken from a column this way.

### 2.4 Repeatability metadata does not change serialization

Some vocabularies include columns like `tdwgutility_repeatable` (described at `process/create-vocabulary.md:98`), but these are published as metadata properties; they do not change how RDF is emitted.

---

## 3. Why `bdqffdq.owl` does not fit the ordinary term-list model unchanged

### 3.1 `bdqffdq.owl` is an ontology, not just a term list

Since 2026-11-09 the ontology is generated by rs.tdwg.org's `process/build_ontology.py` from the `bdqffdq` term list and its extension term list (Sections 9.5, 9.6), and published as `tg2/_review/dist/bdqffdq.{ttl,rdf,jsonld}` (a copy is kept as `tg2/_review/vocabulary/bdqffdq.owl`, Turtle despite its extension, because the build still reads that path). It begins with ontology-level assertions: the ontology IRI is the vocabulary IRI `https://rs.tdwg.org/bdqffdq/`, typed as `owl:Ontology`, with `owl:versionIRI` the vocabulary version `https://rs.tdwg.org/version/bdqffdq/2026-11-09`, and the vocabulary's metadata. The draft file before 2026-11-09 is described in [Superseded analysis](#superseded-analysis), item S1.

### 3.2 Its structure

Parsing the generated ontology (1,348 triples) gives:

- 51 `owl:Class`, 36 `owl:ObjectProperty`, 7 `owl:DatatypeProperty`, 13 `owl:AnnotationProperty` (declared for the annotations used, including `skos:scopeNote`), 1 `rdfs:Datatype`, 15 `owl:NamedIndividual` (typed also as `bdqffdq:ResponseResult`, `bdqffdq:ResponseStatus`, or `bdqffdq:ResourceType`);
- per-term metadata: `rdfs:label`, `skos:prefLabel`, `rdfs:comment`, `skos:definition`, `skos:note`, `skos:scopeNote`, `dcterms:issued`, and `skos:notation` for the controlled values (in rs.tdwg.org's tables and term-level RDF, `rdf:value`, see below);
- structural properties with IRI values and bounded multiplicity: `rdfs:subClassOf`, `rdfs:subPropertyOf`, `rdf:type`, `owl:differentFrom`, and `rdfs:range`, all in the term list;
- **graph-native structures**, in the extension term list (Section 9.6): 16 `owl:allValuesFrom` restrictions on the subject classes of the 15 properties whose ranges were restrictions in the draft (form 2, Section 9.5), 2 `owl:AllDisjointClasses` axioms with `owl:members` RDF lists, and 2 `owl:AllDifferent` axioms; 112 triples involve blank nodes.

The generated ontology is in OWL 2 DL (Section 9.5).

The logical content is light (subclass and subproperty hierarchies, ranges, value restrictions, disjointness, distinct individuals). The use of `rdf:value` mattered for deployment. The [Standards Documentation Specification](http://rs.tdwg.org/sds/doc/specification/) (SDS), Section 4.5.4, says that each controlled vocabulary term MUST have a string unique within its vocabulary, which SHOULD be a plain literal value of `rdf:value`. rs.tdwg.org's column mapping templates follow this (`controlled_value_string` → `rdf:value`), as do BDQ's other vocabularies. SDS 4.5.4 is written for `skos:Concept` terms, but the 13 `bdqffdq` individuals are controlled values in practice (the response codes that implementations emit). The convention is at the RDF level and predates any OWL 2 DL concern: it conflicts with OWL 2 DL only when such a term list becomes part of an ontology. *Decided 2026-11-09:* `rdf:value` stays in rs.tdwg.org, and the generator replaces it with `skos:notation` in the OWL serializations (Section 9.5).

### 3.3 Must these nodes be blank?

**In OWL 2 DL, yes.** The [OWL 2 mapping to RDF graphs](https://www.w3.org/TR/owl2-mapping-to-rdf/) represents anonymous class expressions (such as `owl:Restriction`), the main node of n-ary axioms (such as `owl:AllDisjointClasses`), and the cells of RDF lists (such as `owl:members`) as blank nodes, and an RDF graph is parsed as an OWL 2 DL ontology only if those nodes are blank. If the restriction nodes are given IRIs, the graph remains valid RDF and has a meaning under the OWL 2 RDF-Based Semantics (OWL 2 Full), but it is no longer OWL 2 DL: DL reasoners and the OWL API, used by Protégé, would not read the restrictions as class expressions. An IRI-named restriction cannot be written in the OWL 2 functional syntax at all. Naming a class and declaring it `owl:equivalentClass` to the restriction does not help, because the restriction on the right-hand side is still a blank node.

The ways to give these structures identifiers, or to avoid them, are:

1. **Skolemize for storage only.** [RDF 1.1 skolemization](https://www.w3.org/TR/rdf11-concepts/#section-skolemization) replaces each blank node with a skolem IRI (e.g. `https://rs.tdwg.org/.well-known/genid/bdqffdq-hasCriterion-range`), which can then be stored in tables like any other resource. The build step that generates the ontology must turn the skolem IRIs back into blank nodes. This keeps the current semantics, but the skolem IRIs must never appear in the published ontology, and a term-level response generated from those tables would not be OWL 2 DL.
2. **Remove the blank nodes by changing the ontology** (not taken: Section 9.5 kept the restrictions, in form 2, as blank nodes). Replace each restriction range with a named-class range (Section 3.2), and replace each `owl:AllDisjointClasses` axiom with pairwise `owl:disjointWith` statements between named classes: 3 for the first axiom (3 members) and 6 for the second (4 members). `owl:AllDisjointClasses` is defined as pairwise disjointness, so this second change does not alter the meaning. The first change does alter the meaning, to what appears to be the intended one. Every remaining triple then has a named subject and a named or literal object.
3. **Keep them as blank nodes** in an axioms file (Option C, Section 9.3). *Decided and implemented:* the axioms are the extension term list `https://rs.tdwg.org/bdqffdq/extension/` (Section 9.6).

### 3.4 Consequence

There is no existing rs.tdwg.org pathway that takes an RDF file and publishes its triples through the database-backed negotiation system. The closest precedent is the ABCD handler (`html/restxq.xqm:772-814`), which **only redirects**: it returns a 303 to externally hosted `https://abcd.tdwg.org/ontology/abcd_concepts.{owl,ttl,jsonld}` or to an HTML fragment. It never returns file content. Options for `bdqffdq` are evaluated in Section 9; as implemented on the BDQ branches, the extension term list's axioms and the `bdqtest` graphs are read from files and appended to the table-derived RDF (Sections 9.6, 10.9.2).

---

## 4. Why `bdqtest` does not fit a single-table current-term model

### 4.1 The source data contains repeated and structured relationships

`bdqtest_term_versions.csv` (254 Tests, all `recommended`: 149 Measures, 72 Validations, 29 Amendments, 4 Issues) has a richer model than a normal TDWG term-list row. Its header (`tg2/_review/vocabulary/bdqtest_term_versions.csv:1`) includes:

- `InformationElement:ActedUpon`
- `aggregatesResponsesFrom`
- `InformationElement:Consulted`
- `Parameters`
- `AuthoritiesDefaults`
- `References`
- `Example Implementations (Mechanisms)`
- `UseCases`
- `ArgumentGuids`

Several of these headers (`InformationElement:ActedUpon`, `Example Implementations (Mechanisms)`) would produce invalid XML element names in the rs.tdwg.org loader (Section 1.2), so the rs.tdwg.org version of this table uses renamed columns (`bdqtest/bdqtest.csv`; the mapping back to the published names is `process/bdq-revisions/bdqtest_columns.py`, Section 10.8).

Examples of multiple values packed into single cells:

- multiple acted-upon information elements: `dwc:minimumDepthInMeters,dwc:maximumDepthInMeters` (`bdqtest_term_versions.csv:5`, also `27`)
- multiple acted-upon and multiple consulted information elements in the same row (`bdqtest_term_versions.csv:11`, `41`, `64`)
- multiple parameters (`bdqtest_term_versions.csv:23`)
- multiple Use Cases and multiple examples are common
- references may be supplied as HTML list content containing multiple URLs

### 4.2 BDQ already requires custom parsing logic

The BDQ Python RDF builder, `tg2/_build_review/build_bdqtest_rdf.py` (since 2026-11-14 replaced as the builder by its pinned, changed copy in rs.tdwg.org, `process/bdq-revisions/bdqtest_rdf.py`, Section 13.1), performs semantics that rs.tdwg.org does not perform generically:

- splits information-element CSV lists into multiple IRIs: `474-504`
- creates special MultiRecord aggregated acted-upon nodes: `507-541`
- parses HTML/plaintext references into multiple `dcterms:references` links: `137-176`, `739-744`
- parses multiple examples from `[...],[...]` syntax: `181-203`, `797-799`
- creates `bdqffdq:Argument` nodes by pairing `Parameters` with values from `AuthoritiesDefaults`: `580-618`, `809`
- collects repeated `UseCases` into policy collections and creates UseCase / Policy resources: `811-850`
- serializes to Turtle, RDF/XML, and JSON-LD: `855-865`

It takes as input the term-version CSV plus four GUID tables in `tg2/core/`: `TG2_tests_additional_guids.csv` (Method and Specification `urn:uuid` IRIs per Test), `information_element_guids.csv` (information element `urn:uuid` IRIs by label), `TG2_policy_guids.csv`, and `TG2_citation_guids.csv` (`build_bdqtest_rdf.py:1-40`, `875-910`).

**Current state of the build pipeline:** since 2026-11-14, `tg2/_review/dist/bdqtest.{xml,ttl,json}` are generated from rs.tdwg.org by `tg2/_make_review/export_rs_baseline.py`, with rs.tdwg.org's builder (`bdqtest_graphs.py --whole`), and the site build checks them against rs.tdwg.org (`pages.yml`). `copy_files.sh` no longer runs kurator-ffdq, and `build_bdqtest_rdf.py` is used only by `compare_bdqtest_rdf.py`.

### 4.3 How BDQ models information elements and arguments

Multiplicity in the BDQ graph is not always where the CSV suggests:

- Each Test has **one** `bdqffdq:hasActedUponInformationElement` (and at most one `bdqffdq:hasConsultedInformationElement`) pointing to a shared information element node whose `urn:uuid` IRI is looked up from `information_element_guids.csv`. The multiple Darwin Core terms are `bdqffdq:composedOf` members of that node (`build_bdqtest_rdf.py:487-504`, `710-734`).
- Arguments hang off the Specification, not off the Test (`build_bdqtest_rdf.py:606`).
- Methods, Specifications, information elements, Arguments, and Policies were identified by `urn:uuid` IRIs, which cannot be dereferenced over HTTP. Since 2026-11-14 they have resolvable rs.tdwg.org IRIs, as term lists of `bdqtest`, each `owl:sameAs` its `urn:uuid:` (Sections 10.6, 10.9.9). The current `tg2/_review/dist/bdqtest.ttl` has 254 Methods, 254 Specifications, 63 Arguments, 148 information element nodes, and 16 Policies, against 254 Tests.

### 4.4 Consequence

If the columns of `bdqtest_term_versions.csv` were mapped directly through the rs.tdwg.org serializer, the packed relationships would become opaque string literals, and the nested structure would be absent. That is valid RDF, but not a lossless or semantically adequate publication of `bdqtest`. Options are evaluated in Section 10.

---

## 5. Using `linked-classes.csv` for BDQ multiplicity

The `linked-classes.csv` mechanism (Section 2.3) is the rs.tdwg.org-native way to represent one-to-many relationships, and it can represent some of `bdqtest`, but its one-level depth limits it.

### 5.1 What linked classes can represent for a Test

With the Test as the root record, one level of linked children can carry:

- the Test's Method, Specification, and information element nodes (one each, with IRIs taken from a column using the `http` mode);
- the Test's references (as `dcterms:BibliographicResource` children);
- the Test's examples;
- the Test's use-case memberships.

### 5.2 What linked classes cannot represent

- Arguments of a Specification, and the Parameter each Argument is for (depth 2 and 3 from the Test);
- `bdqffdq:composedOf` members of an information element node (depth 2);
- Policy aggregation, which is derived from use-case memberships and policy-type classification rather than literal row expansion (`build_bdqtest_rdf.py:811-850`);
- MultiRecord acted-upon nodes derived from `aggregatesResponsesFrom` (`507-541`).

Splitting these into separate datasets (Specifications with linked Arguments, information elements with linked members) does not help per-Test dereferencing while the roots of those datasets have `urn:uuid` IRIs, which no HTTP request can reach, and a request for a Test IRI returns only the Test and its direct children. *Done 2026-11-14:* the nodes have resolvable IRIs, each kind its own term list with linked tables (Sections 10.6, 10.9.9); a Test's full graph is still delivered from the generated graph files.

So linked classes are a partial fit for `bdqtest` and no fit for the `bdqffdq` axioms.

---

## 6. Source of truth

### 6.1 Target

The target is that the **files in the `rs.tdwg.org` repository are the source of truth for every BDQ vocabulary**, and that this repository's build reads from `rs.tdwg.org` (for List of Terms documents, the Quick Reference Guide, generated CSV lists, and RDF distributions) instead of from `tg2/_review/vocabulary/`. This is the normal TDWG pattern: `process-vocabulary.md`, Section 5, requires List of Terms build scripts to draw from the authoritative CSV files in rs.tdwg.org.

Consequently, the term-version files are outputs of rs.tdwg.org processing (`<database>-versions/<database>-versions.csv`), not inputs, as @tucotuco noted in #340. Changes to terms after deployment are made in a new release directory, `process/bdq-revisions/bdq-revisions-<date>/` on `bdq-source` (release-input CSVs and `config.yaml`), processed with `process.py --config` onto `bdq`, following the [Vocabulary Maintenance Specification](http://rs.tdwg.org/vms/doc/specification/); for Tests, `process/bdq-revisions/bdq_new_release.py` creates the release directory from proposed rows (Section 13.1).

*Status 2026-11-15:* the source of truth is in rs.tdwg.org. The BDQ build takes the document metadata and versions and the term list metadata from rs.tdwg.org (`tg2/_build_review/function_lib.py`), and the vocabularies from copies in `tg2/_review/vocabulary/` exported from a pinned rs.tdwg.org commit (`export_rs_baseline.py`, Section 13.1); the builders read the document and term list metadata from rs.tdwg.org directly, from a configurable source (`BDQ_RS_SOURCE`, since 2026-11-16, Section 13).

### 6.2 Feasibility per vocabulary

| Vocabulary | Source of truth in rs.tdwg.org | Who generates RDF | Section |
|---|---|---|---|
| `bdqdim`, `bdqenh`, `bdqcrit`, `bdquc`, `bdqval` | CSV, via `process.py`, standard pattern | rs.tdwg.org serializer | 8 |
| `bdqffdq` | *Decided (2026-11-09):* hybrid, a term list CSV plus a parallel axioms Turtle file, both in rs.tdwg.org (Option C) | Term-level RDF: rs.tdwg.org serializer. Whole ontology: a generator in rs.tdwg.org (`process/build_ontology.py`) merging CSV and axioms, run by the BDQ build's baseline export into `tg2/_review/dist/` (Section 6.4) | 9, 9.5, 9.6 |
| `bdqtest` | CSV (a flat, versioned term list plus GUID tables, from which five element term lists are derived) in rs.tdwg.org | Per Test: the full graph, as generated files served by rs.tdwg.org (T3; flat descriptions, T1 and T2, are rejected). Whole vocabulary: the complete serializations, built from the rs.tdwg.org files (Section 6.4) | 10 |

### 6.3 What stays in `tdwg/bdq`

- The human-readable documents (List of Terms, guides, Quick Reference Guide) and their build scripts, published on `bdq.tdwg.org`; these become consumers of rs.tdwg.org data.
- Build, audit, and validation scripts (SHACL, SPARQL, consistency audits, `tg2/_make_review/do_build.sh:7-30`; `tg2/_build_review/tools/validate_bdqtest_against_shacl.py:5-20`, `85-87`). These should read from rs.tdwg.org (a local checkout, or `https://raw.githubusercontent.com/tdwg/rs.tdwg.org/<branch>/`).
- Generated distributions (`tg2/_review/dist/`), built here from rs.tdwg.org data (Section 6.4).

### 6.4 Whole-vocabulary serializations

*Decided 2026-11-09.* The complete serializations of every BDQ vocabulary (the five simple vocabularies, `bdqffdq`, and `bdqtest`) are artifacts of the BDQ build. They are written to `tg2/_review/dist/` in this repository and published from there on `bdq.tdwg.org`, so that this repository produces a single artifact containing the entire standard: documents and vocabulary files together.

The two repositories then have separate roles:

- **rs.tdwg.org** holds the source of truth (Section 6.1) and serializes individual resources on demand: terms, term versions, term lists, vocabularies, the standard, and documents. It does not store or serve whole-vocabulary files.
- **This repository's build** reads the rs.tdwg.org files and generates the whole-vocabulary files: `export_rs_baseline.py` exports a pinned rs.tdwg.org commit and writes `dist/bdqffdq.*` and `dist/bdqffdq_terms.*` (with rs.tdwg.org's `build_ontology.py`) and `dist/bdqtest.*` (with rs.tdwg.org's `bdqtest_graphs.py --whole`), and `draft_build-termlist.py` writes `dist/bdq{dim,enh,crit,uc,val}.{xml,ttl,json}` from the exported CSVs.

The per-term responses and the whole-vocabulary files are generated independently from the same rs.tdwg.org files, and neither depends on the other. To make the artifact reproducible, the export records the rs.tdwg.org commit it read in `tg2/_make_review/rs_tdwg_org_baseline.json` (*done 2026-11-14*).

Consequences:

- rs.tdwg.org needs no route that returns whole-vocabulary files for BDQ, which narrows question 2 of Section 15 for `bdqffdq`; the per-Test graph files for `bdqtest` (option T3, implemented) are a separate question.
- The ontology file is a generated file in `dist/` (`bdqffdq.ttl`, `bdqffdq.rdf`, `bdqffdq.jsonld`), built from rs.tdwg.org (Section 9.5, *done*); `tg2/_review/vocabulary/bdqffdq.owl` is kept as an identical copy because the build still reads that path.
- The ontology IRI is the vocabulary IRI `https://rs.tdwg.org/bdqffdq/` (Section 9.5), which rs.tdwg.org serves as a vocabulary record; the whole-ontology files are linked from the documents' distribution tables on `bdq.tdwg.org`, and need stable, non-`/draft/` locations before ratification (Section 15, questions 3 and 4).

---

## 7. `https` as the canonical protocol for BDQ IRIs

### 7.1 What already works

- Term IRIs in RDF output are built from the dataset's `domainRoot` in `constants.csv`, which `process.py` derives from the configured namespace URI (`process/process.py:119`, and `173` for the versions dataset), so `https://rs.tdwg.org/bdqdim/terms/` produces `https` term and term-version IRIs.
- Term lookup is by local name, so `https://…/bdqdim/terms/Completeness` and `http://…/bdqdim/terms/Completeness` both resolve.
- Term list version IRIs are derived from the term list URI (`process/process.py:414-416`), so they keep `https`.
- The `list_localName` for `term-lists.csv` is taken from path segments (`process/process.py:337-338`), independent of scheme.
- The server answers `https` requests (Section 1.4).

### 7.2 What needed changing

*Items 1–4 done 2026-11-09 on the BDQ branches (Section 7.4, status); item 5 done except one IRI in `tg2/supplementary/TG2_supplementary_tests.xml`.*

1. **`process/process.py:747`, `750`** hard-code `http://rs.tdwg.org/` for the vocabulary IRI and vocabulary version IRI.
2. **`html/restxq.xqm`** hard-codes `http://rs.tdwg.org/` in lookups for documents (`111-137`), vocabularies (`246-256`), vocabulary versions (`280-284`), term lists (`302-306`), and term list versions (`324-328`). Without a change, `https://rs.tdwg.org/bdqdim/terms/`, `https://rs.tdwg.org/bdqdim/`, and BDQ document IRIs return 404.
3. **`html/html.xqm`** assumes `http` when generating HTML pages: a term's version IRI is only shown if `term_isDefinedBy` contains `http://rs.tdwg.org/` (`265`), and a vocabulary page builds its "this version" IRI from `http://rs.tdwg.org/version/` (`509`).
4. **`index/dereferencing-test.py:94`** skips URLs not beginning with `http://rs.tdwg.org/`.
5. **Consistency in this repository.** BDQ documents and data currently mix `https://rs.tdwg.org/bdq…` (the large majority) with some `http://rs.tdwg.org/bdq…` IRIs; the `http` occurrences should be changed.

Section 7.4 describes how to make items 1-4 per-vocabulary.

### 7.3 Governance

BDQ would be the first `https` vocabulary on rs.tdwg.org; every existing `domainRoot` and hierarchy IRI is `http`. The patches are made on the BDQ branches for the public review (Section 7.4), but merging them to rs.tdwg.org `master` needs agreement from the rs.tdwg.org maintainers and the TDWG Technical Architecture Group. That agreement should be sought early, as the IRIs cannot change after ratification.

### 7.4 Making the protocol a per-vocabulary choice

**This is possible, and it needs no new configuration.** Existing standards can keep `http` with no change to their data or to how their IRIs behave, while a new standard (or a new vocabulary) can use `https`. The protocol becomes a property of each vocabulary, determined by the IRIs recorded for it in the rs.tdwg.org tables.

#### Why the data already carries the choice

- **Terms and term versions:** RDF subjects are built from the `domainRoot` in each dataset's own `constants.csv` (Section 7.1), so the scheme is already per term list.
- **Hierarchy and documents:** the `term-lists`, `term-lists-versions`, `vocabularies`, `vocabularies-versions`, and `docs` datasets have an empty `domainRoot` and use the full IRI as their `baseIriColumn` (`list`, `vocabulary`, `current_iri`; see e.g. `term-lists/constants.csv`, `vocabularies/constants.csv`, `docs/constants.csv`). A record is found by exact match on that full IRI (`page:find-db`, `html/restxq.xqm:1589-1603`), and the same string becomes the RDF subject. So a row recorded as `https://rs.tdwg.org/bdqdim/terms/` is published with an `https` subject once the handler can find it; the only obstacle is that the handler constructs its lookup string with `http`.
- **Requests carry no scheme.** Behind the proxy, RESTXQ sees only the path (`/bdqdim/terms/`), and the same response is served whether the client used `http` or `https`. The canonical IRI therefore cannot come from the request; it has to come from the data, and it does.

#### Implementation

1. **`process/process.py`.** The scheme is already configured per vocabulary: each processing run has its own `config.yaml`, whose `namespace_uri` gives the scheme. Replace the hard-coded prefix at `747` and `750` with the scheme of the term list IRI, e.g.

   ```python
   scheme = termlist_uri.split('//')[0]   # 'http:' or 'https:'
   vocabularyUri = scheme + '//rs.tdwg.org/' + vocab_subpath + '/'
   vocabularyVersionUri = scheme + '//rs.tdwg.org/version/' + vocab_subpath + '/' + date_issued
   ```

   For every existing vocabulary, `scheme` is `http:`, so the output is unchanged. Everything else `process.py` generates for a term list (term, term version, term list version, `list_localName`, redirects) already follows the namespace. The standard IRI comes from `config.yaml` unchanged, and the dataset index IRIs (`http://rs.tdwg.org/index/…`) describe rs.tdwg.org itself, so they stay `http`. Document IRIs are taken from the `documents` declared in the release `config.yaml` (on `master` before 2026-11, from `document_configuration.yaml` by `tdwg_docs_metadata_update.py`), with no hard-coded scheme.

   Optional safeguard: have `process.py` refuse to create a vocabulary, term list, or document whose path is already recorded under the other scheme.

2. **`html/restxq.xqm`.** Add one helper that resolves a path to whichever IRI is recorded, trying `http` first so existing vocabularies take the same path as now:

   ```xquery
   declare function page:canonical-iri($path, $db)
   {
     let $http := "http://rs.tdwg.org/" || $path
     let $https := "https://rs.tdwg.org/" || $path
     return
       if (page:find-db($http, $db)) then $http
       else if (page:find-db($https, $db)) then $https
       else $http   (: not found under either; the caller returns 404 as now :)
   };
   ```

   In each of the twelve lookups listed in Section 7.2 item 2, replace `"http://rs.tdwg.org/" || $path` with `page:canonical-iri($path, $db)`. The resolved IRI is then passed to `page:handle-repesentation` or `page:see-also` exactly as now, so the RDF subject is the recorded IRI. The special cases in the same handlers (`decisions`, `index`, and the Darwin Core guides) keep their fixed `http` IRIs. The cost is one extra `find-db` for `https` records only; `http` records are found at the first attempt.

3. **`html/html.xqm`.** Replace the test at `265` with `matches($record/term_isDefinedBy/text(), '^https?://rs\.tdwg\.org/')`, and build the vocabulary version IRI at `509` from the scheme of `$record/vocabulary/text()` rather than from a hard-coded `http://rs.tdwg.org/version/`.

4. **`index/dereferencing-test.py:94`.** Accept both `http://rs.tdwg.org/` and `https://rs.tdwg.org/` prefixes. For `https` vocabularies, add checks that the RDF subjects returned are the `https` IRIs.

5. **Documentation.** Add to `process/process-vocabulary.md` and the `config.yaml` comments that the scheme of `namespace_uri` sets the canonical protocol for the whole vocabulary (vocabulary, term list, terms, and versions), that TDWG vocabularies created before this change use `http`, and that a vocabulary's scheme cannot change after it is first processed. Document IRIs follow whatever is declared in the release `config.yaml` `documents`, and should use the same scheme as the standard's vocabularies.

#### Behavior after the change

| Case | Before | After |
|---|---|---|
| Existing `http` vocabulary, requested over `http` or `https` | resolves; `http` subjects | unchanged |
| New `https` vocabulary term, requested over either scheme | resolves; `https` subjects | unchanged |
| New `https` vocabulary, term list, their versions, or document, requested over either scheme | 404 | resolves; `https` subjects |
| Path not recorded under either scheme | 404 | 404 |

#### Alternatives considered

- **An explicit setting**, such as a `canonical_scheme` column in `term-lists.csv`, `vocabularies.csv`, and `docs.csv`, or a list of `https` vocabularies read by `restxq.xqm`. This makes the choice easier to see, but duplicates information already in the recorded IRIs and can contradict them. Not recommended.
- **Switching everything to `https`.** This would change the canonical IRIs of every existing TDWG vocabulary, which is not acceptable for ratified standards.
- **A single fallback without the helper** (retry with `https` in each handler). Equivalent in behavior, but repeats the logic in every handler.

#### Status (2026-11-09): implemented and tested on `bdq-source`

Implemented in rs.tdwg.org commit `231e8a2c` on `bdq-source` ([tdwg/rs.tdwg.org@231e8a2c](https://github.com/tdwg/rs.tdwg.org/commit/231e8a2c)), against the code merged from `master` (Section 8.7). The design above held. Because of the rewrite of `process.py` on `master`, the details differ from the implementation steps above:

- **`process.py`.** The vocabulary IRI is no longer built from the term list IRI: it is now configured explicitly per vocabulary (`vocabulary` in `config.yaml`), so its scheme is already set by configuration. Only the vocabulary version IRI was still hard-coded to `http`, in two places: the metadata update and the release report. Both now use a helper, `vocabularyVersionIri`, that takes the scheme from the configured vocabulary IRI. The optional safeguard was implemented in preflight validation. It rejects a non-borrowed `rs.tdwg.org` term list whose scheme differs from its vocabulary's, and a vocabulary or term list already recorded under the other scheme.
- **`restxq.xqm`.** `page:canonical-iri` was added as above, and used in the twelve generic lookups for documents, document versions, vocabularies, vocabulary versions, term lists, and term list versions. The Darwin Core, `decisions`, and `index` special cases keep their fixed `http` IRIs. The serializer's IRI helpers (`page:expand-iri`, `page:wrap-turtle-iri`) already accepted `https://`, and needed no change.
- **`html.xqm`.** Implemented as above: the term version test, and the vocabulary "this version" IRI.
- **`dereferencing-test.py`.** Implemented as above for database examples. The document test also cut `current_iri` at a fixed position, which would garble `https` document IRIs; it now uses the same prefix handling. The checks of `https` RDF subjects are still to be added with the BDQ examples (Section 12.5).
- **Documentation.** `process/process-vocabulary.md` Section 3.3 now describes the rule. The `config.yaml` comments were not changed, because on `master` that file is the current Darwin Core release declaration, not a template.

**Tests.**

- *No change for existing vocabularies.* A dry run of the current Darwin Core 2026-10-13 release with the patched `process.py` passes preflight and proposes no file changes, and its output is identical to the unpatched processor's. Docker images built from `bdq` (unpatched) and `bdq-source` (patched) gave identical responses to 118 requests (existing documents and their versions, vocabularies and their versions, term lists and their versions, terms, Darwin Core special cases, `decisions`, `index`, and 404 cases, each with every Accept header and extension), apart from randomly generated blank node identifiers. `index/dereferencing-test.py` gave identical results against both (268 pattern, 312 document, and 120 legacy requests).
- *`https` resolution.* A test-only image (never committed) duplicated the `acorient` vocabulary, its term list, their versions, the `ac/doc/orient` document and its versions, and their standard part rows, under `https` IRIs. All of these resolved, with `303` responses followed by `200` responses whose RDF subjects are the `https` IRIs, and their HTML pages were generated. The vocabulary page's "This version" and "Latest version" links use `https`. The same paths return 404 on images without these records. The `html.xqm` term version test was checked directly in BaseX.
- *Observation (unchanged behavior).* A vocabulary's HTML page fails, with an empty 404, if the vocabulary is not a part of any standard, because `html:find-standard` requires exactly one standard. This does not affect BDQ, whose vocabularies `process.py` records as parts of the standard.

---

## 8. Deploying the simple vocabularies (`bdqdim`, `bdqenh`, `bdqcrit`, `bdquc`, `bdqval`)

These are flat term lists and can go through the standard `process.py` pipeline described in `process/process-vocabulary.md` Section 3.

### 8.1 Structure in the TDWG hierarchy

With the namespaces BDQ already uses (e.g. `https://rs.tdwg.org/bdqdim/terms/`), `process.py` derives the vocabulary from the first path segment of the term list (`process/process.py:743-747`). Each prefix therefore becomes its own vocabulary with one term list:

| Level | IRI (example for `bdqdim`) |
|---|---|
| Standard | `http://www.tdwg.org/standards/NNN` (number to be assigned) |
| Vocabulary | `https://rs.tdwg.org/bdqdim/` |
| Vocabulary version | `https://rs.tdwg.org/version/bdqdim/YYYY-MM-DD` |
| Term list | `https://rs.tdwg.org/bdqdim/terms/` |
| Term list version | `https://rs.tdwg.org/bdqdim/version/terms/YYYY-MM-DD` |
| Term | `https://rs.tdwg.org/bdqdim/terms/Completeness` |
| Term version | `https://rs.tdwg.org/bdqdim/terms/version/Completeness-YYYY-MM-DD` |
| List of Terms document | `https://rs.tdwg.org/bdqdim/doc/list/` (decided 2026-11-09, Section 8.2.1) |

This matches the Audiovisual Core precedent, where the subjectOrientation controlled vocabulary is its own vocabulary (`http://rs.tdwg.org/acorient/values/`) within the Audiovisual Core standard, with its List of Terms document at `http://rs.tdwg.org/ac/doc/orient/`.

*Done:* `tg2/_build_review/temp_term-lists.csv`, which used term list IRIs such as `https://rs.tdwg.org/bdq/bdqdim/`, was retired on 2026-11-15; the builders read the term lists from rs.tdwg.org. The List of Terms documents gave "This version" as `https://rs.tdwg.org/bdqdim/terms/2026-06-03`, conflating the term list with the document; since 2026-11-12 they cite the document version in rs.tdwg.org, e.g. `https://rs.tdwg.org/bdqdim/doc/list/2024-09-30` (Section 11.4).

### 8.2 Processing run

*Revised 2026-11-09 for the release-level `process.py` now on rs.tdwg.org `master` (`process/process-vocabulary.md` Sections 1.3, 2, and 3). Earlier revisions of this section described one run per vocabulary, each with its own `config.yaml` and `vocab.yaml`, and a separate `tdwg_docs_metadata_update.py` run per document. That workflow no longer applies: `vocab.yaml` is not used, and document metadata are processed by `process.py` from `config.yaml`.*

One run of `process.py` processes one complete release of one Standard. The BDQ standard is processed as a sequence of releases, one per date (Section 8.5): 54 as of 2026-11-15, from 2022-03-25 to 2026-11-15. Each is declared in its release directory's `config.yaml` and run from the `process` directory with `python process.py --config bdq-revisions/bdq-revisions-YYYY-MM-DD/config.yaml --dry-run` to preview, then without `--dry-run`. The inputs, kept on `bdq-source`, are:

- **A release directory**, `process/bdq-revisions/bdq-revisions-YYYY-MM-DD/`. It holds one release-input CSV per namespace, named by prefix (`bdqdim.csv`, `bdqenh.csv`, `bdqcrit.csv`, `bdquc.csv`, `bdqval.csv`, and later `bdqffdq.csv` and `bdqtest.csv`), the release declaration `config.yaml`, and where needed `mappings/<dataset>/` (the BDQ column mappings, copied into the dataset directories after processing), `bdqtest-graph-inputs/` (the `bdqtest` GUID tables), and the `bdqffdq` axioms file (Section 12.2).
- **`config.yaml`** in the release directory, the release declaration, with:
  - *release-level settings:* `standard: http://www.tdwg.org/standards/YYY`, `standard_label`, `standard_description`, `date_issued`, `local_offset_from_utc`, `decision_number`, `decisions_text`, `revision_directory: bdq-revisions`, `release_directory: bdq-revisions/bdq-revisions-YYYY-MM-DD`, and `document_defaults`;
  - *`vocabularies`:* one entry per BDQ vocabulary, with `vocabulary` (e.g. `https://rs.tdwg.org/bdqdim/`), `vocab_type`, `list_of_terms_iri`, `vocabulary_label`, `vocabulary_description`, `dc_creator`, `dcterms_license`, and one namespace (`namespace_uri: https://rs.tdwg.org/bdqdim/terms/`, `pref_namespace_prefix: bdqdim`, `database: bdqdim`, `label`, `description`, `borrowed: false`, `utility_namespace: false`, `new_term_list: true`, `termlist_uri: ''`, `prepend_url`, `use_namespace_in_fragment: true`, `separator: '_'`). With the per-vocabulary protocol change (Section 7.4), the `https` scheme of `vocabulary` and `namespace_uri` sets the scheme of everything minted for the vocabulary, and preflight validation rejects a vocabulary that mixes schemes;
  - *`documents`:* the complete list of the Standard's direct Documents. Each entry has its `document` IRI, its metadata (title, abstract, creator, media type, access URL, browser redirect URI), and its `contributors`. These entries replace the per-document `document_configuration.yaml` and `authors_configuration.yaml` files, so BDQ's existing files (Section 11.2) are converted into them. **Each vocabulary's `list_of_terms_iri` must also be declared here**, because the processor takes the List of Terms metadata from it. The List of Terms document IRIs (Section 11.3) are therefore needed, at least provisionally, before the first run.

`config.yaml` declares the complete current composition of the Standard, and rerunning the same release converges on the current inputs (`process-vocabulary.md` Sections 3.7 and 7.4), so a release can be corrected and rerun on the same date (with `new_term_list: false` after the first run, Section 8.7). The earlier plan of building up one release in steps is in [Superseded analysis](#superseded-analysis), item S2.

`process.py` used to read only `process/config.yaml`, which on `master` holds the current Darwin Core release. Replacing it with the BDQ release declaration on `bdq-source` would conflict with every later change to it on `master`. `bdq-source` therefore adds a `--config PATH` option ([tdwg/rs.tdwg.org@7772340a](https://github.com/tdwg/rs.tdwg.org/commit/7772340a)). The BDQ declaration stays in its release directory, and the run is `python process.py --config bdq-revisions/bdq-revisions-YYYY-MM-DD/config.yaml`, leaving `process/config.yaml` unchanged. The default is unchanged, so this does not assume any particular branch arrangement. It was proposed to the rs.tdwg.org maintainers, and @tucotuco supports making the configuration location a parameter, with corresponding changes to the process documentation ([comment on #340](https://github.com/tdwg/bdq/issues/340#issuecomment-6744546653)). This fits the current recommendation to keep a copy of `config.yaml` in the active revisions directory (e.g. `process/dwc-revisions/dwc-revisions-2026-10-13/config.yaml`).

### 8.2.1 First run: bootstrapping the BDQ standard record

`process.py` creates the standard record itself when the configured standard does not exist yet (`update_standard_metadata`). There is no separate bootstrap step: the first BDQ run creates the standard, its first version, its parts, and the vocabularies and documents. On the `bdq-source` and `bdq` branches (Section 8.7):

1. **Standard IRI.** For the public review, use the placeholder `http://www.tdwg.org/standards/YYY` (see *Standard number* below), and replace it with the assigned number on ratification.
2. **Standard metadata.** Set `standard_label` and `standard_description` at the release level of `config.yaml`. They are used to create the standard row and the standard version row.
3. **Release date.** Preflight requires `date_issued` in `YYYY-MM-DD` form, so a placeholder date such as MIDS's `2026-MM-DD` is rejected. Use the date of the public-review processing run (Section 8.5).
4. **Decision.** `decision_number` and `decisions_text` are required. The processor creates a record `decision-{date_issued}_{decision_number}`, labelled "TDWG Executive Committee decision {decision_number}", in `decisions/decisions.csv`, and links each new or changed term to it in `decisions/decisions-links.csv`. A public review has no Executive Committee decision. *Decision for the public review:* `decision_number: YYY`, matching the standard number placeholder, with `decisions_text` stating that the terms are published for public review and are not ratified. This creates the record `decision-{date_issued}_YYY` on the `bdq` branch only. On ratification it is replaced by the real decision and the processing is rerun.
5. **Document IRIs.** *Decided 2026-11-09:* each List of Terms document IRI is `https://rs.tdwg.org/{vocabulary}/doc/list/`, e.g. `https://rs.tdwg.org/bdqval/doc/list/`. This mirrors the published location (`https://bdq.tdwg.org/draft/docs/list/bdqval/`, which becomes the `browserRedirectUri`), follows the Darwin Core pattern (`http://rs.tdwg.org/dwc/doc/list/`), and is served by the existing document route (Section 11.3). Declare these documents in `documents`.
6. **Run.** Commit the inputs on `bdq-source` and bring them into `bdq`. On `bdq`, run `python process.py --config bdq-revisions/bdq-revisions-YYYY-MM-DD/config.yaml --dry-run`, then without `--dry-run`, and commit the output.
7. **Inspect** `standards/standards.csv`, `standards/standards-parts.csv`, `standards/standards-versions.csv`, `standards-versions/*`, `decisions/*`, the vocabulary, term list, and document tables, and the release report and log (`process/reports/release-report-YYYY-MM-DD.md`, `process/logs/process-YYYY-MM-DD.log`). The processor leaves `status`, `category`, and `citation` empty in a new standard row. `bdq-source` adds optional release settings `standard_status` and `standard_category` ([tdwg/rs.tdwg.org@2e42cc7d](https://github.com/tdwg/rs.tdwg.org/commit/2e42cc7d)). *Decided:* `standard_status: Draft Standard` for the public review; the category is not set.

`process.py` marks the new standard version, and the new term, term list, and vocabulary versions, `recommended`. *Decided 2026-11-09:* keep `recommended`. Semantically, that is what the draft asserts: these are the versions it recommends. Existing data uses only `recommended`, `superseded`, and `deprecated`, so a separate value such as `public-review` would need a processor change and could break consumers that select recommended versions. The draft status is carried by the standard record (`Draft Standard`, step 7) and the placeholder decision (step 4).

**Standard number.** Checked on rs.tdwg.org `master` as of 2026-11-09:

- *Numbers in use* (`standards/standards.csv`, `docs/docs.csv`): 101–117 (prior standards, and ABCD, SDD, TCS), 147 (SDS), 150 (GUID AS), 312 (NCD), 449 (TAPIR), 450 (Darwin Core), 638 (Audiovisual Core), 640 (ABCDDNA), 642 (VMS), 643 (Latimer Core, 2024). The numbers are not in date order (SDS and VMS, both 2017, are 147 and 642); they appear to come from the former TDWG website, which now uses slugs (`/standards/dwc/`), and `/standards/639/`, `/641/`, and `/644/` return 404. The next number in sequence would be 644, but MIDS is also in public review and may be ratified first. The number is assigned by TDWG.
- *Placeholders used before.* `x` in the rs.tdwg.org templates (`process/files_for_new_template/new_standard.csv`) and in `config.yaml` comments for Latimer Core before 643 was assigned; `12345` on the unratified `efg` branch (2021); `XXX`, with version date `2026-MM-DD`, on the `mids` public-review branch (2026), which ran `process.py` with it; `nnn` in old rs.tdwg.org README files. Latimer Core was set up after ratification and never used a placeholder.
- *A real number is not needed for processing.* rs.tdwg.org does not route standard IRIs (they resolve on `www.tdwg.org`), so the number is metadata only. The earlier `process.py` took the number from the IRI as a string, which a placeholder satisfies, and the current `process.py` does not extract it at all. (Earlier revisions of this document said a real number was a prerequisite; that was wrong.)
- *Decision for the public review:* `http://www.tdwg.org/standards/YYY`, following the MIDS pattern but distinct from MIDS's `XXX`, since MIDS is still in review. The placeholder becomes part of the standard and standard version IRIs on the `bdq` branch, so on ratification it is replaced in the inputs on `bdq-source` and the processing is rerun (Section 8.7).

The `document_configuration.yaml` files in `tg2/_build_review/templates/` still contain other placeholders (`https://www.tdwg.org/standards/nnnn`, `http://example.org/to_be_determined`).

For each new term list, `process.py` creates the dataset directories, `constants.csv`, `namespace.csv`, mapping and classes files, and the rows in `index/index-datasets.csv`, `term-lists/term-lists.csv`, and `html/redirects.csv`, from the templates in `process/files_for_new/`.

### 8.3 Column conversion

*Revised 2026-11-09.* The mapping is taken from the RDF that BDQ already publishes for these vocabularies: `tg2/_review/dist/bdq{dim,enh,crit,uc,val}.xml`, written by `tg2/_build_review/draft_build-termlist.py`. That RDF describes term versions; the same properties apply to the terms.

**Vocabulary type.** Use `vocab_type: 2`, the simple controlled vocabulary template (`simple-cv-column-mappings.csv`), not type 1 as an earlier revision proposed. BDQ's RDF uses `skos:inScheme` and `rdf:value`, which are in the type 2 template, and does not use `tdwgutility:organizedInClass`, which only the type 1 template has. `bdqval` also contains `skos:Concept` terms.

**Definitions.** As in BDQ's RDF and in rs.tdwg.org practice since 2017 (all term vocabularies, and all templates for new term lists), `definition` is mapped to both `rdfs:comment` (for backward compatibility) and `skos:definition`, with language `en`. The template rows are kept unchanged.

| BDQ column | Predicate in BDQ's RDF | rs.tdwg.org input column and mapping |
|---|---|---|
| `term_localName` | (subject) | `term_localName` |
| `label` | `rdfs:label`, `@en` | `label` → `rdfs:label`, `@en`. The template's second row, `label` → `skos:prefLabel`, is replaced by the next row. |
| `prefLabel` | `skos:prefLabel`, `@en` | new column `prefLabel` → `skos:prefLabel`, `@en` |
| `definition` | `rdfs:comment` and `skos:definition`, `@en` | `definition`, as in the template |
| `comments` | `skos:note`, `rdf:XMLLiteral` (content wrapped in `<div xmlns="http://www.w3.org/1999/xhtml">`) | `notes` → `skos:note`, datatype `rdf:XMLLiteral`, replacing the template's `dcterms:description`. Each cell holds the complete XHTML `div`. Empty cells emit nothing, whereas BDQ's RDF has an empty `div`. |
| `rdf_type` | `rdf:type`, one per comma-separated value | `type`, and a new column `type1`, both → `rdf:type`, as full IRIs. Only `bdqval`'s `bdqffdq:Parameter, owl:NamedIndividual` rows use `type1`. |
| (fixed) | `skos:inScheme` the term list IRI (e.g. `https://rs.tdwg.org/bdqdim/terms/`) | `skos_inScheme`, holding the full term list IRI. The template's namespace prefix is removed from the mapping, because Darwin Core uses this column for a concept scheme term's local name. |
| `term_localName` | `rdf:value` | `controlled_value_string` → `rdf:value`, plain literal, filled from `term_localName`, except `bdquc:SDM-Trees` ("Species-Distribution-Modeling-Trees") and `bdquc:Spatial-Temporal_Patterns` ("Spatial-Temporal Patterns"), decided 2026-11-14 (Section 8.4) |
| `hasFitnessRequirements` (`bdquc`) | `bdqffdq:hasFitnessRequirements`, `rdf:XMLLiteral` | new column `hasFitnessRequirements`, same predicate and datatype; `bdqffdq` is added to `namespace.csv` |
| `scopeNote` (`bdquc`) | `skos:scopeNote`, `xsd:string` | `usage` → `skos:scopeNote`, datatype `xsd:string` instead of the template's `@en` |
| `organized_in` | not emitted | dropped |
| `iri`, `term_iri`, `issued`, `status` | version metadata | generated by `process.py` |
| `flags` | not emitted | dropped |

The same changes are made to the versions mapping (`simple-cv-versions-column-mappings.csv`), so that term version RDF matches as well.

**Mapping files.** `process.py` always creates a new term list's mapping files from the templates and has no option for a custom mapping. As `process/process-vocabulary.md` Section 3.10 describes, the generated files are edited after the first run. To keep this reproducible, the BDQ mapping files (`<db>-column-mappings.csv`, `<db>-versions-column-mappings.csv`, and `namespace.csv` for each dataset) are kept as inputs on `bdq-source`, in `process/bdq-revisions/bdq-revisions-YYYY-MM-DD/mappings/<dataset>/`, and copied into the dataset directories after `process.py` has run. `process.py` never reads them; they are used only when BaseX loads the data.

**Conversion.** A conversion script reads `tg2/_review/vocabulary/*_term_versions.csv`, the List of Terms `document_configuration.yaml` files, and `authors_configuration.yaml`. It writes the release-input CSVs (all five with the same columns), the mapping files, and the release `config.yaml`. It checks that every XML literal is well-formed. Four `hasFitnessRequirements` values and one `comments` value contain `<ul><li>` markup.

The script is `process/bdq-revisions/bdq_to_rs.py` on `bdq-source` (commit `c513a26c`). It produced the inputs in `process/bdq-revisions/bdq-revisions-2026-11-09/` (commit `c87d2a06`) from this repository's `master` at `10a5d682`, and rerunning it reproduces them exactly. **It is for the public review only.** It is a one-way bootstrap from the files in this repository, not part of the rs.tdwg.org workflow, and is intended to be replaced by authoritative information kept in `rs.tdwg.org` (Section 6). Since 2026-11-14 the direction is reversed: this repository's `*_term_versions.csv` are generated from rs.tdwg.org by `export_rs_baseline.py` (Section 13.1). From now on, the release-input CSVs, `config.yaml`, and mapping files on `bdq-source` are the source and are edited directly. Rerunning the script would overwrite those edits. The script's header and the `bdq-revisions/README.md` say this.

**Checks (scratch copy of `bdq-source`, 2026-11-09).**

- `process.py --dry-run` and a full run of the five vocabularies succeed.
- In the shared tables, only BDQ rows are added. The one change to existing rows is the modification date of six shared datasets in `index/index-datasets.csv`, which `process.py` updates when a release adds records to them (`process-vocabulary.md` Section 4.8).
- Every new BDQ IRI uses `https`.
- The triples produced by applying the BDQ mappings to the generated current-term CSVs, following the serializer's rules for `iri`, `language`, `datatype`, and `plain`, equal BDQ's own RDF for all 44 terms. The only differences are the `dcterms:created` and `dcterms:modified` that rs.tdwg.org adds, and the 9 empty `skos:note` values in BDQ's `bdqval` RDF, which rs.tdwg.org does not emit.

**Rerunning.** A release that creates new term lists cannot currently be rerun with the same `date_issued`. With `new_term_list: true`, preflight rejects the term lists, which now exist. With `false`, processing fails, because a term list that is not new must have an earlier version. The same happens to the release's new documents (e.g. the Lists of Terms).

*Evaluation (2026-11-09).* This is a gap in `process.py`, not a safeguard:

- `process/process-vocabulary.md` (Sections 3.7 and 7.4) makes same-release idempotence the intended invariant ("processing the same release again produces no repository metadata changes"), and makes correcting an input and rerunning on the same branch the supported workflow, instead of recreating the branch.
- Reruns already work for existing term lists: rerunning the Darwin Core 2026-10-13 release proposes no changes. Vocabularies and standards already handle a version created earlier in the same release (`alreadyAddedVocab`, `alreadyAddedStandard`). Only term lists and documents that the release itself creates lack this, so the gap affects every new standard, vocabulary, or term list, including MIDS.
- What protects a published release in deployment is the version date. A new `date_issued` creates new versions that supersede the old, while a same-date rerun rewrites the versions of that date. Refusing same-date reruns protects nothing that the date does not already protect.

*Fix, committed on `bdq-source` (`7f0120b9`, pushed 2026-11-09; not yet on rs.tdwg.org `master`).* Treat a term list or document whose only versions are dated `date_issued` as created by this release, with no predecessor, as the first run did. The changes are a small helper in `generate_current_terms_metadata` and an early return in `_document_predecessor`. With them, rerunning the BDQ release (`new_term_list: false`) changes no files, and a further dry run proposes none. Correcting one definition and rerunning changes exactly that term and its same-date version, in place. The BDQ mapping files are kept, because templates are copied only when `new_term_list` is `true`. The fix is a single commit that applies cleanly to `master`, for the rs.tdwg.org maintainers to consider. With it, the BDQ release can be rerun on `bdq` after correcting its inputs; after the first run, `new_term_list` is set to `false`.

*Second rerun fix (2026-11-21, `bdq-source` `1fed8f73`; not yet on rs.tdwg.org `master`).* `writeCsv` writes `term-lists-versions/term-lists-versions-members.csv` as a set, so it removes only exact duplicate rows. A rerun in which a term gets a different version than in the earlier run of the same date therefore kept the earlier member beside the new one. The rerun of BDQ release 2026-11-20 left three term list versions with two versions of one term (Section 8.7). `process.py` checks for this, but only when the next release reads the term list version, so the check failed in the dry run of release 2026-11-21. The fix, in `update_termlist_version_members`, drops the rows that an earlier run wrote for the target term list version before writing its members, since a run generates that membership in full. A first run is unaffected. So is a rerun in which every term keeps its version, and so is every other vocabulary. The bug is on `master` too, so the fix applies to it unchanged.

**Whitespace.** Five BDQ definitions end with a space (`bdqcrit:Consistent`, `bdquc:SDM-Trees`, `bdquc:Spatial-Temporal_Patterns`, `bdqval:Empty`, `bdqval:NotEmpty`). The rs.tdwg.org loader trims it, so the conversion trims trailing whitespace from plain-text fields, and the input CSVs match what is served.

**Served output (local Docker image, 2026-11-09).** All 44 terms were fetched as Turtle, RDF/XML, and JSON-LD, and compared with BDQ's RDF. Turtle and RDF/XML match, apart from the whitespace above and the empty notes. JSON-LD loses one of the two `rdf:type` values of the 16 `bdqval` terms typed `bdqffdq:Parameter` and `owl:NamedIndividual`. This is an existing rs.tdwg.org bug: the JSON-LD serializer writes a repeated predicate as duplicate keys in one JSON object, and JSON parsers keep only the last. It also affects production: in the current data, 29 records have two `dcterms:replaces` values (10 Darwin Core terms and 13 term versions, for example `http://rs.tdwg.org/dwc/terms/eventDate`; 2 terms and 2 versions in `dwcore`; 1 term and 1 version in `curatorial`). An earlier revision of this section also counted the multilingual values in `dwc-translations`; those records repeat `skos:prefLabel` and `skos:definition`, but they do not appear to be served (Section 15, question 11).

*Fix (2026-11-09).* The JSON branch of `page:describe-resource` in `html/restxq.xqm` now groups the pairs by predicate and writes one key with an array when a predicate has more than one value (commit `fcac8741` on `bdq-source`, a single commit that applies cleanly to `master`). Tested on a local image: of 308 resources in four formats, only the JSON-LD of resources with duplicate keys changed, and the fixed JSON-LD is valid and isomorphic to the Turtle. It is deployed on `bdq-public-review.rs.tdwg.org`, e.g. `https://bdq-public-review.rs.tdwg.org/dwc/terms/eventDate.json`. Reported to the rs.tdwg.org maintainers as [tdwg/rs.tdwg.org#619](https://github.com/tdwg/rs.tdwg.org/issues/619), and proposed as pull request [tdwg/rs.tdwg.org#621](https://github.com/tdwg/rs.tdwg.org/pull/621) (open).

### 8.4 Data problems to fix before import

*Status 2026-11-15.* The first two problems did not affect the import, because `iri` and `term_iri` are generated by `process.py`, and since 2026-11-14 the baseline export has corrected them in this repository's copies too (Section 13.1). The third: *decided 2026-11-14*, "Species-Distribution-Modeling-Trees" and "Spatial-Temporal Patterns" are the intended controlled values, and they are in rs.tdwg.org (`bdq-source` `f54267ad`, `bdq` `b5314c38`). *Resolved 2026-11-15:* the fitness requirements of `bdquc:SDM-Trees` referred to `bdquc:Species-Distribution-Modeling-Trees`, a term that did not exist; the term is renamed `bdquc:Species-Distribution-Modeling-Trees` throughout the release history, with the label "Species Distribution Modeling: Trees" (Summary for the review manager, item 4).

- `bdqenh` and `bdqcrit` version IRIs lacked `/version/` (e.g. `https://rs.tdwg.org/bdqenh/terms/AssumedDefault-2024-09-30`). *Fixed 2026-11-14 by the baseline export.*
- The `term_iri` values for `bdquc:SDM-Trees` and `bdqval:AggregatedTestResponseOutcomes` contained `/version/`. *Fixed 2026-11-14 by the baseline export.*
- `bdquc:SDM-Trees` has controlled value `Species-Distribution-Modeling-Trees`, which does not match its local name (intended, decided 2026-11-14), and its fitness requirements referred to `bdquc:Species-Distribution-Modeling-Trees` (*resolved 2026-11-15* by renaming the term to that name, label "Species Distribution Modeling: Trees"). `bdquc:Spatial-Temporal_Patterns` has controlled value `Spatial-Temporal Patterns` (intended).

### 8.5 Version dates

`process.py` gives every version created in a run the single `date_issued` from `config.yaml`. (The analysis before the decision below is in [Superseded analysis](#superseded-analysis), item S3.)

*Decided 2026-11-09:* on `bdq-public-review.rs.tdwg.org`, the BDQ draft dates become term versions, so that the review site shows what the term versions will look like in production. In the draft these versions are placeholders (that happen to reflect the terms' history); on ratification and going to production, they become real term versions with the release date. Each BDQ source term has one version, dated when its current content last changed (`issued` in the `*_term_versions.csv` files, `dcterms:issued` in `bdqffdq.owl`). The dates belong on the term versions (SDS Section 4.3: `dcterms:issued` of a version; `dcterms:created` and `dcterms:modified` of the current term), not in the ontology. The release is replayed as a sequence of draft releases, one per date, each adding the terms whose content dates from it, with that term's faithfully converted content:

*Expected on ratification (noted 2026-11-15):* the standard is expected to go to production as a single release on the ratification date. Every BDQ term, term list, vocabulary, and document version then has that date, and rs.tdwg.org (`master`) does not contain the history of draft dates before ratification: the sequence of draft releases and their placeholder versions described here exist only on the BDQ branches. The current version history (54 releases as of 2026-11-15) is kept on the review site for testing: it exercises the versioning machinery (new, modified, and superseded versions, per-Test versions, documents versioned without terms, the migration tool) the way later maintenance releases will. The release sent to `master` is therefore built from the latest state of the inputs on `bdq-source` as one release (Section 14, step 6), not by replaying the draft sequence, and the BDQ documents are rebuilt to cite the ratification-date version IRIs.

| Date | Terms first versioned |
|---|---|
| 2024-04-13 | `bdqffdq`: 1 (`Response`) |
| 2024-09-30 | `bdqdim` 6, `bdqenh` 5, `bdqcrit` 8; `bdqffdq` 100 |
| 2026-03-23 | `bdqffdq`: 1 (`hasFitnessRequirements`) |
| 2026-04-13 | `bdqffdq`: 4 (the four Response subclasses) |
| 2026-04-22 | `bdquc` 3, `bdqval` 19 |
| 2026-04-23 | `bdqval` 1 (`AggregatedTestResponseOutcomes`); `bdqffdq` 1 (`aggregatesResponsesFrom`, which has no date in `bdqffdq.owl`; added on 2026-04-23 in tdwg/bdq `fe55c9ff`, with `AggregatedTestResponseOutcomes`) |
| 2026-04-26 | `bdquc` 1 |
| 2026-04-27 | `bdqval` 1 |
| 2026-05-16 | `bdqffdq`: 2 (`QualityAssurance`, `QualityControl`) |
| 2026-11-09 | The decided `bdqffdq` changes (Section 9.5): new versions only of the terms whose rows change |

The release sequence later grew: 2024-10-01 (the `bdqffdq` extension term list, Section 9.6), the 40 `bdqtest` dates from 2022-03-25 (Section 10.9.3), 2026-11-12 (`bdqval` and four `bdqtest` Measures, Section 10.9.7), 2026-11-13 (documents only, Section 11.3), and 2026-11-15 (one `bdqtest` Test example, tdwg/bdq#346): 54 releases as of 2026-11-15 (Section 8.7).

The version IRIs then follow rs.tdwg.org's pattern with the BDQ dates (e.g. `https://rs.tdwg.org/bdqdim/terms/version/Completeness-2024-09-30`), which also resolves the version IRIs cited in BDQ documents (the `bdqenh` and `bdqcrit` IRIs that lacked `/version/` were corrected by the baseline export, Section 8.4). Each draft release declares the composition of the standard at that date (the vocabularies that exist, and their Lists of Terms), so standard, vocabulary, and term list versions follow the same dates. *Done 2026-11-09:* on `bdq`, the derived output of the single 2026-11-09 run was reverted with new commits and the sequence processed (`82f25f1e`, `a8afd307`), so no force-push was needed. *Done 2026-11-13:* `bdqtest` follows the same approach (Sections 10.9.2, 10.9.3).
### 8.6 Redirects for HTML

`process.py` writes the `html/redirects.csv` row from `prepend_url`, `use_namespace_in_fragment`, and `separator` (`process/process.py:632-673`; `process/process-vocabulary.md:73-77`). The BDQ List of Terms documents already use anchors of the form `bdqdim_Completeness`, so `use_namespace_in_fragment: true` and `separator: '_'` fit, with `prepend_url` set to the published List of Terms URL plus `#` (currently `https://bdq.tdwg.org/draft/docs/list/bdqdim/#`; this should be changed to the final location before release).

### 8.7 Branch workflow

`process/process-vocabulary.md` Section 2.3 separates a source branch (steps 1-10, input files only) from a disposable derived branch (steps 11-17, generated files), so that the processing can be rerun from clean inputs. Because the `bdq` branch is the deployed branch (Section 1.4), it has to be the **derived** branch; the inputs should be kept on a separate source branch (e.g. `bdq-source`). To revise, correct the inputs on the source branch, merge them into `bdq`, and rerun the processing. In practice, when the release sequence changes, the derived output on `bdq` is reverted with new commits and the whole sequence reprocessed, so no force-push is needed; a new release is processed on top of the existing output. After ratification, a pull request from the source branch into `master` is merged by the rs.tdwg.org maintainers, who rerun the processing with the ratification date.

**Status (2026-11-09 to 2026-11-15).** On `rs.tdwg.org`:

- `bdq` is the derived, deployed branch. `origin/master` (`18a520dc`) was merged into it (merge commit `b5b3d28c`), so its files are again identical to `master`'s before any BDQ content is added.
- `bdq-source` (the source branch) was created from that merge commit. It holds only the hand-edited inputs: release-input CSVs, `config.yaml` (including the document declarations), column mapping edits, and the code patches in Section 7.4.
- Only these two branches of `rs.tdwg.org` receive commits for this work. `master`, releases, and production `rs.tdwg.org` are unchanged. Commits reference tdwg/bdq#340.
- `bdq-source` (pushed 2026-11-09, at `c513a26c`) holds, besides the protocol patches (Section 7.4): the `--config` option and optional `standard_status` / `standard_category` settings (Section 8.2), the same-release rerun fix and the JSON-LD fix (Section 8.3), and the inputs for the five simple vocabularies, with the review-only conversion script (Section 8.3, *Conversion*).
- **The five simple vocabularies are deployed** (2026-11-09). `bdq-source` was merged into `bdq` (`c6633213`), the release was processed with `process.py --config bdq-revisions/bdq-revisions-2026-11-09/config.yaml`, the BDQ mapping files were copied into place, and the output was committed separately (`7990425b`, 132 files). In the shared tables only BDQ rows were added, apart from the six modification dates in `index/index-datasets.csv` (Section 8.3, *Checks*). A local Docker image of that checkout was checked, and `index/dereferencing-test.py` passed (760 requests, no errors). After the push, GBIF rebuilt https://bdq-public-review.rs.tdwg.org. It gives the same responses over `http` and `https`, and the dereferencing test passes against it. Term IRIs redirect browsers to the `/draft/` Lists of Terms, and all versions were then dated 2026-11-09.
- *2026-11-09:* the single-date output was reverted (`82f25f1e`) and the BDQ draft release sequence processed (`a8afd307`, Section 8.5); then reprocessed with the `bdqffdq` extension term list (`20da2198`) and with its axioms served (`fc4c4eb1`), Section 9.6.
- *2026-11-10:* rs.tdwg.org `master` `9aa8f5a6` (deletion of `standards/standards.ttl`, tdwg/rs.tdwg.org#620; data-only) merged into `bdq-source` (`3d89aa65`) and from there into `bdq` (`1b1ab375`), without reprocessing.
- *2026-11-12:* release `bdq-revisions-2026-11-12` (`bdq-source` `7725e271`; `bdq` `bc5e7818`), the first BDQ release edited directly in rs.tdwg.org rather than converted from this repository: new definitions of `bdqval:AllValidationTestsRunOnSingleRecord` and `bdqval:AllAmendmentTestsRunOnSingleRecord` (Section 10.9.7), with new versions of the two terms and of the `bdqval` term list, vocabulary, List of Terms, and the standard, dated 2026-11-12, and a decision linked to the two terms. Outside BDQ rows, only the dataset modification dates in `index/index-datasets.csv` changed; a rerun proposes no changes.
- *2026-11-12:* the release sequence reprocessed with the `bdqffdq` axioms dated 2024-10-01 (`e4386f50`) and with decisions linked to the extension term list (`6ba66adc`); the 2026-11-09 release reprocessed with the BDQ document records (`10172532`, Section 11).
- *2026-11-13:* `bdqtest` deployed (`bdq-source` `413f54cb`; `bdq` `3deb7e6a`), Section 10.9.2, *Status*. Because `bdqtest` adds 40 release dates before and between the existing ones, the earlier processing output on `bdq` was reverted (`b7725905`) and the whole BDQ release sequence, now 52 releases from 2022-03-25 to 2026-11-12, was reprocessed from `bdq-source` (`518bbb42`). Outside BDQ rows, only the dataset modification dates in `index/index-datasets.csv` changed.
- *2026-11-13:* release `bdq-revisions-2026-11-13` (`bdq-source` `23f7beec`), in which the ten documents other than the Lists of Terms are first issued (decided 2026-11-13; Section 11.3); they had been declared in the 2026-11-09 release. It changes no terms, and `process.py` on `master` creates no Standard version for a release that versions only Documents, while still writing that version's parts (question 17). The fix is a single commit on `bdq-source` (`88fe9863`, `process/process.py` and `process/process-vocabulary.md`), which also applies cleanly to `master`, where it leaves the output of master's own release unchanged. The release sequence, now 53 releases, was reprocessed (`bdq` `cc2d6c9f`): the ten documents have created and modified dates 2026-11-13 and a single 2026-11-13 version, and the standard has a `recommended` 2026-11-13 version with 24 parts. Term, term list, and vocabulary tables are unchanged; outside BDQ rows, only the dataset modification dates in `index/index-datasets.csv` changed. The local checks (`bdqtest` graphs, serializations, the dereferencing test of 1,440 IRIs) passed before the push. For about four hours the site kept serving `bdq` `bc5e7818`: the GBIF rebuilds of this day's pushes did not appear, although a fresh build of `cc2d6c9f` from a clean clone with the repository's own `Dockerfile` (`--no-cache --pull`) completed and served the same RDF as the local image. After an empty commit to trigger a rebuild (`8c006695`), the site serves this work: `bdqtest` and the documents' 2026-11-13 versions resolve, and nine representative IRIs (`bdqtest` terms and versions, term list and List of Terms, a guide and its version, the `bdqffdq` extension, a `bdqval` term, `dwc:recordedBy`) give the same RDF as the local image in all three serializations, over `http` and `https`; the `bdqtest` graph and `bdqffdq` extension checks pass on the live site.
- *2026-11-14:* rs.tdwg.org `master` `40f6b600` (tdwg/rs.tdwg.org#623, the fix for #622, question 17) merged into `bdq-source` (`6deb0bae`) and from there into `bdq` (`eee4352f`), without reprocessing. Its commit `d9706033` is the same change as the cherry-picked `88fe9863`, so neither merge changes a file.
- *2026-11-14:* the `bdquc` controlled values "Species-Distribution-Modeling-Trees" and "Spatial-Temporal Patterns" corrected in the inputs (`bdq-source` `f54267ad`) and the sequence reprocessed (`bdq` `8898589e` revert, `b5314c38`), Section 8.4.
- *2026-11-14:* the elements of the Tests as term lists of `bdqtest`, and current and versioned Test graphs (Section 10.9.9): `process.py` processes several Term Lists of one Vocabulary in a release (`9ca24ffb`, question 19), per-dataset HTML redirects and forward-only linked tables in `restxq.xqm` (`b9db07de`), the element inputs and graphs (`d26c9ea7`, `6ceafc8a`, `bd1a60f4`); on `bdq`, revert `833cd0bc`, merge `9206b39b`, reprocessing `92265b01`, `561c701a`.
- *2026-11-15:* review banner on the BDQ HTML pages (`bdq-source` `4f876f71`, `6712c6df`; `bdq` `c3d40f7b`, `8cc43bd8`, pushed), to be disabled on ratification (Section 12.4).
- *2026-11-15:* `process/bdq-revisions/bdq_new_release.py`, which creates a release directory from proposed Test rows (`bdq-source` `58bcdbe6`, Section 13.1), and release `bdq-revisions-2026-11-15` made with it: the first example of VALIDATION_TAXON_UNAMBIGUOUS gives the authorship "G. Perry, 1811" (tdwg/bdq#346), a non-substantive change, with new versions of the Test, its Specification and Method, the three Policies that include it, the `bdqtest` term lists, vocabulary, List of Terms, Quick Reference Guide, and standard (`bdq-source` `eb0bf264`; `bdq` `e611485f`, `37ad1f72`). Only BDQ rows changed in the shared tables, apart from the dataset dates in `index/index-datasets.csv`; a local image passed the checks. *Pushed;* the baseline export in tdwg/bdq was rerun and committed after the push, as the site build's check of the baseline (`export_rs_baseline.py --ref bdq --check`) requires (Section 13.1).
- *2026-11-16:* release `bdq-revisions-2026-11-16`: the definition of `bdqffdq:includedInPolicy` reads in the direction in which the term is used, from the Policy to the Need ("Relates a bdqffdq:Policy to a bdqffdq:DataQualityNeed that is part of that bdqffdq:Policy"), with a usage note giving subject, object, and pattern; the term keeps its name. New versions of the term, the `bdqffdq` term list and vocabulary, the `bdqffdq` List of Terms, the `bdqffdq` guide (marked modified; its sentence on Needs and Policies reworded in tdwg/bdq, `298e3067`), and the standard; the extension term list has no new version, as the term is not one of its members. The date 2026-11-16 was reused (decided 2026-11-16) after the earlier release of that date was withdrawn (Section 13, ISSUE_ANNOTATION_NOTEMPTY). `bdq-source` `b1775b40`; `bdq` `0aef199a`, `ccc6d582`. Only BDQ rows changed, apart from the dataset dates in `index/index-datasets.csv`; a local image passed the checks; pushed.
- *2026-11-17:* release `bdq-revisions-2026-11-17`, Method labels. They were "{Method}: {Test} with Specification for: {Test}" for ValidationMethods and "… with Specification Specification for: …" for the other kinds, where the word "Specification" ran into the Specification's label; from this release every kind of Method is labelled "{Method}: {Test} with Specification: Specification for: {Test}". The pinned builder `bdqtest_rdf.py` (change 5) chooses the wording by the date of the version it builds, so the graphs and element rows of earlier versions are unchanged. All 254 Tests get non-substantive new versions: their rows are unchanged and `dateLastUpdated` stays, so implementations keep citing the same versions (Section 10.9.3). Also new versions of the 254 Methods, the 16 Policies, the `bdqtest` term lists, vocabulary, and List of Terms, and the standard; no Specification, Argument, or information element changed. The release was made with `bdq_new_release.py --unchanged-test`, a new option that accepts an unchanged Test row when the change is in the elements derived from it. The rebuilt tdwg/bdq documents changed, so the release, rerun, also versions the `bdqffdq` and `bdqtest` guides (their example Method labels) and the Quick Reference Guide (the Tests' current version IRIs). `bdq-source` `bd791d3c`, `ec965bd0`, `8068d485`; `bdq` `378eb87c`, `0059a88d`, `8ec66bef`, `59dcd932`. `bdqtest_graphs.py` changed no existing version graph; the local checks passed (dereferencing test: 0 failures); pushed. The baseline was exported again in tdwg/bdq (`5db9cfa7`, `796e66b5`).
- *2026-11-20:* release `bdq-revisions-2026-11-20`, an editorial change to 105 Tests: their Example Implementations cite the November 2026 releases of the FilteredPush libraries as the BDQ reference list does (geo_ref_qc 2.2.0 "(Morris, Lowery & Wieczorek 2026)" in 34 Tests, rec_occur_qc 1.2.0 "(Morris 2026d)" in 26, event_date_qc 3.2.0 "(Morris, Lowery & Johaadien 2026)" in 23, sci_name_qc 1.3.0 "(Morris & Dou 2026)" in 22), instead of the 2025 releases. Only `exampleImplementations` changed and `dateLastUpdated` stays (decided 2026-11-20), so implementations keep citing the same versions (Section 10.9.3). Made with `bdq_new_release.py` (`--modified-document` for the Quick Reference Guide, which shows the Tests' current version IRIs). New versions of the 105 Tests, their Methods, the 12 Policies that include them, the `bdqtest`, `bdqtestmethod`, and `bdqtestpolicy` term lists, the vocabulary, the `bdqtest` List of Terms, the Quick Reference Guide, and the standard. `bdq-source` `ce288b2d`; `bdq` `3dd03032`, `e0082b30`. Only BDQ rows changed, apart from the dataset dates in `index/index-datasets.csv`; `bdqtest_graphs.py` changed no existing version graph; a local image passed the checks (dereferencing test: 0 failures); pushed. The baseline was exported again in tdwg/bdq (`fdabbd9d`), with no 2025 citations left in the Test files and documents. The Test links to the implementations' source code keep their pinned tags (decided 2026-11-20). *Rerun the same day* (decided 2026-11-20): `oa:hasTarget`, the information element of ISSUE_ANNOTATION_NOTEMPTY, was `http://www.w3.org/ns/hasTarget` in the Test graphs, because the builders replicated a kurator-ffdq bug (`URI.resolve` dropped the last segment of the `#` namespace; fixed in kurator-ffdq 4.0.1-SNAPSHOT, `e09b42d`). From this release it is `http://www.w3.org/ns/oa#hasTarget` (`bdqtest_rdf.py` change 6, `OA_NAMESPACE_FIXED`, by the version's date, so earlier versions keep the old IRI). ISSUE_ANNOTATION_NOTEMPTY gets a non-substantive version (row and `dateLastUpdated` unchanged), with new versions of its information element (definition "composed of oa:hasTarget"), the information element term list, its Method, and the Taxon-Management IssuePolicy. `bdq-source` `bd2021eb`; `bdq` `9ee9f895`, `b7ab47a3`. Only BDQ rows changed; no existing version graph changed; a local image passed the checks (dereferencing test: 0 failures); pushed. The baseline was exported again in tdwg/bdq (`4ac91485`), and `tg2/_build_review/build_bdqtest_rdf.py` here maps `oa:` to the Web Annotation namespace too. *Rerun again the same day* (decided 2026-11-20): the notes of `bdqffdq:DataResource` and `bdqffdq:appliesTo` used `oa:target`, `oa:body`, and `bdqffdq:Annotation`, which are not defined terms (in the W3C Web Annotation Vocabulary, `body` and `target` are only JSON-LD keys, for `oa:hasBody` and `oa:hasTarget`); they now use `oa:hasTarget`, `oa:hasBody`, and `oa:Annotation`, as the annotation examples in the Supplement and the Implementer's Guide do since tdwg/bdq `738281e4`. ISSUE_ANNOTATION_NOTEMPTY's IE Class is `oa:Annotation`, the class of the information it consults, instead of `oa:target`. Both editorial. The Implementer's Guide, Supplement, Tutorial, `bdqffdq` and `bdqtest` guides, the ontology document, and the Vocabulary Extension document, whose text had changed here since their last versions, are marked modified and get 2026-11-20 versions. `bdq-source` `8ef4264f`, `c24c0485`; `bdq` `ee3526b1`, `d70ecb5b`, `a68ca4ee`, `9cfd3b2c`. Only BDQ rows changed; no Test graph changed; a local image passed the checks (dereferencing test: 0 failures); pushed. The baseline was exported again in tdwg/bdq (`4480f826`): the document headers cite the new versions, and no undefined `oa:` term is left in the generated documents and `dist/`. *Repaired 2026-11-21:* the first rerun had left three stale members in the 2026-11-20 term list versions, beside their 2026-11-20 versions: the 2026-11-17 versions of ISSUE_ANNOTATION_NOTEMPTY (`fecaa8a3`) in `bdqtest/version/terms/2026-11-20`, of its Method (`0dacd2f5`) in `…/version/method/2026-11-20`, and of the Taxon-Management IssuePolicy (`966d36a1`) in `…/version/policy/2026-11-20`. These were served on the review site from 2026-11-20 to 2026-11-21. A `process.py` bug caused it (Section 8.3, *Rerunning*; fixed on `bdq-source` `1fed8f73`), found when the dry run of release 2026-11-21 stopped on the duplicate. The release was rerun with the fix (`bdq` `6ee76f0d`), which removed exactly those three rows and changed nothing else.
- *2026-11-21:* release `bdq-revisions-2026-11-21`, editorial corrections to the texts of 36 Tests (approved 2026-11-21), made with `bdq_new_release.py` from proposed rows; the changed columns are prefLabel, definition, Description, Notes, ExpectedResponse, AuthoritiesDefaults, and Examples. The corrections are of five kinds:
  - status tokens written with a space;
  - misspelt Darwin Core terms (e.g. `dwc:taxonomicRank` for `dwc:taxonRank`, `dwc:dwc:`, `dwcmaximumElevationInMeters`, `dwc:degreeOfEstablishment` in three prefLabels), `bdqval:` Parameters (`bdqval:taxonIsMarine` in the TERRESTRIALMARINE example, `bdqval:sourceAuthority` for `bdqval:countryShapes`), and Test names (VALIDATION_COORDINATESCOUNTRYCODE_CONSISTENT, AMENDMENT_EVENTDATE_FROM_YEARMONTHDAY);
  - a wrong GUID in VALIDATION_TAXON_UNAMBIGUOUS;
  - the markup of AuthoritiesDefaults (braces and the `bdqval:… default = "…"` form), which leaves every Argument's default value unchanged;
  - "Vaildation".

  `dateLastUpdated` stays, so implementations keep citing the same versions (Section 10.9.3). Deliberately unchanged: GEODETICDATUM and DCTYPE give their single source authority without "default", because Tests with only one possible source authority are not parameterized (confirmed 2026-11-21). New versions of the 36 Tests, their Methods, 26 Specifications, the 10 Policies that include them, the `bdqtest`, `bdqtestmethod`, `bdqtestspecification`, and `bdqtestpolicy` term lists, the vocabulary, and the standard. No Argument or information element changed. Document versions:
  - the `bdqtest` List of Terms and the Quick Reference Guide;
  - the Implementer's Guide, Users' Guide, Supplement, Tutorial, `bdqffdq` and `bdqtest` guides, and the Vocabulary Extension document, marked modified for the template corrections in tdwg/bdq (`58759980` to `373df8a3`).

  `bdq-source` `83a8ba23`, `1fed8f73`, `3eac6f83`; `bdq` `6ee76f0d`, `6cfac8f5`. Only BDQ rows changed, apart from the dataset dates in `index/index-datasets.csv`. `bdqtest_graphs.py` wrote the 36 new versions' graphs and changed no existing version graph. A local image passed the checks, the dereferencing test with no failures among them. Pushed on 2026-11-21. The tdwg/bdq template corrections were pushed at the same time, before the baseline was exported again, so the site build failed its check of the vocabulary copies against rs.tdwg.org. Export the baseline before pushing tdwg/bdq after an rs.tdwg.org release. The baseline was then exported again and the documents rebuilt (tdwg/bdq `861b45e1`). The rebuild also showed that the SPARQL query in the Supplement for a `Specification` version returned no rows. It matched the version 2023-09-18 of Specification `f3e03531` (VALIDATION_MINDEPTH_INRANGE) through `dcterms:hasVersion` in `dist/bdqtest.ttl`, which states only each element's latest version, and this release gave that Specification a new version. The query keeps its version IRI, now used as the `Specification`, as in the graph from dereferencing the Test's version IRI, and is tested against that graph, copied into the validator's test data (tdwg/bdq `b8f9ad62`).
  GBIF deployed the release on 2026-11-22, more than 75 minutes after the push; it was live by the time release 2026-11-22 was pushed.
- *2026-11-22:* release `bdq-revisions-2026-11-22`, editorial corrections to the texts of 33 terms of the other vocabularies (approved 2026-11-21), from a scan of their labels, definitions, usage notes, notes, and fitness requirements (aspell, prefixed names checked against the defined terms and Darwin Core, doubled words):
  - `bdqval` (13 terms): `bdqval:ParameterizedTest`, which is not a term, becomes "a Test with bdqffdq:Parameters" in the definitions of the 11 Parameters, and in `bdqval:sourceAuthority` "Where the Test has bdqffdq:Parameters, a default bdqval:sourceAuthority …" (there is no `bdqval:defaultSourceAuthority`); `bdqval:Parameter` becomes `bdqffdq:Parameter`; `bdqval:taxonIsMarine` in `assumptionOnUnknownBiome`; "evaluation" in `bdqval:Empty`;
  - `bdquc` (3): "analyses", a doubled "when", `bdqval:Empty`;
  - `bdqffdq` (16): misspellings (e.g. "Critera", "appoximates", "proccess", `ResponesStatus`, `EXTERNAL_PREREQISITES_NOT_MET`, `MeasureAsssertions`), terms that do not exist (`bdqffdq:Method` becomes `bdqffdq:DataQualityMethod`, `bdqffdq:Measurement` becomes `bdqffdq:Measure`, `NON_COMPLIANT`, "Use Case"), and Darwin Core classes written in the plural, which become the singular class names ("dwc:Taxon instances", "dwc:Occurrence instances");
  - `bdqcrit` (1): "values of bdqval:sourceAuthority";
  - the synthetic data guide's abstract: "analyses".

  Plural forms of BDQ class names in the text (e.g. "bdqffdq:InformationElements") are a documented convention and stay; the `bdquc` local names and labels stay as they are (decided 2026-11-21). New versions of the terms, the four term lists and vocabularies, the `bdqffdq` extension term list (some of its member terms changed), the four Lists of Terms, the ontology document and the synthetic data guide (marked modified), and the standard. `bdq-source` `41f8c262`; `bdq` `e70f8f03`, `c1ea03cd`. Only BDQ rows changed, apart from the dataset dates in `index/index-datasets.csv`; superseded versions changed only in status; `bdqtest_graphs.py` changed no graph; a local image passed the checks (dereferencing test: no failures); pushed on 2026-11-21 and deployed on 2026-11-22. The baseline was exported again and the documents rebuilt (tdwg/bdq `7a43150c`).
- *2026-11-23:* release `bdq-revisions-2026-11-23`, editorial corrections to 7 Tests (approved 2026-11-22), made with `bdq_new_release.py`:
  - VALIDATION_COUNTRYCODE_STANDARD, AMENDMENT_COUNTRYCODE_STANDARDIZED (ISO 3166) and VALIDATION_COUNTRYCOUNTRYCODE_CONSISTENT (Getty TGN, the de facto sole authority) have a single source authority and are not parameterized, so their AuthoritiesDefaults give it without "default", like GEODETICDATUM and DCTYPE. VALIDATION_COUNTRY_FOUND, VALIDATION_STATEPROVINCE_FOUND, and VALIDATION_COUNTRYSTATEPROVINCE_UNAMBIGUOUS keep `bdqval:sourceAuthority` as a Parameter with TGN as its default;
  - examples: VALIDATION_PHYLUM_FOUND ("GBIF.org uses Tracheophyta", not "Trachyophyta"); AMENDMENT_PATHWAY_STANDARDIZED (the AMENDED example starts from the non-standard "transport stowaway", not the standard value); AMENDMENT_COORDINATES_TRANSPOSED (the uninterpretable country code is "XX", where "AX", meant as a non-existent code, is the Åland Islands); AMENDMENT_OCCURRENCESTATUS_ASSUMEDDEFAULT (the NOT_AMENDED example has an empty `dwc:occurrenceStatus` and a `dwc:individualCount`, where a non-empty `dwc:occurrenceStatus` gives INTERNAL_PREREQUISITES_NOT_MET).

  `dateLastUpdated` stays. New versions of the 7 Tests, their Methods and Specifications, the 4 Policies that include them, the `bdqtest`, `bdqtestmethod`, `bdqtestspecification`, and `bdqtestpolicy` term lists, the vocabulary, the `bdqtest` List of Terms, and the standard; the Quick Reference Guide, the Implementer's Guide, and the Supplement are marked modified (the last two quote the PHYLUM_FOUND example, corrected there and in the validation data in tdwg/bdq `034b3c20`). `bdq-source` `8823713c`; `bdq` `17206f26`, `b857a345`. Only BDQ rows changed, apart from the dataset dates; superseded versions changed only in status; `bdqtest_graphs.py` wrote the 7 new versions' graphs and changed no existing version graph. A local image passed the checks (dereferencing test: no failures); pushed on 2026-11-22, and the baseline exported again in tdwg/bdq.
- *2026-11-24:* release `bdq-revisions-2026-11-24`, an editorial correction to MEASURE_EVENTDATE_DURATIONINSECONDS (approved 2026-11-22; tdwg/bdq#347), made with `bdq_new_release.py`. Its example with Response.status INTERNAL_PREREQUISITES_NOT_MET (`dwc:eventDate="95"`) gave `Response.result=NOT_REPORTED`, which is not a `bdqffdq` value. A Measure whose prerequisites are not met returns no value, so the example now gives no result, as the other Tests' examples do. The validation data had the same error in three rows (dataIDs 1066, 1067, 1070), and the Implementer's Guide 8.2 described `NOT_REPORTED` as a Measure's result; both were corrected in tdwg/bdq (`bb2ccfb5`), which also added validation data for the single-record Measures that count Test outcomes (#135, #31, #134, #65; Section 10.9.7), run with FilteredPush/bdqtestrunner#1. `dateLastUpdated` stays (2024-09-16). New versions of the Test, its Method and Specification, the Policy that includes it, the `bdqtest`, `bdqtestmethod`, `bdqtestspecification`, and `bdqtestpolicy` term lists, the vocabulary, the `bdqtest` List of Terms, and the standard; the Quick Reference Guide and the Implementer's Guide are marked modified. `bdq-source` `e8558f5a`; `bdq` `f39a0257`, `148be72f`. Only BDQ rows changed, apart from the dataset dates; `bdqtest_graphs.py` wrote the new version's graphs and changed no existing version graph. A local image passed the checks (dereferencing test: no failures, results identical to release 2026-11-23's); pushed on 2026-11-22, and the baseline exported again in tdwg/bdq.
- *2026-11-25:* release `bdq-revisions-2026-11-25`, a substantive change to MULTIRECORD_MEASURE_QA_TYPESTATUS_STANDARD (decided 2026-11-23; tdwg/bdq#295), made with `bdq_new_release.py`. Most records have no type status, so an empty `dwc:typeStatus` (VALIDATION_TYPESTATUS_STANDARD with Response.status INTERNAL_PREREQUISITES_NOT_MET) now counts towards COMPLETE, as in MULTIRECORD_MEASURE_QA_SEX_STANDARD and the other QA Measures for terms most records leave empty. The Description and Expected Response changed, and `dateLastUpdated` is 2026-11-25. New versions of the Test, its Method and Specification, the Policy that includes it, the `bdqtest`, `bdqtestmethod`, `bdqtestspecification`, and `bdqtestpolicy` term lists, the vocabulary, the `bdqtest` List of Terms, and the standard; the Quick Reference Guide is marked modified. `bdq-source` `005b6172`; `bdq` `1888fe64`, `30ccbecb`. Only BDQ rows changed, apart from the dataset dates; `bdqtest_graphs.py` wrote the new version's graphs and changed no existing version graph. A local image passed the checks (dereferencing test results identical to release 2026-11-24's); pushed on 2026-11-23, and the baseline exported again in tdwg/bdq (`cc443715`).
- *2026-12-12:* release `bdq-revisions-2026-12-12`, a substantive change to ISSUE_ANNOTATION_NOTEMPTY (proposed and decided on tdwg/bdq#29), made with `bdq_new_release.py`. The default of `bdqval:annotationSystem` becomes AnnoSys (BGBM), an annotation system that can be queried, instead of "W3C Web Annotation", a data model, with which every implementation could only return EXTERNAL_PREREQUISITES_NOT_MET; the Expected Response gives INTERNAL_PREREQUISITES_NOT_MET for an empty `oa:hasTarget`; the Notes say what the framework binds to `oa:hasTarget` and how AnnoSys identifies records; new Examples; `dateLastUpdated` is 2026-12-12. `bdqval:annotationSystem` has a definition to match, and the notes of both annotation Parameters name the Test correctly. Also an editorial correction found while preparing it: release 2026-11-25 had not updated the `definition` of MULTIRECORD_MEASURE_QA_TYPESTATUS_STANDARD (which repeats its Description and Expected Response); it now does, with `dateLastUpdated` unchanged. `bdq_new_release.py` does not recompose `definition` from the changed columns, so a proposal that changes the Description or Expected Response must give `definition` too. New versions of the two Tests, the Argument for the default, the Specification, the two Methods, three Policies, the two `bdqval` terms, the term lists, vocabularies, Lists of Terms, and the standard; the Quick Reference Guide and the Implementer's Guide are marked modified. `bdq-source` `bfa7c15f`; `bdq` `7b13416e`, `df1e1195`. Only BDQ rows changed, apart from the dataset dates; no existing version graph changed. A local image passed the checks (dereferencing test: no failures); pushed on 2026-12-12, and the baseline exported again in tdwg/bdq (`a4981875`). The validation data follow (`271dbdaf`: the columns `oa:hasTarget`, `bdqval:annotationSystem`, `bdqval:annotationAlertIf`, and dataIDs 69–74, 76, 77), as does FilteredPush rec_occur_qc (`90f1712`), with which all eight rows pass.
- `master` is under active development, including the processing code (`process/`, `html/*.xqm`), not only standards data. Its new commits are reviewed regularly and merged by agreement: first into `bdq-source`, then into `bdq`. If `bdq` already holds processing output and `master` changes the shared tables that `process.py` writes, `bdq` is rebuilt from `bdq-source` and the processing is rerun, rather than resolving CSV conflicts by hand. Changes to the processing procedure on `master` are reflected in this plan.

---

## 9. Options for `bdqffdq`

### 9.1 Option A: ABCD-style redirect to a file published from this repository

The ontology file stays in `tdwg/bdq`, is published on `bdq.tdwg.org` (GitHub Pages), and rs.tdwg.org only redirects, following `html/restxq.xqm:772-814`: a route `/bdqffdq/terms/{path}` returns a 303 to `https://bdq.tdwg.org/…/bdqffdq.ttl`, `.rdf`, or `.jsonld` according to the Accept header, and to `https://bdq.tdwg.org/…/list/bdqffdq/#bdqffdq_{path}` for HTML.

This mechanism works with `bdq.tdwg.org`:

- Literal path segments take priority over the generic `/{vocab}/{ns}/{local-id}` route in RESTXQ, as the ABCD route already relies on.
- GitHub Pages serves `.ttl` as `text/turtle` with `access-control-allow-origin: *` (checked for `https://bdq.tdwg.org/draft/vocabulary/bdqffdq.ttl`).
- A 303 from each term IRI of a slash namespace to the whole ontology document is a standard linked data pattern.

Caveats:

1. `bdqffdq.owl` is Turtle, but GitHub Pages serves `.owl` as `application/rdf+xml`. A redirect for RDF/XML must point to a real RDF/XML serialization (e.g. `bdqffdq.rdf` generated with rdflib in the build); likewise JSON-LD.
2. The ontology IRI `https://rs.tdwg.org/bdqffdq/terms` (no trailing slash) is matched by the term list route (`/{namespace}/{local-id}`, `html/restxq.xqm:289-310`), not by `/bdqffdq/terms/{path}`; it needs its own route. The version IRI `…/bdqffdq/terms/1.0` would be caught by `{path}` and redirected to the current ontology rather than to version 1.0.
3. Redirect targets are hard-coded in `restxq.xqm`, so changing them needs an rs.tdwg.org release. `/draft/` is not a stable location. The ABCD precedent illustrates the risk: `https://abcd.tdwg.org/ontology/abcd_concepts.ttl`, a current ABCD redirect target, returns 404.
4. Individual `bdqffdq` terms get no rs.tdwg.org records: no term versions, no presence in the term list or vocabulary hierarchy, no `dump`.
5. **The source of truth stays in `tdwg/bdq`, which does not meet the target in Section 6.**

Effort: small (one route in `restxq.xqm`, serializations in the BDQ build).

### 9.2 Option B: the whole ontology file stored in rs.tdwg.org

The Turtle file lives in the rs.tdwg.org repository (e.g. `bdqffdq/bdqffdq.ttl`) and is edited there (with Protégé or carefully by hand). Either:

- **B1:** `restxq.xqm` returns the file directly with the right media type (`file:read-text` on `/usr/src/rs.tdwg.org/bdqffdq/…`), with pre-generated `.rdf` and `.jsonld` files alongside. This is a new pattern for rs.tdwg.org, needing review by its maintainers; or
- **B2:** the BDQ build copies the file from rs.tdwg.org to `bdq.tdwg.org`, and rs.tdwg.org redirects as in Option A.

Assessment: meets the target that the source is in rs.tdwg.org, but not as CSV. Caveats 2 and 4 of Option A still apply; caveat 3 applies to B2. Term-level versioning is whatever the ontology file records (currently only `owl:versionIRI` and per-term `dcterms:issued`), outside the TDWG version model. Effort: small to moderate.

### 9.3 Option C (decided): hybrid, term list CSV plus axioms file

*Decided 2026-11-09.* The design as carried out is in Sections 9.5 and 9.6; items 2–5 below describe it, and the first design of those items is in [Superseded analysis](#superseded-analysis), item S4.

Term metadata is maintained as an ordinary rs.tdwg.org term list processed by `process.py`; the few triples that cannot be rows are kept in a small Turtle file in rs.tdwg.org; the complete ontology is generated by merging the two.

Why it is feasible: except for 78 blank-node triples, every triple in the draft `bdqffdq.owl` was an IRI- or literal-valued property of a named term, with bounded multiplicity (at most 3 `rdfs:subClassOf`, 4 `rdfs:subPropertyOf`, 2 `rdf:type`, 2 `owl:differentFrom` per term; Section 3.2), which fixed repeated columns handle (Section 2.2).

What is needed:

1. **Term list.** A term list `https://rs.tdwg.org/bdqffdq/terms/` in vocabulary `https://rs.tdwg.org/bdqffdq/`, database `bdqffdq`, created by `process.py` with a custom column mapping. Input columns and mappings:

   | Column | Predicate | Mapping type |
   |---|---|---|
   | `term_localName` | (subject) | |
   | `label` | `rdfs:label` | language `en` |
   | `prefLabel` | `skos:prefLabel` | language `en` |
   | `definition` | `rdfs:comment`, `skos:definition` | language `en` |
   | `notes` | `skos:note` | language `en` |
   | `usage` | `skos:scopeNote` | language `en` |
   | `type`, `type1` | `rdf:type` | iri |
   | `subClassOf`, `subClassOf1`, `subClassOf2` | `rdfs:subClassOf` | iri |
   | `subPropertyOf`, `subPropertyOf1`, `subPropertyOf2`, `subPropertyOf3` | `rdfs:subPropertyOf` | iri |
   | `range` | `rdfs:range` | iri (only where the range is a named class or datatype; restriction ranges go in the axioms file) |
   | `controlled_value_string` | `rdf:value`, as in the template and SDS 4.5.4, and also `skos:notation` (decided 2026-11-09, Section 9.5); the generated OWL serializations use only `skos:notation` | plain |
   | `differentFrom`, `differentFrom1` | `owl:differentFrom` | iri |

   The per-term `dcterms:issued` in the ontology is replaced by the `dcterms:created`/`dcterms:modified` and term versions that `process.py` generates. `namespace.csv` needs `owl`, `skos`, and `bdqffdq` entries. The generated ontology must declare the annotation properties it uses (`skos:prefLabel`, `skos:definition`, `skos:note`, `skos:scopeNote`, `skos:notation`, `dcterms:created`, `dcterms:modified`, and any others in the mapping), or it will not be OWL 2 DL.

2. **Axioms file.** This is what the SDS (Section 4.4.2.2) calls a *vocabulary extension term list*: axioms asserted in a document separate from the basic term list, itself typed `owl:Ontology`, while the basic term list SHOULD NOT be declared an `owl:Ontology`. *As implemented (Section 9.6):* the extension term list `https://rs.tdwg.org/bdqffdq/extension/`, whose axioms file (`bdqffdq/bdqffdq-axioms.ttl`, from the release inputs) holds the 16 `owl:allValuesFrom` restrictions (form 2), the 2 `owl:AllDisjointClasses`, and the 2 `owl:AllDifferent` axioms (115 triples). It is edited by hand when those structures change, which is rare.

3. **Merge step.** *As implemented (Section 9.5):* rs.tdwg.org's `process/build_ontology.py` (documented in `process/process-ontology.md`) builds `bdqffdq.ttl`, `.rdf`, and `.jsonld` from `bdqffdq/bdqffdq.csv` plus the axioms, using the same column mappings, and the BDQ build runs it at a pinned rs.tdwg.org commit (`export_rs_baseline.py`).

4. **Serving.**
   - Term IRIs (`https://rs.tdwg.org/bdqffdq/terms/{term}`) dereference through the generic handler from the term list: labels, definitions, types, subclass and subproperty links, named ranges, versions. The restrictions are absent from term-level responses.
   - The extension term list IRI returns its record with its axioms appended (Section 9.6).
   - The whole ontology is not served by rs.tdwg.org: it is a BDQ build artifact in `tg2/_review/dist/` on `bdq.tdwg.org` (Section 6.4).
   - The ontology IRI is the vocabulary IRI `https://rs.tdwg.org/bdqffdq/` (Section 9.5), which rs.tdwg.org serves as a vocabulary record.

5. **Ontology version IRI.** *As implemented:* `owl:versionIRI` is the vocabulary version IRI that `process.py` generates (`https://rs.tdwg.org/version/bdqffdq/YYYY-MM-DD`), so the ontology version and the TDWG version hierarchy coincide (Section 9.5).

6. **Editing workflow.** Term additions and changes go through the normal modification CSV and `process.py`; axiom changes are edits to the axioms file on the same source branch; the merge step is rerun. Editing in Protégé is no longer the primary workflow (Protégé can still be used to check the merged file).

Assessment: meets the target (source in rs.tdwg.org, term metadata in CSV), gives `bdqffdq` terms the same TDWG version history and dereferencing as other vocabularies, and keeps the graph-native parts in RDF. Costs: a custom mapping file, a merge script, the risk of the two sources drifting (mitigated by the isomorphism check and a check that every IRI in the axioms file is a term in the CSV), and term-level responses that omit restriction ranges. Effort: moderate.

### 9.4 Option C without an axioms file: a blank-node-free ontology

If the BDQ maintainers make the two changes in Section 3.3 item 2 (named-class ranges instead of the 15 restrictions, pairwise `owl:disjointWith` instead of the 2 `owl:AllDisjointClasses` axioms), the whole ontology fits the term list of Option C:

- the `range` column holds every property's range;
- a `disjointWith` column set holds the disjointness statements (at most 3 per class for the current axioms, so `disjointWith`, `disjointWith1`, `disjointWith2`);
- the ontology header (`owl:Ontology`, label, notes, license, `owl:versionIRI`) is the only content left outside the term list. It can be a few lines in the generating script's configuration, or be generated from the term list and vocabulary records in rs.tdwg.org.

Term-level responses from rs.tdwg.org then carry every statement about each term, and the whole ontology is simply the union of the term records plus the header, so there is nothing to drift. The merge step reduces to serializing the term list in three formats, and the ontology stays in OWL 2 DL.

Future ontology changes that need class expressions (for example, unions or cardinality restrictions) would bring back the need for an axioms file, so the option C machinery should be kept available.

Assessment: the simplest way to make rs.tdwg.org CSV the complete source of truth for `bdqffdq`. It depends on a modeling decision by the BDQ maintainers about the 15 ranges, which should be made before the public review, since it changes the ontology's meaning. Effort: small, beyond Option C's term list. *Not taken for the review:* the restrictions were kept, in form 2, as blank nodes in the extension term list (Section 9.5); this option remains a possible later route.

### 9.5 Decision: Option C, with the ontology generated in rs.tdwg.org

*Decided 2026-11-09:* Option C. Term metadata is a term list CSV, and a parallel axioms file holds what cannot be rows. Both are kept and processed in rs.tdwg.org in the same way, and a replicable, valid OWL ontology is generated from them in several serializations by a generator in rs.tdwg.org. The whole-ontology files are artifacts of the BDQ build in `tg2/_review/dist/` (Section 6.4), separate from the per-term responses that rs.tdwg.org serializes on demand. This follows the layered approach of SDS Section 4.4.2.2, *Vocabulary extension term lists*: axioms are asserted in a document separate from the basic term list, the basic term list is not itself declared an `owl:Ontology`, and an enhanced vocabulary combines the two (SDS's example is Audubon Core with an axioms term list of `owl:Restriction`s). The axioms file is such an extension term list, and the generated ontology is the combination. Section 9.4 remains possible later: if the BDQ maintainers remove the blank nodes (Section 15, question 6), the axioms file shrinks to the ontology header, and nothing else changes.

Design:

1. **Inputs, on `bdq-source`.** In the BDQ release directory, beside the other vocabularies' inputs: `bdqffdq.csv` (the release-input CSV, with the columns of Section 9.3 item 1), the column mapping files and `namespace.csv` in `mappings/bdqffdq/` and `mappings/bdqffdq-versions/`, and `bdqffdq-axioms.ttl`. The axioms file holds the extension term list's header and the axioms that need blank nodes: since 2026-11-09 the 16 form 2 restrictions, the 2 `owl:AllDisjointClasses`, and the 2 `owl:AllDifferent` axioms.
2. **Processing.** `bdqffdq` is added to the BDQ release `config.yaml` and processed by `process.py` with the other vocabularies, as a rerun of the same release (Section 8.2). Like the mapping files, the axioms file is then copied into the dataset directory (`bdqffdq/bdqffdq-axioms.ttl`), so that `bdq` holds the current axioms next to the current terms (`bdqffdq/bdqffdq.csv`), and each release directory keeps the inputs of that release. The axioms file is not loaded into BaseX: term-level responses carry everything in the term list, but not the restriction ranges or disjointness axioms. *Superseded 2026-11-09 by Section 9.6:* `process.py` now handles the axioms file itself, as the extension term list, and rs.tdwg.org serves the axioms with that list's RDF.
3. **Generator, in rs.tdwg.org.** *Decided 2026-11-09: a general tool, not specific to BDQ, documented with how to describe an ontology in rs.tdwg.org* (a term list with its column mappings, plus an axioms file for what cannot be rows), so that other standards can use it. *Implemented as `process/build_ontology.py` (`8ffe39b5`).* A script reads a dataset directory (the current-term CSV, its column mappings, `namespace.csv`, and the axioms file) and the vocabulary version from `vocabularies-versions/`, and writes the ontology as Turtle, RDF/XML, and JSON-LD. It applies the column mappings with the serializer's rules (`iri`, `language`, `datatype`, `plain`), so the ontology and the per-term responses state the same thing. It sets `owl:versionIRI` to the vocabulary version IRI (decided 2026-11-09, below) and declares every annotation property it uses. Output is deterministic, so the same inputs always give the same files. The files are written outside the repository by default and are not committed to rs.tdwg.org; the BDQ build runs the generator against a checkout of rs.tdwg.org and writes them to `dist/`.
4. **Validity.** The generator fails if: the axioms file refers to a `bdqffdq` IRI that is not a term in the CSV; a term has no `rdf:type`; or the result is not OWL 2 DL (checked with the OWL API profile checker, e.g. `robot validate-profile --profile DL`). On the first build, the result is compared with `bdqffdq.owl` for graph isomorphism, apart from the intended differences (`dcterms:issued` replaced by `dcterms:created`/`modified`, the version IRI, and the annotation fixes below).
5. **Layer-appropriate serializations.** *Decided 2026-11-09.* rs.tdwg.org keeps the TDWG conventions, and the generator makes the OWL serializations OWL 2 DL without forcing any ontology produced with it into OWL 2 Full:
   - the term list keeps `rdf:value` for controlled value strings (SDS 4.5.4), so term-level responses from rs.tdwg.org follow TDWG convention and match BDQ's other vocabularies;
   - in the OWL serializations, the generator replaces `rdf:value` with `skos:notation`, declared as an annotation property, rather than dropping it, so the value string is kept. This is a general, documented rule of the tool (a table of reserved-vocabulary annotation properties and their substitutes, with `rdf:value` → `skos:notation` as the default), and the generated ontology states it in a note;
   - the generator declares the other annotation properties it uses (e.g. `skos:scopeNote`).
   The layers then differ in one known, documented way. SKOS uses `skos:notation` for codes that identify a concept within a scheme, usually with a datatype; a plain literal is allowed. Whether rs.tdwg.org should also emit `skos:notation` beside `rdf:value` at term level: *decided 2026-11-09, yes* (below).
6. **Data preparation.** The first inputs are converted from `tg2/_review/vocabulary/bdqffdq.owl`, as the simple vocabularies' inputs were (Section 8.3), with `rdf:value` kept as `controlled_value_string`.

*Decisions of 2026-11-09 (continued):*

- **IRIs, following SDS Section 4.4.2.2.** The ontology IRI is the vocabulary IRI `https://rs.tdwg.org/bdqffdq/` (the "enhanced vocabulary", typed both `tdwgutility:Vocabulary` and `owl:Ontology`), replacing `https://rs.tdwg.org/bdqffdq/terms`; `owl:versionIRI` is the vocabulary version IRI. The basic term list `https://rs.tdwg.org/bdqffdq/terms/` is not declared an `owl:Ontology`. The axioms file is the extension term list `https://rs.tdwg.org/bdqffdq/extension/` (typed `owl:Ontology`), matching BDQ's existing Vocabulary Extension document. `process.py` had no notion of a term list holding only axioms; *done:* recording the extension term list is a change to `process.py` (`process/extension_lists.py`, Section 9.6).
- **`skos:notation` at term level too.** The `bdqffdq` term list maps `controlled_value_string` to both `rdf:value` (SDS 4.5.4) and `skos:notation`, so the term-level responses and the OWL serializations share `skos:notation`; the generator leaves `rdf:value` out of the OWL serializations.
- **Restriction ranges: form 2** (see *The 15 restriction ranges* below).
- **Cardinality and subject expectations** stay as normative prose in the Concepts and Use guide, checked with SHACL, not as OWL axioms: OWL axioms are absolute, so they cannot express SHOULD, and under the open world assumption they do not flag missing or extra values.
- **ROBOT** (BSD-3-Clause, OBO Foundry, built on the OWL API) is an optional dependency of the generator, used for the OWL 2 DL profile check, the Turtle and RDF/XML serializations, and a reasoner check. Without it the generator still builds the files (rdflib) and reports that they were not validated. ROBOT is distributed as a jar and as Docker images (`obolibrary/robot`, `obolibrary/odkfull`); it is not packaged for Debian or Homebrew.

**The 15 restriction ranges.** All have the form `P rdfs:range [ owl:onProperty P ; owl:someValuesFrom C ]`, which says that every value of P itself has some P whose value is a C. Checked against `bdqtest` and the five simple vocabularies, 8 of the properties are used 864 times; in every use the value is typed C, and no value has P itself, so the axioms entail false statements (for `:v1 bdqffdq:hasCriterion bdqcrit:Found`, that `bdqcrit:Found` has a `hasCriterion` of its own, and so on without end) while not entailing that `bdqcrit:Found` is a `Criterion`. The Concepts and Use guide (Section 3.1) states the intent: "An axiom places an `owl:restriction` on the object of the `bdqffdq:forValidation` object property as a `bdqffdq:Validation`", and gives the expected subjects separately (e.g. "`bdqffdq:hasCriterion` … SHOULD have an individual with a type that is a `bdqffdq:Validation` or a `bdqffdq:Issue` as its subject"). The alternatives compared were: (1) a global range `P rdfs:range C`; (2) a range as a restriction on the subject class, `S rdfs:subClassOf [ owl:onProperty P ; owl:allValuesFrom C ]`; (3) existence, `S rdfs:subClassOf [ owl:onProperty P ; owl:someValuesFrom C ]`, which reads a SHOULD as a MUST; (4) qualified cardinality, under which two values of a property that should have one are inferred to be the same individual rather than reported.

*Decided 2026-11-09: form 2*, the restriction that the guide describes. The axioms, with the subject classes from the guide:

| Subject class S | Property P | All values from C |
|---|---|---|
| `AmendmentMethod` | `forAmendment` | `Amendment` |
| `IssueMethod` | `forIssue` | `Issue` |
| `MeasurementMethod` | `forMeasure` | `Measure` |
| `ValidationMethod` | `forValidation` | `Validation` |
| `Validation` | `hasCriterion` | `Criterion` |
| `Issue` | `hasCriterion` | `Criterion` |
| `DataQualityNeed` | `hasDataQualityDimension` | `DataQualityDimension` |
| `Amendment` | `hasEnhancement` | `Enhancement` |
| `DataQualityMethod` | `hasSpecification` | `Specification` |
| `Policy` | `hasUseCase` | `UseCase` |
| `Implementation` | `implementedBy` | `Mechanism` |
| `Implementation` | `usesSpecification` | `Specification` |
| `Amendment` | `improvedBy` | `ImprovementTarget` |
| `ImprovementTarget` | `targetedIssue` | `Issue` |
| `ImprovementTarget` | `targetedMeasure` | `Measure` |
| `ImprovementTarget` | `targetedValidation` | `Validation` |

Notes: `hasCriterion` has two subject classes, so there are 16 axioms. For `improvedBy`, the current axiom has the wrong class as well as the wrong form: its filler is `Amendment`, but the property's note says it "Originally had Domain: Amendment and Range: ImprovementTarget", and the guide's example query uses `?amendment bdqffdq:improvedBy ?it`. For the four `ImprovementTarget` properties, the subject class comes from their definitions, since the guide gives no subject statement. The guide's subject statement for `forMeasure` names `bdqffdq:MeasureMethod`, which does not exist; the class is `bdqffdq:MeasurementMethod` (a follow-up for the guide, Section 13). With these axioms (and `skos:notation` in place of `rdf:value`, `skos:scopeNote` declared), ROBOT 1.9.11 reports the ontology in OWL 2 DL, and HermiT finds it consistent merged with `bdqtest.ttl` and the five simple vocabularies. The axioms keep blank nodes, so they stay in the extension term list.

**`owl:differentFrom` and `owl:AllDisjointClasses`.** The ontology has 8 `owl:differentFrom` statements, all between opposite response codes (e.g. `COMPLIANT`/`NOT_COMPLIANT`, `AMENDED`/`NOT_AMENDED`). They say only that the two IRIs name different individuals (OWL has no unique names assumption), and cover few of the pairs: 3 of the 15 among the 6 `ResponseStatus` values, 5 of the 21 among the 7 `ResponseResult` values. With no functional properties or cardinality restrictions in the ontology, they have no effect on their own, and they do not say that a Response cannot have two results. The 2 `owl:AllDisjointClasses` axioms (the four Test types; `AbstractInformationElement`, `ActedUpon`, `Consulted`) are real constraints, and the current data satisfies them: each of the 253 Tests and 147 information element nodes in `bdqtest` has one of the types.

*Decided 2026-11-09:*

- The `ResponseStatus` and `ResponseResult` values are distinct codes: each set gets an `owl:AllDifferent` axiom (`[ a owl:AllDifferent ; owl:distinctMembers ( … ) ]`) in the extension term list. The 8 pairwise statements are then redundant and are dropped from the term list. `ResourceType` (`SingleRecord`, `MultiRecord`) gets no `owl:AllDifferent`: "record" is a fuzzy enough concept.
- "One status and one result per Response" belongs in SHACL, not OWL. `tg2/core/bdqffdq_SHACL_constraints.ttl` already had exactly one `hasResponseStatus` and `sh:in` lists of the allowed status and result codes for each Response subclass, but nothing limiting `hasResponseResult` to one value. Added (Warning, as for status): at most one `hasResponseResult`, at most one `hasResponseResultValue` (a literal), and not both (guide Section 2.4.1) (`8f47bf06`). A related fix (`21c76e1c`): the 14 SPARQL-based constraints had `sh:severity` inside the `sh:sparql` node, where it is ignored, so their SHOULD rules were reported as Violations; the severity is now on each shape. `bdqtest` still conforms, and the SPARQL queries embedded in the documentation templates still pass (`validate_sparql_in_templates.py --strict`: 21 executed, 6 skipped).
- The parallel families (`*Method`, `*Policy`, `*Response`) and the `*Concept` groupings are not made disjoint: they serve for grouping rather than reasoning.

*Rendering fix.* The Vocabulary Extension document showed each restriction range as `[ owl:someValuesFrom bdqffdq:hasCriterion ]` (the restricted property in place of the class), because the query in `draft_build_bdqffdq.py` did not select the filler. Fixed in this repository (`510510f6`); the document now shows `[ owl:onProperty bdqffdq:hasCriterion ; owl:someValuesFrom bdqffdq:Criterion ]`. *Done 2026-11-09* (`0f1f74ea`): with the form 2 axioms in place, the document shows the subclass restrictions.

**Status (2026-11-09): `bdqffdq` deployed, ontology generated.**

- *Inputs on `bdq-source`.* `e229ed37`: a faithful conversion of `bdqffdq.owl` by the review-only `process/bdq-revisions/bdqffdq_to_rs.py` (109 terms in `bdqffdq.csv`, 81 axiom triples in `bdqffdq-axioms.ttl`; the converter checks that the two reproduce `bdqffdq.owl` apart from documented differences), the `config.yaml` entry (vocabulary `https://rs.tdwg.org/bdqffdq/`, `vocab_type: 1`, List of Terms document `https://rs.tdwg.org/bdqffdq/doc/list/`, `prepend_url` `https://bdq.tdwg.org/draft/docs/list/bdqffdq/#` with no namespace in the fragment, matching the List of Terms anchors), and `new_term_list: false` for the five term lists created by the first run. `ada883fd`: the decided changes (form 2, `owl:AllDifferent`, the extension term list header, `differentFrom` dropped). The vocabulary record carries the ontology's label and note.
- *Deployed.* `bdq-source` merged into `bdq` (`92d21a4d`) and processed (`425e18c0`): only `bdqffdq` rows added (399 lines), the five existing vocabularies unchanged. Checked in a local Docker image (dereferencing test: 772 requests, no errors) and on `bdq-public-review.rs.tdwg.org` over `http` and `https` (responses identical to the image). Two full dereferencing runs against the live site stopped on connection timeouts after about 120 and 200 requests, with no error responses before that; the live server appears to throttle a sustained run.
- *Generator.* `process/build_ontology.py` with `process/process-ontology.md` (referenced from `process-vocabulary.md` Section 3.12) on `bdq-source` (`8ffe39b5`); `rdflib` added to `requirements.txt`. For `bdqffdq`: 1348 triples, OWL 2 DL and consistent (ROBOT 1.9.11, HermiT); output deterministic. Problems found and fixed while testing: rdflib's `pretty-xml` writer drops statements on list nodes (plain `xml` is used); OWL API writes `xsd:string` literals as plain literals (equal in RDF 1.1); some rdflib writers depend on the string hash seed (fixed).
- *In this repository.* `3350a4ea`: the generated `tg2/_review/dist/bdqffdq.{ttl,rdf,jsonld}`; `tg2/_review/vocabulary/bdqffdq.owl` is now a copy of `dist/bdqffdq.ttl` (kept because the build, templates, and site refer to that path; the README marks it as generated); SHACL imports `https://rs.tdwg.org/bdqffdq/`. `0f1f74ea`: the Vocabulary Extension shows the restrictions on classes (Section 4.2), `owl:AllDifferent` (4.3.6), and `owl:differentFrom` (4.3.7, none); the key's examples come from the axioms; the guide links each property to its restrictions; superclass lists show only named classes; the guide's named-range links were missing `#`. `feb38123`: the guide's 11 sentences about restricted properties describe the restrictions; `MeasureMethod` corrected to `MeasurementMethod`; documents regenerated (audits, strict SPARQL checks, and SHACL validation pass). Also `4aff59f0`: raw strings for two regular expressions in `function_lib.py` (Python 3.12+ warnings; same values).
- *Comparison with the previous `bdqffdq.owl`.* Labels, preferred labels, definitions, comments, notes, and scope notes of all 109 terms are identical; types, superclasses, superproperties, named ranges, and the two `owl:AllDisjointClasses` axioms are unchanged. The differences are the intended ones (header, form 2, `owl:AllDifferent`, `skos:notation`, declarations, rs.tdwg.org term metadata), plus the definitions of `bdqffdq:COMPLETE` and `bdqffdq:amendmentProperty`, which lacked the `@en` tag that every other definition had and now have it.

*Term dates.* The previous `bdqffdq.owl` gave each current term a `dcterms:issued` (2024-09-30 for 100 terms; 2026-04-13, 2026-05-16, 2026-03-23, 2024-04-13 for the others; six of them untyped). SDS Section 4.3 puts `dcterms:issued` on versions ("the date on which a version was published"), and `dcterms:created` and `dcterms:modified` on the current resource (the dates the first and the most recent versions were issued); rs.tdwg.org does exactly that. In the SDS these are dates of versions issued by TDWG, and BDQ's dates mark draft revisions that TDWG never issued, so for the first release `created` = `modified` = the release date is consistent with the SDS. *Decided 2026-11-09:* on the review site the draft dates become term versions, processed as a sequence of draft releases (Section 8.5). They are placeholders for the draft (that happen to reflect the terms' history), which become real term versions with the release date on ratification; they live on the term versions, not in the ontology.

*Entailment properties in the basic term list.* SDS Section 4.5: "Properties that extend the meaning of terms by introducing machine-computable entailments SHOULD NOT be included with the basic properties … Rather they SHOULD be included in a vocabulary extension list." `rdfs:subClassOf`, `rdfs:subPropertyOf`, and `rdfs:range` are such properties, and are currently columns of the basic `bdqffdq` term list. Following the SDS strictly would split the inputs into a basic term list (labels, definitions, types, notes) and an extension list made of a CSV for the row-shaped axioms and the Turtle file for the blank-node axioms. *Decided 2026-11-09:* recorded as a point for discussion; for now the boundary stays where it is (named superclasses, superproperties, and ranges in the term list; blank-node axioms in the extension term list) (Section 15, question 14).

*Resolved:* the generator is `process/build_ontology.py`, documented in `process/process-ontology.md` and referenced from `process/process-vocabulary.md`; `process.py` records the extension term list (Section 9.6). In the BDQ build, `export_rs_baseline.py` runs the generator at the exported commit and writes `dist/bdqffdq.*` (Section 13.1).

### 9.6 The extension term list in rs.tdwg.org

*Implemented 2026-11-09 on `bdq-source` and deployed on bdq-public-review.rs.tdwg.org; needs the agreement of the rs.tdwg.org maintainers (Section 15, question 15).*

**What the SDS asks.** A vocabulary extension term list is a term list in its own right (SDS 2.2.3, 3.3.3): "A vocabulary extension MUST be identified by a different IRI from the basic term list"; it is typed `owl:Ontology` (4.1); it may list terms defined elsewhere, asserting "additional properties for those terms… for example: subclass relationships, ranges, or cardinality restrictions" (2.2.3); it is versioned like other term lists (2.3); its human-readable representation is a separate document (3.3.3); its distributions are linked with `dcterms:hasFormat` (2.2.4, 4.4.3); and it is part of the vocabulary that combines it with the basic term list (4.4.2.3). Before this step, rs.tdwg.org had no extension term list and no way to represent one: the `bdqffdq` axioms file sat next to the current terms with no record, versions, or dereferencing.

**Two parts.**

1. *A term list record with versions and distributions* (`bdq-source` `05e5cd69`, `d7cc3f8e`). A vocabulary declares its extension term lists under `extension_lists` in `config.yaml` (IRI, label, description, dataset, axioms file name, distribution base URL, optional browser redirect). In each release in which the list is new, its axioms change (the release directory contains the axioms file, and its axioms differ from the current ones), or one of its member terms has a new version since the list's latest version, `process.py` (new module `process/extension_lists.py`, `bdq-source` `7ad0c5bf` for the member-term rule):
   - writes the current axioms, with `owl:versionIRI`, as Turtle, RDF/XML, and JSON-LD (`<dataset>/<dataset>-axioms.*`), and an immutable copy for the version (`<dataset>/axioms-versions/`), deterministically;
   - records the term list (`term-lists/term-lists.csv`) and its members, the vocabulary's terms that the axioms are about (as for a list of borrowed terms); its dated version, with the term versions applicable on that date as members and a replacement link to the previous version; and the join that gives `dcterms:hasVersion`;
   - records its distributions in two new linked tables, `term-lists/term-lists-formats.csv` and `term-lists-versions/term-lists-versions-formats.csv`;
   - adds it to the vocabulary and creates the vocabulary and standard versions through the existing `update_vocabulary_metadata` and `update_standard_metadata`;
   - records the browser redirect in `term-lists/term-lists-redirects.csv`, which `html/restxq.xqm` uses to redirect HTML requests for the list and its versions to the human-readable document.

   A release that changes neither the axioms nor a member term creates no version; a same-release rerun rewrites the version of that date. Documented in `process/process-ontology.md`, Section 4.

   *Versioning (decided 2026-11-12):* the list is versioned on changes to its axioms or to its member terms, so a version takes the date of the most recent change of either, and always lists the current versions of the terms it is about. (First implemented on changes to the axioms only.) In synthetic tests, a change to `bdqffdq:Validation` alone created an extension list version with unchanged axioms, and a change to a term the axioms do not mention (`bdqffdq:QualityControl`) created none.

2. *The axioms served with the list's RDF* (`bdq-source` `5946a6a0`). `term-lists/term-lists-axioms.csv` gives the axioms files of each extension list IRI and version IRI, and `html/restxq.xqm` (`page:with-axioms`) appends them to the RDF that rs.tdwg.org serializes from the tables: the Turtle is appended, the RDF/XML node elements are inserted into the same `rdf:RDF` (with any missing prefix declarations), and the JSON-LD nodes are appended to the `@graph`. The list IRI, and each version IRI, then return both the metadata and the axioms, so the IRI can be the object of `owl:imports`, as the SDS layered model assumes.

**Distributions: current TDWG practice rather than SDS 4.4.3.** *Decided 2026-11-09.* SDS 4.4.3 gives each distribution `ac:accessURI`, `dcterms:modified`, and `dc:format`. No dataset in rs.tdwg.org uses `ac:accessURI`, and none declares the `ac:` prefix; adding it would add an unused prefix declaration to every term list and term list version response. rs.tdwg.org describes Document distributions (`docs/docs-formats.csv`, used for every standard's documents, including recent ones such as the Humboldt Extension) with `dcterms:hasFormat` to the access URL as the distribution's IRI, typed `foaf:Document`, with `dc:format`. The extension term list follows that practice, so no prefix is added and existing responses are unchanged.

**Interim limitation.** The term list record is typed `tdwgutility:TermList` only, because the term list class is fixed per dataset; the axioms themselves type the list `owl:Ontology`, and with part 2 both are in the same response.

**Observation for the rs.tdwg.org maintainers (not specific to BDQ).** Term list records served by rs.tdwg.org have `dcterms:created` but no `dcterms:modified` (e.g. `https://rs.tdwg.org/bdqdim/terms/` on bdq-public-review.rs.tdwg.org, and the term lists on production rs.tdwg.org). The shared mapping `term-lists/term-lists-column-mappings.csv` maps a column `version_modified` to `dcterms:modified` and `owl:versionInfo`, but `term-lists/term-lists.csv` has `list_modified` instead, so neither is emitted. The extension term list inherits this.

**`bdqffdq`.** `https://rs.tdwg.org/bdqffdq/extension/` is declared from the 2024-10-01 release, a release of the faithful axioms alone, dated by their history in this repository: the axioms of `bdqffdq.owl` (restriction ranges, `owl:AllDisjointClasses`) last changed on 2024-10-01 (`8005faba`) before the decided changes, and every term they refer to exists by then (decided 2026-11-12; first placed in 2024-04-13, then in 2024-09-30). Its versions are `https://rs.tdwg.org/bdqffdq/version/extension/2024-10-01` (faithful axioms, superseded; 28 member terms) and `…/2026-11-09` (decided axioms, recommended; 50 member terms); every `bdqffdq` vocabulary version from 2024-10-01 includes the applicable extension list version. The 2024-10-01 release creates the vocabulary version `https://rs.tdwg.org/version/bdqffdq/2024-10-01` (members: the term list version of 2024-09-30 and the extension list version of 2024-10-01), a standard version, and a decision, and no term versions or List of Terms document versions. HTML requests redirect to the Vocabulary Extension document, `https://bdq.tdwg.org/draft/docs/extension/bdqffdq/` (provisional `/draft/` location). The distributions' access URLs point to files on the `bdq` branch of tdwg/rs.tdwg.org (`https://raw.githubusercontent.com/tdwg/rs.tdwg.org/bdq/bdqffdq/…`); in production, `distribution_base_url` would point to `master`. On bdq-public-review.rs.tdwg.org the list is served at `https://bdq-public-review.rs.tdwg.org/bdqffdq/extension/`; the identifier `https://rs.tdwg.org/bdqffdq/extension/` resolves at rs.tdwg.org only after the work is merged to `master` and production is redeployed.

**Changing the axioms** (*documented 2026-11-12*, `process/process-ontology.md` Section 5). The source of the axioms is the axioms file in the release directories; the derived files on `bdq`, the generated ontology, and this repository's `bdqffdq.owl` and `dist/bdqffdq.*` are outputs. A change is a new release: on `bdq-source`, a release directory for the date of the change, with the complete `config.yaml` (`new_term_list: false` throughout, `extension_lists` declared), header-only release-input CSVs (unless terms change too), and a copy of the current axioms with the change; a new term the axioms refer to is added in the same release. It is processed on `bdq` (`--dry-run`, then the run), the ontology is regenerated with ROBOT to check that it is still OWL 2 DL and consistent, and, after the Docker check, pushed. The release creates a new extension list version (members recomputed; it replaces the previous version, which becomes superseded; the list IRI returns the new axioms), a new `bdqffdq` vocabulary version (whose members are the unchanged term list version and the new extension list version), a new standard version, and a decision linked to the extension term list; it creates no term versions and no List of Terms document version. The generated ontology gets the new vocabulary version as its `owl:versionIRI`, and this repository's build regenerates `dist/` and the Vocabulary Extension document. On the review site the dates are placeholders; after ratification the same mechanics would run on rs.tdwg.org `master` under the Vocabulary Maintenance Specification.

- *Decision links* (*decided and implemented 2026-11-12*, `bdq-source` `4e6ccaef`). `process.py` linked a release's decision only to changed terms (`decisions/decisions-links.csv`), so a release that changed only the axioms recorded a decision that linked to nothing. It now also links the decision to each extension term list that the release creates a version of. Existing decision links point to current resources (term IRIs, never version IRIs), so the link is to `https://rs.tdwg.org/bdqffdq/extension/`. Reprocessing the release sequence added exactly two rows, for the decisions of 2024-10-01 and 2026-11-09, and changed nothing else (question 15).
- *The Vocabulary Extension document.* HTML requests for the list redirect to that document. *Done 2026-11-13:* it is a document record in rs.tdwg.org, `https://rs.tdwg.org/bdqffdq/doc/extension/` (Section 11.3), first issued in release 2026-11-13. A release that changes the axioms marks it `modified: true`, which gives it a version of the same date (`process.py` versions an existing document other than a List of Terms only when it is so marked).

**Tests** (local Docker images, then bdq-public-review.rs.tdwg.org). All eleven releases process; rerunning the last release changes no file; only BDQ rows and the six dataset modification dates in `index/index-datasets.csv` change. For the list and both versions, each format parses and equals the metadata plus the axioms (graph isomorphism; e.g. 243 triples for the list, 129 of metadata and 115 of axioms). 276 other term list and term list version responses are byte-identical to before. The dereferencing test passes (772 requests, no errors). The generated ontology is unchanged.

---

## 10. Options for `bdqtest`

The goal is for the source of truth of `bdqtest` to be files in rs.tdwg.org, ideally with rs.tdwg.org delivering RDF for both individual Tests and the whole vocabulary; building the whole-vocabulary RDF in this repository is acceptable.

*Requirement (decided 2026-11-10):* for the public review, the full graph of each Test (the Test and everything that describes it: Method, Specification, Arguments and the Parameters they are for, information element nodes and their members, references, examples, and policy memberships) must be deliverable both as the complete `bdqtest` serializations and as a serialization per Test, dereferenceable from the Test's IRI. A Test is defined by that whole graph; a partial description is not an adequate representation of it. (The structural nodes then kept their `urn:uuid:` identifiers, so the Test's IRI was the only way to reach them; since 2026-11-14 they also have resolvable IRIs, Section 10.6, and the Test's IRI still delivers the full graph.) Options T1 and T2, which deliver a partial description per Test, are therefore rejected (Sections 10.2, 10.3).

### 10.1 What has to move

*Done 2026-11-13/14* (Sections 10.9.2, 10.9.9), with these differences: the GUID tables are in each release's `bdqtest-graph-inputs/` (where they change), and the five element term lists are derived from them (`bdqtest_elements_to_rs.py`); the builder is rs.tdwg.org's pinned, changed copy `process/bdq-revisions/bdqtest_rdf.py`, and `dist/bdqtest` is generated from rs.tdwg.org by `export_rs_baseline.py`, not by kurator-ffdq.

- `bdqtest_term_versions.csv`: its input part becomes an rs.tdwg.org modification CSV for a `bdqtest` term list (`https://rs.tdwg.org/bdqtest/terms/`, database `bdqtest`), with renamed columns (no `:`, `(`, `)`, or spaces), and `iri`, `issued`, and `status` generated by `process.py`.
- The four GUID tables in `tg2/core/` (`TG2_tests_additional_guids.csv`, `information_element_guids.csv`, `TG2_policy_guids.csv`, `TG2_citation_guids.csv`) become auxiliary CSVs in the rs.tdwg.org `bdqtest` directory. They are identifiers that must stay stable, so they belong with the source of truth.
- `build_bdqtest_rdf.py` changes its inputs to these files (and should replace `kurator-ffdq` in `copy_files.sh`).

### 10.2 Option T1: flat term list in rs.tdwg.org; whole-vocabulary RDF built from it

*Rejected (2026-11-10).* A Test IRI would dereference to a flat, partial description, missing the Specification, Arguments, information elements, and the rest of the Test's graph, which does not meet the requirement above. Retained here as the record of the analysis; the flat term list and GUID tables remain the source in T3.

- rs.tdwg.org holds the flat term list plus the auxiliary GUID tables, and `process.py` manages versions and status.
- Single-valued columns map to real predicates in the rs.tdwg.org mapping (e.g. `Type` to `rdf:type`, and Dimension, Criterion, Enhancement, and Resource Type as IRIs, using the same predicates as `build_bdqtest_rdf.py`). Packed columns (information elements, parameters, references, examples, use cases) are mapped as plain literals, or left unmapped.
- rs.tdwg.org serves a flat, partial description for each Test IRI through the generic handler.
- `build_bdqtest_rdf.py` builds the full `bdqtest.ttl`, `.rdf`, and `.jsonld` from the rs.tdwg.org files (in this repository or in rs.tdwg.org `process/`), and they are published on `bdq.tdwg.org` and/or committed to rs.tdwg.org, with a redirect or route for the whole vocabulary.

Assessment: source of truth in rs.tdwg.org with standard versioning, few rs.tdwg.org changes (only renamed columns and a custom mapping). But the per-Test RDF from rs.tdwg.org is not the full graph, so a Test IRI has two different RDF descriptions (the rs.tdwg.org response and the full distribution), in tension with the SDS principle that all representations carry the same data. Effort: moderate.

### 10.3 Option T2: normalized linked-class tables served by the generic serializer

*Rejected (2026-11-10).* Still a partial graph per Test (no Arguments, Parameters, `composedOf` members, or Policies), which does not meet the requirement above.

Normalize `bdqtest` into a root table and linked child tables (Section 5). Because of the one-level depth and `urn:uuid` IRIs (Sections 2.3 and 4.3), a response for a Test IRI can contain the Test, its Method, Specification, and information element node IRIs, references, examples, and use-case links, but not the Arguments, the Parameters they are for, `composedOf` members, or Policies.

Assessment: better than T1 per Test, still not the full graph, and the normalized tables are harder to edit by hand than the current single table. Effort: moderate to large. Rejected.

### 10.4 Option T3: generated per-Test RDF files served by rs.tdwg.org

- Source: a flat `bdqtest` term list and the GUID tables in rs.tdwg.org, versioned by `process.py` (as described for T1).
- A BDQ-specific step, run in rs.tdwg.org after `process.py`, runs `build_bdqtest_rdf.py` on the rs.tdwg.org files and writes:
  - the whole vocabulary (`bdqtest.ttl`, `.rdf`, `.jsonld`), and
  - one graph per Test: the Test plus everything reachable from it that has no dereferenceable IRI of its own (Method, Specification, Arguments, information element nodes and their members, references, examples, policy memberships), in three serializations.
- A new route in `restxq.xqm`, `/bdqtest/terms/{id}`, returns the per-Test file for the requested media type (`file:read-text`), with a 303 pattern and extensions matching the generic handler. HTML is redirected via `html/redirects.csv` to the BDQ List of Terms or Quick Reference Guide. Test versions (`/bdqtest/terms/version/{id}`) can use the generic handler (flat) or the same mechanism.

Assessment: full-fidelity RDF for individual Tests and the whole vocabulary, both from rs.tdwg.org, with the source in rs.tdwg.org. Costs: a new route and a new processing step in rs.tdwg.org that the rs.tdwg.org maintainers must accept, about 254 × 3 generated files committed per release, and moving (or pinning a copy of) `build_bdqtest_rdf.py` to rs.tdwg.org. Effort: moderate to large. *As implemented*, the per-Test graphs are appended to the table-derived RDF through a generic lookup table rather than served by a new route, and Test versions have graphs of their own (Sections 10.9.2, 10.9.9).

### 10.5 Option T4: extend rs.tdwg.org for nested linked classes

Extend the loader and serializer so linked children can have their own linked children (nested `linked-classes.csv`), letting the generic handler emit the full per-Test graph from normalized tables.

Assessment: the most general solution, potentially useful for other graph-rich standards, but a significant change to rs.tdwg.org's core serializer, and it still leaves the derivations in Section 5.2 (policies, MultiRecord nodes) to be precomputed into tables. Effort: large. Not recommended for the public review timeline.

### 10.6 Resolvable IRIs for the structural nodes

*Decided and implemented 2026-11-14:* the Methods, Specifications, Arguments, information element nodes, and Policies in `bdqtest`, which were identified by `urn:uuid:` IRIs (Section 4.3), have resolvable IRIs under rs.tdwg.org, with the UUIDs as local names and versions of their own: five term lists of `bdqtest`, `https://rs.tdwg.org/bdqtest/{method,specification,argument,informationelement,policy}/<uuid>` (versions `…/method/version/<uuid>-<date>`), each `owl:sameAs` its `urn:uuid:` (`bdq-source` `d26c9ea7`, `6ceafc8a`; `bdq` `92265b01`; Section 10.9.9). The pattern, datasets, and routes need the rs.tdwg.org maintainers' agreement (Section 15, questions 5 and 19). The analysis that led to it follows.

They could be minted as resolvable IRIs under rs.tdwg.org, keeping the UUIDs as local names, for example `https://rs.tdwg.org/bdqtest/specification/01b96157-e4a1-4884-95d7-3bcfc5f3c047`.

Effects:

- Each kind of node could be the root of its own rs.tdwg.org dataset, with its children in linked tables one level down: Specifications with their Arguments, information element nodes with their `composedOf` members, Policies with their Tests. A request for a Test would return the Test with links to its Method, Specification, and information elements, and a client would follow those links for the rest. This would not, on its own, deliver the full graph of a Test from the Test's IRI (a client would have to follow the links), so it does not replace T3 or T4 for the requirement above; and the derived structures (policy aggregation, MultiRecord nodes) would still have to be precomputed into tables.
- Each node would be described where it is identified, in line with linked data practice.
- Several hundred more TDWG-minted IRIs (about 730 in the current `bdqtest.ttl`) would need stability, versioning, and routing (`term-lists.csv` rows, or routes, for each new path).
- The BDQ standard's documents, the RDF distributions, and any implementations that record these identifiers use the `urn:uuid:` values now. Changing them before ratification is possible; changing them afterwards would not be. Keeping the `urn:uuid:` values and linking them to the new IRIs with `owl:sameAs` is possible, but adds triples and complexity.

The decision of 2026-11-10 to keep the `urn:uuid:` identifiers is in [Superseded analysis](#superseded-analysis), item S5.

*Reopened 2026-11-14:* a Test version must return a versioned graph (10.9.9). The elements then need versions of their own, with an identity that a `urn:uuid:` alone cannot give. Either a new `urn:uuid:` is minted for each element version, or the elements get resolvable IRIs as above, which is the reading the SDS favours (10.9.9, point 5). *Decided 2026-11-14:* resolvable IRIs, for the current elements and their versions; the pattern, datasets, and routes are for the rs.tdwg.org maintainers (10.9.9, point 5). *Implemented 2026-11-14* (above).

### 10.7 Recommendation for `bdqtest`

*Revised 2026-11-10.* T1 and T2 are rejected: the public review needs the full graph of each Test, both in the complete `bdqtest` serializations and per Test (Section 10, requirement). Use T3 for the public review: the source of truth in rs.tdwg.org (flat term list and GUID tables, versioned by `process.py`), the full graph of each Test generated as RDF files and served from the Test's IRI by rs.tdwg.org, and the complete serializations built from the same files (Section 6.4). T4 remains the general alternative if the rs.tdwg.org maintainers prefer extending the serializer, but is not feasible for the review timeline. The processing step and the appending of graph files to RDF need the rs.tdwg.org maintainers' agreement (Section 15, question 2); the extension term list (Section 9.6), which appends files to a list's RDF, is a precedent for serving content read from files. The design, and what remains open, are in Section 10.9.

### 10.8 Generated CSV lists and documents

This repository generates flat lists and documents from `bdqtest_term_versions.csv`, including:

- `tg2/_review/dist/bdqtest_singlerecord_tests_current.csv`, `bdqtest_multirecord_tests_current.csv` (`draft_build_bdqtest_singlerecord_tests_current.py`)
- `tg2/_review/dist/bdqtest_tests_vertical.csv` (`make_bdq_tests_vertical.py`)
- the Quick Reference Guide and filtering (`draft_build_bdqtest_qrg.py`, `generate_bdq_qrg_filtering.py`)
- the `bdqtest` List of Terms (`draft_build-termlist_bdqtest.py`) and other documents (`draft_build-docs.py`)

With T3, these can read the rs.tdwg.org current terms file (`bdqtest/bdqtest.csv`), which stays flat; column renames need a mapping back to the published column names so that implementers using the `dist` CSVs are not affected. *Done 2026-11-14* through the baseline export: `export_rs_baseline.py` regenerates `bdqtest_term_versions.csv` from rs.tdwg.org, mapping the columns back with `bdqtest_columns.py`, and the builders read it (Section 13.1). If the source becomes non-flat (T4), these lists should be generated by SPARQL queries over the `bdqtest` RDF instead; the existing SPARQL template validation in `do_build.sh` is a starting point.

### 10.9 T3 design (implemented 2026-11-13; current and versioned graphs 2026-11-14)

*Started 2026-11-10. Implemented and deployed for the review 2026-11-13 (10.9.2, Status). The section keeps the analysis that led to the design.*

#### 10.9.1 What "a Test" is

The graph that a Test's IRI must deliver (Section 10, requirement) is defined by the example in the Fitness For Use Framework Ontology: Concepts and Use guide, Section 2.6 (`VALIDATION_COUNTRY_FOUND`), which is the reference for the generated per-Test graphs:

- the Test version (typed, labelled, `dcterms:isVersionOf` its term IRI, `dcterms:issued`), with its links to information elements, Criterion, Dimension, Enhancement, Resource Type, and citations;
- its Method (`forValidation` etc. pointing to the Test version), the Method's Specification, and the Specification's Arguments;
- its information element nodes in full (`composedOf` the Darwin Core terms);
- its citations as `dcterms:BibliographicResource` with `dcterms:bibliographicCitation`;
- minimal descriptions (type and label) of the named terms it uses: Criterion, Dimension, Enhancement, Resource Type, Parameters, Use Cases;
- each Policy that includes it, with the Policy's label and `hasUseCase`, and only this Test's `includedInPolicy` (the example's Validation Policy covers 50 Validations; the example shows one);
- links only, not descriptions, for `composedOf` members and for other Tests (`aggregatesResponsesFrom`, which is for the inputs of a Test).

The embedded SPARQL queries in the documentation (all `SELECT`) traverse the same structure (Policy → Test, Method → Test, Method → Specification), and Supplement 2.4.1 reads the Test node as the "Term Version IRI" (`?iri dcterms:isVersionOf ?term_iri`).

The generator was kurator-ffdq, which built this structure with RDFBeans and wrote only the union of all Tests (described, with the counts of its `dist/bdqtest.ttl` as of 2026-11-10, in [Superseded analysis](#superseded-analysis), item S6). A per-Test graph is the closure of the Test, plus the closure of its Method, plus its Policies restricted to this Test, and the union of all per-Test graphs is the complete graph. Since 2026-11-13/14 the graphs are built in rs.tdwg.org by the pinned builder `process/bdq-revisions/bdqtest_rdf.py` and `bdqtest_graphs.py`, per Test (current graph) and per Test version (Sections 10.9.2, 10.9.9), and `dist/bdqtest` is generated from rs.tdwg.org with the same builder. The current `dist/bdqtest.ttl` has 11,394 triples: 254 Tests (149 Measures, 72 Validations, 29 Amendments, 4 Issues), 16 Policies, and 72 `aggregatesResponsesFrom` links.

#### 10.9.2 Design (implemented)

1. *Source in rs.tdwg.org:* `bdqtest.csv` as a flat term list with renamed columns, processed by `process.py` with versions; the four GUID tables of `tg2/core/` as auxiliary inputs kept with the term list.
2. *The graph is a graph of a Test version*, as BDQ models it (Methods point to the version). A version IRI dereferences to its metadata from the tables plus its full graph; a Test's term IRI dereferences to the term's metadata plus the full graph of its current version. This is the mechanism of the extension term list (Section 9.6), applied per Test. *Revised and implemented 2026-11-14:* a term IRI returns the current graph, in which the links are between current resources, and a version IRI returns a graph in which the links are between versions of the elements (10.9.9).
3. *Per-version graph files generated during processing:* a pinned copy of `build_bdqtest_rdf.py` (BDQ-specific, kept with the BDQ inputs; since 2026-11-14 the Test-graph builder for both repositories, Section 13.1) generates the complete graph from the rs.tdwg.org files and cuts it into one graph per Test version (10.9.1), written once per version as Turtle, RDF/XML, and JSON-LD and never changed afterwards. Check: the union of the current versions' graphs equals the complete graph; and the generated graph of `VALIDATION_COUNTRY_FOUND` matches the example in the guide, Section 2.6.
4. *Serving, generic:* for a dataset with a lookup table (e.g. `bdqtest/bdqtest-graphs.csv`, IRI → file), `restxq.xqm` appends the file to the term's or version's RDF, as `page:with-axioms` does for extension lists; other datasets are unaffected. HTML redirects to the List of Terms.
5. *Complete serializations:* built by this repository's build with the same generator against a pinned rs.tdwg.org commit (`dist/bdqtest.{ttl,rdf,jsonld}`, Section 6.4). *Done 2026-11-14* (`export_rs_baseline.py`, `bdqtest_graphs.py --whole`).

Needs the rs.tdwg.org maintainers' agreement: the generic lookup in `restxq.xqm`, generating files during processing, and the files committed for each release that changes Tests: three new version files per changed Test, plus the regenerated current graphs of the affected Tests (release 2026-11-15 changed 216 graph files) (Section 15, question 2). *Decided 2026-11-12:* implemented on the BDQ branches and deployed for the review before that agreement, and flagged for the maintainers, as the extension term list was (Section 9.6).

*Status (2026-11-13).* Implemented on `bdq-source` and deployed on `bdq`:

- *Inputs* (`a6d87a7c`). `process/bdq-revisions/bdqtest_to_rs.py` (review only, like `bdq_to_rs.py`) converts `bdqtest_term_versions.csv` at this repository's `ac825581`. All columns are carried, renamed for rs.tdwg.org (`process/bdq-revisions/bdqtest_columns.py` maps each rs.tdwg.org column back to the published name, Section 10.8), with derived columns for the Test's type, resource type, dimension, criterion (Validations and Issues), and enhancement (Amendments). `bdqtest` is `vocab_type: 1`, with the vocabulary `https://rs.tdwg.org/bdqtest/`, the List of Terms document `https://rs.tdwg.org/bdqtest/doc/list/`, and `prepend_url` `https://bdq.tdwg.org/draft/docs/list/bdqtest/#`. Each Test is added in the release on its `DateLastUpdated` and versioned again in the release on its `issued` date (10.9.3): 40 new release directories, 52 in all from 2022-03-25. The earlier version carries the Test's current content as a placeholder, except for the four counting Measures (10.9.7), whose earlier versions carry their content before the 2026-11-12 change, taken from the previous `bdqtest_term_versions.csv`, and whose 2026-11-12 versions carry the new content. The mapping files mirror the Test node of the RDF (10.9.1). The four GUID tables of `tg2/core/` are inputs, in `bdqtest-graph-inputs/` of the release in which they apply (the tables before `ac825581` in 2022-03-25, the current information element table in 2026-11-12).
- *Graphs* (`fb92205b`). `process/bdq-revisions/bdqtest_graphs.py` builds each version's graph from its own row with a pinned copy of `build_bdqtest_rdf.py` (`process/bdq-revisions/bdqtest_rdf.py`, at `ac825581`, with four marked patches: the canonical version IRI, `bdqffdq:hasDateLastUpdated`, labels and Policy sizes from outside the row, and no `bdqffdq` class axioms). Labels that depend on other Tests come from the Tests current on the version's date, so a Policy's label gives its number of Tests as of that date, and a graph is never changed after it is written. The output was `bdqtest/graphs/<uuid>-<date>.{ttl,rdf,jsonld}` (511 versions of 254 Tests, 1,533 files) and `bdqtest/bdqtest-graphs.csv` (765 rows: every version IRI, and every term IRI with its current version's graph). *Since 2026-11-14* (10.9.9) term IRIs have their own current graphs (`bdqtest/graphs/<uuid>.*`); with release 2026-11-15 (committed, not yet pushed) there are 512 version graphs and 254 current graphs, 2,298 files, and 766 rows. The script fixes Python's hash seed, so the RDF/XML and JSON-LD files are reproducible. It is run on `bdq` after processing, like the copy of the mapping files. Check: the current versions' graphs together equal the graph of all current Tests built at once, apart from the Policy labels of versions issued before a Policy last grew.
- *Serving* (`8a2b01cf`, `413f54cb`). `restxq.xqm` appends the graph to the RDF of a term or version whose dataset has a `<dataset>-graphs.csv` lookup table, in all three formats, as for the extension term list's axioms (Section 9.6); other datasets have no such table and are unaffected. HTML redirects to the Test's anchor in the List of Terms. Testing found that the JSON-LD merge (Section 9.6) collapsed repeated spaces inside values, which the axioms happened not to contain; fixed (`413f54cb`).
- *Checks* (local Docker image of `bdq` at `3deb7e6a`). For a Test, two of its versions, and both versions of `MEASURE_AMENDMENTS_PROPOSED`, Turtle, RDF/XML, and JSON-LD give isomorphic graphs (`VALIDATION_COUNTRY_FOUND`: 76 triples for the term, 68 and 69 for its versions), each with its Method, Specification, Arguments, information elements, Policy, and `hasDateLastUpdated`; the 2024-08-18 version of `MEASURE_AMENDMENTS_PROPOSED` has no ActedUpon, and its 2026-11-12 version has one. The extension term list and its versions are unchanged; `dwc` and the other BDQ vocabularies resolve as before. `index/dereferencing-test.py` passes (970 requests, including `bdqtest`, no errors). *Done 2026-11-13:* the example in the guide, Section 2.6, matches the graph of `VALIDATION_COUNTRY_FOUND` served by rs.tdwg.org (its 2025-03-07 version) and in `dist/bdqtest.ttl`, apart from the Validation Policy's size: 51 Validations since `VALIDATION_LICENSE_NOTEMPTY` joined Spatial-Temporal_Patterns, where the example said 50; the guide is corrected (this repository `2716a674`). All 27 SPARQL blocks in the documents (the Fitness For Use Framework Ontology guide and the Supplement; the Implementer's Guide's other queries are SQL) give the same row counts against `dist/` and against the current `bdqtest` graphs of rs.tdwg.org with the ontology; of the 6 skipped by `tools/validate_sparql_in_templates.py`, one is a fragment (an `OPTIONAL` clause) and one asks for `bdqffdq:improvedBy`, which no Test states yet; the two tables of example results match their queries.

#### 10.9.3 The two dates of a Test

Each Test has two date properties with different meanings:

- `issued`: the most recent change of any sort. This is TDWG versioning, so it dates a term version in rs.tdwg.org.
- `DateLastUpdated` (`bdqffdq:hasDateLastUpdated`): the most recent change in substance (e.g. defined behavior) that implementers must pay attention to. It is part of the Test's content, carried as a column and emitted in the Test's graph, not a version date.

There is an implicit assumption, which the data bear out: every `DateLastUpdated` is also the `issued` date of the version that made that substantive change. For any `DateLastUpdated` there is a corresponding issued version (there may be newer ones), so `DateLastUpdated` also allows the construction of a particular version IRI. In `bdqtest_term_versions.csv`, `DateLastUpdated` is earlier than `issued` for 253 Tests and equal for 1, never later.

*Decided 2026-11-12:* each Test gets both versions on the review site. Each Test therefore has at least two meaningful versions: the one issued on its `DateLastUpdated`, which implementations must match, and the latest, issued on `issued`. For the placeholder versions on bdq-public-review.rs.tdwg.org (Section 8.5), each Test would be added in the draft release on its `DateLastUpdated` and get a further version in the release on its `issued` date: 35 `DateLastUpdated` dates (2022-03-25 to 2025-03-03) and 6 `issued` dates (2024-09-17, 2024-09-24, 2024-09-25, 2025-03-06, 2025-03-07, 2026-04-24), 40 dates in all, interleaved with the existing draft releases. The content of the earlier version is a placeholder with the Test's current content: its behavior is the same by definition, and non-behavioral differences are not recovered (they could be reconstructed from this repository's history if wanted). Every version's graph carries `bdqffdq:hasDateLastUpdated`.

#### 10.9.4 Findings: the generation and documents (2026-11-10), since fixed

The findings of 2026-11-10 (four ways of identifying a Test version, with two dates; no `bdqffdq:hasDateLastUpdated` in `bdqtest.ttl`) are in [Superseded analysis](#superseded-analysis), item S7. *Since 2026-11-13/14:* the Test nodes in `dist/bdqtest` and in the served graphs are the term IRIs (current form, 10.9.9), each with its versions in the canonical form `…/terms/version/<uuid>-<date>` and `bdqffdq:hasDateLastUpdated`; the `iri` column of `bdqtest_term_versions.csv` and the List of Terms cite each Test's current version; the Quick Reference Guide no longer uses `…/terms/<uuid>/<date>` (Section 13). *Done 2026-11-15:* the Implementer's Guide now says that implementations cite the version on `DateLastUpdated` (10.9.3, Section 13).

#### 10.9.5 Findings: the implementations (2026-11-10), since fixed

The FilteredPush libraries annotate each Test method with `@Provides("<uuid>")` (the term name) and `@ProvidesVersion("…")` (a version identifier). On 2026-11-10 their 203 `@ProvidesVersion` values used several forms, and where the date matched it was `DateLastUpdated` (148 cases; `issued` once): implementations identify the behavioral version they implement, which fits the semantics in 10.9.3 (details in [Superseded analysis](#superseded-analysis), item S8). *Done 2026-11-13* (Section 13): every `@ProvidesVersion` for a Test in the standard is the canonical IRI of its version on `DateLastUpdated`, and Tests not in the standard are cited by `urn:uuid:`, which is how they are identified: they have no resolvable versions until adopted into the standard (decided 2026-11-15, Section 13).

#### 10.9.6 The version IRI form (decided 2026-11-12, implemented 2026-11-13)

SDS 2.3.2: "Typically, the IRI of a version is formed by appending the ISO 8601 creation date of the resource to the IRI of the abstract resource", with examples such as `http://rs.tdwg.org/dwc/terms/MaterialSample-2014-10-23`. BDQ's identifiers followed that guidance (`…/bdqtest/terms/<uuid>-<date>`). rs.tdwg.org's implementation differs: every TDWG-minted term version in rs.tdwg.org (38 datasets, including Darwin Core) uses `…/terms/version/<local name>-<date>`, `process.py` generates only that form, and the SDS's own example does not resolve on production rs.tdwg.org (`http://rs.tdwg.org/dwc/terms/MaterialSample-2014-10-23` returns 404, `…/dwc/terms/version/MaterialSample-2014-10-23` resolves). This is an inconsistency between the SDS and rs.tdwg.org, to be raised with the rs.tdwg.org maintainers and probably the TAG (Section 15, question 16).

Options considered:

- *A:* rs.tdwg.org's form, `…/terms/version/<uuid>-<date>`, as for every other TDWG vocabulary; identifiers in implementations and documents change.
- *B:* BDQ's SDS form, `…/terms/<uuid>-<date>`, as the canonical version IRI; needs a per-vocabulary version IRI form in `process.py` and routing that resolves `…/terms/<uuid>-<date>` as a version.
- *C:* a canonical form in rs.tdwg.org, with the other forms in use (the SDS form, `…/terms/<uuid>/<date>`, the older `bdq/` namespace) resolving to it by redirects. (Correction 2026-11-12: `index/legacy-urls.csv` is not a redirect mechanism, only a list of URLs that `dereferencing-test.py` checks; rs.tdwg.org's legacy redirects are routes in `restxq.xqm`.) Because every form in use can be normalized to the pair (UUID, date), and every `DateLastUpdated` names a version (10.9.3), C can make every identifier in use resolve to the version it names.

*Decided 2026-11-12 (a form of C):* the canonical version IRI is rs.tdwg.org's `…/terms/version/<local name>-<date>`, as for every TDWG vocabulary, so `process.py` needs no change. An opt-in, per-vocabulary fallback in `restxq.xqm` redirects the SDS 2.3.2 form `…/terms/<local name>-<date>` to the canonical IRI when that version exists; it applies only to the vocabularies that opt in (the BDQ vocabularies), so existing vocabularies, for which such URLs return 404, are unaffected. It also makes SDS-form version IRIs cited elsewhere resolve (the generated Lists of Terms cite the canonical form since 2026-11-14, Section 13). The Quick Reference Guide's `…/terms/<uuid>/<date>` and the forms used in implementations (including the older `bdq/` namespace) are not redirected: they are fixed at their source (Section 13). Still for the maintainers: the inconsistency between SDS 2.3.2 and rs.tdwg.org (question 16). Related: what an implementation should cite (a version IRI, or the term IRI with `hasDateLastUpdated`), and whether the Implementers guide's "Term Version IRI (`rdf:about`)" should be clarified. (The choice had to be made before `bdqtest` was processed, because `process.py` bakes the version IRIs into the data.) *Implemented 2026-11-13* (`8a2b01cf`): `html/sds-version-iri-redirects.csv` lists the term lists that opt in (the seven BDQ term lists); for them, `…/terms/<local name>-<date>` is redirected (301) to `…/terms/version/<local name>-<date>` when no term has that local name and the version exists, and returns 404 otherwise. For example, `…/bdqtest/terms/69b2efdc-6269-45a4-aecb-4cb99c2ae134-2025-03-07` and `…/bdqdim/terms/Completeness-2024-09-30` redirect, and `…/dwc/terms/recordedBy-2017-10-06` still returns 404.

#### 10.9.7 The single-record Measures that count Test outcomes (modeled 2026-11-12)

Four single-record Measures count the outcomes of other Tests on the same record: `MEASURE_VALIDATIONTESTS_COMPLIANT`, `MEASURE_VALIDATIONTESTS_NOTCOMPLIANT`, `MEASURE_VALIDATIONTESTS_PREREQUISITESNOTMET` (Consulted `bdqval:AllValidationTestsRunOnSingleRecord`), and `MEASURE_AMENDMENTS_PROPOSED` (Consulted `bdqval:AllAmendmentTestsRunOnSingleRecord`). None has an ActedUpon information element. `MEASURE_AMENDMENTS_PROPOSED` should be included in `bdqtest` (the current builders exclude it, because of its token), and needs a defined information element to be included. *Decided 2026-11-12:* they are modeled before `bdqtest` is processed. *Done 2026-11-12* (this repository `ac825581`): all four act upon the set of responses of the counted Tests run on the record, `bdqval:AllValidationTestsRunOnSingleRecord` or `bdqval:AllAmendmentTestsRunOnSingleRecord`, with nothing Consulted and no `aggregatesResponsesFrom`, and IE Class `bdqffdq:ValidationResponse` or `bdqffdq:AmendmentResponse`; their Descriptions, Expected Responses, definitions, and Examples were made consistent with each other and with `bdqffdq` (RUN_HAS_RESULT with the count, without an INTERNAL_PREREQUISITES_NOT_MET clause; a note that the result is 0 when no Tests of that type were run); `MEASURE_AMENDMENTS_PROPOSED` is Reliability and is now included in `bdqtest` (its information element node was added, and the builders no longer exclude it); the information element node `cccfdbf6` was retyped to ActedUpon and two unused duplicates removed; all four have new versions dated 2026-11-12, as do the two `bdqval` terms, whose definitions were aligned (in rs.tdwg.org, release 2026-11-12, Section 8.7). The multi-record Measures are unchanged. Implementations: `bdq_workbench` (`8e2d2ab`) computes all four as the implementation framework, `MEASURE_AMENDMENTS_PROPOSED` in the amendment phase; `rec_occur_qc` (`9e6748c`) implements all four as methods that take a collection of responses, the framework being responsible for presenting the responses of one run under one Use Case on one record, one per distinct Test. These Measures are oddities that likely need more careful modeling; the aggregating multi-record Measures, which use ActedUpon `bdqval:AggregatedTestResponseOutcomes` with `aggregatesResponsesFrom` the input Tests, are one pattern to consider.

#### 10.9.8 Future direction, out of scope for the review

The ideal is a triple store holding `bdqtest` (and the other BDQ vocabularies), so that SPARQL queries could return, for example, all Tests relevant to a Use Case, or the Tests acting on a given Darwin Core term. The design above does not preclude it: the per-Test graphs and the complete serializations are ordinary RDF that can be loaded into a triple store later, and the SPARQL queries embedded in the BDQ documents (validated against `bdqtest.ttl` by `validate_sparql_in_templates.py`) would carry over.

#### 10.9.9 Current and versioned Test graphs

*Proposed and decided 2026-11-14; implemented on the rs.tdwg.org branches the same day (see Status below), and deployed.* The model of a Test that the user set out on 2026-11-14:

- **A Test version links to a versioned graph.** The details of a Test are distributed across its graph (Method, Specification, Arguments, information elements, Policies), and a change to a Test may be confined to one element, for example its Specification. So a version of a Test must return the graph as it was in that version.
- **The relationships between the elements of a Test also have a general form, without versions,** which gives the current graph.

The implementation of 10.9.2 had only half of this. Every version has its own graph file, built from that version's row and the GUID tables in force on its date. But:

- the Test's term IRI returned its current version's graph, whose links pointed to the version, not to the term;
- the elements had one `urn:uuid:` each, shared by every version's graph, so they had no versions. If an element changes, two version graphs state different things about the same node, and their union is wrong.

Writing the version IRIs in full in the documents' examples (Section 13) made the first point visible: the object of `forValidation` and `includedInPolicy` is `<https://rs.tdwg.org/bdqtest/terms/version/69b2efdc-…-2025-03-07>`, which cannot be written as a `bdqtest:` name.

**The TDWG Standards Documentation Specification** ([SDS](https://github.com/tdwg/vocab/blob/master/sds/documentation-specification.md)):

- *2.3, the versioning model.* Every resource (document, vocabulary, term, etc.) has a *current resource*, whose IRI "does not change over time" and "SHOULD be the IRI that is cited and is linked to whenever one wishes to refer to the resource in general" (2.3.1). It also has *versions*, "snapshots" of the resource over time, each with its own IRI (2.3.2). They are linked by `dcterms:hasVersion` and `dcterms:isVersionOf`, and versions to each other by `dcterms:replaces` and `dcterms:isReplacedBy`, so that "either [humans or machines] should be able to use the resource IRIs and properties to traverse the links from one version to another".
- *4.3.* `dcterms:issued` dates a version; the current resource's `dcterms:created` and `dcterms:modified` are the dates of its first and latest versions.
- *4.5.* "Because terms are resources, they are versioned". The same basic properties, including `rdf:type`, are recommended for current terms and for term versions (the example version in 4.5.1 is `a rdfs:Property`). So the typing of both the term `bdqtest:69b2efdc-…` and its versions as `bdqffdq:Validation` follows the SDS. Properties "that extend the meaning of terms by introducing machine-computable entailments" SHOULD be in a vocabulary extension list, not with the basic properties (Section 9.6; question 14).
- *2.1.1.* Resources are identified by HTTP IRIs, so that representations can be retrieved.
- *Scope.* The SDS covers standards, documents, vocabularies, term lists, terms, and their versions. It says nothing about resources like a Test's Methods, Specifications, Arguments, information elements, and Policies, which are not terms.

**Steve Baskauf's description of rs.tdwg.org:**

- In [Understanding TDWG standards documentation](https://baskauf.blogspot.com/2019/10/understanding-standards-documentation.html) (2019), the CSV files in rs.tdwg.org are the authoritative metadata. Each directory of current terms has a `-versions` directory for their versions. "Whenever a new version of a term is generated, that should spawn a series of new versions up the standards hierarchy": a new modified date for the current term, a new version of its term list, a new version of the vocabulary. The same post says document versioning was not yet implemented in rs.tdwg.org; it has been since, in `docs-versions/`.
- rs.tdwg.org's [README of 2017-10-10](https://github.com/tdwg/rs.tdwg.org/blob/master/README-2017-10-10.md), Sections 1 and 2.2:
  - *The model.* It is the SDS model: versions are "snapshots", most properties of a current resource are shared by its most recent version, and "the *issued* date of the new version becomes the *modified* date of the current resource".
  - *The IRI patterns for versions:* `http://rs.tdwg.org/vvv/sss/version/ttt-yyyy-mm-dd` for terms, `http://rs.tdwg.org/vvv/version/sss/yyyy-mm-dd` for term lists, `http://rs.tdwg.org/version/vvv/yyyy-mm-dd` for vocabularies, and `http://www.tdwg.org/standards/nnn/version/yyyy-mm-dd` for standards.

**The rs.tdwg.org implementation** keeps two parallel structures:

- *Current to current.* `term-lists/term-lists-members.csv` links a current term list to its current terms; on rs.tdwg.org, `http://rs.tdwg.org/dwc/terms/` has `dcterms:hasPart <http://rs.tdwg.org/dwc/terms/acceptedNameUsage>`.
- *Version to version.* `term-lists-versions/term-lists-versions-members.csv` links each term list version to the term versions current on its date, and `vocabularies-versions/vocabularies-versions-members.csv` links each vocabulary version to its term list versions.
- *Versions only on change.* A version's members are not all new. On rs.tdwg.org, the term list version `http://rs.tdwg.org/dwc/version/terms/2023-09-13` has `dcterms:hasPart <http://rs.tdwg.org/dwc/terms/version/year-2023-06-28>`. A term gets a new version only when it changes, while its term list gets a new version in every release that changes any of its terms: Baskauf's cascade, as `process.py` implements it.

**Discrepancies between them:**

| | SDS | Baskauf, README 2017 | rs.tdwg.org as implemented |
|---|---|---|---|
| Term version IRI | 2.3.2: "typically" the resource IRI plus the date (`…/dwc/terms/MaterialSample-2014-10-23`, 4.5.3); 4.5.1 and 6.1: in a history term list (`…/dwc/terms/history/#recordedBy-2014-10-23`) | `…/vvv/sss/version/ttt-yyyy-mm-dd` | `…/terms/version/<local name>-<date>`; the SDS forms return 404 (10.9.6, question 16) |
| Document version IRI | 4.3.1: `http://rs.tdwg.org/dwc/2014-11-08/terms/guides/text` | not implemented (2019) | `docs-versions/` with dated IRIs of their own |
| Where versions belong | one history term list per term list (4.5.1, 6.1) | a `-versions` directory per directory of current terms | a dated term list version per release, with the term versions current on its date |
| Cascade of versions | implied by the model; not stated | stated | implemented for terms, term lists, and vocabularies |
| Resources that are not in the standards hierarchy | not covered | not covered | none so far: the BDQ Test graphs are the first case (generated files, 10.9.2) |

All of them agree on the model: a current resource with stable links, versions as snapshots, and links between versions. They differ on IRI forms. The one common point there is that versions are not in the namespace of the current terms. So a graph that links versions cannot be written with the current term list's prefix: `bdqtest:` names are for the current graph.

**The proposal for BDQ** applies that model to the elements of a Test. It is illustrated with `VALIDATION_COUNTRY_FOUND`, whose nodes are those of its current graph: Method `urn:uuid:04cee4e0-…`, Specification `urn:uuid:051f6ad7-…`, Argument `urn:uuid:3e00109a-…`, information element `urn:uuid:30db5994-…`, and Validation Policy `urn:uuid:0348eccf-…`.

1. *The current graph, the general form,* is returned by the Test's term IRI. Its links are between current resources:

   ```turtle
   bdqtest:69b2efdc-6269-45a4-aecb-4cb99c2ae134 a bdqffdq:Validation ;
       rdfs:label "VALIDATION_COUNTRY_FOUND" ;
       dcterms:modified "2025-03-07"^^xsd:date ;
       bdqffdq:hasDateLastUpdated "2024-08-19"^^xsd:date ;
       bdqffdq:hasActedUponInformationElement <urn:uuid:30db5994-81fa-4684-ac54-cfc226209d27> ;
       bdqffdq:hasCriterion bdqcrit:Found ;
       bdqffdq:hasDataQualityDimension bdqdim:Conformance ;
       bdqffdq:hasResourceType bdqffdq:SingleRecord .

   <urn:uuid:04cee4e0-0c83-40cc-8de2-e7391f0a97a9> a bdqffdq:ValidationMethod ;
       bdqffdq:forValidation bdqtest:69b2efdc-6269-45a4-aecb-4cb99c2ae134 ;
       bdqffdq:hasSpecification <urn:uuid:051f6ad7-1a4b-4e6c-8a1d-2af76de24848> .

   <urn:uuid:051f6ad7-1a4b-4e6c-8a1d-2af76de24848> a bdqffdq:Specification ;
       bdqffdq:hasExpectedResponse "EXTERNAL_PREREQUISITES_NOT_MET if …" ;
       bdqffdq:hasArgument <urn:uuid:3e00109a-13d3-416d-9a91-127c99b47473> .

   <urn:uuid:0348eccf-fc7f-49b3-88b6-1d911e98cbbb> a bdqffdq:ValidationPolicy ;
       bdqffdq:hasUseCase bdquc:Spatial-Temporal_Patterns ;
       bdqffdq:includedInPolicy bdqtest:69b2efdc-6269-45a4-aecb-4cb99c2ae134 .
   ```

   `dist/bdqtest.{ttl,xml,json}`, the graph of all current Tests, would be this form, and the documents' examples could again use `bdqtest:` names (SDS 2.3.1: cite and link the current resource).

2. *The versioned graph* is returned by a Test version IRI. Its links are between versions, and each element version `dcterms:isVersionOf` its current element. Below, element versions are written `Sv`, `Mv`, etc., for whichever identifiers are chosen (point 5):

   ```turtle
   <https://rs.tdwg.org/bdqtest/terms/version/69b2efdc-6269-45a4-aecb-4cb99c2ae134-2025-03-07>
       a bdqffdq:Validation ;
       dcterms:isVersionOf bdqtest:69b2efdc-6269-45a4-aecb-4cb99c2ae134 ;
       dcterms:issued "2025-03-07"^^xsd:date ;
       bdqffdq:hasDateLastUpdated "2024-08-19"^^xsd:date ;
       bdqffdq:hasActedUponInformationElement <IEv> .

   <Mv> a bdqffdq:ValidationMethod ;
       dcterms:isVersionOf <urn:uuid:04cee4e0-0c83-40cc-8de2-e7391f0a97a9> ;
       bdqffdq:forValidation <https://rs.tdwg.org/bdqtest/terms/version/69b2efdc-6269-45a4-aecb-4cb99c2ae134-2025-03-07> ;
       bdqffdq:hasSpecification <Sv> .

   <Sv> a bdqffdq:Specification ;
       dcterms:isVersionOf <urn:uuid:051f6ad7-1a4b-4e6c-8a1d-2af76de24848> ;
       dcterms:issued "2024-08-19"^^xsd:date ;
       bdqffdq:hasExpectedResponse "EXTERNAL_PREREQUISITES_NOT_MET if …" ;
       bdqffdq:hasArgument <Av> .
   ```

3. *Element versions only on change, cascading upward,* as rs.tdwg.org does for terms and term lists, and as Baskauf describes.
   - *Example.* Suppose a later release (hypothetical date 2027-01-15) changes only the default `bdqval:sourceAuthority` of `VALIDATION_COUNTRY_FOUND`. That gives:
     - a new Argument version;
     - so a new Specification version, whose `hasArgument` changed;
     - so a new Method version;
     - so a new Test version `…/version/69b2efdc-…-2027-01-15`, with `hasDateLastUpdated` 2027-01-15, because behavior changed (10.9.3);
     - and new versions of the `bdqtest` term list and vocabulary.

     The information element keeps its version. The 2025-03-07 graph is unchanged and still returned by its IRI.
   - *Methods.* A Method is the pairing of a Test and a Specification, so its versions follow the Test's versions one for one.
   - *Policies* are to Tests as term lists are to terms. In the general form, a Policy includes Test terms. A Policy version includes the Test versions current on its date, and its label ("(51) validations") belongs to that version.

4. *Citations of versions.*
   - Implementations cite the Test version on `DateLastUpdated` in `@ProvidesVersion` (10.9.5), and Annotations cite the source Test version. These are full IRIs, as in Darwin Core.
   - An `Implementation` `bdqffdq:usesSpecification` a Specification. With versioned Specifications, it would name the Specification version it implements. This would correct the Implementer's Guide's Annotation example, whose object of `usesSpecification` is a Test version (Section 13).

5. *The identity of element versions* (open until decided 2026-11-14, below). The SDS model needs each element to have a current identity and versions that can be traversed (2.3.2), and its resources are identified by HTTP IRIs (2.1.1). With `urn:uuid:` identifiers (10.6) there are two options:
   - **(a) A new `urn:uuid:` for each element version,** recorded in the GUID table of the release that creates it, with `dcterms:isVersionOf` the element's current `urn:uuid:`. This stays within the decision of 10.6, but neither can be dereferenced, so the versions can be traversed only within the graphs that contain them.
   - **(b) Resolvable IRIs following rs.tdwg.org's pattern for terms,** for example `https://rs.tdwg.org/bdqtest/specification/051f6ad7-1a4b-4e6c-8a1d-2af76de24848` and `https://rs.tdwg.org/bdqtest/specification/version/051f6ad7-1a4b-4e6c-8a1d-2af76de24848-2024-08-19`. This is the reading the SDS favours. It reopens 10.6 and question 5, with the effects listed there (about 730 more IRIs to keep stable, version, and route).

   The UUIDs stay the same in either case: they identify the current elements.

   *Decided 2026-11-14: (b).* The structural nodes get resolvable rs.tdwg.org IRIs for the current elements and their versions, with the UUIDs as local names. Still open, and needing the rs.tdwg.org maintainers' agreement: the IRI pattern (the form above follows rs.tdwg.org's pattern for terms and versions), the datasets and routes, and whether the `urn:uuid:` values are kept as links (for example `owl:sameAs`) for identifiers already in use (10.6).

   *Decided 2026-11-14, further:*
   - **The elements are term lists of the `bdqtest` vocabulary, processed by `process.py`** (option P): fully in the rs.tdwg.org infrastructure, with its versions, version links, status, cascade to term list and vocabulary versions, and its generic routes `/{vocabulary}/{namespace}/{local name}` and `/{vocabulary}/{namespace}/version/{local name}-{date}`. The alternative, generated files with lookup tables and new routes (option F), was rejected.
   - **Namespaces, with full words rather than abbreviations:** `https://rs.tdwg.org/bdqtest/method/`, `…/bdqtest/specification/`, `…/bdqtest/argument/`, `…/bdqtest/informationelement/`, and `…/bdqtest/policy/`. Policies are under `bdqtest`, not `bdquc`, to keep the properties of the Test graphs out of the `bdquc` controlled vocabulary.
   - **`owl:sameAs` to the bare `urn:uuid:` values,** for each element and for each Test (`bdqtest:<uuid> owl:sameAs <urn:uuid:<uuid>>`). This keeps the identifiers already in use linked, and helps implementations that identify Tests by bare UUID (`@Provides`).
   - **The bibliographic resources stay as they are:** their external URLs, or `urn:uuid:` for the three without one.
   - **Prefixes include `test`:** `bdqtestmethod`, `bdqtestspecification`, `bdqtestargument`, `bdqtestinformationelement`, and `bdqtestpolicy`. These also name the release-input files and the databases.
   - **HTML redirects to the context of the Test.** The elements are not interpretable without the Test they belong to. So an element IRI requested as HTML redirects to its Test's anchor in the `bdqtest` List of Terms, for the Methods, Specifications, and Arguments, each of which belongs to one Test. That needs a per-IRI redirect, because the generic redirect in `html/redirects.csv` appends the element's own local name. The redirect table of the extension term list (`term-lists/term-lists-redirects.csv`, Section 9.6) is the precedent. Element versions get rs.tdwg.org's own version pages, as the `bdqtest` versions do.
   - **Policies and information elements, which do not belong to one Test.** A Policy redirects to the anchor of its Use Case in the `bdquc` List of Terms: a Policy links out to the Tests for a Use Case, and from a Policy node there is no direct route to the related Policies. An information element (99 of 148 are shared between Tests) is not redirected: rs.tdwg.org serves its own term page.
   - **Definitions.** SDS 4.5 only recommends a definition (`rdfs:comment`), and the Methods, Specifications, and Arguments redirect to their Test, so they get no definition where none exists; the Specifications keep their `dcterms:description`. The information elements, whose pages are delivered and viewed, get definitions (`rdfs:comment` and `skos:definition`, as for the Tests).
   - **The Method and Specification UUIDs come from the GUID table.** In `bdqtest_term_versions.csv`, and so in rs.tdwg.org's `bdqtest.csv`, the `methodGuid` and `specificationGuid` columns of 144 multi-record Measures carry the UUIDs of the single-record Test they aggregate, so the same UUIDs appear on three rows. The graph is right, because it takes them from `TG2_tests_additional_guids.csv`, where each is unique. The columns are corrected from the table in the rs.tdwg.org inputs, and in this repository's copy through the baseline export.

6. *Placeholder history on the review site.* The GUID tables have no history before 2026-11-12 (Section 8.5). Each element would get one version, dated by the earliest Test version that includes it. The exceptions are the elements changed on 2026-11-12, the counting Measures (10.9.7). Real element histories start with the first release after this one.

**Work** (*done 2026-11-14*, see Status; still open: kurator-ffdq, for draft RDF):

- In rs.tdwg.org:
  - `bdqtest_rdf.py` and `bdqtest_graphs.py`: the two forms, and element versions in the GUID tables, as a column or a table of element versions;
  - reprocessing of the Test graphs, a Docker check, and the redeployment of bdq-public-review.rs.tdwg.org;
  - "Changing a Test" in `process/bdq-revisions/README.md`.
- In this repository: `dist/bdqtest` in the general form, then the examples and SPARQL in the documents (Supplement 2.4.1 reads the Test node as the "Term Version IRI"), and the maintenance README.
- Elsewhere: kurator-ffdq, for draft RDF.

The switch of `dist/bdqtest` to rs.tdwg.org's builder (Section 13) was held until this was decided; *done 2026-11-14*, in the general form (Status, below).

*Status (2026-11-14): implemented on the rs.tdwg.org branches, and pushed and deployed (`bdq` `92265b01`, `561c701a`).*

- *`bdq-source`:*
  - `9ca24ffb`: `process.py`, so a Vocabulary can create several Term Lists in one release. The namespaces are processed one at a time, and the Vocabulary version was reconciled with Term Lists not yet created, so the first release failed. Only releases that failed before are affected (question 19).
  - `b9db07de`: `restxq.xqm`, two opt-in mechanisms:
    - a per-dataset HTML redirect table, `<dataset>/<dataset>-redirects.csv`, in which an empty redirect gives rs.tdwg.org's own term page;
    - linked tables with `link_property` `null`, which give forward links only (`includedInPolicy`, `composedOf`), since `bdqffdq` has no inverse properties.
  - `d26c9ea7`: the scripts and README:
    - `bdqtest_elements_to_rs.py` derives the element rows from the Test rows and GUID tables of each release with the pinned builder. The element rows are not edited by hand.
    - `bdqtest_graphs.py` writes the current graph of each Test term, the versioned graph of each Test version, the linked tables, and the redirect tables.
  - `6ceafc8a`: the derived inputs. Elements and versions: Arguments 63 and 63, Specifications 254 and 258, information elements 148 and 149, Methods 254 and 511, Policies 16 and 154. The Test rows' `methodGuid` and `specificationGuid` are corrected from the GUID table for 144 multi-record Measures.
- *`bdq`:* `833cd0bc` reverts the previous output, `9206b39b` merges, and `92265b01` holds the output of the whole sequence.
- *Checks:*
  - The shared tables gain BDQ rows only; no row is changed or removed.
  - The current graphs of the 254 Tests together equal the current graph of all current Tests (9,406 triples).
  - A local image of the same output:
    - element terms and versions are isomorphic in Turtle, RDF/XML, and JSON-LD;
    - a Policy gives its 51 `includedInPolicy` Tests;
    - HTML: Methods, Specifications, and Arguments redirect to their Test's anchor, Policies to their Use Case's anchor, and an information element gets its own page with its generated definition;
    - `dwc` and the other BDQ vocabularies are unchanged;
    - `index/dereferencing-test.py` reports no errors (1,020 requests).
- *In this repository,* the baseline export from `92265b01` changes only the 144 `MethodGuid` and `SpecificationGuid` values of `bdqtest_term_versions.csv`, and `dist/bdqtest`, which is now in the current form. The audits pass. Four SPARQL queries of the Supplement return no rows, because they were written for the Test version as the Test node: lines 342 (`dcterms:issued`), 393 and 627 (Section 2.4.1, `dcterms:isVersionOf`), and 463 (the Specification as `urn:uuid:`). *Done the same day:*
- *rs.tdwg.org:* `bd1a60f4` on `bdq-source` makes each Test and element in the current form state `dcterms:hasVersion` its most recent version and `dcterms:modified` that version's date (SDS 2.3.2, 4.3; decided 2026-11-14). On `bdq`, `561c701a` regenerates the 254 current Test graphs; the version graphs are unchanged.
- *This repository, exported from `561c701a`:*
  - The four Supplement queries now traverse the current form: 342 uses `dcterms:modified`, 393 selects the Tests and their UUIDs, and 463 and 627 (2.4.1) follow `dcterms:hasVersion`.
  - In the 2.4.3 competency question and the query from a Response, an Implementation `usesSpecification` a Specification version, reached by `dcterms:hasVersion`, and the description is `dcterms:description` (the queries had `rdfs:comment`, which a Specification does not have).
  - The Annotation examples cite Specification versions: the Supplement's (3.8) and the Implementer's Guide's, which had named a Test version.
  - The examples of a Test's graph in the Fitness For Use Framework Ontology guide (Section 2.6, and the multi-record Measure) and the `bdqtest` guide (RDF/XML) are in the current form, with `owl:sameAs` the `urn:uuid:` values. Every triple of the two Turtle examples (63 and 20) is in `dist`.
  - The `bdqtest` List of Terms header names `rdf:about` the Term IRI and `dcterms:hasVersion` the Term Version IRI. The List of Terms finds each Test's Method by the term.
  - The Tutorial's example Term IRI no longer contains `version/`.
  - The audits and all 21 SPARQL queries pass, and the 2.4.3 question returns its example row on `dist` plus the Annotation example.
  - The List of Terms showed the Methods and Specifications as `urn:uuid:` values, from the CSV's GUID columns. *Done 2026-11-14* (`a98a5b65`): it shows and links the Method and Specification IRIs.

---

## 11. Metadata records for the human-readable documents

Every human-readable component of a TDWG standard is a document in the TDWG hierarchy (a part of the standard, alongside its vocabularies), with a permanent IRI that dereferences through rs.tdwg.org. `html/restxq.xqm` serves documents from the `docs` and `docs-versions` datasets (route `/{vocab}/doc/{local-id}` and `/{vocab}/doc/{local-id}/{date}`), redirecting browsers to the document's `browserRedirectUri` and returning RDF metadata otherwise.

*Revised 2026-11-12.* This section was written for the workflow before the release-level `process.py` (Section 8.2), in which each document was processed separately by `tdwg_docs_metadata_update.py` from per-document YAML files. That workflow is gone; Sections 11.1, 11.2, and 11.4 now describe the current one.

### 11.1 What a document record consists of

- `docs/docs.csv`: one row per document (`documentTitle`, `current_iri`, `doc_created`, `doc_modified`, `publisher`, license, `citation`, `creator`, `comment`, `accessUrl`, `browserRedirectUri`, `dcterms_isPartOf` (the standard IRI), `abstract`);
- `docs-versions/docs-versions.csv`: one row per version, with `version_iri` = `current_iri` + issue date;
- `docs/docs-authors.csv` and `docs-roles/docs-roles.csv`: contributors, their roles, ORCIDs, and affiliations;
- `docs/docs-formats.csv`: the media type and URL of the source file (e.g. the raw Markdown).

All of these are written by `process.py` from the `documents` array of the release `config.yaml` (`process/process-vocabulary.md`, Sections 3.3 and 3.4): one entry per document of the standard, with its `document` IRI, its metadata (`documentTitle`, `abstract`, `creator`, `mediaType`, `accessUrl`, `browserRedirectUri`; common values in `document_defaults`), and its `contributors`. `dcterms_isPartOf` is the standard IRI, and the dates come from the release. The `documents` array lists every current document of the standard, not only those changed in the release. A document that is new in a release gets its first version in that release; an existing document other than a List of Terms gets a new version only when the release marks it `modified: true`. The seven Lists of Terms are already declared this way (Section 8.2.1).

### 11.2 What BDQ already has

BDQ keeps a `document_configuration.yaml` in the old rs.tdwg.org format for each document, in `tg2/_build_review/templates/*/` (e.g. `templates/guide/bdqtest/document_configuration.yaml`), and one shared `tg2/_build_review/authors_configuration.yaml`. They are converted into `documents` entries, as was done for the Lists of Terms (`process/bdq-revisions/bdq_to_rs.py`), with these changes:

- `current_iri` becomes the `document` IRI decided in Section 11.3;
- `dcterms_isPartOf` (`http://example.org/to_be_determined` in the drafts) is dropped: `process.py` sets the standard IRI, `http://www.tdwg.org/standards/YYY` for the review;
- `browserRedirectUri`: the provisional `/draft/` URL on `bdq.tdwg.org`, as for the Lists of Terms; the final URL is open (Section 15);
- `accessUrl`: the raw Markdown URL in tdwg/bdq;
- `doc_created` and `doc_modified` are dropped: `process.py` sets them from the release;
- contributors: all BDQ documents currently share one author list, converted from `authors_configuration.yaml`; documents with different authors or roles get their own `contributors`.

The `bdquc` List of Terms was titled "BDQ Use Case Controlled Vocabulary", without "List of Terms", unlike the other six. *Corrected 2026-11-12* in the rs.tdwg.org inputs (`bdq-source` `4d70b833`) and in `tg2/_build_review/templates/list/bdquc/document_configuration.yaml`; the published document's heading changes with the next build.

### 11.3 Document IRIs

*Decided 2026-11-12* (scheme B): a document about one vocabulary has its IRI under that vocabulary, `https://rs.tdwg.org/{vocabulary}/doc/{name}/`, as the Lists of Terms already do (`https://rs.tdwg.org/{vocabulary}/doc/list/`, decided 2026-11-09); a document about the standard as a whole has its IRI under the standard's abbreviation, `https://rs.tdwg.org/bdq/doc/{name}/`. All are `https`.

| Document | Source in this repository | Document IRI |
|---|---|---|
| The BDQ Standard (landing page) | `tg2/_review/index.md` | not a document: covered by the standard record `http://www.tdwg.org/standards/YYY`, as for other TDWG standards |
| Fitness For Use Framework Ontology | `docs/bdqffdq/index.md` | `https://rs.tdwg.org/bdqffdq/doc/ontology/` |
| Fitness For Use Framework Ontology Vocabulary Extension | `docs/extension/bdqffdq/index.md` | `https://rs.tdwg.org/bdqffdq/doc/extension/` |
| Fitness For Use Framework Ontology: Concepts and Use | `docs/guide/bdqffdq/index.md` | `https://rs.tdwg.org/bdqffdq/doc/guide/` |
| BDQ Tests: Concepts and Use | `docs/guide/bdqtest/index.md` | `https://rs.tdwg.org/bdqtest/doc/guide/` |
| Quick Reference Guide | `docs/terms/bdqtest/index.md`, with its supporting pages | `https://rs.tdwg.org/bdqtest/doc/qrg/` |
| BDQ Implementer's Guide | `docs/guide/implementers/index.md` | `https://rs.tdwg.org/bdq/doc/implementers/` |
| BDQ User's Guide | `docs/guide/users/index.md` | `https://rs.tdwg.org/bdq/doc/users/` |
| Guide to Marking and Identifying Synthetic and Modified Data | `docs/guide/synthetic/index.md` | `https://rs.tdwg.org/bdq/doc/synthetic/` |
| BDQ Supplemental Information | `docs/supplement/index.md` | `https://rs.tdwg.org/bdq/doc/supplement/` |
| Tutorial: From Use Case to Test | `docs/tutorial/index.md` | `https://rs.tdwg.org/bdq/doc/tutorial/` |
| Lists of Terms (7) | `docs/list/{vocabulary}/index.md` | `https://rs.tdwg.org/{vocabulary}/doc/list/` (decided 2026-11-09, Section 8.2.1) |

Reasons: it is consistent with the Lists of Terms decision; the path says which vocabulary a document is about, so short names such as `guide` can repeat (as `ac/doc/guide/` does) without names that encode the kind of document; it needs no new routes, since every IRI has one name segment after `doc/` (`restxq.xqm` treats a second segment as a version date); and it follows the `docs/list/`, `docs/guide/`, `docs/extension/` layout of the published documents. Existing TDWG standards put all their documents under the standard's abbreviation (Darwin Core: 12 documents under `dwc/doc/`, including per-vocabulary Lists of Terms such as `dwc/doc/doe/`; Audiovisual Core: 10 under `ac/doc/`); BDQ's per-vocabulary documents depart from that, as its Lists of Terms already do.

These IRIs do not collide with the vocabulary and term list IRIs: the ontology document is distinct from the ontology `https://rs.tdwg.org/bdqffdq/` (the vocabulary IRI, Section 9.5), and the Vocabulary Extension document from the extension term list `https://rs.tdwg.org/bdqffdq/extension/` (Section 9.6), whose HTML representation it is (SDS 3.3.3), just as a List of Terms is distinct from its term list.

*Also decided 2026-11-12:*

- **The Quick Reference Guide is one document.** Its term descriptions page (`bdqtest_qrg_term_descriptions.md`) and its index pages (`qrg_index_by_dimension.md`, `qrg_index_by_ie_actedupon.md`, `qrg_index_by_ie_class.md`, `qrg_index_by_usecase.md`, `qrg_multirecord_index.md`) are supporting parts of it, not separate documents.
- **The index of normative sections** (`docs/normative_index.md`) is not a document of the standard: it is an artifact that helps development and review.
- **On the review site, each document has only its latest version**, not placeholder versions from draft dates as the terms have (Section 8.5). The Lists of Terms keep the versions that the release sequence gives them. *Revised 2026-11-13:* the ten other documents are first issued in a release of their own, `bdq-revisions-2026-11-13`, so they are created and have their first version on 2026-11-13; rs.tdwg.org (`bdq-source` and `bdq`) is the source of truth for that date. *Since release 2026-11-15* (`bdq-source` `eb0bf264`, `bdq` `37ad1f72`, committed, not yet pushed), documents changed in a later release get further versions as usual (Section 11.4, step 3): the Quick Reference Guide has versions 2026-11-13 and 2026-11-15.

Document version IRIs are `{document IRI}{YYYY-MM-DD}`, e.g. `https://rs.tdwg.org/bdq/doc/supplement/2026-11-13`. Like the List of Terms IRIs, they are baked into records by `process.py`, so they must not change after ratification.

### 11.4 Processing steps

1. Convert each document's `document_configuration.yaml` and the shared contributors into a `documents` entry (Section 11.2), with the IRI from Section 11.3, in the 2026-11-09 release `config.yaml` on `bdq-source` (*revised 2026-11-13:* declared in the 2026-11-13 release instead) (review only: a conversion script, like `bdq_to_rs.py`, and afterwards the entries are edited in place). *Done 2026-11-12:* `process/bdq-revisions/bdq_docs_to_rs.py` (`bdq-source` `94c6196e`) declares the ten documents other than the Lists of Terms. `accessUrl` and `browserRedirectUri` are derived from each document's published location (the `/draft/` pages, provisional), and the publisher and license come from `document_defaults`, as for the Lists.
2. Process the release sequence on `bdq` (Section 8.5); the documents get their first version in the 2026-11-09 release. The standard version of 2026-11-09 lists them as parts. *Done 2026-11-12* (`bdq` `10172532`, a same-release rerun of 2026-11-09): only the document tables and the standard's parts changed; deployed on bdq-public-review.rs.tdwg.org, where each document IRI and its 2026-11-09 version return RDF and redirect HTML requests to the published page. *Revised 2026-11-13* (Section 8.7, status): the documents are first issued in release 2026-11-13, whose standard version lists them as parts; their 2026-11-09 versions no longer exist.
3. In later releases, mark a document `modified: true` when it changes; a release that changes the `bdqffdq` axioms also marks the Vocabulary Extension document (Section 9.6). *First done in release 2026-11-15* for the Quick Reference Guide, with `bdq_new_release.py --modified-document` (Section 13.1).
4. The document IRIs are `https`. The document handlers in `restxq.xqm` find the scheme of an IRI from the data (`page:canonical-iri` tries `http`, then `https`), not from a list of vocabularies, so the `bdq/doc/` IRIs need no change; checked 2026-11-12.
5. In this repository, the build writes the IRIs into each document's header ("This version", "Latest version", "Previous version", citation). *Done 2026-11-12* (option (a), decided 2026-11-12): `current_iri` in each `document_configuration.yaml` is the document IRI, and the version cited ("This version", "Date version issued", citation year, "Previous version") is the latest version of the document in rs.tdwg.org's `docs-versions/docs-versions.csv`, read from the `bdq` branch for the review (`function_lib.rs_document_version`; `master` after ratification), rather than `doc_modified`, which named versions that do not exist in rs.tdwg.org. A document without versions there falls back to `doc_modified`. *Done 2026-11-13* (`eecda4ed`): the rest of the header and footer metadata also come from rs.tdwg.org. `function_lib.rs_document_metadata` reads `docs/docs.csv` and `docs/docs-authors.csv` from the same branch, and their values replace those of the document's `document_configuration.yaml` (title, abstract, creator, publisher, licence, comment, standard, created and modified dates, access and redirect URLs) and of `authors_configuration.yaml`. Authors and contributors keep rs.tdwg.org's order and roles: authors (`contributor_role` `author`) are shown in the documents, and other contributors are in the metadata only. The landing page takes its created and modified dates from `standards/standards.csv` (created 2022-03-25, the first release of the sequence; accepted 2026-11-13); its authors, and values rs.tdwg.org does not hold (the Quick Reference Guide's maintainer, `mediaType`), stay local. A document not in rs.tdwg.org keeps its local values, with a warning. Compared with the YAML, the documents now cite the `https` licence URL, the standard IRI instead of `http://example.org/to_be_determined`, and rs.tdwg.org's created dates (the Lists of Terms the dates the release sequence gives them, e.g. 2024-09-30 for `bdqdim`); the authors are unchanged. The Darwin Core build does the same (`load_document_metadata` in tdwg/dwc `build/dwcterms.py`), but stops with an error when a document is missing. The documents change with the next full build.
6. Add each document to `index/dereferencing-test.py`, and check that the HTML redirect goes to the published page. *Not needed:* the script tests every document in `docs/docs.csv`, BDQ's included (run 2026-11-14 and 2026-11-15 with no errors); the HTML redirect target is recorded, not followed.

---

## 12. Concrete change list per file in rs.tdwg.org

*Rewritten 2026-11-15 as implemented: `bdq-source` compared with rs.tdwg.org `master`.* The list as planned in Sept 2026 is in [Superseded analysis](#superseded-analysis), item S9.

### 12.1 Created by `process.py` for the BDQ term lists

For each of the term lists `bdqdim`, `bdqenh`, `bdqcrit`, `bdquc`, `bdqval`, `bdqffdq`, `bdqtest`, and the five `bdqtest` element term lists (`bdqtestmethod`, `bdqtestspecification`, `bdqtestargument`, `bdqtestinformationelement`, `bdqtestpolicy`): the `<db>/` and `<db>-versions/` directories with core CSV, `constants.csv`, `namespace.csv`, `-column-mappings.csv`, `-classes.csv`, `-replacements*.csv`, and `linked-classes.csv`; rows in `index/index-datasets.csv`, `term-lists/term-lists.csv` (and versions/members tables), `vocabularies/`, `vocabularies-versions/`, `standards/`, `standards-versions/`, `docs/`, `docs-versions/`, `decisions/`, and `html/redirects.csv`. For the `bdqffdq` extension term list: rows in `term-lists/term-lists.csv` and its versions tables, `term-lists/term-lists-axioms.csv`, `term-lists/term-lists-redirects.csv`, `bdqffdq/bdqffdq-axioms.{ttl,rdf,jsonld}`, and `bdqffdq/axioms-versions/`.

Written after processing by `process/bdq-revisions/bdqtest_graphs.py`: `bdqtest/graphs/` (the current graph of each Test and the graph of each Test version), `bdqtest/bdqtest-graphs.csv`, the linked tables of the element term lists, and `<dataset>/<dataset>-redirects.csv`.

### 12.2 Hand-edited inputs

- `process/bdq-revisions/bdq-revisions-YYYY-MM-DD/` (54 release directories): one release-input CSV per namespace, `config.yaml` (with the document declarations, Section 11), `mappings/<dataset>/` (the BDQ column mappings and `namespace.csv`), `bdqtest-graph-inputs/` (the `bdqtest` GUID tables, where they change), and `bdqffdq-axioms.ttl` (Sections 8.2, 9.5, 10.9.2). The `bdqtest` element rows are derived, not edited (`bdqtest_elements_to_rs.py`).
- BDQ scripts in `process/bdq-revisions/`: the review-only converters (`bdq_to_rs.py`, `bdqffdq_to_rs.py`, `bdqtest_to_rs.py`, `bdq_docs_to_rs.py`, `bdq_split_by_date.py`), the `bdqtest` steps (`bdqtest_columns.py`, `bdqtest_rdf.py`, `bdqtest_elements_to_rs.py`, `bdqtest_graphs.py`), the migration tool `bdq_new_release.py` (Section 13.1), and `README.md`.
- Opt-in tables in `html/`: `sds-version-iri-redirects.csv` (Section 10.9.6), `review-banner.csv` and `review-links.csv` (12.4).

### 12.3 `process/process.py` and new modules

- the canonical protocol per vocabulary (`231e8a2c`, Section 7.4);
- `--config` (`7772340a`) and optional `standard_status` and `standard_category` (`2e42cc7d`), Sections 8.2, 8.2.1;
- same-release reruns of term lists and documents the release creates (`7f0120b9`, Section 8.3, question 12);
- same-release reruns that give a term a different version: the target term list version's members are regenerated in full, not added to the earlier run's (`1fed8f73`, Section 8.3, question 12);
- vocabulary extension term lists, in `process/extension_lists.py` (`05e5cd69`, `d7cc3f8e`, `5946a6a0`, `7ad0c5bf`, `4e6ccaef`; Section 9.6, question 15);
- the Standard version for a release that versions only Documents (`88fe9863`, upstream as `d9706033`, question 17);
- several Term Lists of one Vocabulary in one release (`9ca24ffb`, question 19);
- the ontology generator `process/build_ontology.py`, documented in `process/process-ontology.md` (`8ffe39b5`; `rdflib` added to `process/requirements.txt`), Section 9.5;
- `versions_uri` of new term lists written as the base of the version IRIs (`…/version/terms/`), not the first version's IRI, in `process.py` and `process/extension_lists.py` (`bdq-source` `c9110055`), with the one-time fix of the 13 BDQ rows already written, `process/bdq-revisions/bdq_fix_versions_uri.py` (`bdq` `2cb6d26f`; not yet pushed). Since `91a2e897` (2022) `process.py` had written the first version's IRI, so the term list pages showed "This version" with two dates run together (`…/bdqval/version/terms/2026-04-222026-11-12`); 17 non-BDQ term lists on production show the same problem: reported as tdwg/rs.tdwg.org#624 (2026-11-15), with the `process.py` change and the correction of the 17 rows proposed for `master` in tdwg/rs.tdwg.org#625 (2026-11-16).

### 12.4 `html/restxq.xqm` and `html/html.xqm`

- `page:canonical-iri` in the document, vocabulary, and term list handlers and their version handlers, so each resolves to whichever scheme is recorded; `html.xqm`'s term version test and vocabulary version IRI scheme-aware (`231e8a2c`, Section 7.4).
- JSON-LD: repeated properties as arrays (`fcac8741`, tdwg/rs.tdwg.org#619 and #621, question 11).
- The extension term list's axioms appended to its RDF (`term-lists/term-lists-axioms.csv`, `page:with-axioms`) and its browser redirect (`term-lists/term-lists-redirects.csv`) (Section 9.6).
- A resource's graph file appended to its RDF through a `<dataset>-graphs.csv` lookup table, and the opt-in SDS-form version IRI redirect (`8a2b01cf`, `413f54cb`; Sections 10.9.2, 10.9.6). No new route was needed for the whole `bdqffdq` ontology (a BDQ build artifact, Section 6.4) or for the `bdqtest` graphs.
- Per-dataset HTML redirect tables and linked tables of forward links only (`b9db07de`, Section 10.9.9).
- `html.xqm`: Definition and Type on term pages from the column mappings, for `https` vocabularies (`b3a52df4`, `5ddd9c3c`; question 18).
- Review banner, *done 2026-11-15* (`bdq-source` `4f876f71`, `6712c6df`; `bdq` `8cc43bd8`): `html/html.xqm` adds a review banner ("⚠️ Under Review", a warning box below the navigation bar) to the HTML pages that rs.tdwg.org generates for a resource whose IRI starts with a prefix listed in the opt-in table `html/review-banner.csv` (`iri_prefix,banner`): `https://rs.tdwg.org/bdq` and `https://rs.tdwg.org/version/bdq`, so the term version, term list, term list version, vocabulary, and vocabulary version pages of the BDQ vocabularies. Without the table, or for other IRIs, the pages are unchanged. Current BDQ term pages and the extension term list redirect to the review documents on bdq.tdwg.org, which have their own banner. **On ratification, before BDQ goes to production (`master`), disable the banner:** remove the BDQ rows from `html/review-banner.csv` (or the file), and either leave the general mechanism for the maintainers to keep as an opt-in or drop `html:review-banner` and the IRI argument of `html:generate-header` from the change proposed for `master`.
- Host-relative links, *done 2026-11-15* (`bdq-source` `e55739c4`; `bdq` `9f2301cd`, not yet pushed): `html:review-links` in `html/html.xqm`, applied by `html/restxq.xqm` to every HTML page that rs.tdwg.org generates, makes a link whose target starts with a prefix in the opt-in table `html/review-links.csv` (`https://rs.tdwg.org/bdq`, `https://rs.tdwg.org/version/bdq`) host-relative (`/bdqval/terms/`), so that on bdq-public-review.rs.tdwg.org the links are followed there while their text shows the IRI. **On ratification, remove it together with the banner.**

### 12.5 `index/dereferencing-test.py`

*Done:* accepts `https://rs.tdwg.org/` URLs (Section 7.4). No BDQ examples need to be added: the script tests the first row of every dataset in `index/index-datasets.csv` and every document in `docs/docs.csv`, BDQ's included. *Done 2026-11-16* (`bdq-source` `8b3cc141`): a check that each vocabulary's RDF describes its example resource by its IRI with its own scheme (`scheme-check-results.csv`); against a local image of `bdq`, 91 of 91 (67 `http`, 24 `https`).

### 12.6 Documentation in rs.tdwg.org

*Done:* `process/process-vocabulary.md` records the per-vocabulary protocol rule (Section 3.3), `--config`, and the ontology step (referencing `process/process-ontology.md`); `process/bdq-revisions/README.md` describes the BDQ releases, the `bdqtest` steps, and "Changing a Test". *Done 2026-11-16* (`bdq-source` `8b3cc141`): `README.md` describes the per-vocabulary choice of `http` or `https` and where the BDQ work is; `process/process-ontology.md` Section 5.3 says that the Vocabulary Extension document is a document record (since 2026-11-13, Section 9.6), to be marked modified when the axioms change.

### 12.7 No change needed

`index/load-db-from-github.py`, `docker/`, and `Dockerfile` are unchanged from `master`; BDQ CSV headers are valid XML names and datasets follow the standard layout.

---

## 13. Changes needed in `tdwg/bdq`

*Status 2026-11-16.* Open items first; then the completed ones, each marked **Done** with its date, and their history. Steps that belong to ratification are in Section 13.2.

- **Open:** validation data dataID 521 (*Solanum centrale* 'Desert Tang', #70) cannot run: every API under biodiversity.org.au (APNI) answers automated requests with an AWS WAF captcha (HTTP 405). The ALA name-matching service answers but matches only the species for this cultivar; whether the NSL offers an API route for automated clients is open (details in the tdwg/bdq#346 item below). The Implementer's Guide, Section 8.1, notes that the validation data's hard-coded values depend on external authorities and need regular review.
- **Open, outside BDQ for now, tdwg/bdq#29:** ISSUE_ANNOTATION_NOTEMPTY. Its Examples and validation data treat annotations as data passed in, while its Expected Response consults an annotation system, and `bdqval:annotationSystem`'s default names no system that can be queried, so an implementation returns EXTERNAL_PREREQUISITES_NOT_MET. *Decided 2026-11-16:* the Test definition, `bdqval:annotationSystem`, and the validation data stay as they are (the default explicitly names no system that can be queried) until a change of the default source authority is approved on tdwg/bdq#29. The desired path, which needs that approval: make AnnoSys the default source authority of `bdqval:annotationSystem`, drop the statement that no such system exists, and add validation data rows that work with AnnoSys. Meanwhile the implementation internals are developed outside BDQ, in `rec_occur_qc`, and, once shown to work, mentioned on tdwg/bdq#29 in support of that change. On 2026-11-16 the comment on tdwg/bdq#29 was revised to state the two problems (the alignment of the terms: `oa:hasTarget` and the empty target; and a system to test against, AnnoSys in place of "W3C Web Annotation"), and the specific proposals were posted (https://github.com/tdwg/bdq/issues/29#issuecomment-6927519012): the Expected Response with the empty-target case, AnnoSys as the default, the `bdqval:annotationSystem` definition, Notes, Examples, and eight validation data rows from the AnnoSys test cases of `rec_occur_qc`. *Decided 2026-11-16:* that these validation rows depend on live services (GBIF and AnnoSys) is acceptable for the current state of the Test validation data. A fix put in place earlier the same day (rs.tdwg.org release 2026-11-16, a static annotation collection in the Implementer's Guide as the annotation system of the validation data) was withdrawn: `bdq-source` `7092acc6`, `bdq` `f4f47e9a`/`48add435` (the `bdq` tree is again that of `6a9454d9`); in this repository the validation data, the Implementer's Guide, and the generated copies are back to their earlier state, and `annotation_test_fixture.jsonld` is removed. *Explored:* AnnoSys (BGBM, integrated with GBIF occurrence pages; https://annosys.bgbm.fu-berlin.de/) as a `bdqval:annotationSystem`. As checked on 2026-11-16 it is live and public (803 records, 853 annotations, the latest from 2026), stores W3C Open Annotation data, and has RESTful services (https://wiki.bgbm.org/annosys/index.php?title=TechnicalDocumentation, Section 11.3): `GET https://annosys.bgbm.fu-berlin.de/AnnoSys/services/records/<institution>/<collection>/<catalogue number>/annotations` (each URL-encoded) returns JSON with `hasAnnotation` (true or false), `size`, and the annotations (annotator, time, motivation), and `"record": "not found"` for an unknown record. Records are identified there by the triple ID (e.g. `B` / `Herbarium Berolinense` / `B -W 20363 -01 0`), not by an IRI; an annotation's `oa:hasTarget` is a specific resource whose `oa:hasSource` is AnnoSys's stored copy of the record (`…/AnnoSys/repository/<uuid>`), which carries the record's own IRI as `unitGUID` and `recordURI` (e.g. `https://herbarium.bgbm.org/object/BW20363010`), but no lookup by that IRI is documented, and the SPARQL endpoint the annotations refer to (`…/AnnoSys/repository/sparql`) returned HTTP 500. So AnnoSys can answer the Test for a record given its triple ID, which would mean consulting `dwc:institutionCode`, `dwc:collectionCode`, and `dwc:catalogNumber` beside `oa:hasTarget` (a change to the Test's information elements), or for a record IRI if BGBM offers a lookup by `unitGUID`/`recordURI` or a working SPARQL endpoint. *Implemented 2026-11-16 in `rec_occur_qc`, outside BDQ, without changing the Test or its API:* with `bdqval:annotationSystem` = `AnnoSys`, the identifier used for this annotation system (its service base IRI, `https://annosys.bgbm.fu-berlin.de/AnnoSys`, is also accepted), the implementation looks the record's IRI up in GBIF (occurrences with that `dwc:occurrenceID`, or a GBIF occurrence IRI) for its Darwin Core triplets and asks AnnoSys whether it holds annotations of a record with any of them; tested live with an annotated Berlin herbarium specimen (`https://herbarium.bgbm.org/object/BW20363010`, POTENTIAL_ISSUE) and, not annotated, a Smithsonian NMNH bird and an MCZ mollusc (NOT_ISSUE). (GBIF's experimental rule-based annotations on labs.gbif.org are a different thing: rules over taxa and areas, not annotations of records.) Its `@ProvidesVersion` stays the Test's current version; the default and any other value give EXTERNAL_PREREQUISITES_NOT_MET, as the Test defines.
- **Open (Section 13.1):** migration on acceptance for changes other than Test rows (the other vocabularies, the GUID tables, the axioms), and exporting `bdq_usecase_builder`'s new Use Cases and Tests as proposal rows.

- **Done** (2026-11-14): The term-version files, the GUID tables, and the ontology are read-only exports from rs.tdwg.org, not retired. *Revised 2026-11-13* (Section 13.1): rather than retire them, make them read-only exports generated from rs.tdwg.org (the baseline export), so that the existing build and its readers keep working; `tg2/_review/vocabulary/README.md` and the other READMEs already say that rs.tdwg.org is the source of truth (`df73febe`).
- **Done** (2026-11-17): "Changing a Test" in rs.tdwg.org `process/bdq-revisions/README.md` describes `bdq_new_release.py --unchanged-test`, for releases that version Tests only because the elements derived from them change: non-substantive versions with the same rows, a builder change that depends on the version date, and the checks that earlier versions do not change (release 2026-11-17, Section 8.7; `bdq-source` `3d9988b6`, `bdq` `5255b8be`).
- **Done** (2026-11-16): The build scripts read rs.tdwg.org: the term-version files, GUID tables, ontology, and Test graphs through the baseline export, and the document and term list metadata directly, from a configurable source (`BDQ_RS_SOURCE`: a branch, tag, or commit of tdwg/rs.tdwg.org on GitHub, default `bdq`, or the path of a local checkout; `function_lib.py`), as the Darwin Core build does. Originally: point the build scripts at rs.tdwg.org, through the baseline export, or by reading rs.tdwg.org directly with a configurable source (a local checkout, branch, or commit, as the Darwin Core build's `rsPath` and `githubBranch`), not a fixed `bdq` branch (Section 13.1). *Partly done:* the baseline export is configurable (`--ref`, or a local checkout) and the builders read the exported copies; they take document metadata and versions and term list metadata from rs.tdwg.org through `function_lib.py`, on the hard-coded `RS_TDWG_ORG_BRANCH = 'bdq'`. *Done 2026-11-16:* the configurable source; the readers of `bdqtest_term_versions.csv` and the other exported copies stay as they are, reading the exports, which are regenerated from the configured source. `tg2/_build_review/draft_build-termlist.py` reads `../_review/vocabulary/{term}_term_versions.csv` (`193`) and already has the rs.tdwg.org pattern commented out (`53`: `githubBaseUri = 'https://raw.githubusercontent.com/tdwg/rs.tdwg.org/' + github_branch + '/'`). Other readers of `bdqtest_term_versions.csv` include `build_bdqtest_rdf.py`, `draft_build_bdqtest_qrg.py`, `draft_build_bdqtest_singlerecord_tests_current.py`, `draft_build-docs.py`, `draft_build-termlist_bdqtest.py`, `generate_bdq_qrg_filtering.py`, `make_bdq_tests_vertical.py`, `function_lib.py`, `compare_bdqtest_rdf.py`, and `tools/find_current_tests_in_csv_missing_from_rdf.py`.
- **Done** (2026-11-15): `tg2/_build_review/temp_term-lists.csv` and `temp_namespaces.yaml` are retired. *Done 2026-11-15:* the builders (`draft_build-termlist.py`, `draft_build-termlist_bdqtest.py`, `draft_build_bdqffdq.py`, `draft_build_bdqtest_qrg.py`; `draft_build-docs.py` only declared them) take each term list's namespace prefix, namespace IRI, and term list IRI from rs.tdwg.org's `term-lists/term-lists.csv` (`function_lib.rs_term_list_info`, on `RS_TDWG_ORG_BRANCH`), and the two files are removed. The generated documents are unchanged.
- **Done** (2026-11-14): `dist/bdqtest.{ttl,xml,json}` is generated from rs.tdwg.org. *Done 2026-11-14, in the current form of Section 10.9.9 (see its Status); first implemented with Test versions as the Test nodes, as described here:* `export_rs_baseline.py` generates them with rs.tdwg.org's builder (`bdqtest_graphs.py --whole`, `bdq-source` `b3af9a19`); the graph equals kurator-ffdq's (8,681 triples) plus `bdqffdq:hasDateLastUpdated` on each of the 254 Tests, with canonical version IRIs. The Test version IRIs quoted in the guides, the Implementer's Guide, and the Supplement are in the canonical form (17, dates kept), the `bdqtest` guide's RDF/XML example has the Policy's current size (51), and the `bdqtest` List of Terms queries `dist/` by the canonical IRI; the guide's Section 2.6 example and the Supplement's example results match `dist/`, and the SPARQL checks pass. kurator-ffdq is no longer run by `copy_files.sh`. ~~*Still to look at:* the Implementer's Guide's Annotation example gives a Test version as the object of `bdqffdq:usesSpecification`, where a Specification is expected.~~ *Done 2026-11-14* (`d7cd1656`): it gives the Specification version of VALIDATION_DAY_STANDARD (`…/bdqtest/specification/version/c0fce1a1-…-2023-09-18`). Originally: generate `dist/bdqtest.{ttl,xml,json}` from the rs.tdwg.org source of truth instead of with kurator-ffdq from `bdqtest_term_versions.csv` (`tg2/_make_review/copy_files.sh`): with rs.tdwg.org's `bdqtest_rdf.py`, the Test-graph builder for both repositories (decided 2026-11-14, Section 13.1), from the rs.tdwg.org tables of a pinned commit, recording the commit (as for the other vocabularies, Section 6.4). This gives `dist/` the canonical version IRIs (`…/terms/version/<uuid>-<issued>`; `dist/bdqtest.ttl` now names Tests `…/terms/<uuid>-<issued>`, which only redirects) and `bdqffdq:hasDateLastUpdated`, which it now lacks. The examples in the guides and the Supplement that quote Test IRIs from `dist/` (e.g. `bdqtest:69b2efdc-…-2025-03-07` in the ontology guide's Section 2.6, the Supplement's example results) change with it. Until then, the documents cite the canonical IRIs and `dist/` the redirecting ones. *Revised 2026-11-13* (Section 13.1): generate it from the baseline plus any proposed changes, so that the same step builds the accepted and the draft `dist/bdqtest`, with one shared Test-graph builder.
- **Done** (2026-11-14): `dist/bdqffdq.{ttl,rdf,jsonld}` is generated by rs.tdwg.org's ontology generator. *Done 2026-11-14* (`b759af51`, `27b58c6d`): `export_rs_baseline.py` runs `build_ontology.py` at the exported commit and writes `dist/bdqffdq.*`, `dist/bdqffdq_terms.*`, and `vocabulary/bdqffdq.owl` (an identical copy, still read by the build).
- **Done** (2026-11-16): All whole-vocabulary files in `tg2/_review/dist/` are generated from rs.tdwg.org files, with the commit recorded, for the accepted state (2026-11-14) and for a draft revision (2026-11-16: `draft_build.sh`, from a release under test in a local rs.tdwg.org checkout, exported with `export_rs_baseline.py --worktree`, with every generated document marked as a draft by `mark_draft.py`; Section 13.1, `tg2/maintenance/README.md`). Generate all whole-vocabulary files in `tg2/_review/dist/` from rs.tdwg.org files, and record the rs.tdwg.org commit they were built from (Section 6.4); for a draft revision, from the baseline plus the proposed changes (Section 13.1). *Done 2026-11-14 for the accepted state:* `dist/bdqffdq.*` and `dist/bdqtest.*` are exported directly, and the simple vocabularies' `dist` files are built from the exported CSVs, all from the commit recorded in `rs_tdwg_org_baseline.json`. The draft revision case is still to do (draft mode, Section 13.1).
- **Done** (2026-11-12): The document IRIs in all document headers and `document_configuration.yaml` files. *Done 2026-11-12* (`dea12bcb`, `b7492f52`; Section 11.4): `current_iri` is the decided document IRI in all 17 `document_configuration.yaml` files (with `accessUrl` and `browserRedirectUri` corrected), and the headers' "This version", "Date version issued", citation year, and "Previous version" come from the document versions in rs.tdwg.org. *Done 2026-11-12* (`f9a01c34`): the landing page, which is not a document (Section 11.3), has the standard IRI as `current_iri`, and its header cites the standard's versions in rs.tdwg.org (`http://www.tdwg.org/standards/YYY/version/<date>`; `function_lib.rs_document_version` falls back to `standards-versions.csv`); it had cited `http://rs.tdwg.org/bdqffdq/2026-06-03`.
- **Done** (2026-11-14): The Lists of Terms cite term versions in the canonical form. *Done 2026-11-14* (baseline export, `b759af51`, `396fbf95`): all Lists of Terms cite the canonical form `…/terms/version/<local name>-<date>`, from the exported `iri` column; the opt-in SDS-form redirect remains for IRIs cited elsewhere. Originally: the generated Lists of Terms cited term versions in the SDS 2.3.2 form `…/terms/<local name>-<date>` (e.g. `https://rs.tdwg.org/bdqcrit/terms/NotEmpty-2024-09-30`), which rs.tdwg.org does not serve: its term version IRIs are `…/terms/version/<local name>-<date>` (question 16). With the site's links to bdq-public-review.rs.tdwg.org (below), these links returned 404. *Since 2026-11-13* they redirect to the canonical version IRIs for the BDQ term lists (Section 10.9.6); the List of Terms could still cite the canonical form directly. *Done 2026-11-13 for `bdqtest`* (`480862e9`, `3be1cddd`): its List of Terms and both forms of the Quick Reference Guide cite each Test's current version, `…/bdqtest/terms/version/<uuid>-<issued>` (the `recommended` version in rs.tdwg.org for all 254 Tests), as SDS 3.3.3.1 defines the term version IRI; they had cited the version on `DateLastUpdated`, superseded for 249 Tests, or the unserved `…/terms/<uuid>/<date>`. The `iri` column of `bdqtest_term_versions.csv` is the current version too. The version on `DateLastUpdated` remains the one implementations cite (10.9.3).
- **Done** (2026-11-12): The landing page lists the decided IRIs (Section 3.3.3, "Landing Page IRIs"). *Done 2026-11-12* (`f9a01c34`): Section 3.3.3 "Landing Page IRIs" of the landing page lists the standard, vocabulary, term list, vocabulary extension, and document IRIs as decided (Sections 8.2.1, 9.5, 9.6, 11.3), with the documents' pages, how HTML and RDF are served, and that the IRIs are served at bdq-public-review.rs.tdwg.org for the review. It had linked 21 pages on bdq.tdwg.org that do not exist, the nonexistent `https://rs.tdwg.org/bdq/` as the `bdqval` vocabulary IRI, and RDF on bdq.tdwg.org. Section 1.8's example namespace IRI, whose closing quote had become part of its link, is now in code with its trailing slash. All 29 links to bdq-public-review.rs.tdwg.org in Section 3.3.3 resolve.
- **Done** (2026-11-13): The document metadata come from rs.tdwg.org. *Done 2026-11-13* (`eecda4ed`, Section 11.4, step 5). The `document_configuration.yaml` files and `authors_configuration.yaml` remain as the fallback and for values rs.tdwg.org does not hold; after ratification, the fallback could become an error, as in the Darwin Core build. The landing page's licence URL is `https` like the documents' (`8b70158d`).
- **Done** (2026-11-13): The filterable Quick Reference Guide takes its metadata and version from rs.tdwg.org. *Done 2026-11-13* (`80972484`): the filterable Quick Reference Guide takes its metadata from rs.tdwg.org and cites the Quick Reference Guide's latest version there; it had cited the nonexistent `…/bdqtest/doc/qrg/2025-05-10` and linked the standard as `http://example.org/to_be_determined`.
- **Done** (2026-11-13): Version identifiers in implementations. *Done 2026-11-13.* In the FilteredPush libraries, every `@ProvidesVersion` for a Test in the standard (158) is the canonical IRI of its version on `DateLastUpdated`, which resolves on bdq-public-review.rs.tdwg.org (`sci_name_qc` `aa96f6d`, `geo_ref_qc` `aa84fa1`, `rec_occur_qc` `e3c5226`; `event_date_qc` already was); six wrappers in the `…Defaults` classes that cited an older date cite the version of the method they call. The 49 values for Tests not in the standard (Supplementary, older, or retired Tests), which have no rs.tdwg.org IRI, are `urn:uuid:<uuid>`, with the date kept in the javadoc (`700dae8`, `3f5759c`, `e9713fa`, `ca4b272`); how such Tests are versioned is to be decided. Where such a Test has a tdwg/bdq issue, its version would in principle match the date (`DateLastUpdated`) in that issue's markdown table, which is what `bdq_issue_to_csv` reads. `bdq_workbench` (`cd13cf3`) matches `@ProvidesVersion` to a Test by UUID and date in any IRI form, on the date of the Test's IRI or its `bdqffdq:hasDateLastUpdated`, and reports the cited version when it binds by UUID alone; kurator-ffdq (`48ea255`) generates Java and Python stubs with the canonical IRI and recognizes older forms of the same version as current; `bdq_issue_to_csv` (`f8c3795`) prints the canonical IRI for CORE Tests and `urn:uuid:` for others. Originally: once `bdqtest` has its canonical version IRIs (`…/terms/version/<uuid>-<date>`, Section 10.9.6), update every `@ProvidesVersion` in the FilteredPush libraries (`event_date_qc`, `sci_name_qc`, `geo_ref_qc`, `rec_occur_qc`; 203 values, Section 10.9.5, including those citing Tests not in the current CSV and the older `bdq/` namespace) and the Quick Reference Guide's `…/terms/<uuid>/<date>`, which are fixed at their source rather than redirected. The four counting Measures in `rec_occur_qc` already use the canonical form.
- **Done** (2026-11-12 to 2026-11-15): The site links `https://rs.tdwg.org/bdq…` IRIs to bdq-public-review.rs.tdwg.org. *Done 2026-11-12* (`097a86ad`): the site (`_site_resources/render_site_links.py`) links `https://rs.tdwg.org/bdq…` IRIs to the same paths on `https://bdq-public-review.rs.tdwg.org`, showing the IRI as the link text; IRIs not yet deployed there stay plain text: the `bdqtest` vocabulary, its RDF, terms, term list, and List of Terms (`e71048be`, `2b16beef`; its other documents are linked). The placeholder standard IRI `http://www.tdwg.org/standards/YYY` and its version IRIs are plain text too (`2b16beef`). Autolinks in the document headers, which had remained links to rs.tdwg.org, follow the same rule. After ratification, the mode becomes "keep". *Done 2026-11-13* (`8cfa189a`): `bdqtest` is served on bdq-public-review.rs.tdwg.org, so its IRIs are linked like the others, except the Quick Reference Guide's Test version form `…/bdqtest/terms/<uuid>/<date>` (254 IRIs), which is not served and stays plain text until it is fixed at its source (below). *Since 2026-11-13* the Quick Reference Guide no longer uses that form (`2716a674`, `480862e9`), so the exception (`BDQ_RS_UNSERVED_PATTERNS`) matches nothing and can be removed. *Done 2026-11-15:* removed. Of the 779 distinct `bdqtest` IRIs in the published pages, the others resolve, apart from two in the Supplement's table of Tests, `…/terms/0bb8297d-8f8a-42d2-80c1-558f29efe798-2024-09-04` and `…/terms/01c6dafa-0886-4b7e-9881-2c3018c98bdc-2024-09-05`, which cite dates that are not versions of those Tests (they have versions on 2023-09-17 and 2025-03-07, and 2023-09-18 and 2025-03-06); the Supplement's table is to be corrected. *Done 2026-11-13* (`2716a674`): they cite the current versions, 2025-03-07 and 2025-03-06.
- **Done** (2026-11-12): The `bdquc` List of Terms title. Done 2026-11-12: "BDQ Use Case Controlled Vocabulary List of Terms" in `tg2/_build_review/templates/list/bdquc/document_configuration.yaml` and in the rs.tdwg.org inputs (Section 11.2); the published document's heading changes with the next build.
- **Done** (2026-11-09, 2026-11-15): The generated ontology replaces `bdqffdq.owl`, in `dist/`. *Done 2026-11-09 (Section 9.5, status):* the generated ontology replaces `bdqffdq.owl` (form 2 axioms, ontology IRI `https://rs.tdwg.org/bdqffdq/`), the Vocabulary Extension renders the restrictions on classes and `owl:AllDifferent`, and the guide is corrected. ~~Move the build's references from `vocabulary/bdqffdq.owl` to `dist/`.~~ *Done 2026-11-15:* `tg2/_review/vocabulary/bdqffdq.owl` is removed; the ontology is in `tg2/_review/dist/`, where the build, tools, documents, READMEs, and the site workflow read and link `dist/bdqffdq.ttl`, and `dist/bdqffdq.owl` is a copy of the RDF/XML (`dist/bdqffdq.rdf`), the conventional serialization for `.owl`, as GitHub Pages serves `.owl` as `application/rdf+xml` and has no per-file content types (it was first a copy of the Turtle, linked through a site rewrite to `.ttl`); so `https://bdq.tdwg.org/draft/vocabulary/bdqffdq.ttl` becomes `https://bdq.tdwg.org/draft/dist/bdqffdq.ttl` (`bdq_workbench`'s default ontology source is updated to match). `tg2/_review/vocabulary/` now holds only term-version files exported from rs.tdwg.org, all seven, with `bdqffdq_term_versions.csv` added (the current version of each `bdqffdq` term, with its types, superclasses, superproperties, and named ranges). *Done 2026-11-14:* the build runs `build_ontology.py` at a pinned rs.tdwg.org commit (`export_rs_baseline.py`, above).
- **Superseded** (2026-11-09): The `bdqffdq` fixes as first proposed. *Superseded 2026-11-09* (Section 9.5, question 6): `skos:scopeNote` is declared by the generator, `rdf:value` is kept in the source and replaced in the OWL serializations, the ranges became `owl:allValuesFrom` restrictions on the subject classes (form 2), and `owl:AllDisjointClasses` is kept.
- **Done** (2026-11-15): The remaining `http://rs.tdwg.org/bdq…` IRIs are `https` (Section 7.2); the last one, in `tg2/supplementary/TG2_supplementary_tests.xml`, went with its regeneration (`b464e557`).
- **Done** (2026-11-13): `dist/bdqtest` regenerated after the modeling of the counting Measures (superseded 2026-11-14 by the export). *Done 2026-11-13* (this repository `e1dfaaa5`, `copy_files.sh` run by hand): `dist/bdqtest.{ttl,xml,json}` regenerated after the modeling of the counting Measures; they had been stale because `do_build.sh` does not run `copy_files.sh`. kurator-ffdq warned that the References value of 144 Tests (Veiga et al. 2017) is not wrapped in `<ul>…</ul>`, and treated it as one citation; the value could be wrapped for consistency. *Superseded 2026-11-14:* `dist/bdqtest` comes from rs.tdwg.org, not kurator-ffdq.
- **Done** (2026-11-13): The procedure for changing a Test in rs.tdwg.org. Changing a Test in rs.tdwg.org: `bdq-source` is now the source of `bdqtest`, so a change is a row in a release CSV (and, if information elements, citations, or Policies change, the GUID tables in that release's `bdqtest-graph-inputs/`), followed by `process.py`, the copy of the mapping files, and `bdqtest_graphs.py`. `process/bdq-revisions/README.md` has the processing loop but not this procedure or the versions it produces; it needs a section like `process/process-ontology.md` Section 5 for the axioms. *Done 2026-11-13* (`bdq-source` `2a8aa706`): "Changing a Test" in that README. The READMEs of `tg2/` in this repository state the sources of truth during the review and which files are copies or generated (`df73febe`).
- **Done** (2026-11-13): The `bdqtest` List of Terms header cites rs.tdwg.org's versions. The `bdqtest` List of Terms header falls back to `doc_modified` (2026-06-03) when rs.tdwg.org's `bdq` branch has no versions of `https://rs.tdwg.org/bdqtest/doc/list/`; it has them since 2026-11-13, so the next build cites them. *Done 2026-11-13* (rebuild `b2e3ce40`).
- **Done** (2026-11-12 to 2026-11-15): `bdqtest` generation (Section 10.9.4), and the Implementer's Guide on what implementations cite. `bdqtest` generation (Section 10.9.4): ~~emit `bdqffdq:hasDateLastUpdated` in every Test's graph; build version IRIs from `issued` everywhere (List of Terms, Quick Reference Guide, the `iri` column), in the form decided under Section 10.9.6; define the information element of `MEASURE_AMENDMENTS_PROPOSED` and include it (Section 10.9.7)~~ *done 2026-11-12 to 2026-11-14*. *Done 2026-11-15:* the Implementer's Guide (Section 6.4.5, the `event_date_qc` example) now says that a framework picks out a Test by its Term Name (`@Provides`) or by the version it implements (`@ProvidesVersion`), the version issued on its `DateLastUpdated`, identified by its Term Version IRI; it had said "Term Version IRI (`rdf:about`) or Term Name (`rdf:value`)", and in the current form `rdf:about` is the term IRI and `bdqtest` does not use `rdf:value`.
- **Done** (2026-11-14): Tools that read the BDQ definitions, checked against the current form. *Done 2026-11-14:* tools that read the BDQ definitions, checked against the current form (Section 10.9.9):
  - `bdq_usecase_builder` (FilteredPush, `be95da2`, `a6781ed`): its default `bdqtest` source (`tg2/_review/vocabulary/bdqtest.ttl`) no longer existed; it now loads `bdqffdq.ttl` and `bdqtest.ttl` from `https://bdq.tdwg.org/draft/dist/`. Its bundled Test catalog (61 entries, 46 with the label, type or dimension of another Test) and its BDQ picklists are regenerated, 254 Tests and the current `bdqcrit`, `bdqdim`, `bdqenh`, `bdquc`, `bdqval` terms from rs.tdwg.org, by a new `scripts/update_catalogs.py`; `bdqffdq:forMeasurement` became `bdqffdq:forMeasure`; the README discloses Claude Code. Loading the published `bdqtest.ttl` through the builder gives the same 254 Tests as the catalog.
  - `bdq_issue_to_csv` (kurator-org, `9d7bfb8`): it was the source of the 144 wrong Method and Specification GUIDs of the MultiRecord Measures corrected in this repository (Section 10.9.9): a Measure's row was copied from its Validation's. The Measures now take their own from `TG2_tests_additional_guids.csv`; reading that file no longer fails on its removed `Policy` column. With the cached issue list, all 144 Measures and 110 single-record Tests match the GUID table.
  - `bdq_workbench`: no change needed. With the current-form `dist` files it binds every implementation by `@ProvidesVersion` to the Test's version on `DateLastUpdated`, with no binding problems; its 370 unit tests pass.
  - `bdqtestrunner` (FilteredPush, `8d154d9`): it failed at startup with the current libraries (log4j-core 2.17.1 against log4j-api 2.25.5), and it did not pass `bdqval:sourceAuthority` from the validation data to implementations annotated `bdq:sourceAuthority`, so 26 rows expecting `EXTERNAL_PREREQUISITES_NOT_MET` failed. With both fixed, the FilteredPush implementations (current masters) pass 1093 of 1097 cases in `tg2/_review/docs/guide/implementers/TG2_test_validation_data.csv`.
  - FilteredPush libraries: parameter names and specification text use `bdqval:` (tdwg/bdq#330), as `geo_ref_qc` already did: `event_date_qc` `b757e9b` (which also corrects the stale `earliestDate`/`latestDate` names and a comment on the upper bound of VALIDATION_YEAR_INRANGE), `sci_name_qc` `922dd2c`, `rec_occur_qc` `f3f2a8f`. Their tests pass (101, 76, 45), and with them bdqtestrunner and `bdq_workbench` give the same results as above.
- **Done** (2026-11-15): The validation data fixes of tdwg/bdq#346. *Done 2026-11-15* (tdwg/bdq#346): @tasilee corrected dataID 289 (the fictional "Johnpaulius ArthurLeei" for *Puma concolor*) and 354 and 515 (the authorship "G. Perry, 1811") in the validation data (`0dc1c0b4`), carried into its template source (`fbf9820d`, since the build regenerates the published copy from `tg2/_build_review/templates/guide/implementers/`); the matching Test example of VALIDATION_TAXON_UNAMBIGUOUS is changed in rs.tdwg.org release 2026-11-15 (Section 8.7; committed, not yet pushed). The Implementer's Guide, Section 8.1, notes that the validation data's hard-coded values depend on external authorities and need regular review. Originally (*open, for @tasilee's evaluation*): the four remaining failures and one case that cannot run come from changes in external authorities, not from the implementations. #51 (dataID 289): WoRMS now lists *Puma concolor* (AphiaID 1860277, terrestrial), so the row's expectation that the name is unknown no longer holds; expected change: a fictional species name. #57 (dataID 354) and #70 (dataID 515): WoRMS now gives the authorship of *Triplex rosaria* (AphiaID 406078) as "G. Perry, 1811", so "Perry, 1811" no longer matches exactly; expected change: correct the authorship in these rows. #70 (dataID 521, *Solanum centrale* 'Desert Tang' against APNI): every API under biodiversity.org.au now answers automated requests with an AWS WAF captcha (HTTP 405), so the test cannot run. The ALA name-matching service (`https://api.ala.org.au/namematching/api/search`, built from the NSL including APNI) answers and returns APNI identifiers, but matches accepted taxon concepts and, for this cultivar, only the species; whether the NSL offers an API route for automated clients is open.
- **Done** (2026-11-15): The FilteredPush libraries' generation inputs, the supplementary Tests, and ISSUE_ANNOTATION_NOTEMPTY. *Done 2026-11-15:* the FilteredPush libraries' generation inputs (`generation/*_tests.csv`, `additional_guids.csv`, and Turtle, used by kurator-ffdq to check that implementations are current and to add stubs) were regenerated from this repository, as each library's `generation/README.md` describes; they dated from 2025. This showed that `tg2/supplementary/TG2_supplementary_tests.csv` lacked the core Test CSV's `aggregatesResponsesFrom` and `definition` columns, so the supplementary rows, appended under the core header, were misaligned and dropped by kurator-ffdq; both columns were added (`b05b449d`, `aggregatesResponsesFrom` empty, `definition` built as for the core Tests). `geo_ref_qc`'s recipe now includes the supplementary SPACE Tests and a report-only `-checkVersion` command. With kurator-ffdq `-checkVersion`, every implementation of a Test in the standard is current. `rec_occur_qc` had no implementation of ISSUE_ANNOTATION_NOTEMPTY; it now returns EXTERNAL_PREREQUISITES_NOT_MET (no annotation system is supported), which follows the Expected Response (see the open item above and tdwg/bdq#29). *Decided 2026-11-15:* Tests not in the standard (the supplementary Tests) are identified by `urn:uuid:<uuid>` and have no resolvable versions; a Test adopted into the standard becomes resolvable in rs.tdwg.org, with a version history. Their implementations already cite `urn:uuid:` (since 2026-11-13); `TG2_supplementary_tests.csv` gave `https://rs.tdwg.org/bdqtest/terms/…` IRIs that rs.tdwg.org does not serve, and now gives `urn:uuid:<uuid>` as `iri` and `term_iri`, so `-checkVersion` finds those implementations current. *Done 2026-11-15:* the gaps in the supplementary GUID data were filled (`b464e557`: the Argument GUIDs of eight Tests and a Method from the previous `TG2_supplementary_tests.xml`, and a new Specification UUID for VALIDATION_REPRODUCTIVECONDITION_NOTEMPTY, which had none), and `TG2_supplementary_tests.xml` was regenerated with kurator-ffdq, which now identifies a Test whose `iri` is a `urn:uuid:` by that `urn:uuid:`, without `dcterms:isVersionOf`, and expects `urn:uuid:` as its `@ProvidesVersion` (kurator-ffdq `719a924`); MEASURE_DWC_COMPLETENESS (Acted Upon `AllDarwinCoreTerms`, which kurator-ffdq cannot represent) is left out, as before. The `http` IRI in the file is gone. With the libraries' generation inputs regenerated again, `-checkVersion` reports every implemented Test, in the standard or not, current.

### 13.1 Maintenance and future draft revisions

*Added 2026-11-13.* After the review, the standard will be maintained: changes are proposed (as now, often in tdwg/bdq issues with markdown tables), drafted and discussed, and, when accepted, added to the source of truth. This section sets out how the two repositories divide that work, so that what is done now makes the CSV files in rs.tdwg.org the source of truth for the vocabularies and the document metadata without closing off options for the maintenance workflow.

**Two layers.**

- *Accepted:* rs.tdwg.org is the only source of truth for terms, versions, the `bdqtest` graph inputs (GUID tables), the `bdqffdq` axioms, and the document metadata: the release directories in `process/bdq-revisions/` on `bdq-source`, processed onto `bdq`, during the review; after ratification, `master`, under the rs.tdwg.org maintainers.
- *Proposed:* tdwg/bdq is where changes are proposed, drafted, and reviewed: issue markdown tables, draft CSV and RDF, and draft documents built from them. Nothing there is authoritative until it is accepted and migrated into rs.tdwg.org.
- *Document content and its files:* tdwg/bdq stays the source of truth for the text of the documents and the files that go with them, in `tg2/_build_review/templates/`: the images (`.svg`, `.png`) in each document's template directory, and the Test validation data, `templates/guide/implementers/TG2_test_validation_data.csv` and `TG2_test_validation_data_nonprintingchars.csv`. `draft_build-docs.py` copies them into `tg2/_review/`, so a change made only to the copy is lost at the next build (as with the #346 fixes, `0dc1c0b4`, carried into the template in `fbf9820d`). The images are their own source: no diagram sources are kept in the repository. The site's own assets (stylesheet, scripts, logos, the RDF graph icon) are in `_site_resources/assets/`. rs.tdwg.org holds none of these, only the documents' metadata and versions.

**Three flows, each with a tool.**

1. *Baseline export (rs.tdwg.org → tdwg/bdq).* *Done 2026-11-14* (`b759af51`, `396fbf95`): `tg2/_make_review/export_rs_baseline.py` exports one rs.tdwg.org commit (from GitHub, or a local checkout); the provenance is in `tg2/_make_review/rs_tdwg_org_baseline.json` (in `tg2/_review/vocabulary/` until 2026-11-14; moved because it is build information, not part of the published standard), and the site build fails if the generated files differ from rs.tdwg.org's `bdq` branch (`.github/workflows/pages.yml`). The round trip is exact for `bdqtest` (cell by cell) and `bdqdim`; for the others the export corrected this repository's copies (canonical version IRIs for `bdqenh` and `bdqcrit`, two malformed term IRIs, CURIEs for `rdf_type`, trailing spaces), and the ontology copies, which predated the release-sequence rework, were regenerated first (`35d8348e`). It also found two `bdquc` controlled values that the conversion to rs.tdwg.org had replaced with the term names; "Spatial-Temporal Patterns" and "Species-Distribution-Modeling-Trees" are the intended values (decided 2026-11-14), corrected in the inputs of the releases that create these terms and reprocessed (`bdq-source` `f54267ad`, `bdq` `b5314c38`; only those two values changed). The builders' indexes of the ontology no longer depend on the order of the ontology file (`b759af51`). As designed: a tool regenerates tdwg/bdq's `tg2/_review/vocabulary/*_term_versions.csv` and the `tg2/core/` GUID tables from a pinned rs.tdwg.org commit, mapping column names back with `bdqtest_columns.py` and its equivalents (Section 10.8), and records the commit. These files become generated, read-only exports instead of being retired: the existing builders, kurator-ffdq, and their readers keep working, and hand edits to them stop (as the READMEs already ask, `df73febe`).
2. *Proposals and draft build (in tdwg/bdq).* A proposed change is a set of rows that differ from the baseline, in the published BDQ column names: from an issue's markdown table (`bdq_issue_to_csv`), or edited by hand in a proposals file, with changes to GUID tables or the axioms where needed. New Use Cases and new Tests can also be authored with `bdq_usecase_builder` (FilteredPush), which guides the work through the phases of the BDQ Tutorial and exports RDF following `bdqffdq` (see below). The draft build combines the baseline with the proposals and produces draft Lists of Terms, the Quick Reference Guide, and `dist/`, marked as draft.
3. *Migration on acceptance (tdwg/bdq → rs.tdwg.org).* A tool turns accepted proposals into an rs.tdwg.org release directory: release-input CSVs in rs.tdwg.org's column names, `config.yaml` (documents whose content changes marked `modified: true`), and `bdqtest-graph-inputs/` or the axioms file where they change, following "Changing a Test" in `process/bdq-revisions/README.md` (`bdq-source` `2a8aa706`) and `process/process-ontology.md`, Section 5, for the axioms. It is validated with `process.py --dry-run` and the graph check (`bdqtest_graphs.py`); after processing, the baseline export brings the new state back to tdwg/bdq. *Partly implemented 2026-11-15* (`bdq-source` `58bcdbe6`): `process/bdq-revisions/bdq_new_release.py` creates a release directory from proposed Test rows in the published BDQ column names (only the columns given change, keyed on `term_localName`): the latest `config.yaml` for the new date with `modified: true` on the documents given, header-only CSVs for the other namespaces, and each proposed Test's latest row with the proposed values; `dateLastUpdated` moves to the release date only for Tests given with `--substantive`. It automates steps 1, 2, and 5 of "Changing a Test"; it does not change GUID tables or the axioms, does not handle the simple vocabularies, does not read issue tables directly, and does not process. First used for release 2026-11-15 (Section 8.7). After a release is pushed to `bdq`, the baseline export must be rerun and committed here, or the site build's check (`export_rs_baseline.py --ref bdq --check`) fails.

**What keeps options open.**

- *Configurable rs.tdwg.org source.* Builders and tools take their rs.tdwg.org source as a setting (a local checkout, or a branch or commit), as the Darwin Core build does (`rsPath`, `githubBranch` in tdwg/dwc `build/dwcterms.py`), rather than the fixed `bdq` branch (`function_lib.RS_TDWG_ORG_BRANCH` is a start; the baseline export already takes `--ref` or a local checkout, but the builders' branch is still a hard-coded constant). They then work unchanged when the source moves to `master` after ratification, and can build against a local branch with a release under test. *Done 2026-11-16:* `BDQ_RS_SOURCE` (Section 13).
- *Draft mode for documents.* The document metadata and versions read from rs.tdwg.org (Section 11.4, step 5) are right for accepted content. A draft revision needs a mode in which headers say that the document is a draft, not yet issued, instead of citing a version that rs.tdwg.org does not have, and Lists of Terms cite proposed term versions as proposed. *Done 2026-11-16* as the draft build (`draft_build.sh`, Section 13): the proposed change is a release under test in a local rs.tdwg.org checkout, so the draft documents cite its versions, and every generated document carries a notice that it is a draft, not issued, and that versions dated on the release under test are proposed.
- *One Test-graph builder.* *Decided 2026-11-14:* the builder is rs.tdwg.org's `process/bdq-revisions/bdqtest_rdf.py`, used by both repositories at a pinned version; *done 2026-11-14* for `dist/bdqtest` (`a98a5b65`, `export_rs_baseline.py` with `bdqtest_graphs.py --whole`), replacing kurator-ffdq and `build_bdqtest_rdf.py` for the accepted state; `build_bdqtest_rdf.py` is used only by `compare_bdqtest_rdf.py` and can be retired. Originally: there are two copies: `tg2/_build_review/build_bdqtest_rdf.py` here, and the pinned `process/bdq-revisions/bdqtest_rdf.py` in rs.tdwg.org with marked changes (canonical version IRIs, `bdqffdq:hasDateLastUpdated`, labels as of a version's date). One should be the master copy that both use at a pinned version, so that draft and accepted graphs cannot drift apart. Which one is a decision for the BDQ and rs.tdwg.org maintainers; kurator-ffdq remains usable for draft RDF until it is replaced.
- *Identifiers and dates.* UUIDs minted for drafts (new Tests, GUID-table entries) are kept unchanged when migrated. Version dates are assigned only at migration (the release date); `DateLastUpdated` is set to it for substantive changes (Section 10.9.3).
- *Column mappings stay documented and stable* (`bdqtest_columns.py`, the mapping files in each release directory), since all three flows depend on them.

**Maintainers' guide.** `tg2/maintenance/README.md` (started 2026-11-14) describes the two layers, the generated files, how to change accepted content and bring this repository up to date, versions and identifiers, proposals, the Test graphs, and the checks; the parts not yet implemented are marked planned.

**`bdq_usecase_builder` as a source of proposals.** It defines a new Use Case and its Tests (information elements, selection of existing Tests, new Tests with criterion, expected response, authorities and parameters, a gap matrix, SHACL-aligned validation) and exports Turtle following `bdqffdq`: the Use Case, its Policy (with existing Tests by their unversioned `bdqtest:` IRIs), and new Tests with their Methods, Specifications, and information elements; also starter conformance CSVs, a Markdown summary, and the project state as JSON. To serve as an input:

- its catalog of existing Tests and its vocabulary picklists are bundled (`src/main/resources/catalog/`); since 2026-11-14 (`be95da2`) they are regenerated, 254 Tests, by `scripts/update_catalogs.py` from the published `dist/bdqtest.ttl` and from rs.tdwg.org (configurable with `--rs`: the `bdq` branch on GitHub or a local checkout). Regeneration is by hand; it had been a snapshot of 61 Tests and 4 Use Cases as of 2026-07-26;
- its identifiers are provisional: new Tests and their nodes get name-based UUIDs computed from their labels (renaming a draft changes them), and the Use Case and Policy random UUIDs, the Use Case as `urn:uuid:`. On acceptance, the UUIDs are fixed in the GUID tables and a new Use Case gets a `bdquc` IRI (`https://rs.tdwg.org/bdquc/terms/<name>`);
- it can be extended to export its new Use Cases and Tests also as proposal rows, in the same CSV format as a proposals file (the published BDQ column names, with GUID-table entries for new nodes), so that its proposals go through the same draft build and migration as those from issues and proposals files, and no converter from RDF to rows is needed. Its RDF then serves as a check: the graph that the Test-graph builder makes from those rows should be isomorphic to the graph it exported, up to the identifiers fixed on acceptance;
- its conformance CSVs are candidates for the Test validation data (`TG2_test_validation_data.csv`).

**Tests not in the standard** (*noted 2026-11-15*). The supplementary Tests (`tg2/supplementary/`: `TG2_supplementary_tests.csv`, `TG2_supplementary_additional_guids.csv`, and the RDF/XML generated from them with kurator-ffdq) are outside both layers: they are not in rs.tdwg.org and are not proposals. They are identified by `urn:uuid:<uuid>` and have no resolvable versions; implementations cite `urn:uuid:` in `@ProvidesVersion`. If one is adopted into the standard, it is added to rs.tdwg.org as a new Test (a release with its row and GUID-table entries, `bdq_new_release.py`), gets a resolvable IRI with the same UUID and a version history, and its implementations then cite its version on `DateLastUpdated`. For future maintenance: their CSV must keep the column layout of the core Test CSV (the FilteredPush libraries' generation recipes append supplementary rows under the core header, and kurator-ffdq drops misaligned rows silently); their GUID data have to be complete for kurator-ffdq to generate their RDF; and nothing yet checks either. A maintenance group should decide whether these Tests stay in this repository, move to the proposed layer, or are retired.

**Order.** *Status 2026-11-15:* done: the baseline export (2026-11-14), the shared Test-graph builder for `dist/bdqtest` (2026-11-14), and the migration tool for Test rows (2026-11-15, partly); *2026-11-16:* a configurable source and draft mode in the builders, and the draft build (from a release under test, `draft_build.sh`); still to do: the migration of the other kinds of change, and proposal rows from `bdq_usecase_builder`. The order as planned: first the baseline export: it is small, makes the copies in tdwg/bdq generated rather than edited, changes nothing in the build, and is what both the draft build and the migration tool start from. Then a configurable source and draft mode in the builders, the shared Test-graph builder with `dist/bdqtest` from the baseline plus proposals (Section 13), and the migration tool, from rows (issues, proposals files, and `bdq_usecase_builder` once it exports rows). Tests not in the standard (Supplementary, older, or retired Tests) stay in the proposed layer; how they are versioned is open (Section 13, version identifiers in implementations).

---


### 13.2 After ratification

*Added 2026-11-16.* Steps that belong to ratification and going to production, not to the review (Section 14, step 6):

- Replace the standard IRI placeholder `http://www.tdwg.org/standards/YYY` and `decision_number: YYY` with the assigned standard number and the Executive Committee decision, in the inputs on `bdq-source`, and reprocess (Section 8.2.1).
- Go to production as a single release on the ratification date: every BDQ term, term list, vocabulary, and document version dated on that date, without the draft-date history kept on the review site for testing (Section 8.5); the BDQ documents are then rebuilt to cite the ratification-date versions.
- Use the final, non-`/draft/` URLs for the documents (`prepend_url`, `browserRedirectUri`, `accessUrl`) (Section 15, question 4).
- Remove the review banner and the host-relative links: the BDQ rows of `html/review-banner.csv` and `html/review-links.csv` (Section 12.4).
- In this repository: the rs.tdwg.org source becomes `master` (`BDQ_RS_SOURCE`, and `--ref` in `export_rs_baseline.py` and `pages.yml`); `render_site_links.py`'s `BDQ_RS_MODE` becomes `"keep"`, so the site links IRIs to rs.tdwg.org itself; the fallback to `document_configuration.yaml` for a document not in rs.tdwg.org could become an error, as in the Darwin Core build.

## 14. Recommended implementation approach

*Status 2026-11-15.* The approach as recommended in Sept 2026 is in [Superseded analysis](#superseded-analysis), item S10. Its steps now stand as follows:

1. **Per-vocabulary `https`**: implemented on the BDQ branches (`231e8a2c`, Section 7.4) and deployed; agreement of the TAG and the rs.tdwg.org maintainers still needed (question 1).
2. **The five simple vocabularies**: deployed (Section 8, 8.7), with the standard record created by the first release (Section 8.2.1), `bdq-source` as the source branch and `bdq` as the derived, deployed branch.
3. **`bdqffdq`** (Option C): deployed as a term list plus the extension term list with its axioms (Sections 9.5, 9.6); the restrictions are kept, in form 2 (question 6); the whole ontology is generated by `process/build_ontology.py` and published from this repository's `dist/` (Section 6.4), with no route for it in rs.tdwg.org.
4. **`bdqtest`** (T3): deployed, with the full graph of each Test appended from generated files to the RDF of its term (current graph) and of each version (versioned graph), and the elements as term lists (Sections 10.9.2, 10.9.9). T1 and T2 are rejected (Section 10).
5. **The BDQ build and rs.tdwg.org**: in progress (Section 13.1). Done: the baseline export, `dist/` from rs.tdwg.org, document and term list metadata from rs.tdwg.org, and the migration tool for Test rows. Done 2026-11-16: a configurable source and draft mode in the builders, and the draft build. To do: migration of the other kinds of change.
6. **After ratification**, the rs.tdwg.org maintainers merge the source branch to `master`, rerun processing with the ratification date, and make a release: a single release in which every BDQ version has the ratification date, without the draft-date history kept on the review site for testing (Section 8.5). Before that: the real standard number and decision, the final (non-`/draft/`) URLs, and the review banner removed (Section 12.4).

---

## 15. Open questions for maintainers

1. Will the TDWG Technical Architecture Group accept `https` as a canonical protocol for new TDWG vocabularies, chosen per vocabulary, and will the rs.tdwg.org maintainers accept the corresponding patches to `process.py`, `restxq.xqm`, and `html.xqm` (Section 7.4)? *Implemented on the BDQ branches and deployed; open for agreement.*
2. Will the rs.tdwg.org maintainers accept routes that serve files directly (Option B1, T3), a pattern rs.tdwg.org has not used before? *For `bdqtest`, needed:* T3 is required for the public review, since T1 and T2 are rejected (Section 10.7). *For `bdqffdq`, not needed:* the whole-ontology files are published from this repository's `dist/` (Sections 6.4, 9.5). A narrower case is now implemented on `bdq-source`: rs.tdwg.org appends a vocabulary extension term list's axioms, read from files, to that list's RDF (Section 9.6; question 15). *Implemented 2026-11-13 for `bdqtest`:* the graph of each Test version, generated after processing and committed as files, is appended to the term's and version's RDF through a per-dataset lookup table (Section 10.9.2), for the maintainers to review.
3. For `bdqffdq`, should the ontology IRI `https://rs.tdwg.org/bdqffdq/terms` (the draft's) and the term list IRI `https://rs.tdwg.org/bdqffdq/terms/` denote the same resource, or should one change? *Decided 2026-11-09:* following SDS 4.4.2.2, the ontology IRI becomes the vocabulary IRI `https://rs.tdwg.org/bdqffdq/`, and the axioms are the extension term list `https://rs.tdwg.org/bdqffdq/extension/` (Section 9.5). With the whole-ontology files in `dist/` (Section 6.4), the ontology IRI could redirect to them by media type; at present rs.tdwg.org serves it as the vocabulary record. SDS Section 4.4.2.2 gives the combined ontology its own IRI, distinct from the basic term list, which is not declared an `owl:Ontology`; this suggests keeping the two IRIs distinct.
4. What standard number will BDQ be assigned, and what are the final (non-`/draft/`) URLs for the BDQ documents on `bdq.tdwg.org`, to be used in `prepend_url` and in any redirect targets? Until it is assigned, the placeholder `http://www.tdwg.org/standards/YYY` is used on the `bdq` branch (Section 8.2.1).
5. Should the structural nodes of `bdqtest` (Methods, Specifications, Arguments, information element nodes, Policies), then identified by non-resolvable `urn:uuid:` IRIs, be given resolvable rs.tdwg.org IRIs (Section 10.6)? *Decided (2026-11-10), at least for now:* no (Section 10.6). *Reopened 2026-11-14:* versioned Test graphs need versions of the elements, so these need an identity for each version: a new `urn:uuid:` for each version, or resolvable IRIs (Section 10.9.9, point 5). *Decided 2026-11-14:* resolvable IRIs; the pattern, datasets, and routes need the rs.tdwg.org maintainers' agreement. *Implemented 2026-11-14* (`bdq-source` `d26c9ea7`, `6ceafc8a`): five element term lists, served by the generic routes and per-dataset redirect tables (Section 10.9.9; see also question 19).
6. For `bdqffdq`, will the BDQ maintainers replace the 15 restriction ranges with named-class ranges (and the `owl:AllDisjointClasses` axioms with pairwise `owl:disjointWith`), making the ontology free of blank nodes (Sections 3.3, 9.4)? *Decided 2026-11-09:* no; the ranges become restrictions on the subject classes (`owl:allValuesFrom`, form 2), as the Concepts and Use guide describes, and stay in the extension term list (Section 9.5).
7. What IRIs should the BDQ documents have, including the Quick Reference Guide and its index pages (Section 11.3)? The landing page is covered by the standard record. *Lists of Terms decided:* `https://rs.tdwg.org/{vocabulary}/doc/list/`. *Decided 2026-11-12:* scheme B, with the Quick Reference Guide as one document and the index of normative sections not a document (Section 11.3).
8. Should rs.tdwg.org support ontologies with blank nodes (class expressions) in general, for future versions of `bdqffdq` or for other standards (Section 3.3)?
9. Should rs.tdwg.org CI adopt BDQ-specific semantic validation (SHACL/SPARQL checks), or should that remain in this repository, reading from rs.tdwg.org?
10. For public review, are the generated `recommended` standard-version status and version date, and any `recommended` term, vocabulary, and term-list versions, acceptable on `bdq-public-review.rs.tdwg.org`, or do they need adjusting (Section 8.2.1; `process/process.py:1110`)? *Decided:* keep `recommended`; the standard record's status is `Draft Standard`. *Decided 2026-11-15:* acceptable; every BDQ page on the review site carries the review banner (Section 12.4).
11. Will the rs.tdwg.org maintainers fix the JSON-LD serializer so that a repeated predicate becomes one key with an array of values, rather than duplicate keys of which parsers keep only the last (Section 8.3, *Served output*)? This changes JSON-LD served for existing vocabularies (e.g. `dwc:eventDate`), as a correction. Filed as [tdwg/rs.tdwg.org#619](https://github.com/tdwg/rs.tdwg.org/issues/619), with a proposed fix (`fcac8741` on `bdq-source`). The rs.tdwg.org maintainers confirmed the problem (it was known since about 2020: the JSON-LD validates, but a triplestore loads only one of the values). The fix is proposed in pull request [tdwg/rs.tdwg.org#621](https://github.com/tdwg/rs.tdwg.org/pull/621), from a branch off `master` with the commit cherry-picked, tested against production rs.tdwg.org (216 resources in four formats: 823 responses byte-identical, 30 JSON-LD responses corrected, recovering 243 triples; dereferencing test passes).
12. Will the rs.tdwg.org maintainers accept the same-release rerun fix for term lists and documents created by the release (Section 8.3, *Rerunning*)? (`7f0120b9`, on the BDQ branches only; not yet proposed upstream.) *Added 2026-11-21:* the same question applies to the fix for the members of a term list version on a rerun (`1fed8f73`, Section 8.3, *Second rerun fix*). That bug is on `master` too, and it affects any standard whose release is rerun on the same date after a term's version changed.
13. Should the `bdqffdq` (and other BDQ) draft revision dates be kept, either as earlier TDWG versions or as information outside the SDS date properties, or should the first rs.tdwg.org release date stand as the date the terms were created (Section 9.5, *Term dates*)? *Decided 2026-11-09:* kept on the review site, as placeholder term versions with the draft dates, processed as a sequence of draft releases; on ratification they become real term versions with the release date (Section 8.5).
14. Following SDS Section 4.5, should the entailment-producing properties of `bdqffdq` (`rdfs:subClassOf`, `rdfs:subPropertyOf`, `rdfs:range`) move from the basic term list to the extension list, and how should rs.tdwg.org represent an extension list that has row-shaped axioms (Section 9.5, *Entailment properties*)? *For discussion;* for now the boundary stays where it is. *Existing practice (checked 2026-11-16 on rs.tdwg.org `master`, the 112 non-BDQ column mapping files):* the boundary is drawn differently by the existing vocabularies. Darwin Core (`terms`, `dwc:`; `iri`, `dwciri:`) asserts no entailment-producing properties anywhere: its terms carry only annotation and metadata properties and `rdf:type` (`rdf:Property`, `rdfs:Class`), and the class under which a property is organized is given by `tdwgutility:organizedInClass` (e.g. `dwc:recordedBy` `tdwgutility:organizedInClass` `dwc:Event`; `dwciri:recordedBy` `tdwgutility:organizedInClass` `…/attributes/UseWithIRI`), which, unlike `rdfs:domain`, entails nothing; so it follows SDS 4.5 by not making such statements, and needs no extension list. Audubon Core's borrowed-term lists (`dcterms-for-ac`, `dwc-for-ac`, `exif-for-ac`, `Iptc4xmpExt-for-ac`, `photoshop-for-ac`, `xmp-for-ac`, `xmpRights-for-ac`) put `rdfs:subPropertyOf` in the basic term list, and the `taxonConcept` dataset `rdfs:domain` and `rdfs:range`. Some controlled vocabularies (`acorient`, `acpart`, `format`, `pathway`, and the `cv-hierarchy` template) use `skos:broader` (`format` also `skos:exactMatch`), SKOS hierarchy and mapping links rather than RDFS or OWL entailments. No vocabulary has a vocabulary extension term list: SDS 4.4.2.2's example (Audubon Core with an axioms term list of `owl:Restriction`s) was not built on rs.tdwg.org, and `https://rs.tdwg.org/bdqffdq/extension/` would be the first. So the choice for `bdqffdq` is between two existing practices: Darwin Core's (no entailment-producing properties in the basic term list, which would move `bdqffdq`'s superclasses, superproperties, and named ranges to the extension list) and Audubon Core's and `taxonConcept`'s (such properties in the basic term list, as `bdqffdq` now has them).
15. Will the rs.tdwg.org maintainers accept vocabulary extension term lists as implemented on `bdq-source` (Section 9.6): the `extension_lists` declaration in `config.yaml` and `process/extension_lists.py`; the new linked tables for term list distributions, following the Document distributions rather than SDS 4.4.3's `ac:accessURI`; the lookup tables for browser redirects and axioms; and `restxq.xqm` appending an extension list's axioms to its RDF, the first time rs.tdwg.org returns content from a file rather than only from its tables (question 2)? And the link from a release's decision to the extension term list when the release creates a version of it, by the list's IRI (Section 9.6, *Changing the axioms*)? And how an extension term list's members are linked to it: SDS 4.4.2 says "All terms are related to the term list that contains them by the property dcterms:isPartOf", and as implemented the extension term list's RDF states both `dcterms:hasPart` and, for each of its 50 members, `dcterms:isPartOf` the list (from `term-lists/term-lists-members.csv`), while each member's own RDF states `dcterms:isPartOf` only its home term list, `https://rs.tdwg.org/bdqffdq/terms/`. Should a member's own RDF also state `dcterms:isPartOf` the extension term list, or is it enough that the extension term list's RDF states the link, given that the term is defined in its home term list (checked on bdq-public-review.rs.tdwg.org 2026-11-22)? The same pattern holds for every vocabulary on rs.tdwg.org between term lists and their vocabulary (stated only in the vocabulary's RDF), and the link from a vocabulary to its standard is not in any RDF; these are raised separately with the rs.tdwg.org maintainers in tdwg/rs.tdwg.org#631.
16. TDWG version IRIs: SDS 2.3.2 forms a version IRI by appending the date to the IRI of the resource (`…/terms/<local name>-<date>`), while every TDWG-minted term version in rs.tdwg.org uses `…/terms/version/<local name>-<date>`, and the SDS's own examples do not resolve on rs.tdwg.org. Which form is canonical for `bdqtest`, whose identifiers followed the SDS and are used by implementations, and should the other forms in use resolve to it (Section 10.9.6)? *Decided 2026-11-12 for the review, implemented 2026-11-13:* rs.tdwg.org's form is canonical, and the SDS form redirects to it for the BDQ term lists only, by an opt-in table; for the maintainers: the SDS inconsistency itself, and whether the opt-in redirect is acceptable.
17. *Resolved: fixed upstream 2026-11-14 (tdwg/rs.tdwg.org#623).* `process.py` created a Standard version only when a term list or vocabulary gets a new version. A release that only adds a Document other than a List of Terms, or only marks one `modified: true` (`process-vocabulary.md` 3.4), creates the Document version, and writes parts in `standards-versions/standards-versions-parts.csv` for a Standard version on the release date, but no such version: the previous Standard version stays `recommended` and still contains the Document's previous version, `standard_modified` does not change, and there is no replacement row (Section 8.7, status). Reproduced on `master` with Darwin Core (a release on 2026-11-20 that only marks `dwc/doc/inclusive/` `modified: true`). The web service shows nothing wrong, since it serves Documents correctly and serves no Standard records; the inconsistency is in the Standard tables, and in what reads them (this repository's landing page does; the Darwin Core build does not). The BDQ release 2026-11-13 needed the fix, `bdq-source` `88fe9863`, which applies cleanly to `master`. *Reported 2026-11-13* as tdwg/rs.tdwg.org#622, as an internal inconsistency in the CSV files with no evident exposure in the served metadata. *Fixed upstream 2026-11-14:* tdwg/rs.tdwg.org#623 (`d9706033`, the same change as `88fe9863`) was merged into `master`, and `master` into the BDQ branches (Section 8.7, status). *Originally, for the maintainers:* take the fix, or document the limitation in `process-vocabulary.md` 3.4, e.g.: "A release must change at least one Term List or Vocabulary to create a new Standard version. A release that only adds a Document, or only marks one `modified: true`, creates the Document version but no Standard version …"
18. *Observation, not BDQ-specific; corrected 2026-11-13; a known issue, tdwg/rs.tdwg.org#65:* the HTML term and term version pages (`html:term-metadata` and `html:term-version-metadata` in `html/html.xqm`) hard-code legacy column names: the definition from `rdfs_comment`, the type from `rdf_type` (its local name after `#`). Those are the names of the older vocabularies (e.g. Darwin Core's terms). But the templates that `process.py` copies for every new term list (`process/files_for_new/`: `simple-vocabulary`, `simple-cv`, `cv-hierarchy`) name the columns `definition` and `type`, as do the term lists made from them or in that style: the Darwin Core and Audubon Core controlled vocabularies, TCS, Latimer Core (`definition` with `rdf_type`), and all the BDQ vocabularies. In every table the column mappings give the same meaning (`rdfs:comment` and `skos:definition`; `rdf:type`), and the RDF, which reads the mappings, is correct; only the HTML, which ignores them, shows Definition and Type empty, on production too (e.g. `http://rs.tdwg.org/dwcdoe/values/version/d-2020-10-13.htm`). This is an inconsistency between the naming the current processing produces and what the HTML expects, so it affects any term list created by `process.py` from now on. Vocabularies with `rdfs_comment` and `rdf_type` are not affected (an earlier version of this question said Darwin Core's terms were). *Done for the review* (`bdq-source` `b3a52df4`, `bdq` `9a667386`): the HTML takes the definition and type columns from the dataset's column mappings, as the RDF does (the column mapped to `skos:definition`, preferring English or no language, else `rdfs:comment`; the column mapped to `rdf:type`), falling back to the legacy names when a mapped column is absent, and Type is the local name after the last `#`, `/`, or `:` (BDQ types are IRIs without `#`, or, for `bdqtest`, prefixed names). It is limited to `https` vocabularies, so that every existing vocabulary's HTML is unchanged on the review branches; the general fix drops that condition. *Several types.* The column mappings allow a dataset to map more than one column to `rdf:type`, and the RDF then gives the term all of these types, but the HTML term tables show one. The BDQ vocabularies use this: they map `type` and `type1`, so that 16 `bdqval` terms are both a `bdqffdq:Parameter` and an `owl:NamedIndividual`, and 13 `bdqffdq` terms both an `owl:NamedIndividual` and a `bdqffdq:ResponseResult` or `bdqffdq:ResponseStatus`. On `master` there is no example outside BDQ (no other table maps more than one column to `rdf:type`, puts several types in one cell, or adds a constant type in its mappings). For the review, the Type row of `https` vocabularies lists the local names of all mapped types (`bdq-source` `5ddd9c3c`, `bdq` `9a667386`; e.g. "Parameter, NamedIndividual"); it is left out of the comment on #65, which is about reading the mappings, and can be raised with the maintainers when it matters beyond BDQ. *For the maintainers:* this is tdwg/rs.tdwg.org#65 (opened by @baskaufs on 2020-10-29, still open), to which the analysis and the mapping-based fix were added as a comment (https://github.com/tdwg/rs.tdwg.org/issues/65#issuecomment-6871657697): the mapping-based fix for all vocabularies, or accepting both names, or one documented naming convention (`process-vocabulary.md` 3.10).
19. `process.py` could not process a release in which one Vocabulary creates several Term Lists: after each namespace it reconciled the Vocabulary version with Term Lists created by namespaces later in the run (Section 10.9.9, Status; `bdq-source` `9ca24ffb`). Will the rs.tdwg.org maintainers take the fix? The BDQ element term lists also use two opt-in mechanisms in `restxq.xqm`, per-dataset HTML redirect tables and linked tables of forward links only (`b9db07de`); are these acceptable?
20. Should the BDQ-specific scripts in `process/bdq-revisions/` (`bdqtest_rdf.py`, `bdqtest_elements_to_rs.py`, `bdqtest_graphs.py`, `bdq_new_release.py`, `bdqtest_columns.py`) go to `master` with the BDQ inputs, and should the opt-in review banner (`html/review-banner.csv`, Section 12.4) be kept as a general mechanism or dropped before BDQ goes to `master`?

---


## 16. Final conclusion

*Rewritten 2026-11-15 as implemented;* the conclusion of Sept 2026 is in [Superseded analysis](#superseded-analysis), item S11.

rs.tdwg.org is the source of truth for all seven BDQ vocabularies on the BDQ branches, and serves them at bdq-public-review.rs.tdwg.org:

- The five simple vocabularies go through the standard `process.py` pipeline, with BDQ column mappings (8.3), the data fixes (8.4), the draft dates as a sequence of releases (8.5), HTML redirects to the Lists of Terms (8.6), and the standard record created by the first release (8.2.1).
- `bdqffdq` is a hybrid: an ordinary term list for the per-term metadata, which is almost all of the ontology, plus the extension term list `https://rs.tdwg.org/bdqffdq/extension/` holding the form 2 restrictions and the disjointness and distinctness axioms, from which `process/build_ontology.py` generates the complete OWL 2 DL ontology (Sections 9.5, 9.6).
- `bdqtest` is a flat, versioned term list with its GUID tables, plus five derived element term lists with resolvable IRIs; the full graph of each Test, current and per version, is generated after processing and appended to the term's and version's RDF, with no new route (Sections 10.9.2, 10.9.9).

The term-version files are outputs of rs.tdwg.org processing, and the BDQ build in this repository consumes rs.tdwg.org data through the baseline export (Section 13.1). What needs the maintainers' agreement is in Section 15.

---

## Superseded analysis

*Added 2026-11-15.* Text moved here from the sections named, because it no longer describes the current state: analysis and plans that were later decided otherwise or carried out differently, and findings that have since been fixed. It is kept as the record of how the decisions were reached. Each item names the section it came from, what superseded it, and where the current text is.

### S1. From Sections 3.1 and 3.2 (the draft `bdqffdq.owl` before 2026-11-09)

*Superseded 2026-11-09:* the file is generated by rs.tdwg.org's `process/build_ontology.py`; the current structure is in Sections 3.1 and 3.2, and the restriction ranges were decided as form 2 (Section 9.5).

The ontology begins with ontology-level assertions: the ontology IRI `https://rs.tdwg.org/bdqffdq/terms` typed as `owl:Ontology`, `owl:versionIRI <https://rs.tdwg.org/bdqffdq/terms/1.0>`, `dcterms:issued`, and ontology-level notes and label (`tg2/_review/vocabulary/bdqffdq.owl:12-16`). The file is Turtle, despite its `.owl` extension.

**3.2 Its structure**

Parsing the ontology (981 triples) gives:

- 51 `owl:Class`, 36 `owl:ObjectProperty`, 7 `owl:DatatypeProperty`, 5 `owl:AnnotationProperty`, 1 `rdfs:Datatype`, 15 `owl:NamedIndividual` (typed also as `bdqffdq:ResponseResult`, `bdqffdq:ResponseStatus`, or `bdqffdq:ResourceType`);
- per-term metadata: `rdfs:label`, `skos:prefLabel`, `rdfs:comment`, `skos:definition`, `skos:note`, `skos:scopeNote`, `dcterms:issued`, `rdf:value`;
- structural properties with IRI values and bounded multiplicity: `rdfs:subClassOf` (at most 3 per class, never a blank node), `rdfs:subPropertyOf` (at most 4), `rdf:type` (at most 2), `owl:differentFrom` (at most 2), and `rdfs:range` (1 per property);
- **graph-native structures**: 15 `rdfs:range` values that are anonymous `owl:Restriction` nodes (e.g. `bdqffdq.owl:209-242`, `335-339`), and 2 `owl:AllDisjointClasses` axioms with `owl:members` RDF lists (`bdqffdq.owl:1421-1439`). Only 78 triples involve blank nodes.

All 15 restrictions have the same form, a property whose range is a restriction on that same property, for example:

```turtle
bdqffdq:hasCriterion rdfs:range [ rdf:type owl:Restriction ;
                                  owl:onProperty bdqffdq:hasCriterion ;
                                  owl:someValuesFrom bdqffdq:Criterion ] .
```

This says that anything that is the value of `bdqffdq:hasCriterion` must itself have some `bdqffdq:hasCriterion` value that is a `bdqffdq:Criterion`. A reasoner would therefore infer that `bdqcrit:Complete`, used as a value, has a criterion of its own. The intended meaning is almost certainly `bdqffdq:hasCriterion rdfs:range bdqffdq:Criterion`. This is a modeling question for the BDQ maintainers, but it affects deployment (Section 9.4).

**OWL level.** Checked with the OWL API 5.1.0 profile checker (`Profiles.OWL2_DL`, `OWL2_EL`, `OWL2_QL`, `OWL2_RL`), the current file:

- is **not in OWL 2 DL**, with 15 violations, all in annotations: `rdf:value` (reserved vocabulary) is used as an annotation property on the 13 named individuals (`bdqffdq:ResponseResult`, `bdqffdq:ResponseStatus`, and `bdqffdq:ResourceType` values), and `skos:scopeNote` is used on 2 terms without being declared;
- is in OWL 2 DL once `skos:scopeNote` is declared as an `owl:AnnotationProperty` and `rdf:value` is replaced by a declared annotation property (for example `skos:notation`);
- is outside OWL 2 EL and QL only because of `xsd:date` (declared as a datatype and used for the `dcterms:issued` dates of terms), which is not in those profiles' datatype maps, and outside OWL 2 RL also because of the 15 existential restrictions used as ranges;
- after the changes in Section 3.3 item 2 as well, is in OWL 2 DL with no blank nodes, and is outside OWL 2 EL, QL, and RL only because of `xsd:date`.

The `@base <https://rs.tdwg.org/bdqffdq/terms#>` and the empty `:` prefix (`bdqffdq.owl:1`, `10`) are not used by any term and could be removed.

### S2. From Section 8.2 (the BDQ standard as one release)

*Superseded 2026-11-09:* BDQ is processed as a sequence of draft releases, one per date (Section 8.5); the current text of Section 8.2 describes it.

One run of `process.py` processes one complete release of one Standard. The BDQ standard is therefore one release, declared in one `config.yaml` and processed in one run, from the `process` directory: `python process.py --dry-run` to preview, then `python process.py`. The inputs, kept on `bdq-source`, are:

`config.yaml` declares the complete current composition of the Standard, and rerunning the same release converges on the current inputs (`process-vocabulary.md` Sections 3.7 and 7.4). The release can therefore be built up in steps with the same `date_issued`. The first step covers the five simple vocabularies and their Lists of Terms; later steps add `bdqffdq`, `bdqtest`, and the other documents, rerunning each time. Each rerun reconciles the parts of the Standard and the Standard version snapshot to what `config.yaml` then declares.

### S3. From Section 8.5 (version dates, before the decision)

*Superseded 2026-11-09* by the decision in Section 8.5 to replay the BDQ draft dates as a sequence of releases.

`process.py` gives every version created in a run the single `date_issued` from `config.yaml`. The version IRIs currently cited in BDQ documents (`…-2024-09-30`, `…-2026-04-22`) will not exist on rs.tdwg.org. The first rs.tdwg.org version of each term should carry the date of the processing run (for the public review) and, after ratification, the ratification date; BDQ documents must be regenerated to cite the rs.tdwg.org version IRIs.

### S4. From Section 9.3, items 2–5 (axioms file, merge step, serving, ontology version IRI, as first designed)

*Superseded 2026-11-09 to 2026-11-12* by Sections 9.5 and 9.6: the axioms are the extension term list `https://rs.tdwg.org/bdqffdq/extension/`, the generator is `process/build_ontology.py`, the ontology IRI is the vocabulary IRI, `owl:versionIRI` is the vocabulary version, and the restrictions are in form 2. The current items 2–5 are in Section 9.3.

2. **Axioms file.** This is what the SDS (Section 4.4.2.2) calls a *vocabulary extension term list*: axioms asserted in a document separate from the basic term list, itself typed `owl:Ontology`, while the basic term list SHOULD NOT be declared an `owl:Ontology`. Whether it gets its own term list IRI (e.g. `https://rs.tdwg.org/bdqffdq/axioms/`), as in the SDS example, is open. `bdqffdq/bdqffdq-axioms.ttl` in rs.tdwg.org containing the ontology header (`owl:Ontology`, label, notes, license, `owl:versionIRI`), the 15 `owl:Restriction` ranges, and the 2 `owl:AllDisjointClasses` axioms, i.e. about 80 triples. It is edited by hand when those structures change, which is rare.

3. **Merge step.** A script (in rs.tdwg.org `process/`, or in this repository reading from rs.tdwg.org) builds `bdqffdq.ttl`, `.rdf`, and `.jsonld` from `bdqffdq/bdqffdq.csv` plus the axioms file, using the same column mappings. When first built, it should be checked for graph isomorphism against the current `bdqffdq.owl` (rdflib `isomorphic`), apart from the intended changes (`dcterms:issued`, version IRI).

4. **Serving.**
   - Term IRIs (`https://rs.tdwg.org/bdqffdq/terms/{term}`) dereference through the generic handler from the term list: labels, definitions, types, subclass and subproperty links, named ranges, versions. Restriction ranges are absent from term-level responses.
   - The whole ontology is served either from generated files in rs.tdwg.org (a route like Option B1) or from `bdq.tdwg.org` (a redirect like Option A).
   - The ontology IRI `https://rs.tdwg.org/bdqffdq/terms` and the term list IRI `https://rs.tdwg.org/bdqffdq/terms/` resolve through the same handler (`html/restxq.xqm:289-310`). Either they are treated as the same resource, with that route (once patched for `https`, Section 7.2) returning the term list, which links to the ontology serializations, or a dedicated route returns the ontology.

5. **Ontology version IRI.** Replace `owl:versionIRI <https://rs.tdwg.org/bdqffdq/terms/1.0>` with the term list version IRI that `process.py` generates (`https://rs.tdwg.org/bdqffdq/version/terms/YYYY-MM-DD`), so the ontology version and the TDWG version hierarchy coincide. This also avoids `1.0` being read as a term local name.

### S5. From Section 10.6 (the decision of 2026-11-10 to keep `urn:uuid:`)

*Superseded 2026-11-14:* the elements have resolvable IRIs (Sections 10.6, 10.9.9).

*Decided 2026-11-10, at least for now:* the structural nodes do not get resolvable IRIs; they keep their `urn:uuid:` identifiers. They are therefore described only within the graph of the Test they belong to, which is why a resolvable Test IRI must deliver the full graph of its related nodes (Section 10, requirement; T3). The analysis above stays as the record, should the question be reopened (see the Summary, item 4, and Section 15, question 5).

### S6. From Section 10.9.1 (the generation of `dist/bdqtest` by kurator-ffdq, as of 2026-11-10)

*Superseded 2026-11-14:* the graphs are built by rs.tdwg.org's `bdqtest_rdf.py` and `bdqtest_graphs.py`, per Test and per version, and `dist/bdqtest` comes from rs.tdwg.org (Sections 10.9.1, 10.9.9, 13.1).

The current generator, kurator-ffdq, builds the same structure with RDFBeans: every model class is an `@RDFBean`; a Test bean nests its information elements, Resource Type, Dimension, and Criterion as beans (hence their minimal descriptions); `composedOf` and `aggregatesResponsesFrom` are plain URI lists; Methods nest the Specification, which nests the Arguments; Policies nest the Use Case and list all their Tests. `TestUtil` saves each Test, Method, and Policy as roots into one repository and serializes the union; there is no per-Test output. `build_bdqtest_rdf.py` reproduces this. A per-Test graph is therefore the closure of the Test's bean, plus the closure of its Method's bean, plus its Policies restricted to this Test. The union of all per-Test graphs is the complete graph.

In the current `dist/bdqtest.ttl` (8651 triples): 253 Tests (148 Measures, 72 Validations, 29 Amendments, 4 Issues), a Test's own graph of 31 to 68 triples (35 on average), 99 information element nodes shared between Tests (keyed by label), 16 Policies with up to 106 Tests each, and 72 `aggregatesResponsesFrom` links.

### S7. From Section 10.9.4 (findings of 2026-11-10: the generation and documents before the work)

*Superseded 2026-11-13/14:* the documents, `dist/bdqtest`, and the served graphs use the canonical version IRIs and carry `bdqffdq:hasDateLastUpdated` (Sections 10.9.4, 13).

The current generation identifies a Test version in four ways, with two dates:

| Where | Form | Date |
|---|---|---|
| `bdqtest` RDF (kurator-ffdq `TestUtil.java`, lines 697-698; `build_bdqtest_rdf.py`): `rdf:about`, and the object of `forValidation` etc. | `…/bdqtest/terms/<uuid>-<date>` | `issued` |
| `bdqtest` List of Terms, "Term Version IRI" | `…/bdqtest/terms/version/<uuid>-<date>` | `DateLastUpdated` |
| Quick Reference Guide | `…/bdqtest/terms/<uuid>/<date>` | `DateLastUpdated` |
| `bdqtest_term_versions.csv`, `iri` column | `…/bdqtest/terms/version/<uuid>-<date>` | `DateLastUpdated` |

The List of Terms and the Quick Reference Guide use `DateLastUpdated` for 253 of 254 Tests (the exception is the Test whose two dates are equal). The RDF uses `issued` for the version, consistent with the semantics above, but neither kurator-ffdq nor `build_bdqtest_rdf.py` emits `DateLastUpdated`: there is no `bdqffdq:hasDateLastUpdated` in `bdqtest.ttl`, although `bdqffdq` defines the property (range `xsd:date`). The Implementers guide says implementations pick out a Test by its "Term Version IRI (`rdf:about`)", while the List of Terms gives a different IRI under that name.

### S8. From Section 10.9.5 (findings of 2026-11-10: the version identifiers in the implementations)

*Superseded 2026-11-13:* the FilteredPush libraries cite the canonical version IRI on `DateLastUpdated`, and `urn:uuid:` for Tests not in the standard (Section 13).

The FilteredPush libraries annotate each Test method with `@Provides("<uuid>")` (the term name) and `@ProvidesVersion("…")` (a version identifier). Of 203 `@ProvidesVersion` values in `event_date_qc`, `sci_name_qc`, `geo_ref_qc`, and `rec_occur_qc` (checked 2026-11-10):

| Library | Values | Forms | Date matches |
|---|---|---|---|
| `event_date_qc` | 35 | 26 `…/bdqtest/terms/version/<uuid>-<date>`, 9 bare `<uuid>-<date>` | `DateLastUpdated` 25, `issued` 1 |
| `sci_name_qc` | 54 | 38 `…/bdqtest/terms/<uuid>/<date>`, 16 `…/bdq/terms/<uuid>/<date>` | `DateLastUpdated` 33, neither 3, Test not in the CSV 18 |
| `geo_ref_qc` | 52 | 48 `…/bdqtest/terms/<uuid>/<date>`, 4 `…/bdq/terms/…` | `DateLastUpdated` 48, neither 1, not in the CSV 3 |
| `rec_occur_qc` | 62 | 54 `…/bdqtest/terms/<uuid>/<date>`, 8 `…/bdq/terms/…` | `DateLastUpdated` 42, neither 1, not in the CSV 19 |

No implementation uses the RDF's `…/terms/<uuid>-<issued>`. Where the date matches, it is `DateLastUpdated` (148 cases; `issued` once): implementations identify the behavioral version they implement, which fits the semantics in 10.9.3, and, by the assumption there, each such identifier names a real earlier term version, written in one of several spellings. The 5 values matching neither date, and the 40 citing Tests not in the current CSV (older or retired Tests, many in the `bdq/` namespace), are for the implementations to update.

### S9. From Section 12 (the change list per file as planned in Sept 2026)

*Superseded 2026-11-15* by Section 12, which lists the changes as implemented on `bdq-source` against `master`. (The review banner entry, added 2026-11-15, is kept in Section 12.4.)

**12.1 Created by `process.py` for each new BDQ term list**

For each of `bdqdim`, `bdqenh`, `bdqcrit`, `bdquc`, `bdqval`, and (Option C) `bdqffdq`, and (T1/T3) `bdqtest`: the `<db>/` and `<db>-versions/` directories with core CSV, `constants.csv`, `namespace.csv`, `-column-mappings.csv`, `-classes.csv`, `-replacements*.csv`, and `linked-classes.csv`; rows in `index/index-datasets.csv`, `term-lists/term-lists.csv` (and versions/members tables), `vocabularies/`, `vocabularies-versions/`, `standards/`, `standards-versions/`, and `html/redirects.csv` (`process/process.py:76-189`, `490-545`, `632-673`, `738-1215`).

**12.2 Hand-edited inputs**

- `process/bdq-revisions/bdq-revisions-YYYY-MM-DD/`: modification CSVs, `config.yaml`, and `vocab.yaml` per vocabulary (Section 8.2).
- Custom column mapping edits for extra columns (Sections 8.3, 9.3, 10.2).
- `process/document_metadata_processing/<doc-dir>/document_configuration.yaml` and `authors_configuration.yaml` per BDQ document.
- Option C: `bdqffdq/bdqffdq-axioms.ttl`. T1/T3: the `bdqtest` auxiliary GUID tables.

**12.3 `process/process.py`**

*Done* (`bdq-source`, Section 7.4 status): vocabulary version IRIs take the scheme of the configured vocabulary IRI, and preflight validates the scheme. No other change is needed for the simple vocabularies. T3 adds a separate BDQ-specific processing step rather than changing `process.py`.

**12.4 `html/restxq.xqm`**

- *Done:* add `page:canonical-iri` and use it in the document, vocabulary, and term list handlers and their version handlers, so each resolves to whichever scheme is recorded (Section 7.4).
- *Done:* `html/html.xqm`: make the term version test and the vocabulary version IRI scheme-aware (Section 7.4).
- Option A or C: a route for the whole `bdqffdq` ontology (redirect, or file serving as in Option B1).
- T3: a route `/bdqtest/terms/{id}` serving generated per-Test files.

**12.5 `index/dereferencing-test.py`**

Accept `https://rs.tdwg.org/` URLs (*done*, for database and document examples) and check that `https` vocabularies return `https` subjects, and add BDQ examples: a term from each simple vocabulary, a `bdqffdq` term and the ontology, a `bdqtest` Test, and the BDQ documents.

**12.6 Documentation in rs.tdwg.org**

`process/process-vocabulary.md` Section 3.3 now records the per-vocabulary protocol rule (*done*). It and `README.md` should also record that BDQ uses `https` IRIs, and describe any BDQ-specific steps (the `bdqffdq` merge, the `bdqtest` generation step).

**12.7 No change needed**

`index/load-db-from-github.py` and `docker/initialize-database.sh` need no change, provided BDQ CSV headers are valid XML names and datasets follow the standard layout.

### S10. From Section 14 (the recommended implementation approach, Sept 2026)

*Superseded 2026-11-15* by the status in Section 14: steps 1–4 are implemented on the BDQ branches and deployed; step 3 differs from what was planned (no merge route; form 2 restrictions kept).

1. **Agree on per-vocabulary `https`** with the rs.tdwg.org maintainers and the TDWG Technical Architecture Group, and patch `process.py`, `restxq.xqm`, `html.xqm`, and `dereferencing-test.py` on the `bdq` branch (Section 7.4).
2. **Deploy the five simple vocabularies** through `process.py` (Section 8), completing the standard-record bootstrap first (Section 8.2.1), using a source branch and `bdq` as the derived, deployed branch, and verify them on `bdq-public-review.rs.tdwg.org`.
3. **Deploy `bdqffdq` as a hybrid** (Option C): term list via `process.py`, axioms file, merge step, and a route or redirect for the whole ontology. If the BDQ maintainers first replace the restriction ranges and `owl:AllDisjointClasses` axioms (Section 3.3), no axioms file is needed (Section 9.4).
4. **Deploy `bdqtest` with full graphs** (T3): the flat term list and GUID tables in rs.tdwg.org as the source, the full graph of each Test generated and served from its IRI, and the complete serializations built from the same files. T1 and T2 are rejected (Section 10).
5. **Switch the BDQ build** to read from rs.tdwg.org, and freeze the files in `tg2/_review/vocabulary/`. *Revised 2026-11-13* (Section 13.1): the files become exports generated from rs.tdwg.org, and the build gains a draft mode that combines them with proposed changes, so that future draft revisions can be prepared in this repository and migrated into rs.tdwg.org on acceptance.
6. After ratification, the rs.tdwg.org maintainers merge the source branch to `master`, rerun processing with the ratification date, and make a release.

### S11. From Section 16 (the final conclusion, Sept 2026)

*Superseded 2026-11-15* by Section 16, which states the conclusion as implemented; the restriction ranges were intended and kept (form 2), and `bdqtest` needed no new route.

rs.tdwg.org can be the source of truth for all BDQ vocabularies, with differing degrees of fit:

- The five simple vocabularies fit the standard `process.py` pipeline, but still need the Section 8 preparation: column-mapping additions (8.3), data fixes (8.4), version-date choices (8.5), HTML redirects (8.6), and the standard-record bootstrap (8.2.1).
- `bdqffdq` fits as a hybrid: an ordinary term list for the per-term metadata, which is almost all of the ontology, plus a small axioms file for the restriction ranges and disjointness axioms, merged to produce the complete ontology. If the restriction ranges, which appear to be unintended, are replaced by named-class ranges and the disjointness axioms by pairwise `owl:disjointWith`, the ontology has no blank nodes and the term list alone is enough.
- `bdqtest` can be versioned as a flat term list with its GUID tables in rs.tdwg.org, but full-fidelity per-Test RDF from rs.tdwg.org needs either generated per-Test files served by a new route (recommended target) or an extension of the serializer.

In every case, the term-version files become outputs of rs.tdwg.org processing, and the BDQ build in this repository becomes a consumer of rs.tdwg.org data.

---

## Revision history

All revisions were made with Claude Code (Claude Opus 5.5). Revisions on the same date are given in one row, in order.

| Date | Revision |
|---|---|
| 2026-09-28 | Revised in place with Claude Code (Claude Opus 5.5) after checking each citation against the `rs.tdwg.org` repository (branch `bdq`, at that time identical to `master`) and this repository. Changes: corrected inaccurate citations and claims (ABCD handling, BDQ information element model, build pipeline, loader behavior); added deployment, routing, and `https` analysis; reframed the source of truth from "BDQ repository authoritative, rs.tdwg.org derived" to "rs.tdwg.org files authoritative for all BDQ vocabularies"; added sections on deploying the simple vocabularies (`bdqdim`, `bdqenh`, `bdqcrit`, `bdquc`, `bdqval`), options for `bdqffdq` (including a hybrid CSV + axioms approach), options for `bdqtest`, and the changes needed in this repository. A further revision the same day added the summary for the TDWG Technical Architecture Group and rs.tdwg.org maintainers, and Section 7.4 on making the protocol a per-vocabulary choice. A third revision added Section 3.3 on whether the `bdqffdq` blank nodes must be blank, Section 9.4 on a blank-node-free ontology, and Section 10.6 on resolvable IRIs for `bdqtest` structural nodes. A fourth revision added the OWL profile of `bdqffdq` (Section 3.2), expanded item 3 of the summary for the TAG, added links for the reader to the draft standard, and added Section 11 on metadata records for the human-readable documents (renumbering later sections). A fifth revision recorded that the landing page is covered by the standard record, and added a note for @tucotuco on document paths and names. Line numbers cited in this document were as of this revision. |
| 2026-09-30 | Added the standard bootstrap and review-status caveats after checking `process.py` and `tdwg_docs_metadata_update.py` on the `rs.tdwg.org` branch `bdq`. |
| 2026-11-09 | Work started on the `rs.tdwg.org` branches (Section 8.7, status). `master` (`18a520dc`, 61 commits ahead) was merged into `bdq`, and the source branch `bdq-source` was created from the result. Those commits include large changes to `process/process.py`, `process/document_metadata_processing/tdwg_docs_metadata_update.py`, `html/restxq.xqm`, and `html/html.xqm`, so **the line numbers cited below for those files refer to the pre-merge `bdq` (`b5e3c680`) and are now stale**. They will be rechecked, and the analysis revised where needed, as each step is carried out. A further revision the same day added a short policy for tracking rs.tdwg.org `master` (Section 8.7), and replaced the claim that a real standard number is needed before processing with a survey of standard numbers and placeholders and the decision to use `http://www.tdwg.org/standards/YYY` for the public review (Section 8.2.1). A third revision the same day rewrote Sections 8.2 and 8.2.1 for the release-level `process.py` now on rs.tdwg.org `master`: there is one `config.yaml` and one run for the whole BDQ release, `vocab.yaml` is no longer used, document metadata are declared in `config.yaml` instead of being processed by `tdwg_docs_metadata_update.py`, and the run needs placeholder decision metadata (decided: `decision_number: YYY`) and List of Terms document IRIs. Sections 11.1, 11.2, 11.4, and 12.2, which describe the old document workflow, have not been revised yet. A fourth revision the same day added the implementation status and test results of the per-vocabulary protocol change (Section 7.4, status; Sections 12.3 to 12.6). A fifth revision the same day rewrote Section 8.3 from BDQ's own RDF (`vocab_type: 2`, mapping table, mapping files kept as inputs, conversion checks, rerun constraint), added a status note to Section 8.4, and recorded the `--config` option in Section 8.2. A sixth revision the same day recorded these decisions: List of Terms document IRIs `https://rs.tdwg.org/{vocabulary}/doc/list/` (Sections 8.2.1, 11.3), `recommended` version status, and standard status `Draft Standard`. It also added the evaluation of same-release reruns, the whitespace and served-output findings including the JSON-LD bug (Section 8.3), @tucotuco's support for `--config` (Section 8.2), and questions 11 and 12 (Section 15). A seventh revision the same day recorded the inputs for the five simple vocabularies and the review-only conversion script `bdq_to_rs.py` on `bdq-source`, which is to be replaced by authoritative information in `rs.tdwg.org` (Section 8.3, *Conversion*; Section 8.7, status), and that the rerun fix is committed on `bdq-source` (Section 8.3, *Rerunning*). An eighth revision the same day recorded the deployment of the five simple vocabularies to `bdq-public-review.rs.tdwg.org` (Section 8.7, status). A ninth revision the same day corrected the count of dual-typed `bdqval` terms to 16 and the records affected by the JSON-LD bug (Darwin Core translations are not served), and recorded the fix and tdwg/rs.tdwg.org#619 (Section 8.3, *Served output*; Section 15, question 11). A tenth revision the same day recorded two decisions: Option C for `bdqffdq`, with a replicable, valid OWL ontology generated in rs.tdwg.org from the term list and a parallel axioms file by a general, documented tool (Section 9.5); and whole-vocabulary serializations of all BDQ vocabularies as artifacts of this repository's build in `tg2/_review/dist/`, separate from rs.tdwg.org's per-term serializations (Section 6.4). It updated the summary, Sections 6.2, 9.3, 13, and questions 2 and 3 of Section 15 accordingly. It also recorded that the generator is a general, documented tool; that `rdf:value` stays in rs.tdwg.org, following the TDWG Standards Documentation Specification (Section 4.5.4), while the generated OWL serializations replace it with `skos:notation` to stay in OWL 2 DL (Sections 3.2, 9.5); and that the axioms file follows SDS Section 4.4.2.2 (vocabulary extension term lists). An eleventh revision the same day recorded further `bdqffdq` decisions: the ontology IRI becomes the vocabulary IRI and the axioms the extension term list `https://rs.tdwg.org/bdqffdq/extension/` (SDS 4.4.2.2); `skos:notation` at term level beside `rdf:value`; form 2 for the 15 restriction ranges, with the analysis; cardinalities as prose and SHACL; `owl:AllDifferent` for the response codes and the SHACL rules for one result per Response; no disjointness for the families; ROBOT as an optional dependency; and the fix to the Vocabulary Extension document's rendering (Section 9.5; Section 15, questions 3 and 6; Section 13). A twelfth revision the same day recorded the `bdqffdq` inputs, deployment, generator, and the regenerated BDQ documents (Section 9.5, status), the dropping of the pairwise `owl:differentFrom` statements and no `owl:AllDifferent` for `ResourceType`, the comparison with the previous `bdqffdq.owl`, the term dates and the SDS Section 4.5 point about entailment properties (questions 13 and 14), and updated Section 13. It also recorded two decisions: on the review site the draft dates become placeholder term versions through a sequence of draft releases, becoming real term versions on ratification (Section 8.5), and the entailment-property boundary stays as it is, for discussion. A thirteenth revision the same day added Section 9.6, the `bdqffdq` extension term list as implemented on `bdq-source` and deployed on bdq-public-review.rs.tdwg.org (a term list record with versions and distributions, and its axioms served with its RDF), the decision to follow rs.tdwg.org's practice for distributions rather than SDS 4.4.3, and question 15. |
| 2026-11-10 | Recorded the merge of rs.tdwg.org `master` `9aa8f5a6` into `bdq-source` and `bdq` (Section 8.7, status), pull request tdwg/rs.tdwg.org#621 for the JSON-LD fix (Section 15, question 11), and an observation for the rs.tdwg.org maintainers on the missing `dcterms:modified` of term lists (Section 9.6). A second revision the same day recorded that options T1 and T2 for `bdqtest` are rejected: the public review needs the full graph of each Test, both as the complete serializations and per Test, so T3 is the option for the review (Summary item 4; Sections 6.2, 10, 10.7, 14; question 2); and that, at least for now, the structural nodes of `bdqtest` keep their `urn:uuid:` identifiers rather than getting resolvable IRIs (Section 10.6; question 5). A third revision the same day added Section 10.9, the T3 design as work in progress: what a Test's graph contains (with the guide's example as the reference), the design, the two dates of a Test, findings on the current generation, documents, and FilteredPush implementations, the version IRI form as open (question 16, leaning C), the counting Measures, and a triple store as a future direction; and added `bdqtest` follow-ups to Section 13. |
| 2026-11-12 | Recorded that the `bdqffdq` extension term list is versioned on changes to its axioms or to its member terms, and that the faithful axioms are dated 2024-10-01, a release of their own (decided 2026-11-12); and added the procedure for changing the axioms, with the resulting versions and two gaps, decision links (agreed: the decision should link to the extension term list) and the Vocabulary Extension document (Section 9.6; question 15). A second revision the same day recorded the implementation of the decision links (Section 9.6; question 15). A third revision the same day rewrote Section 11 for the release-level `process.py` (documents declared in `config.yaml`) and recorded decisions: document IRIs under the vocabulary for documents about one vocabulary and under `bdq` for the others; the Quick Reference Guide as one document with supporting pages; the index of normative sections as a development and review artifact, not a document; only the latest version of each document on the review site; and the corrected `bdquc` List of Terms title (Sections 11, 13; question 7). A fourth revision the same day recorded the document records for the ten documents other than the Lists of Terms (Section 11.4, steps 1 and 2); the corrected `document_configuration.yaml` files; option (a), document headers that cite the document versions in rs.tdwg.org (Section 11.4, step 5); the site's links to bdq-public-review.rs.tdwg.org; and follow-ups (Section 13). A fifth revision the same day recorded the landing page changes: its header cites the standard, and its Section 3.3.3 lists the decided IRIs; and the site's plain-text handling of IRIs not yet served (Section 13). A sixth revision the same day recorded the modeling of the single-record Measures that count Test outcomes, with their implementations in `bdq_workbench` and `rec_occur_qc` (Section 10.9.7), the `bdqval` release 2026-11-12 in rs.tdwg.org (Section 8.7), and the follow-up for version identifiers in implementations (Section 13). |
| 2026-11-13 | Recorded the implementation and deployment of `bdqtest` (option T3) on the rs.tdwg.org branches: its inputs and release sequence, the generated per-version graphs, the serving in `restxq.xqm` (graph files appended to RDF; the opt-in redirect from SDS-form version IRIs), the checks, and a JSON-LD fix found in testing (Sections 8.7, 10.9.2, 10.9.6; questions 2, 15, and 16); and updated the follow-ups (Section 13). A second revision the same day recorded that the ten documents other than the Lists of Terms are first issued in a release of their own, 2026-11-13 (decided 2026-11-13; Sections 8.7, 11.3, 11.4); the fix to `process.py` that this release needed, for a release that versions only Documents (question 17); and that this repository's build takes the documents' metadata from rs.tdwg.org (Sections 11.4, 13). A third revision the same day recorded that bdq-public-review.rs.tdwg.org serves this work after a rebuild-trigger push, with the checks of the live site (Section 8.7, status); the report of the `process.py` issue as tdwg/rs.tdwg.org#622 (question 17); and the follow-ups done in this repository: the filterable Quick Reference Guide and the site's links to `bdqtest` (Section 13). A fourth revision the same day recorded the comparison of `VALIDATION_COUNTRY_FOUND` with the guide's example and the check of the documents' SPARQL queries (Section 10.9.2); that the documents and the `iri` column cite each Test's current version; the canonical `@ProvidesVersion` values in the FilteredPush libraries and `urn:uuid:` for Tests not in the standard, and the related changes in `bdq_workbench`, kurator-ffdq, and `bdq_issue_to_csv`; the procedure for changing a Test and the statements of the sources of truth in the READMEs; and that `dist/bdqtest` is to be generated from rs.tdwg.org (Section 13). A fifth revision the same day corrected question 18: the empty Definition and Type on HTML term pages come from the HTML hard-coding the original column names, while newer term lists follow the templates' `definition` and `type` (a known issue, tdwg/rs.tdwg.org#65); it records the mapping-based fix for `https` vocabularies on the review branches and the listing of several types. A sixth revision the same day added Section 13.1, on maintenance and future draft revisions: rs.tdwg.org as the only source of truth for accepted content, tdwg/bdq as the place where changes are proposed and drafted, the tools between them (a baseline export, a draft build from the baseline plus proposals, and a migration tool), `bdq_usecase_builder` as a source of proposals, and what keeps options open; Section 13 and Section 14, step 5, are revised to match, and some follow-ups done the same day are marked done. |
| 2026-11-14 | Rewrote the Summary for the TAG and the rs.tdwg.org maintainers: the source of truth in rs.tdwg.org and the document metadata records are expected process, not issues; the four challenges are the OWL ontology (the boundary of the additional axioms, blank nodes), the graph-rich `bdqtest` vocabulary, serving files and continuous integration with the division of responsibilities for documents, metadata, per-term RDF, and complete documents (and a triple store as a direction), and `https` per standard; each as implemented on the BDQ branches. A second revision the same day recorded the baseline export and its check in the site build, the corrected `bdquc` controlled values, the regenerated ontology copies, the decision that rs.tdwg.org's `bdqtest_rdf.py` is the Test-graph builder for both repositories, and the maintainers' guide `tg2/maintenance/README.md` (Section 13.1). A third revision the same day recorded that `dist/bdqtest` can be generated from rs.tdwg.org with its Test-graph builder (Section 13). A fourth revision the same day added Section 10.9.9, the proposed model of current and versioned Test graphs: a term IRI returns the current graph and a version IRI a versioned graph, with versions of the elements on change, cascading upward. It records the reading of the SDS, of Steve Baskauf's description of rs.tdwg.org, and of the rs.tdwg.org implementation, and the discrepancies between them, with examples for `VALIDATION_COUNTRY_FOUND`. It reopens the identity of the structural nodes (Section 10.6; question 5), decided the same day: resolvable IRIs for the elements and their versions. It holds the switch of `dist/bdqtest` until the model is decided. A fifth revision the same day recorded the implementation of Section 10.9.9 on the rs.tdwg.org branches, `dcterms:hasVersion` and `dcterms:modified` in the current form, the revised queries and examples in this repository, and question 19; `dist/bdqtest` is generated from rs.tdwg.org in the current form (Section 13). A sixth revision the same day recorded the merge of rs.tdwg.org `master` with the upstream fix for tdwg/rs.tdwg.org#622 into the BDQ branches (Section 8.7, status; question 17). A seventh revision the same day recorded the check of the tools that read the BDQ definitions (`bdq_usecase_builder`, `bdq_issue_to_csv`, `bdq_workbench`, bdqtestrunner), the `bdqval:` parameter names in the FilteredPush libraries, the run of the implementations against the validation data, and the validation data rows that changes in external authorities have broken (Section 13). An eighth revision the same day recorded the rewritten distribution tables of the Lists of Terms, the `bdqffdq` Vocabulary Extension and ontology document, and the `bdqtest` guide, following SDS 3.3.3.2 (Description, IRI, Download URL): downloads of all terms from `tg2/_review/dist/`, now also as Turtle and JSON-LD for the five simple vocabularies and as `bdqffdq_terms.*` for the `bdqffdq` term list alone, and a separate table of each term list's record on rs.tdwg.org, which holds the list's metadata, versions and member IRIs but not the terms' definitions (so, under SDS 2.2.4, it is not a distribution of the term list; rs.tdwg.org emits no `dcterms:hasFormat` for term lists, SDS 4.4.3, for Darwin Core either); and the move of the export's provenance file to `tg2/_make_review/` (Section 13.1). |
| 2026-11-15 | Recorded the review banner on BDQ HTML pages in rs.tdwg.org, and that it is to be disabled on ratification, before BDQ goes to production (Section 12.4). A second revision the same day recorded three Section 13 follow-ups as done: the retirement of `temp_term-lists.csv` and `temp_namespaces.yaml`, the removal of `BDQ_RS_UNSERVED_PATTERNS`, and the Annotation example (already corrected on 2026-11-14). Later the same day: recorded `process/bdq-revisions/bdq_new_release.py` (`bdq-source` `58bcdbe6`), which creates a release directory from proposed Test rows (Section 13.1, flow 3, partly implemented), and release 2026-11-15 made with it, the Test example of VALIDATION_TAXON_UNAMBIGUOUS with the authorship "G. Perry, 1811" (`bdq-source` `eb0bf264`; `bdq` `e611485f`, `37ad1f72`; committed, not yet pushed; Section 8.7), and the validation data fixes for tdwg/bdq#346 by @tasilee (`0dc1c0b4`) carried into the template source (`fbf9820d`) (Section 13). A further revision the same day moved the revision notes from the head of the document into this table; updated the text throughout to the current state (the Summary, Scope, and Sections 1 to 16: resolvable element IRIs since 2026-11-14, the generated ontology and its IRIs, the release sequence and `--config`, the status lists, headings that said proposed or open, Section 12 rewritten as implemented, the status of Sections 13, 13.1, 14, 15, and 16, and question 20 added); added a note on stale line numbers (Section 1); and moved the analysis and plans that no longer describe the current state to the new section Superseded analysis (items S1 to S11), with a pointer from each original location. Host-relative links on BDQ HTML pages (`bdq-source` `e55739c4`, `bdq` `9f2301cd`, not yet pushed; Section 12.4). The `versions_uri` fix for the term list pages' "This version" (`bdq-source` `c9110055`; `bdq` `b5e092d4`, `2cb6d26f`; not yet pushed; Section 12.3). Noted that the standard is expected to go to production as a single release on the ratification date, without the draft-date history, which is kept on the review site for testing (Section 8.5; Section 14, step 6). Added the Summary for the review manager: the substantive changes to BDQ made in deploying it to rs.tdwg.org, with the reasons. Renamed `bdquc:SDM-Trees` to `bdquc:Species-Distribution-Modeling-Trees`, label "Species Distribution Modeling: Trees", throughout the release history, with the whole sequence reprocessed on `bdq` (Section 8.4), and removed the 24 unused rows of the policy GUID table. Recorded the regeneration of the FilteredPush libraries' generation inputs, the supplementary Test CSV columns, ISSUE_ANNOTATION_NOTEMPTY (tdwg/bdq#29), and the decision that Tests not in the standard are identified by `urn:uuid:` without resolvable versions until adopted, with the supplementary Test CSV changed to match (Section 13). Later the same day: the supplementary GUID gaps filled and their RDF/XML regenerated (kurator-ffdq now handles Tests not in the standard); a maintenance note on the supplementary Tests (Section 13.1); the Implementer's Guide wording on what implementations cite; question 10 decided (acceptable, as every review page carries the banner); `vocabulary/bdqffdq.owl` replaced by `dist/bdqffdq.owl`, with `vocabulary/bdqffdq_term_versions.csv` added (Section 13). |
| 2026-11-16 | Section 13 restructured: open items first, completed items each marked **Done** with their date, and the steps that belong to ratification moved to the new Section 13.2. Recorded as done: the builders' configurable rs.tdwg.org source (`BDQ_RS_SOURCE`), the draft build from a release under test (`draft_build.sh`, `export_rs_baseline.py --worktree`, `mark_draft.py`; Sections 13, 13.1, 14), and the last `http` BDQ IRI (in the regenerated supplementary RDF/XML). Later the same day: rs.tdwg.org documentation (README, `process/process-ontology.md` 5.3) and the dereferencing test's scheme check (Sections 12.5, 12.6); the `versions_uri` fix proposed upstream (tdwg/rs.tdwg.org#625); the fix for ISSUE_ANNOTATION_NOTEMPTY proposed on tdwg/bdq#29 put in place, release 2026-11-16 (Section 13), and then withdrawn: the Test definition and `bdqval:annotationSystem` stay as they are, and an AnnoSys implementation is developed outside BDQ, in `rec_occur_qc`, as support for a later change (Section 13). The existing TDWG practice for the boundary between the basic term list and the extension list added to question 14 and noted in the Summary for the TAG (item 1). |
| 2026-11-17 | Recorded releases 2026-11-16 (`bdqffdq:includedInPolicy` definition; the date reused after the withdrawal) and 2026-11-17 (Method labels "with Specification: Specification for:"; non-substantive versions of all 254 Tests; `bdq_new_release.py --unchanged-test`; the date-aware builder; modified guides and Quick Reference Guide), Section 8.7, and the 2026-11-15 release as pushed. In tdwg/bdq: the six supplementary ISSUE_…_NOTEMPTY Tests typed as Issues (`ec83c05b`), and the Labels in the Test validation data set to the standard's Test labels for 18 Tests (`96760608`). A Section 13 follow-up: `--unchanged-test` in rs.tdwg.org's "Changing a Test". Later the same day: that follow-up done (Section 13). |
| 2026-11-20 | Recorded release 2026-11-20 (Section 8.7): the Example Implementations of 105 Tests cite the November 2026 releases of the FilteredPush libraries, as in the reference list updated in tdwg/bdq (`80aaf1e8`, `fe897e1d`); an editorial change, with `dateLastUpdated` unchanged. A second revision the same day recorded, in Section 13.1, that the document content and its files (images, Test validation data) stay in tdwg/bdq's templates, with the maintainers' guide and the sources-of-truth table in `tg2/README.md` to match. Later the same day: the rerun of release 2026-11-20 recorded (Section 8.7), `oa:hasTarget` in the Web Annotation namespace. A further rerun the same day: the Web Annotation terms in the notes of two `bdqffdq` terms and in ISSUE_ANNOTATION_NOTEMPTY's IE Class, and 2026-11-20 versions of seven documents whose text had changed. |
| 2026-11-21 | Recorded release 2026-11-21 (Section 8.7): editorial corrections to the texts of 36 Tests, and new versions of the documents corrected in tdwg/bdq. Also recorded a second `process.py` fix for same-release reruns (Section 8.3, Section 12.3, question 12), and the repair of the 2026-11-20 term list versions, which had kept three stale members after that day's first rerun. |
| 2026-11-22 | Recorded releases 2026-11-22 (Section 8.7), editorial corrections to the texts of 33 terms of `bdqval`, `bdquc`, `bdqffdq`, and `bdqcrit` and to the synthetic data guide's abstract, and 2026-11-23, editorial corrections to 7 Tests (no "default" for three single-authority Tests; four examples). A second revision the same day added to question 15 how the members of an extension term list are linked to it with `dcterms:isPartOf` (SDS 4.4.2). A third revision the same day recorded release 2026-11-24 (Section 8.7): MEASURE_EVENTDATE_DURATIONINSECONDS's INTERNAL_PREREQUISITES_NOT_MET example no longer gives `NOT_REPORTED` as its result (tdwg/bdq#347). |
| 2026-11-23 | Recorded release 2026-11-25 (Section 8.7): MULTIRECORD_MEASURE_QA_TYPESTATUS_STANDARD counts an empty `dwc:typeStatus` as COMPLETE (tdwg/bdq#295). |
| 2026-12-10 | Added Table of Contents, rewrote the introductory part of the summary for the TAG and rs.tdwg.org maintainers to better stand on its own in an issue. |
| 2026-12-11 | Links to issues #347 (notes for the TAG and rs.tdwg.org maintainers, section content copied to create that issue) and #306 (notes for the review manager, content of section added as a comment on the issue) added |
| 2026-12-12 | Recorded release 2026-12-12 (Section 8.7): AnnoSys as the default annotation system of ISSUE_ANNOTATION_NOTEMPTY (tdwg/bdq#29), and the corrected definition of MULTIRECORD_MEASURE_QA_TYPESTATUS_STANDARD. |
