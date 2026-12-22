# AgoraOWL v1.7.0

**Theme: data apps and services, told apart with standard vocabularies.**

Up to 1.6.0 a service that runs at the provider, and that the consumer only sends requests to, could only be
described as a `:DataApp`, and describing its inputs or outputs made a reasoner classify it as one. In the
IDS Information Model, which `:DataApp` specialises, a data app is a software package that the consumer
deploys and runs itself, close to the data. 1.7.0 keeps that meaning and describes services with the DCMI Type
vocabulary, the one DCAT recommends for `dct:type`, so that any catalogue, inside or outside the data space,
can tell what each resource is.

| What the resource is | How it is described | Standard |
| --- | --- | --- |
| A service that runs at the provider | A catalogue resource (a `dcat:Dataset`, as a DSP catalogue presents it) with `dct:type dctype:Service` and `dct:conformsTo` pointing to its API description (e.g. OpenAPI) | DCMI Type, DCAT 3 |
| Software the consumer deploys and runs | `:DataApp` with `dct:type dctype:Software`; its distribution is the package, e.g. `application/vnd.oci.image.manifest.v1+json` | IDS Information Model, DCMI Type, IANA |
| The format of what it delivers | `dcat:mediaType` with an IANA media type | DCAT 3, IANA |
| The data it consumes and produces | `:hasInputProfile`, `:hasOutputProfile` | AgoraOWL (no standard covers it) |

```turtle
@prefix dctype: <http://purl.org/dc/dcmitype/> .

<urn:asset:irrigation-advice> a dcat:Dataset ;
    dct:type dctype:Service ;
    dct:conformsTo <https://example.org/irrigation-advice/openapi.json> ;
    :hasInputProfile [ a :InputProfile ; :hasDataSpecification <urn:agoraowl:spec:…> ] ;
    :hasOutputProfile [ a :OutputProfile ; :hasDataSpecification <urn:agoraowl:spec:…> ] .
```

* **Domains widened.** `:hasInputProfile`, `:hasOutputProfile`, `:hasPerformanceMetric`, `:implementsComponent`
  and `:parameter` go from `:DataApp` to `:DataApp ⊔ dcat:Resource`, and `:hasMetric` adds `dcat:Resource`.
  RDFS with the core no longer turns a service into a `:DataApp`.
* **The endpoint stays out of the catalogue.** The connector hands it over after the contract. This is also why
  a service is not modelled as a `dcat:DataService` with `dcat:endpointURL`: in a DSP catalogue the data
  service is the connector itself, and every offered resource is a `dcat:Dataset`.
* **Participation module.** `:realizedBy` accepts a service published as a `dcat:Dataset`, and the software
  intent says when it becomes a `:DataApp` and when a service.
* **Shapes (warnings, they never block publication).** A `:DataApp` without `dct:type dctype:Software`; a
  resource with profiles that says neither `dctype:Service` nor `dctype:Software`; a service without
  `dct:conformsTo`; a service also typed `:DataApp`. `:ProfileMatchmakingCoherenceShape` now checks every
  resource with input profiles, not only data apps. New fixtures: `warn-service-without-api.ttl`,
  `warn-data-app-without-software-type.ttl`, `warn-service-typed-data-app.ttl`,
  `warn-profiled-resource-without-type.ttl`.
* **Conformance suite.** A new inference check: RDFS with the core must never type a service as `:DataApp`.
  It fails with the 1.6.0 core on the new example `eo-instances.ttl` (Use Case 2b).
* **JSON-LD context.** Adds the `dctype` prefix.

Compatibility: every 1.6.0 IRI is kept. What changes is that `:DataApp` keeps only its IDS meaning and that a
resource with profiles is no longer inferred to be one. A provider-run service published as `:DataApp` still
conforms, with a warning; describe it with `dct:type dctype:Service` instead. The participant attributes
credential of 1.6.0 is unchanged ([`../1.6.0/README.md`](../1.6.0/README.md)).

## Documentation pages

| Page | Content |
| --- | --- |
| [Core](https://khaosresearch.github.io/AgoraOWL/1.7.0/index-en.html) ([es](https://khaosresearch.github.io/AgoraOWL/1.7.0/index-es.html)) | Classes and properties of `AgoraOWL.ttl` |
| [Participation module](https://khaosresearch.github.io/AgoraOWL/1.7.0/participation/index-en.html) ([es](https://khaosresearch.github.io/AgoraOWL/1.7.0/participation/index-es.html)) | `participation.ttl`: profiles, intents, memberships, roles, the participant attributes credential |
| [Alignment module](https://khaosresearch.github.io/AgoraOWL/1.7.0/alignment/index-en.html) ([es](https://khaosresearch.github.io/AgoraOWL/1.7.0/alignment/index-es.html)) | `alignment.ttl`: third-party domain and range axioms |
| [Vocabularies](https://khaosresearch.github.io/AgoraOWL/1.7.0/vocabularies/) | SKOS vocabularies, one anchor per concept |

## What is in this folder

| File | Role |
| --- | --- |
| `AgoraOWL.ttl` | The core ontology. OWL 2 DL conformant. |
| `alignment.ttl` | Optional third-party `domain`/`range` axioms, faithful to their source vocabularies. Not imported by the core. |
| `context.jsonld` | The JSON-LD context, published at `https://w3id.org/AgoraOWL/1.7.0/context.jsonld` (versioned, recommended) and `https://w3id.org/AgoraOWL/context.jsonld` (latest). The 1.4.0 one plus the `dctype` prefix (1.7.0), so deployments that use `…/1.4.0/context.jsonld` need no change. |
| `participation.ttl` | Optional module (proposal of use, since 1.4.0): offerings and needs of organisations that want to join a data space, memberships, roles (1.5.0) and the participant attributes credential (**new in 1.6.0**). |
| `participation.context.jsonld` | JSON-LD context for the participation module only, so `context.jsonld` (used by EDC) is unaffected. Now maps `playsRole`. |
| `participant-attributes-credential.schema.json` | Since 1.6.0. JSON Schema of the participant attributes credential, for its `credentialSchema`. |
| `participant-attributes-credential.context.jsonld` | Since 1.6.0. JSON-LD context of the credential: maps its three claims to AgoraOWL and DCT properties, with IRI values. |
| `shapes/edaan-shapes.ttl` | Authoring shapes. New in 1.7.0: the data app and service shapes (warnings). |
| `shapes/edc-connector-shapes.ttl` | The wire profile: validates the `dcat:Dataset` an EDC connector publishes over DSP. |
| `shapes/participation-shapes.ttl` | Shapes for the participation module. New in 1.6.0: `:AttestedAttributesShape` for the attested roles, type and sectors. |
| `shapes/idsa-shapes.ttl` | IDS profile shapes. |
| `shapes/dcat-ap-alignment.ttl`, `shapes/cred-alignment-shapes.ttl` | DCAT-AP and quality (CRED) alignment shapes. |
| `shapes/compliance/` | The official DCAT-AP and DCAT-AP-ES shapes, unmodified. |
| `vocabularies/` | Bridge vocabularies: `observed-properties.ttl` (observable properties with labels, acronyms and alignments) and `siex.ttl`. Not imported by the core. |
| `examples/` | Authoring examples, the EDC payload and its DSP projection, `participation-example.ttl`, the participant attributes credential of 1.6.0 (`participant-attributes-credential.json`, and its graph in `participant-attributes-credential-example.ttl`) and, new in 1.7.0, a service next to a data app in `eo-instances.ttl` (Use Case 2b). |
| `examples/negative/` | Fixtures that MUST be rejected (`owl-*`, `shacl-*`) or MUST warn (`warn-*`). |

Sections 1 to 5 describe what 1.4.0 introduced in the core and the participation module; it still applies.

## 1. Aligned with how EDC and DSP publish assets

```turtle
# A data asset as a DSP catalogue presents it (an EDC asset published as a dcat:Dataset)
<urn:asset:yield> a ids:Resource , dcat:Dataset , :DataAsset ;
    :hasFieldMapping [ a :FieldMapping ; :mapsField "yield_kg" ;
                       :mapsToSpecification <urn:agoraowl:spec:…> ; :hasUnit unit:KiloGM ] .

# and for a data app (since 1.7.0 with dct:type dctype:Software; a service run by the provider is not one)
<urn:asset:yield-model> a ids:Resource , dcat:Dataset , :DataApp ;
    dct:type dctype:Software ;
    :hasInputProfile [ a :InputProfile ; :hasDataSpecification <urn:agoraowl:spec:…> ] .
```

Up to 1.3.0, the first graph made the reasoner conclude that the asset was also a
`dcat:Distribution`, and the second one was unexpected for every property whose domain is
`ids:Resource`. Both are now intended. The conformance suite has a new inference check: RDFS with the
core must never put a node of an example, or of the EDC projection, in two disjoint classes
(including `dcat:Dataset` and `dcat:Distribution`).

## 2. Reusable specifications

A `DataSpecification` is the pair (feature of interest, observable property): *apple + size*. The unit
is not part of it (it lives in the `FieldMapping` or the `DataConstraint`), so the same specification
matches a dataset in millimetres and one in centimetres, and the unit constraint decides.

```turtle
:DataSpecification owl:hasKey ( :hasFeatureOfInterest :hasObservableProperty ) .
```

Two named specifications with the same pair are therefore the same specification. To reuse one:
point `:mapsToSpecification` / `:hasDataSpecification` at an existing IRI, or mint the deterministic
`urn:agoraowl:spec:<hex SHA-256 of "<FOI IRI>\n<OP IRI>">`, which every connector computes alike.
A group of specifications shared by many datasets (a "weather station" profile) is published once
as a `DataProfile` and referenced with `dct:conformsTo`.

## 3. A more discriminating OWL layer

New negative fixtures, each rejected by HermiT and accepted by 1.3.0:
`owl-metric-type-as-measurement` (`:hasMetric :Completeness`), `owl-two-operators`,
`owl-denormalised-semantics` (observable property copied onto the asset) and
`owl-two-iris-same-specification`.

## 4. Participation module (proposal of use)

The core describes resources that already exist in a data space. Before an
organisation joins there is nothing to describe yet, only an **intention**:
"we can offer olive production data in Excel", "we are looking for a
harvest-forecasting service". `participation.ttl` describes those intentions so
organisations can be matched with each other before onboarding, and keeps the
trace to the `DataAsset` or `DataApp` that later realises each offering.

```turtle
ex:SierraSurProfile a :ParticipationProfile ;
    :describesParticipant ex:SierraSur ;
    :activitySector nace:0126 ;                  # NACE Rev. 2.1
    :seeksRole :DataProviderRole ;
    :declaresIntent ex:OliveProductionData .

ex:OliveProductionData a :Offering ;
    :intentKind :DataIntent ;                    # data | service | software | collaboration
    :concerns agrovoc:c_12926 ;                  # AGROVOC "olives"
    dct:format filetype:XLSX .                   # optional hint
```

* **Two levels.** Kind and topic are enough to match. A data intent can
  optionally be refined with core profiles: an `:Offering` only by
  `:OutputProfile`, a `:Need` only by `:InputProfile`, so detailed intents are
  matched with exactly the DataApp semantics.
* **No side effects on the core.** It uses its own `:concerns` and
  `:activitySector` instead of `:topic` / `:hasDomainSector`, whose domain would
  classify an intention as an IDS resource.
* **Who takes part.** The participant is a `foaf:Agent`: a `foaf:Organization`
  (company, cooperative, university, public body...) or a `foaf:Person`. The kind
  of organisation is `dct:type` with the ADMS publisher-type vocabulary, as in
  DCAT-AP; no `Company` class is minted. Joining a data space is a W3C ORG
  `org:Membership` (member, `:DataSpace`, role, period and `:participantId`, the
  DID or EDC participantId), so the agent keeps its IRI and is never re-typed.
* **Provenance without new terms.** An intent may be `prov:wasGeneratedBy` a
  `prov:Activity` associated with a `prov:SoftwareAgent` (a language model that
  proposed it) and/or a `prov:Person` (who wrote or reviewed it). `dct:created`
  and `dct:modified` date the profile.
* **The OWL layer can fail.** Disjoint union Offering/Need, disjointness with the
  core structural layers and with `foaf:Agent`, `org:Membership` and `:DataSpace`
  (a profile is never the organisation itself), functional `:intentKind`,
  `:describesParticipant` and `:participantId`, inverse-functional
  `:declaresIntent`, `owl:AllDifferent` over the minted concepts. Six OWL and seven
  SHACL negative fixtures prove it (one of each added in 1.6.0), and two warning fixtures test the SHOULD-level
  rules (a role sought with no intent that backs it, an annotation with no agent).
* **Verified:** core + participation and core + alignment + participation are
  OWL 2 DL conformant and consistent (HermiT).

Rationale, modelling choices and a worked example: [`docs/participation-module.md`](../../docs/participation-module.md).

## 5. Eclipse EDC connector profile (unchanged since 1.3.0)

An EDC asset and the DCAT dataset a partner receives are **not the same graph**.
In the DSP catalogue the connector types the node `dcat:Dataset` and lifts every
`edc:properties` entry to a direct predicate of it, so shapes targeting
`dcat:Dataset` never fire on a Management API payload.

```bash
# turn a Management API payload into the graph partners actually see
python3 scripts/edc_catalog_projection.py src/1.7.0/examples/edc/asset-payload.jsonld \
        --local-context src/1.7.0/context.jsonld -o /tmp/catalog.ttl
```

Two EDC behaviours are load-bearing and are documented inline in
`examples/edc/asset-payload.jsonld`:

* A payload whose `@context` does not include the official EDC management
  context, or whose `@type` is not `Asset`, expands to **exactly one triple**.
  The semantic annotation is silently discarded. Put the semantic type
  *alongside*: `"@type": ["Asset", "agoraowl:DataAsset"]`.
* Language tags and datatypes are lost on **scalar** asset properties
  (`JsonValueToGenericTypeTransformer` keeps only the `@value`). They survive
  inside nested node objects, which is why the AgoraOWL subtree round-trips
  intact. Do not expect DCAT-AP-ES multilingual conformance from the DSP
  catalogue output.

Verified against Eclipse EDC Connector v0.18.0 (1.3.0); the context was checked again on EDC 1.0.0-RC4 for 1.4.0.

### Registering AgoraOWL as a dataspace profile

```properties
edc.dataspace.profiles.agora.name=agora
edc.dataspace.profiles.agora.protocol.version=2025-1
edc.dataspace.profiles.agora.protocol.binding=http
edc.dataspace.profiles.agora.protocol.namespace=https://w3id.org/dspace/2025/1/
edc.dataspace.profiles.agora.jsonld.context.urls=https://w3id.org/dspace/2025/1/context.jsonld,https://w3id.org/AgoraOWL/1.7.0/context.jsonld
```

The context compacts correctly together with the DSP 2025-1 context in EDC's own JSON-LD processor
(Titanium 1.7.0). The context published with the 1.3.0 release did not: it carried an empty-string
term that made every DSP 2025-1 response fail with `INVALID_TERM_DEFINITION`; it was fixed in place
shortly after the release. Checked on 2026-12-02 on a running EDC 1.0.0-RC4 connector: the datasets of
its DSP 2025-1 catalogue carry exactly the same RDF with the remote context as with plain `agoraowl:`
prefixes. Note that enabling the context changes the JSON keys partners see (`hasFieldMapping`
instead of `agoraowl:hasFieldMapping`), so clients that read keys literally instead of expanding the
JSON-LD must be ready for it. Prefer the versioned URL, as above: the latest one changes with every release.

## Validation

```bash
python3 scripts/check_rdf.py             # syntax
python3 scripts/validate_shacl.py        # SHACL, all profiles
python3 scripts/conformance_suite.py     # positives AND negatives
bash    scripts/local-validate.sh        # syntax, SHACL and OWL in Docker
```

`conformance_suite.py` is the one that matters: it asserts that the positive
examples conform **and** that every fixture in `examples/negative/` is rejected
by the layer that owns it (`warn-*.ttl` fixtures must instead raise a
`sh:Warning` and no `sh:Violation`). Set `AGORAOWL_ROBOT_JAR` to run the OWL fixtures.

### Known limitation of the upstream DCAT-AP-ES shapes

The official DCAT-AP-ES shape files carry `sh:sparql` constraints with no
`sh:prefixes` block. Prefixed names in those queries cannot be resolved, so those
particular constraints are not evaluated by any conformant SHACL-SPARQL engine.
This is upstream and is not patched here; AgoraOWL's own shapes declare their
prefixes properly and do execute.
