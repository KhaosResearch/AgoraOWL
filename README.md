# AgoraOWL: An ontology for annotating data-space assets aligned with IDSA and BIGOWL

[![Deploy Ontology to GitHub Pages](https://github.com/KhaosResearch/AgoraOWL/actions/workflows/deploy-docs.yml/badge.svg)](https://github.com/KhaosResearch/AgoraOWL/actions/workflows/deploy-docs.yml)
[![Docs](https://img.shields.io/badge/docs-GitHub%20Pages-1f6feb)](https://khaosresearch.github.io/AgoraOWL/)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-green.svg)](LICENSE)
[![Ontology Version](https://img.shields.io/badge/stable-1.8.0-blue.svg)](src/1.8.0/)
[![PURL](https://img.shields.io/badge/purl-w3id.org-blue)](https://w3id.org/AgoraOWL/)
[![SHACL Validation](https://img.shields.io/badge/SHACL-Conformant-success)](src/1.8.0/shapes/edaan-shapes.ttl)
[![DCAT-AP-ES Alignment](https://img.shields.io/badge/DCAT--AP--ES-Alignment-brightgreen.svg)](https://github.com/datosgobes/DCAT-AP-ES)
[![OWL 2 DL](https://img.shields.io/badge/OWL_2-DL_conformant-blueviolet.svg)](src/1.8.0/AgoraOWL.ttl)

> **Sectoral Semantic Interoperability for Data Spaces**: Decoupling domain logic from technical schemas to enable automated matchmaking.

---

## 🚀 Overview

**AgoraOWL** is a lightweight ontology designed to operationalize Data Spaces. It bridges the gap between the **IDSA Information Model** (governance) and **BIGOWL** (analytical workflows), enabling:

- **DCAT-AP-ES 1.0.0 & DCAT 3.0 Alignment**: Standardized metadata and local SHACL shapes for validating the supported profile.
- **Symmetric App Profiling**: Formalized Input and Output ports for data apps and services, enabling automated pipeline chaining.
- **Data apps and services told apart (1.7.0)**: a data app is software the consumer runs (`dct:type dctype:Software`); a service runs at the provider (`dctype:Service`, `dct:conformsTo` to its API).
- **Decoupled Architecture**: A reusable `DataSpecification` (feature of interest + observable property) is linked to the physical layout of a dataset or distribution through `FieldMappings`, preventing schema leakage.
- **Technical Matchmaking**: Support for unit-aware, quality-aware, and data-type-aware constraints for formal interoperability, with an explicit enforcement policy for constraints that cannot be evaluated.
- **OWL 2 DL Conformant**: The core ontology asserts no logical axiom over third-party vocabulary properties; that alignment lives in an optional, opt-in module (`alignment.ttl`).
- **Validation that notices mistakes (1.8.0)**: SHACL warnings for AgoraOWL terms that do not exist or are deprecated, ready to use without loading the ontology.
- **Eclipse EDC Connector Profile**: A published JSON-LD context and dedicated SHACL shapes validate the `dcat:Dataset` graph an EDC connector actually publishes over the Dataspace Protocol.
- **Participation module (optional)**: What organisations offer and need before joining a data space, their memberships and roles (aligned with IDSA, the DSSC Blueprint and Simpl-Open), and a verifiable credential in which a data space authority attests a participant's roles, kind and sectors.

---

## ⚡ Quickstart (Minimal Example)

Annotate a Data Asset and a Data App using the decoupled model:

```turtle
@prefix : <https://w3id.org/AgoraOWL/> .
@prefix agrovoc: <http://aims.fao.org/aos/agrovoc/> .
@prefix dcat: <http://www.w3.org/ns/dcat#> .
@prefix dct: <http://purl.org/dc/terms/> .
@prefix dctype: <http://purl.org/dc/dcmitype/> .
@prefix ex: <https://example.org/> .
@prefix unit: <http://qudt.org/vocab/unit/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

# 1. Semantic Layer: WHAT is observed (feature of interest + observable property).
#    One specification per pair, reused by every dataset and app; the unit is not part of it.
#    Recommended IRI: urn:agoraowl:spec:<hex SHA-256 of "<FOI IRI>\n<OP IRI>">
ex:AirTemperature a :DataSpecification ;
    :hasFeatureOfInterest agrovoc:c_331557 ;   # air
    :hasObservableProperty agrovoc:c_7657 .    # temperature

# 2. Binding Layer: map it to a physical field of the dataset (or of one of its distributions)
ex:MyDataset a :DataAsset, dcat:Dataset ;
    dct:title "Weather station readings"@en ;
    :hasFieldMapping [
        a :FieldMapping ;
        :mapsToSpecification ex:AirTemperature ;
        :mapsField "temp_celsius" ;
        :hasUnit unit:DEG_C ;
        :hasDataType xsd:float
    ] .

# 3. Requirement Layer: what a service needs on one of its input ports
#    (a service runs at the provider; software the consumer runs is a :DataApp with dctype:Software)
ex:FrostRiskService a dcat:Dataset ;
    dct:title "Frost risk analysis"@en ;
    dct:type dctype:Service ;
    dct:conformsTo <http://example.org/frost-risk/openapi.json> ;
    :hasInputProfile [
        a :InputProfile ;
        :hasDataSpecification ex:AirTemperature ;
        :hasConstraint [
            a :DataConstraint ;
            :requiresUnit unit:DEG_C ;
            :constraintMetricType :Accuracy ;
            :constraintOperator :GreaterOrEqual ;
            :constraintValue "0.95"^^xsd:decimal
        ]
    ] .
```

---

## 🇪🇸 Strategic Alignment (Spanish Framework)

AgoraOWL reinforces the **[Marco de Interoperabilidad Técnico (MIT)](https://cred.digital.gob.es/content/dam/cred/img/docs/MarcoInteroperabilidadTecnico.pdf)** by:

- **Sectoral Semantic Interoperability**: By decoupling _technical mapping_ from _domain semantics_, AgoraOWL allows assets to reuse the same semantic library even if their physical schemas differ.
- **SIEX & FEGA Support**: Includes native SKOS alignments for Spanish agricultural catalogs, ensuring immediate operationality in the national context.

---

## 📘 Documentation

- **[Architecture Guide](docs/ARCHITECTURE.md)**: High-level view of the 4-layer model, OWL 2 DL conformance, and the EDC connector profile.
- **[Ontology Overview Diagrams (ES)](docs/ONTOLOGY_OVERVIEW_DIAGRAM_ES.md)**: Visual reference for the 4-layer symmetric architecture.
- **[Semantic Profiling Guide](docs/semantic-profiling-guide.md)**: Detailed matchmaking rules, including constraint enforcement.
- **[Interoperability Examples (ES)](docs/INTEROPERABILITY_EXAMPLES_ES.md)**: Real-world Spanish scenarios.
- **[Interactive Documentation (WIDOCO)](https://khaosresearch.github.io/AgoraOWL/latest/index-en.html)**: the core, plus one page per optional module ([participation](https://khaosresearch.github.io/AgoraOWL/latest/participation/index-en.html), [alignment](https://khaosresearch.github.io/AgoraOWL/latest/alignment/index-en.html)).
- **[Vocabularies](https://khaosresearch.github.io/AgoraOWL/latest/vocabularies/)**: the SKOS vocabularies, one anchor per concept, searchable by label or code.
- **[Version-specific README (v1.8.0)](src/1.8.0/README.md)**: validation warnings for misspelled and deprecated terms, and examples of every property and class (previous: [v1.7.0](src/1.7.0/README.md)).
- **[Core review for 1.4.0](docs/core-review-1.4.0.md)**: Every finding of the review against real connector data, and the decision taken.
- **[Participation module](docs/participation-module.md)**: Optional module (proposal of use) for organisations that want to join a data space.

---

## 🛠️ Validation

Ensure your instances conform to AgoraOWL and DCAT-AP-ES rules:

```bash
# Verify using Docker-powered local suite
bash ./scripts/local-validate.sh
```

---

© 2026 [Khaos Research Group](https://khaos.uma.es/). Licensed under the **Apache License 2.0**.
