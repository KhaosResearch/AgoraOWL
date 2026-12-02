# Core review for 1.4.0

A review of the 1.3.0 core against what data spaces actually publish with it, mainly through
Eclipse EDC connectors and the Dataspace Protocol (DSP). The rule applied throughout: **when the
ontology and established publishing practice disagree, adapt the ontology**, unless that would
contradict a third-party vocabulary. Every change was checked against:

* the examples and the reference EDC DSP projection (`scripts/conformance_suite.py`,
  `scripts/local-validate.sh`);
* HermiT on every example, core alone and core + alignment;
* a corpus of 71 real annotated assets (data assets and data apps) taken from data spaces in
  operation, typed the way a DSP catalogue presents them (`ids:Resource` + `dcat:Dataset` + the
  AgoraOWL class), with SHACL and HermiT before and after: no new violation and no inconsistency;
  the only difference is that the unintended "dataset is also a distribution" inference disappears.

## Changed

| # | Finding | Change | Why the ontology, not the data |
| --- | --- | --- | --- |
| 1 | `:hasFieldMapping`, `:hasProfile`, `:isStreaming` had domain `dcat:Distribution`. In EDC, an asset has a single physical layout and is published in the DSP catalogue as a `dcat:Dataset` carrying the asset's properties, so field mappings declared on an asset hang from the dataset, and every such dataset was inferred to be a distribution. | Domain `dcat:Dataset ⊔ dcat:Distribution`. | Field mappings on the dataset are the natural place when a dataset has one layout; on a distribution when distributions differ. |
| 2 | `:DataApp` was only `ids:DataApp`, so 9 properties with domain `ids:Resource` (`securityClassification`, `recommendedUse`…) re-typed apps unexpectedly. | `:DataApp ⊑ ids:AppResource` (⊑ `ids:Resource`, as in the IDS Information Model). | A data app offered in a data space is a catalogue resource: the IDS model calls it `ids:AppResource`, and in a DSP catalogue every offered resource, apps included, is a `dcat:Dataset`. Authoring examples of apps now need a distribution, as DSP gives them. |
| 3 | `:anonymizationTechnique` had two `rdfs:domain` (= their intersection). | Domain `DataSpecification ⊔ ids:Resource`. | Plain modelling error. |
| 4 | `:hasMetric` domain did not include `:DataApp`, but `:hasPerformanceMetric ⊑ :hasMetric`. | `:DataApp` added to the union. | Plain modelling error. |
| 5 | Prefix `qudt:` pointed to `http://qudt.org/vocab/unit/`, so the range of `:hasUnit` / `:requiresUnit` was the non-existent class `vocab/unit/Unit`. | `unit:` → `vocab/unit/`, `qudt:` → `schema/qudt/`; range `qudt:Unit` (the real class). Examples use `unit:`. | No unit IRI changes. |
| 6 | Functional properties over enumerations could never fail (no unique-name assumption). | `owl:AllDifferent` over operators, enforcement policies, observation metrics and metric types. | — |
| 7 | `:hasFeatureOfInterest` / `:hasObservableProperty` had no domain while their comments allowed assets and metrics. | Domain `:DataSpecification`; comments point metrics to `:measuresProperty`. | Annotated assets use them only inside specifications. |
| 8 | ADMS value `publishertype:AcademicInstitution` does not exist; `PublicBody` neither. | `publishertype:Academia-ScientificOrganisation`; unused `PublicBody` removed. | — |
| 9 | The comment of `prov:wasGeneratedBy` told authors to point it at a DataApp (PROV-O range is `prov:Activity`). | Comment and architecture diagram show `asset → prov:Activity → prov:wasAssociatedWith → app`. No axiom added. | Nothing that follows the old comment becomes invalid. |
| 10 | `context.jsonld` defined short names for 17 individuals (`GreaterOrEqual`, `Mandatory`…) that never apply to `@type: @id` values, so authors relying on them got wrong IRIs. | Removed. | Titanium 1.7.0 (the JSON-LD processor of EDC) compacts the examples and the asset corpus byte-for-byte identically with and without them, alone and with the DSP 2025-1 context. |
| 11 | `:Metric` required exactly one `:metricName`; shapes and examples do not use it. | At most one. | `:metricType` replaced it. |
| 12 | Disjointness could not catch a metric definition used as a measurement. | `MetricType`, `ObservationMetric`, `ConstraintOperator`, `ConstraintEnforcement`, `DataAsset`, `DataApp` join the structural `AllDisjointClasses`. | The asset corpus stays consistent (HermiT). |
| 13 | `:reportingEntity` range `org:Organization` excluded people and quality tools. | Range `foaf:Agent`. | — |
| 14 | `alignment.ttl` narrowed `dqv:computedOn` (range) and `schema:thumbnailUrl` (domain) to `ids:Resource`; neither source vocabulary says so. | Both narrowings dropped. | Faithfulness to the source vocabularies, the stated rule of the module. |
| 15 | Labels and comments: `FieldMapping` "Vínculo de Perfil", `mapsToSpecification` "binds profile", `VerifiableDataSpecification` "Perfil de Datos Verificable", `DataConstraint` "Restricción de Calidad", `Timeliness` with two Spanish labels and outside the metric scheme, `ConstraintOperator` with no label, `declaresDataClass` documented only for specifications, typo "Codelsits", deprecated terms with no machine-readable replacement. | Fixed; every deprecated term has `dct:isReplacedBy`. | — |
| 16 | `:hasProfile` (dataset/distribution → DataProfile) is a coarse list of specifications without the field that carries each one. It came from 1.0.0, when the 0.9.0 monolithic profile (`conformsToProfile`) was split into reusable atomic DataSpecifications plus FieldMappings. | Deprecated (`dct:isReplacedBy :hasFieldMapping`), kept for compatibility. Docs no longer recommend it. | Reuse is kept without it: specifications are reused by IRI from `:mapsToSpecification`, and conformance to a published, shared profile is `dct:conformsTo`. Apps keep `:hasInputProfile` / `:hasOutputProfile`. |
| 17 | Specifications were re-minted inside every asset and app for the same (feature of interest, observable property) pair: in the corpus, 190 specification nodes for 38 distinct pairs. | `:DataSpecification owl:hasKey (:hasFeatureOfInterest :hasObservableProperty)`, a recommended deterministic IRI `urn:agoraowl:spec:<hex SHA-256 of "<FOI IRI>\n<OP IRI>">`, and a SHACL warning for two IRIs with the same pair. | Identity by the pair is what makes specifications reusable across publishers. The unit stays in the field mapping or constraint. |
| 18 | With specifications shared, a data class stated on a specification leaks to every dataset and app using the pair. | `declaresDataClass` documented on profiles (one per app port), field mappings and datasets; SHACL warning on specifications. Matchmakers may keep reading the old place. | Like the unit, the data class describes a usage, not the pair. A publisher can move it to the parent profile or mapping when it serialises, so existing data does not have to change at once. |

New regression checks: four OWL negative fixtures (`owl-metric-type-as-measurement`,
`owl-two-operators`, `owl-denormalised-semantics`, `owl-two-iris-same-specification`) and an
inference check in the conformance suite (RDFS + core must not put any node of an example or of the
EDC projection in two disjoint classes, including `dcat:Dataset` / `dcat:Distribution`). Run against
the 1.3.0 core, it reports the DSP projection as both a Dataset and a Distribution.

## Considered and not changed

* **Ontology header metadata** (creators, licence, title as object/data property assertions on the
  ontology IRI) is kept as it is because WIDOCO and Protégé render it. Only the invalid ADMS value
  was corrected.
* **`hasDataType` as an annotation property** (so that instance data with `xsd:*` values stays in
  OWL 2 DL) was tried and reverted: real instance data is not OWL 2 DL for many other reasons
  (e.g. `dcat:keyword` carrying both literals and concept IRIs), and the change made the reference
  example worse. "At most one" data type and unit is now also checked in the authoring shapes.
* **`dcat:mediaType` domain `dcat:Distribution`** in `alignment.ttl` is DCAT's own axiom. EDC assets
  have no distributions, so a media type declared as an asset property ends up on the DSP dataset,
  and a consumer that merges DCAT infers that dataset is also a distribution. The core does not
  assert the axiom; publishers that build their own DCAT graph should put `dcat:mediaType` (as an
  IANA IRI) and `dct:format` on a distribution.
* **`:hasSpatialCoverage` / `:hasTemporalCoverage`** are close to `dct:spatial` / `dct:temporal` but
  not equivalent (geometry vs. location), so no sub-property axiom was added.
* **Shape IRIs** live in the ontology namespace; renaming them would break references.

## Using `context.jsonld` with EDC and DSP 2025-1

The context published with the 1.3.0 release carried an empty-string term, so registering it in an
EDC connector made every DSP 2025-1 response fail with `INVALID_TERM_DEFINITION`. It was fixed in
place shortly after the release (`55fd54b`). Checked with EDC's own JSON-LD service (EDC 1.0.0-RC4,
Titanium 1.7.0, dspace 2025/1 context registered in the DSP 2025-1 scope, consecutive compactions)
and on a running connector: the datasets of a DSP 2025-1 catalogue carry exactly the same RDF with
the context as with plain `agoraowl:` prefixes. Registering it changes the JSON keys partners see
(`hasFieldMapping` instead of `agoraowl:hasFieldMapping`), so clients that read keys literally
instead of expanding the JSON-LD must be ready for it; prefer a versioned context URL.
