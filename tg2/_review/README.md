# 📣 Welcome to the Public Review of the Biodiversity Data Quality (BDQ) Standard

**A public review period is pending and has not yet been announced**

Thank you for participating in the review of the proposed **Biodiversity Data Quality (BDQ)** standard.  

Please see, and comment on: [The Draft BDQ Standard](https://bdq.tdwg.org/draft/).

## 🧭 How to Approach the Review

The BDQ standard is complex. There are requirements about which documents must exist and even what they should look like. Because of this the body of documentation can be complex to navigate. It will help to think of the standard as having two major, interconnected parts:

- **BDQ Tests:**  
  Practical Tests and associated guidance for assessing biodiversity data quality.
- **Fitness For Use Framework:**  
  The theoretical foundation that defines key concepts of data quality "Fitness For Use".

## 🚀 Choose Your Review Path

### A. Introduction

First, read [**The Biodiversity Data Quality (BDQ) Standard**](./index.md) page. This is the introduction and landing page for the standard (see section '2.2.1 Standards landing page' in the [TDWG Standards Documentation Specification](https://github.com/tdwg/vocab/blob/master/sds/documentation-specification.md)). Then, you can approach the remainder of the review either from the practical perspective (the Tests) or from the theoretical one (the Framework). The landing pages provide overviews of the subjects they cover and refer to more detailed information in associated documents. The details of the individual terms are provided in the corresponding term list documents. The controlled vocabulary term list documents also act as the landing pages for those vocabularies.

### B. Documents emphasizing BDQ in Practice (the Tests)

Within the practical perspective there are two basic audiences, Users and Implementers, with fundamental interests in common. For either of these audiences, the [**BDQ Tests Quick Reference Guide**](docs/terms/bdqtest/index.md) is good continuation following the introductory [**The Biodiversity Data Quality (BDQ) Standard**](./index.md). The Quick Reference Guide is an informative go-to reference with only the essential information about the BDQ Tests. Also of common interest to Users and Implementers is the in-depth introduction to the Tests vocabulary - [**BDQ Tests: Concepts and Use**](docs/guide/bdqtest/index.md). After all of this orientational material, there are guides specifically targeting Users and Implementers:

#### 1. Users

- [**The Biodiversity Data Quality (BDQ) Standard**](./index.md)
- [**BDQ Tests Quick Reference Guide**](docs/terms/bdqtest/index.md)
- [**BDQ User's Guide**](docs/guide/users/index.md)

#### 2. Implementers

- [**The Biodiversity Data Quality (BDQ) Standard**](./index.md)
- [**BDQ Tests Quick Reference Guide**](docs/terms/bdqtest/index.md)
- [**BDQ Implementer's Guide**](docs/guide/implementers/index.md)
- [**Guide to Marking and Identifying Synthetic and Modified Data**](docs/guide/synthetic/index.md)

### C. Documents emphasizing BDQ in Theory (the Framework)

The BDQ Standard is formally based on the [**Biodiversity Data Quality Fitness For Use Framework (Ontology)**](dist/bdqffdq.ttl). The following documents explain the ontology and how it is extended for use with the BDQ Tests and Assertions (the Tests):

- [**Fitness For Use Framework: Concepts and Use**](docs/guide/bdqffdq/index.md)
- [**Fitness For Use Framework Vocabulary Extension**](docs/extension/bdqffdq/index.md)
- [**Biodiversity Data Quality Fitness For Use Framework (Ontology)**](dist/bdqffdq.ttl)
- [**Fitness For Use Ontology**](docs/bdqffdq/index.md) (minimal landing page)

### D. Vocabularies

The Tests and the Framework are linked with each other via **foundational vocabularies** and **controlled vocabularies of values**. The terms in these vocabularies are formally defined in the **List of terms** documents, one for each vocabulary defined by the BDQ standard.  IRIs in these documents follow the patterns in [TDWG Standards Metadata](https://tdwg.github.io/rs.tdwg.org/#2-iri-patterns). Following the guidance of the [TDWG Standards Documentation Specification](https://github.com/tdwg/vocab/blob/master/sds/documentation-specification.md), the Fitness For Use Ontology has term definitions in a List of Terms document (below), and axioms providing additional ontology logic in a Vocabulary Extension document (above). We recommend reviewing these vocabularies carefully as well:

- [**BDQ Tests and Assertions List of Terms (bdqtest:)**](docs/list/bdqtest/index.md)
- [**BDQ Controlled Vocabulary List of Terms (bdqval:)**](docs/list/bdqval/index.md)
- [**Data Quality Criterion Controlled Vocabulary List of Terms (bdqcrit:)**](docs/list/bdqcrit/index.md)
- [**Data Quality Dimension Controlled Vocabulary List of Terms (bdqdim:)**](docs/list/bdqdim/index.md)
- [**Data Quality Enhancement Controlled Vocabulary List of Terms (bdqenh:)**](docs/list/bdqenh/index.md)
- [**Fitness For Use Framework Ontology List of Terms (bdqffdq:)**](docs/list/bdqffdq/index.md)

### E. Supplementary

The standard is a result of a long history of development. The rationale for how the Tests and standard are defined, challenges encountered, and specifications for tests not included in the release of the standard are captured in the document

- [BDQ Supplemental Information](docs/supplement/index.md)

## 📥 How to Provide Feedback

To be determined. [File an issue](https://github.com/tdwg/bdq/issues/new/choose) on the tdwg/bdq repository in github or contact the review manager directly.

Note that as a draft standard, this document gives the identifiers the BDQ terms and documents will have when the standard is ratified and published, in the form `https://rs.tdwg.org/bdqtest/terms/{identifier}`.  During the public review they are served from the review instance of the TDWG infrastructure, https://bdq-public-review.rs.tdwg.org/, and the links on this site lead there.  After ratification, they will resolve at https://rs.tdwg.org/.

🙏 We appreciate your contributions to ensuring the clarity, relevance, and usability of the BDQ Standard!

## Related Documents and Issues

The [github tdwg/bdq/tg2/](https://github.com/tdwg/bdq/tree/master/tg2) directory contains documents that are intended to form part of the standard, as well as supporting resources to use, develop and maintain it, the deployed documents forming the standard are at [The Draft BDQ Standard](https://bdq.tdwg.org/draft/), and machine readable metadata is available at [a temporary bdq-public-review deployment of rs.tdwg.org](https://bdq-public-review.rs.tdwg.org/bdq/doc/users.ttl).

[Notes for the Review Manager](https://github.com/tdwg/bdq/issues/306).

[Issues for the TDWG TAG and maintainers of rs.tdwg.org](https://github.com/tdwg/bdq/issues/348).

