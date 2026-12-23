## 📐 Architecture Overview

![AgoraOWL architecture](../images/agoraowl-architecture.svg)

_Figure 1: Data assets describe their fields (supply); data apps and services describe what they take in and what they give (demand). Both sides point to the same data specifications, and that shared point is what makes matchmaking possible._

The figures below go into one part each: the catalogue and workflow context, the matchmaking flow and the classes.

### 🗂 Catalogue and workflow context

```mermaid
flowchart LR
    subgraph Catalogue ["Catalogue (DCAT-AP 3.0, CRED / UNE 0087)"]
        CAT["dcat:Catalog"]
        SRV["dcat:DataService<br/>(access point)"]
        DCAT["dcat:Dataset<br/>(every offered resource)"]
        POL["odrl:Offer<br/>(usage conditions)"]
        AGN["foaf:Agent<br/>(publisher)"]
    end

    subgraph AgoraOWL ["AgoraOWL"]
        DA[":DataAsset"]
        APP[":DataApp<br/>(dctype:Software)"]
        SVC["Service<br/>(dctype:Service)"]
    end

    subgraph Workflow ["Workflow and provenance (BIGOWL, PROV-O)"]
        COMP["bigwf:Component"]
        WF["bigwf:Workflow"]
        RUN["prov:Activity"]
    end

    CAT -- "dcat:dataset" --> DCAT
    CAT -- "dcat:service" --> SRV
    SRV -- "dcat:servesDataset" --> DCAT
    DCAT -- "odrl:hasPolicy" --> POL
    DCAT -- "dct:publisher" --> AGN

    DA -. "published as" .-> DCAT
    APP -. "published as" .-> DCAT
    SVC -. "published as" .-> DCAT

    APP -- ":implementsComponent" --> COMP
    COMP -- "part of" --> WF
    DA -- "prov:wasGeneratedBy" --> RUN
    RUN -- "prov:wasAssociatedWith" --> APP

    classDef catalogue fill:#f3e5f5,stroke:#7b1fa2,color:#1f2933
    classDef supply fill:#cfe8fb,stroke:#3a86bf,color:#1f2933
    classDef demand fill:#fde3c8,stroke:#d0813a,color:#1f2933
    classDef workflow fill:#fdf0c0,stroke:#b98f1f,color:#1f2933
    class CAT,SRV,DCAT,POL,AGN catalogue
    class DA supply
    class APP,SVC demand
    class COMP,WF,RUN workflow
```

_Figure 2: How the resources AgoraOWL describes appear in a catalogue, and how an app and the data it produces connect to a workflow._

### 🔄 Semantic Matchmaking Flow

```mermaid
flowchart LR
    subgraph Supply ["Supply"]
        Asset[":DataAsset"]
        Dist["dcat:Distribution"]
        Map[":FieldMapping<br/>(field, unit, data type)"]
        Metric[":Metric"]
        Asset -- "dcat:distribution" --> Dist
        Asset -- ":hasFieldMapping<br/>(single layout)" --> Map
        Dist -- ":hasFieldMapping<br/>(layout per distribution)" --> Map
        Map -- ":hasMetric" --> Metric
    end

    Spec{{":DataSpecification<br/>(key: feature of interest<br/>+ observable property)"}}

    subgraph Demand ["Demand"]
        App[":DataApp or service"]
        InProf[":InputProfile"]
        OutProf[":OutputProfile"]
        Cons[":DataConstraint"]
        App -- ":hasInputProfile" --> InProf
        App -- ":hasOutputProfile" --> OutProf
        InProf -- ":hasConstraint" --> Cons
    end

    Map -- ":mapsToSpecification" --> Spec
    InProf -- ":hasDataSpecification" --> Spec
    OutProf -- ":hasDataSpecification" --> Spec
    Cons -. "checked against the field and its metrics" .-> Map

    classDef supply fill:#cfe8fb,stroke:#3a86bf,color:#1f2933
    classDef demand fill:#fde3c8,stroke:#d0813a,color:#1f2933
    classDef core fill:#bfe6c9,stroke:#2f8f4e,color:#1f2933,stroke-width:3px
    class Asset,Dist,Map,Metric supply
    class App,InProf,OutProf,Cons demand
    class Spec core
```

_Figure 3: A dataset can feed an app or a service when a field mapping and an input profile reach the same specification and the constraints hold. The normative steps are in [Matchmaking Specification](#6-matchmaking-specification-normative-steps)._

### 🧬 Class Diagram

```mermaid
classDiagram
    direction LR
    class DataSpecification {
        key: FeatureOfInterest + ObservableProperty
    }
    class Service {
        dcat:Dataset with dct:type dctype:Service
        no class of its own
    }

    DataAsset --> Distribution : dcat distribution
    DataAsset --> FieldMapping : hasFieldMapping
    Distribution --> FieldMapping : hasFieldMapping

    FieldMapping --> Unit : hasUnit
    FieldMapping --> Metric : hasMetric
    FieldMapping --> DataSpecification : mapsToSpecification

    DataSpecification --> FeatureOfInterest : hasFeatureOfInterest
    DataSpecification --> ObservableProperty : hasObservableProperty

    DataApp --> InputProfile : hasInputProfile
    DataApp --> OutputProfile : hasOutputProfile
    Service --> InputProfile : hasInputProfile
    Service --> OutputProfile : hasOutputProfile

    DataProfile <|-- InputProfile
    DataProfile <|-- OutputProfile
    DataProfile --> DataSpecification : hasDataSpecification
    DataProfile --> DataClass : declaresDataClass
    InputProfile --> DataConstraint : hasConstraint
    DataConstraint --> Unit : requiresUnit
```

_Figure 4: Core classes. The unit lives in the field mapping (and in constraints), the data class in the profile, and a specification is identified by its (feature of interest, observable property) pair._

### CRED / DCAT-AP 3.0 Alignment (since v1.2.1)

As of version 1.2.1, AgoraOWL provides an alignment layer for the **Spanish Data Office (CRED)**, the **UNE 0087:2025** standard, and **DCAT-AP 3.0**. Conformance to a specific application profile must be established by running the corresponding official SHACL suite.

- **`dcat:Catalog`**: Acts as the root container for all assets and services within a data space.
- **`dcat:DataService`**: Describes technical access points. In a DSP catalogue the data service is the connector itself; a service offered to consumers is a `dcat:Dataset` with `dct:type dctype:Service` (since 1.7.0).
- **`odrl:Policy` / `odrl:Offer`**: Provides a standardized way to describe usage conditions, rights, and prohibitions, replacing generic text with machine-readable rules.
- **`foaf:Agent`**: Standardizes the representation of publishers, providers, and consumers.
- **ADMS Metadata**: Uses the Asset Description Metadata Schema for versioning (`adms:versionNotes`) and status tracking (`adms:status`).

This layer provides the "Discovery" and "Governance" metadata, while AgoraOWL's core provides the "Deep Semantics" required for automated processing and quality assessment.

### Alignment with the IDSA Information Model

In the IDSA model, **`ids:Resource`** is the generic notion of something offered in the data space
(and, in the IDS Information Model, every `ids:Resource` is a `dcat:Dataset`). It is refined into:

- **`ids:DataResource`**, used to describe data assets (datasets, files, etc.).
- **`ids:AppResource`**, the catalogue resource that offers a data app.

The app itself, as software, is **`ids:DataApp`**, which is not a resource in IDS. In AgoraOWL:

- **`DataAsset`** specialises `ids:DataResource` (supply side).
- **`DataApp`** specialises both `ids:DataApp` and, since 1.4.0, `ids:AppResource` (demand side): a
  DataApp published in a data space is also the catalogue entry that offers it. This is exactly how
  a DSP catalogue presents apps (every offered resource is a `dcat:Dataset`), so the
  properties whose domain is `ids:Resource` apply to apps as well. Since 1.7.0 it keeps only its IDS
  meaning, software the consumer deploys and runs, and carries `dct:type dctype:Software`.
- **Services** that run at the provider are not data apps: they are catalogue resources with
  `dct:type dctype:Service` and `dct:conformsTo` to their API description (since 1.7.0). Profiles,
  metrics and parameters apply to them as to data apps.
- Field mappings may hang from the dataset (the asset itself, as in EDC, where an asset
  has one physical layout) or from a distribution (when distributions of the same dataset differ).
  `:hasProfile` on datasets or distributions is deprecated in favour of `:hasFieldMapping`.

### Matchmaking Layer: Atomic Specifications and Field Mappings (since v1.2.1)

Since version 1.2.1, AgoraOWL consolidates the decoupled architecture that separates semantic meaning from technical schema to enable extreme reusability and symmetric app discovery.

#### 1. Atomic Data Specifications (`DataSpecification`)

Specifications are now **pure semantic units** that define WHAT is being measured (e.g., "NDVI for Olives", "Soil Moisture"). They contain:

- `:hasFeatureOfInterest` (generic category, e.g., Olives).
- `:hasObservableProperty` (semantic concept, e.g., NDVI).
  They do **NOT** contain column names, units, data classes or metrics.

Since 1.4.0 a specification is **identified by its pair** (`owl:hasKey (:hasFeatureOfInterest :hasObservableProperty)`): two IRIs with the same pair denote the same specification. Reuse an existing IRI for the pair, or mint the deterministic `urn:agoraowl:spec:<hex SHA-256 of "<FOI IRI>\n<OP IRI>">`.

#### 2. Data Profiles (`DataProfile`)

A profile groups specifications. It is the superclass of the app ports (`InputProfile` / `OutputProfile`, below), where it also carries the data class of the port (`:declaresDataClass`), and it can describe a shared group of specifications published once and referenced with `dct:conformsTo` by every dataset that follows it. Datasets and distributions no longer point to a profile (`:hasProfile` is deprecated since 1.4.0): their variables are those of their field mappings.

- `:hasDataSpecification`: Points to the reusable atomic specification.

#### 3. Field Mappings (`FieldMapping`)

This bridge layer connects an atomic specification to a specific field of the data. It hangs from the dataset when the dataset has a single physical layout, or from a distribution when distributions of the same dataset differ:

- `:mapsToSpecification`: Points to the reusable atomic specification.
- `:mapsField`: Specifies the column name or field (e.g., "ndvi_column").
- `:hasUnit`: Defines the unit of measure (QUDT, `http://qudt.org/vocab/unit/`) used in this dataset or distribution.
- `:hasDataType`: Defines the XSD data type.
- `:hasObservationMetric`: Defines the aggregation or statistical metric (e.g., DailyAverage).
- `:hasMetric`: Links technical quality metrics (e.g., Accuracy).

#### 4. DataApp Profiles (`InputProfile` / `OutputProfile`)

Apps define their ports through specialized profiles:

- `InputProfile`: Specifies what data an app needs (Demand).
- `OutputProfile`: Specifies what data an app produces (Supply).
- `:hasDataSpecification`: Specifies the needed/produced atomic variables.
- `:hasConstraint`: Defines requirements for units, data types, or thresholds (e.g., `requiresDataType: xsd:float`, `requiresUnit: Celsius`).

This enables high-precision matchmaking where an app's semantic and technical needs are compared against the field mappings of datasets and distributions.

#### 5. Automatic Discovery (Matchmaking)

By reusing the same semantic variable (`DataSpecification`) across supply (Datasets) and demand (Apps), the system can perform automated discovery:

- **Datasets** declare what specifications they provide via `FieldMapping`.
- **Apps** specify what specifications they require via `InputProfile`.
- Discovery is performed by comparing the required and provided atomic specifications: the same IRI or, equivalently, the same (feature of interest, observable property) pair.

---

#### 6. Matchmaking Specification (Normative Steps)

To ensure full semantic interoperability, agents MUST follow these validation steps.

> **Changed in v1.3.0.** The v1.2.x table referenced two things that did not exist:
> a property named `expectedValue` (the ontology declares `:constraintValue`) and a
> required `dct:format` for which no property existed at all. It also left the most
> important case undefined: what happens when a constraint **cannot be evaluated**
> because the candidate publishes no corresponding evidence. AgoraOWL's own reference
> example hit exactly that case - `SmartIrrigatorApp` requires `Accuracy >= 0.90` and
> the only matching `FieldMapping` in `eo-instances.ttl` carries no `:Metric` at all -
> so two conformant implementations could return opposite answers for the same pair.
> `:constraintEnforcement`, `:requiresFormat` and `:requiresMediaType` close the gap.

| Step | Rule | Validation mechanism |
| :--- | :--- | :--- |
| **1. Semantic match** | The app's `InputProfile` and the candidate's `FieldMapping` MUST share the same `DataSpecification` (same IRI or, since 1.4.0, same feature of interest and observable property). | SPARQL over the catalogue graph |
| **2. Data type** | If the constraint declares `:requiresDataType`, it MUST equal the mapping's `:hasDataType`. | Exact IRI match (XSD datatype IRIs) |
| **3. Unit** | If the constraint declares `:requiresUnit`, it MUST equal the mapping's `:hasUnit`. | Exact IRI match. Units MUST use the canonical `http://qudt.org/vocab/unit/` namespace; the `www.` variant is a different IRI and silently breaks every match. |
| **4. Observation metric** | If the constraint declares `:requiresMetric`, it MUST match the mapping's `:hasObservationMetric`. | SKOS `broader` / exact match |
| **5. Quality threshold** | If the constraint declares `:constraintValue`, it MUST also declare `:constraintOperator`, and the comparison is made against the `:metricValue` of the mapping's `:Metric` whose `:metricType` equals `:constraintMetricType`. Values of `:Accuracy`, `:Completeness`, `:Uniqueness`, `:Consistency` and `:Duplication` are on the closed unit interval `[0,1]`. | SHACL + SPARQL |
| **6. Format** | If the constraint declares `:requiresFormat` or `:requiresMediaType`, it MUST match `dct:format` / `dcat:mediaType` of the candidate's distribution. | Exact IRI match |

##### 6.1 Unevaluable constraints (normative)

A constraint is **unevaluable** against a candidate when the candidate publishes no
evidence for it - typically a quality threshold with no corresponding `:Metric`, or a
`:requiresMetric` with no `:hasObservationMetric`.

* A constraint carrying `:constraintEnforcement :Mandatory` that is unevaluable MUST
  cause the match to be **rejected**.
* A constraint carrying `:constraintEnforcement :Preferred`, or **no**
  `:constraintEnforcement` at all, that is unevaluable MUST **not** reject the match,
  but the candidate MUST be ranked below any candidate that satisfies it explicitly.

The default is `:Preferred`. This is a deliberate open-world reading: absence of a
published metric is absence of evidence, not evidence of failure. Publishers who need
the stricter reading declare it per constraint.

##### 6.2 Scale (normative)

`:metricValue` for any `:UnitIntervalMetric` MUST be a decimal in `[0,1]`. Connectors
that compute these figures as percentages MUST divide by 100 before publishing.
Comparing `93` against a `0.90` threshold succeeds silently and is a known source of
false matches; `shapes/edc-connector-shapes.ttl` rejects it.

---

## 🏛 Strategic Design Principles

This model follows three core principles for resilient data space annotation:

### 1. Reusable Semantic Variables

`DataSpecification` represents a scientific variable (e.g., _SoilMoisture_, _AirTemperature_). These are schema-agnostic and can be reused by hundreds of datasets, making them the "common language" of the data space.

### 2. Profiles as Grouping Units

`DataProfile` (and its specialisations `InputProfile` / `OutputProfile`) allows grouping multiple variables into a single logical unit. An app doesn't just need "data"; it needs a specific _profile_ of variables to function. A group of variables shared by many datasets is published once as a profile and referenced with `dct:conformsTo`.

### 3. Separation of Concerns

By separating the **Meaning** (Specification), **Structure** (FieldMapping), and **Requirement** (Constraint), we ensure that an application remains decoupled from the physical format (CSV, JSON, SQL) of the data asset.

---

> **Domain-Specific Catalogs: SIEX (FEGA)**
> Although AgoraOWL follows a "Zero-Local" vocabulary policy, we include a strategic exception for the **[SIEX (Spain)](https://www3.sede.fega.gob.es/bdcsixpor/catalogos)** catalogs. These codes are essential for the Spanish agricultural sector and government aid (CAP/PAC). Since no official RDF version exists, we curate them locally via automated CSV-to-SKOS transformation to support Spanish agri-food data spaces. The vocabulary has its own version and is published once: see [`src/vocabularies/README.md`](../src/vocabularies/README.md).

### Workflow perspective with BIGOWL

The **BIGOWL** part of the diagram introduces the workflow view:

- **`Workflow`** represents an analytical or data-processing pipeline.
- **`Component`** represents a step, operator, or module within that workflow.

Smart data apps are linked to this workflow layer by:

- **Data apps** are linked by **`:implementsComponent`**, meaning they realise or execute specific BIGOWL components.
- Components are **part of** a workflow, placing the app in the context of a larger analytical or processing chain.

This alignment allows:

- AgoraOWL to describe assets and apps at the data-space level.
- BIGOWL to describe how those apps participate in concrete analytical workflows.

Together, these layers provide a coherent view from real assets and services, through their semantic descriptions, to their role in executable workflows.

---

## 🔒 OWL 2 DL Conformance & Third-Party Alignment (v1.3.0)

Up to v1.2.1, `AgoraOWL.ttl` asserted ~110 `rdfs:domain` / `rdfs:range` axioms over
properties it does not own — DCAT, DCMI Terms, ODRL, FOAF. Sixteen of them
contradicted the source vocabulary (e.g. `odrl:permission`, `odrl:prohibition` and
`odrl:obligation` all shared range `odrl:Rule`, collapsing a distinction policy
engines depend on), and the ontology itself failed the OWL 2 DL profile (13
violations: annotation/data-property punning on `dct:modified`, and `rdfs:Resource`
/ `rdfs:Datatype` used as classes).

**As of v1.3.0:**

- The core ontology asserts **no logical axiom** over a third-party property.
  `robot validate-profile --profile DL` passes with zero violations.
- Corrected third-party axioms live in `alignment.ttl`, an **optional, opt-in**
  module — not imported by the core, so merging AgoraOWL with the real DCAT / ODRL
  / FOAF graphs no longer changes what those vocabularies mean.
- The OWL layer gained discriminating power it never had: `owl:AllDisjointClasses`
  across the structural layers (`DataSpecification`, `FieldMapping`, `DataProfile`,
  `DataConstraint`, `Metric`) and across `{DataAsset, DataApp}`, plus ten
  `owl:FunctionalProperty` declarations. Up to v1.2.1 there was not a single
  disjointness or functional axiom, so a reasoner could not detect a modelling
  error in any input graph — `robot reason` was a smoke test that could not fail.

SHACL remains the normative validation layer; OWL reasoning is a schema-coherence
check, not a data-validation mechanism. See `src/1.3.0/README.md` for the full
list of corrected axioms and `src/1.4.0/examples/negative/` for the fixtures that
now make the reasoner and the SHACL shapes fail on purpose.

---

## 🔌 Eclipse EDC Connector Profile (v1.3.0)

An asset stored in an [Eclipse EDC](https://projects.eclipse.org/projects/technology.edc)
connector and the `dcat:Dataset` a partner receives over the Dataspace Protocol are
**not the same graph**: EDC lifts every `edc:properties` entry to a direct
predicate of the dataset node it publishes. Validating the Management API
representation therefore says nothing about what partners actually see.

- **`context.jsonld`**: the JSON-LD context AgoraOWL publishes, consumed by EDC
  0.18+ via `edc.dataspace.profiles.*.jsonld.context.urls` to compact outgoing DSP
  messages.
- **`shapes/edc-connector-shapes.ttl`**: a self-contained SHACL profile that
  validates the graph a connector actually publishes — including a guard against
  copying `FieldMapping`/`DataSpecification` properties up to the dataset node for
  search faceting, which types the dataset as both at once and violates the new
  disjointness axioms.
- **`scripts/edc_catalog_projection.py`**: projects a Management API asset payload
  onto the DSP catalogue graph, reproducing EDC's loss of `@language`/`@type` on
  scalar asset properties (nested node objects survive intact).

See `src/1.4.0/examples/edc/` for a reference payload and its projection, and
`src/1.3.0/README.md` for how this was verified against Eclipse EDC Connector
v0.18.0.

---

## 🧭 What changed in 1.4.0

1.4.0 reviews the core against how annotated assets are published through Eclipse EDC and the
Dataspace Protocol: field mappings may hang from the dataset, a `DataApp` is also an
`ids:AppResource`, specifications are identified by (feature of interest, observable property), the
data class belongs to profiles, field mappings and datasets, and `:hasProfile` is deprecated. It also
adds an optional participation module for organisations that are not yet in a data space. See
[`docs/core-review-1.4.0.md`](core-review-1.4.0.md), [`src/1.4.0/README.md`](../src/1.4.0/README.md)
and [`docs/participation-module.md`](participation-module.md).

## 🧭 What changed in 1.5.0 and 1.6.0

Both releases change only the optional participation module; the core, `alignment.ttl`, the
vocabularies and the core shapes are unchanged since 1.4.0.

* **1.5.0** aligns the participation roles with IDSA RAM 4, the DSSC Blueprint and Simpl-Open (data
  provider, data consumer, data rights holder, service, application and infrastructure providers,
  intermediary, data space operator); `:DataRecipientRole` is deprecated in favour of
  `:DataConsumerRole`. See [`src/1.5.0/README.md`](../src/1.5.0/README.md).
* **1.6.0** adds `:ParticipantAttributesCredential`, a verifiable credential in which a data space
  authority attests a participant's roles (`:playsRole`), kind (`dct:type`, ADMS) and sectors
  (`:activitySector`, NACE Rev. 2.1 with every broader code), with its JSON Schema and JSON-LD context.
  See [`src/1.6.0/README.md`](../src/1.6.0/README.md).

## 🧭 What changed in 1.7.0

1.7.0 tells data apps and services apart with the DCMI Type vocabulary, the one DCAT recommends for
`dct:type`. A `:DataApp` keeps its IDS Information Model meaning, software the consumer deploys and runs
(`dctype:Software`); a service that runs at the provider is a catalogue resource with `dctype:Service`
and `dct:conformsTo` to its API description. The domains of `:hasInputProfile`, `:hasOutputProfile`,
`:hasPerformanceMetric`, `:implementsComponent` and `:parameter` become `:DataApp ⊔ dcat:Resource`, so
describing a service no longer makes a reasoner classify it as a data app. New shapes warn when the type
is missing or contradictory. See [`src/1.7.0/README.md`](../src/1.7.0/README.md).

## 🧭 What changed in 1.8.0

The terms and axioms do not change; validation notices more mistakes, always as warnings.
`shapes/term-usage-shapes.ttl` reports AgoraOWL terms that do not exist, which SHACL ignored until now, and
deprecated ones with their replacement. `shapes/edaan-shapes.ttl` checks that `:nullPercentage` and
`:uniquenessRatio` are between 0 and 1 and that geometries state their reference system. Every property and
class has an example, and the conformance suite keeps it so. SIEX has its own version and is published once.
See [`src/1.8.0/README.md`](../src/1.8.0/README.md).

---

## 📁 Repository Structure & Branching Model

This repository uses a `feat/*` -> `main` -> `gh-pages` git flow, automated by
[release-please](https://github.com/googleapis/release-please) for versioning
and changelog generation.

> [!NOTE]
> An earlier revision of this document described a `dev` -> `main` -> `gh-pages`
> flow with a mandatory `dev` staging branch. That branch exists but has been
> stale since before the EDAAnOWL → AgoraOWL rename and is not part of the live
> workflow — every recent release (v0.7.0 through v1.2.1) merged a feature
> branch directly into `main` via Pull Request. The description below matches
> what actually happens.

> [!CAUTION]
> **`gh-pages` branch is AUTO-GENERATED. DO NOT EDIT MANUALLY.**

1. **Feature branches** (e.g. `feat/v1.3.0-...`, `fix/...`): all new work,
   including new ontology versions. Commit messages MUST follow
   [Conventional Commits](https://www.conventionalcommits.org/) — release-please
   parses them to decide the next version number and to write the changelog.
   A commit under `src/<version>/` for a version folder that does not yet exist
   on `main` is what introduces a new ontology release; bumping requires at
   least one `feat:` commit (minor) or a `!`/`BREAKING CHANGE:` marker (major).

2. **Pull Request into `main`**: opened from the feature branch, targeting
   `main` directly. `.github/workflows/validate.yml` runs RDF syntax, the OWL 2
   DL profile, SHACL, and the conformance suite (`scripts/conformance_suite.py`)
   on every PR that touches `src/` or `scripts/`.

3. **Merge into `main`**: squash is fine when the PR title is itself a
   conventional commit (it becomes the single commit release-please reads);
   use a merge commit only when the PR's individual commits should each
   appear in the changelog. Commits typed `docs`, `chore`, `ci`, `build`,
   `test`, `refactor` or `style` are hidden and never cut a release
   (`.github/release-please-config.json`). `main` always represents the most recently merged state. The push triggers
   `.github/workflows/release-please.yml`, which opens or updates a
   `chore(main): release X.Y.Z` Pull Request carrying the computed version bump
   and the generated `CHANGELOG.md` entry — it does **not** publish anything by
   itself.

   - **Structure of `main`**:
     - `/src/`
       - `X.Y.Z/` (One folder per version; the highest is the latest stable one, the others are kept as released)
       - `vocabularies/` (Shared vocabularies, with their own version: SIEX)
     - `/.github/workflows/` (The CI/CD workflows)

4. **Merging the release-please PR** is what actually cuts the release: it
   bumps `.github/.release-please-manifest.json`, updates `CHANGELOG.md`,
   creates the git tag (e.g. `v1.4.0`), and publishes a GitHub Release. Only
   *this* merge is irreversible in the way a public release is — review its
   generated CHANGELOG before merging it.

5. **`gh-pages` branch**: the GitHub Release (step 4) triggers
   `.github/workflows/deploy-docs.yml` (`on: release: types: [created]`), which
   builds the Widoco documentation, the vocabulary docs
   (`scripts/generate_vocab_docs.py`), and publishes everything to `gh-pages` —
   the branch served at <https://khaosresearch.github.io/AgoraOWL/>. To fix the
   documentation of a released version without a new release, run the workflow
   by hand (`workflow_dispatch`) with `version=X.Y.Z`: it republishes that
   folder in place (`/latest/` is only replaced when X.Y.Z is the newest).

   - **Structure**:
     - `/latest/` (A mirror of the most recent version, plus the shared vocabularies in full: other versions only
       link to them, unless they changed them)
     - `/X.Y.Z/` (One folder per released version: the core pages
       `index-en.html` / `index-es.html`, the module pages under `participation/` and `alignment/`,
       the vocabulary pages under `vocabularies/`, and the published artefacts)
     - `.nojekyll` (Disables Jekyll on GitHub Pages)

---

## 🧪 Local Validation (Docker-based)

This repository includes a Docker-based local validation environment to check the ontology and its vocabularies _before_ creating a new release.

The validation pipeline (`scripts/local-validate.sh`, the same steps as `.github/workflows/validate.yml`)
runs against the **latest version folder**, the highest `src/X.Y.Z/`:

1. **RDF syntax** (`scripts/check_rdf.py`): every `*.ttl` file of the version folder, its
   vocabularies, examples and shapes must parse.
2. **SHACL** (`scripts/validate_shacl.py`, pySHACL): the examples against the authoring shapes
   (`shapes/edaan-shapes.ttl`, the participation shapes and the relevant compliance shapes).
3. **OWL 2 DL profile** (ROBOT `validate-profile`): the core alone, core + `alignment.ttl`, and
   core + `alignment.ttl` + `participation.ttl`.
4. **Conformance suite** (`scripts/conformance_suite.py`): positive examples must conform, every
   `owl-*` and `shacl-*` fixture in `examples/negative/` must be rejected (HermiT for OWL),
   every `warn-*` fixture must raise a `sh:Warning` and no violation, and RDFS inference with the core
   must not put any node of an example or of the EDC projection in two disjoint classes.
5. **OWL consistency** (ROBOT + ELK): `examples/test-consistency.ttl` and `examples/eo-instances.ttl`.

Both also run `scripts/check_release_consistency.py`: every place that names the current version (landing
pages, versions page, `CITATION.cff`, `SECURITY.md`, root README, Widoco metadata, negative-fixture table)
must agree with the latest folder, and no `TODO(release)` left by `scripts/new_version.py` may remain. The
CI workflow also checks that the DSP projection of the EDC example is up to date
(`scripts/check_projection_sync.py`), that the participant attributes credential conforms to its JSON Schema
(`scripts/check_credential_schema.py`) and that the vocabulary pages build (`scripts/generate_vocab_docs.py`).

If any step fails, the script stops with a non-zero exit code.

### Docker Image

All local validations run in the same Docker image, defined by the root-level `Dockerfile`:

- Base image: `eclipse-temurin:17-jdk-jammy` (JDK 17)
- Installs:
  - `python3`, `python3-pip`
  - Python packages: the pinned ones in `scripts/requirements.txt`
  - `wget` to download `robot.jar`
- Downloads ROBOT to:
  - `/opt/robot/robot.jar`
- Sets the default working directory to:
  - `/app`, where the repository is mounted at runtime (`-v <repo>:/app`).

### Scripts & Usage

Two convenience scripts are provided to run the full local validation pipeline:

- **Windows**: `scripts/local-validate.bat`
- **Linux/macOS**: `scripts/local-validate.sh`

Both scripts:

1. Build (or rebuild) the Docker image:

   ```bash
   docker build -t agoraowl-validator -f Dockerfile .
   ```

2. Detect the latest version under `src/`.

3. Run the steps listed above. The Windows script (`local-validate.bat`) runs a subset (syntax, SHACL,
   consistency); use the shell script or the CI workflow for the full set.

If any step fails, the script prints an error message and exits with a non-zero code.

### How to run

From the repository root:

- On Windows (PowerShell or CMD):

  ```bash
  .\scripts\local-validate.bat
  ```

- On Linux/macOS:

  ```bash
  chmod +x scripts/local-validate.sh
  ./scripts/local-validate.sh
  ```

> [!NOTE]
> These scripts are intended to be used locally by developers before creating a new release, and can also be integrated into CI pipelines if desired.

---

## 🔗 Resolvability (PID)

This repository manages the _source code_. The Persistent Identifiers (PIDs) (e.g., `https://w3id.org/AgoraOWL/...`) are resolved by the `.htaccess` file located in the [w3id.org repository](https://github.com/perma-id/w3id.org/tree/master/ids/AgoraOWL).

That `.htaccess` file points all requests to the documentation and files automatically built and published by our CI/CD workflow to the `gh-pages` branch, which is hosted at:

**`https://khaosresearch.github.io/AgoraOWL/`**
