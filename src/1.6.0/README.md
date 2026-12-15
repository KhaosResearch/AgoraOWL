# AgoraOWL v1.6.0

**Theme: a verifiable credential for the attributes of a data space participant.**

The core ontology, `alignment.ttl`, the vocabularies and the core shapes are unchanged since 1.4.0, apart from
the documentation metadata read by Widoco
([`../1.4.0/README.md`](../1.4.0/README.md)); the participation roles are those of 1.5.0
([`../1.5.0/README.md`](../1.5.0/README.md)). 1.6.0 adds to the participation module what a data space
authority needs to attest, in a verifiable credential, what a participant is in that data space, so that
data offers can require it in their policies.

| Claim (JSON) | Property | Recommended values |
| --- | --- | --- |
| `participantRoles` | `:playsRole` (**new**, domain `foaf:Agent`) | `:ParticipationRoleScheme` (IDSA, DSSC, Simpl-Open) |
| `organizationType` | `dct:type` | ADMS publisher type, as in DCAT-AP |
| `sector` | `:activitySector` (domain widened to `:ParticipationProfile ⊔ foaf:Agent`) | NACE Rev. 2.1, every broader code included |

* **`:ParticipantAttributesCredential`** (new class, `⊑ cred:VerifiableCredential`, disjoint with
  `foaf:Agent`): its `credentialSubject` is the participant, identified by its DID.
* **`participant-attributes-credential.schema.json`**: JSON Schema of the credential, for its
  `credentialSchema`.
* **`participant-attributes-credential.context.jsonld`**: JSON-LD context that maps the three claims to the
  properties above, with IRI values. Read with it, the credential gives the same graph as
  `examples/participant-attributes-credential-example.ttl` (see `examples/participant-attributes-credential.json`).
* **`:playsRole`** is the counterpart of `:seeksRole`: the role a participant plays, as attested, versus the
  role it wants. With several data spaces, `org:role` on each `org:Membership` keeps them apart.
* **Exact comparison.** Credential-based policies compare values as text, so full IRIs are used, and a
  sector is stated with every broader NACE code (35.12 → 35.1, 35, D): a policy on the section, the division
  or the class then matches.
* **FOAF hierarchy.** The module now states `foaf:Organization ⊑ foaf:Agent` and `foaf:Person ⊑ foaf:Agent`,
  as FOAF does, so the disjointness of profiles, intents and credentials with agents reaches organisations.
* **Shapes.** `:AttestedAttributesShape` checks the attested values (roles from the scheme, IRIs for type
  and sector); the deprecated-role warning also covers `:playsRole`. New fixtures:
  `shacl-plays-role-out-of-scheme.ttl`, `owl-credential-is-agent.ttl`.

Compatibility: every 1.5.0 IRI keeps its meaning. `:activitySector` accepts more subjects than before; nothing
that conformed stops conforming.

## Documentation pages

| Page | Content |
| --- | --- |
| [Core](https://khaosresearch.github.io/AgoraOWL/1.6.0/index-en.html) ([es](https://khaosresearch.github.io/AgoraOWL/1.6.0/index-es.html)) | Classes and properties of `AgoraOWL.ttl` |
| [Participation module](https://khaosresearch.github.io/AgoraOWL/1.6.0/participation/index-en.html) ([es](https://khaosresearch.github.io/AgoraOWL/1.6.0/participation/index-es.html)) | `participation.ttl`: profiles, intents, memberships, roles, the participant attributes credential |
| [Alignment module](https://khaosresearch.github.io/AgoraOWL/1.6.0/alignment/index-en.html) ([es](https://khaosresearch.github.io/AgoraOWL/1.6.0/alignment/index-es.html)) | `alignment.ttl`: third-party domain and range axioms |
| [Vocabularies](https://khaosresearch.github.io/AgoraOWL/1.6.0/vocabularies/) | SKOS vocabularies, one anchor per concept |

## What is in this folder

| File | Role |
| --- | --- |
| `AgoraOWL.ttl` | The core ontology. OWL 2 DL conformant. |
| `alignment.ttl` | Optional third-party `domain`/`range` axioms, faithful to their source vocabularies. Not imported by the core. |
| `context.jsonld` | The JSON-LD context, published at `https://w3id.org/AgoraOWL/1.6.0/context.jsonld` (versioned, recommended) and `https://w3id.org/AgoraOWL/context.jsonld` (latest). Identical to the 1.4.0 one, so deployments that use `…/1.4.0/context.jsonld` need no change. |
| `participation.ttl` | Optional module (proposal of use, since 1.4.0): offerings and needs of organisations that want to join a data space, memberships, roles (1.5.0) and the participant attributes credential (**new in 1.6.0**). |
| `participation.context.jsonld` | JSON-LD context for the participation module only, so `context.jsonld` (used by EDC) is unaffected. Now maps `playsRole`. |
| `participant-attributes-credential.schema.json` | **New.** JSON Schema of the participant attributes credential, for its `credentialSchema`. |
| `participant-attributes-credential.context.jsonld` | **New.** JSON-LD context of the credential: maps its three claims to AgoraOWL and DCT properties, with IRI values. |
| `shapes/edaan-shapes.ttl` | Authoring shapes (unchanged since 1.4.0). |
| `shapes/edc-connector-shapes.ttl` | The wire profile: validates the `dcat:Dataset` an EDC connector publishes over DSP. |
| `shapes/participation-shapes.ttl` | Shapes for the participation module. New in 1.6.0: `:AttestedAttributesShape` for the attested roles, type and sectors. |
| `shapes/idsa-shapes.ttl` | IDS profile shapes. |
| `shapes/dcat-ap-alignment.ttl`, `shapes/cred-alignment-shapes.ttl` | DCAT-AP and quality (CRED) alignment shapes. |
| `shapes/compliance/` | The official DCAT-AP and DCAT-AP-ES shapes, unmodified. |
| `vocabularies/` | Bridge vocabularies: `observed-properties.ttl` (observable properties with labels, acronyms and alignments) and `siex.ttl`. Not imported by the core. |
| `examples/` | Authoring examples, the EDC payload and its DSP projection, `participation-example.ttl` and, new in 1.6.0, a participant attributes credential (`participant-attributes-credential.json`, and its graph in `participant-attributes-credential-example.ttl`). |
| `examples/negative/` | Fixtures that MUST be rejected (`owl-*`, `shacl-*`) or MUST warn (`warn-*`). |

Sections 1 to 5 describe what 1.4.0 introduced in the core and the participation module; it still applies.

## 1. Aligned with how EDC and DSP publish assets

```turtle
# A data asset as a DSP catalogue presents it (an EDC asset published as a dcat:Dataset)
<urn:asset:yield> a ids:Resource , dcat:Dataset , :DataAsset ;
    :hasFieldMapping [ a :FieldMapping ; :mapsField "yield_kg" ;
                       :mapsToSpecification <urn:agoraowl:spec:…> ; :hasUnit unit:KiloGM ] .

# and for an app: the same catalogue typing
<urn:asset:yield-predict> a ids:Resource , dcat:Dataset , :DataApp ;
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
python3 scripts/edc_catalog_projection.py src/1.6.0/examples/edc/asset-payload.jsonld \
        --local-context src/1.6.0/context.jsonld -o /tmp/catalog.ttl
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
edc.dataspace.profiles.agora.jsonld.context.urls=https://w3id.org/dspace/2025/1/context.jsonld,https://w3id.org/AgoraOWL/1.6.0/context.jsonld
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
