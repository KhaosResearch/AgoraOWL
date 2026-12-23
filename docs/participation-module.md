# Participation module (proposal of use, since AgoraOWL 1.4.0)

`src/X.Y.Z/participation.ttl` · shapes `src/X.Y.Z/shapes/participation-shapes.ttl` ·
example `src/X.Y.Z/examples/participation-example.ttl` · context `src/X.Y.Z/participation.context.jsonld` ·
[documentation page](https://khaosresearch.github.io/AgoraOWL/latest/participation/index-en.html)

Ontology IRI `https://w3id.org/AgoraOWL/participation`, version IRI
`https://w3id.org/AgoraOWL/participation/X.Y.Z`. Optional: the core does not import it and does not
depend on it. First published with 1.4.0; 1.5.0 aligned the participation roles with IDSA, the DSSC
Blueprint and Simpl-Open, and 1.6.0 added the participant attributes credential (§3, decision 15).

> **Resumen.** Antes de que una organización entre en un espacio de datos no hay activos que
> describir, solo intenciones: «tenemos diez años de producción de aceituna en Excel», «buscamos
> previsiones de cosecha». Este módulo las describe con dos niveles (tipo + tema con AGROVOC/EuroVoc,
> y opcionalmente perfiles de entrada/salida del núcleo), registra la pertenencia a espacios de datos
> con W3C ORG y la procedencia de la anotación (modelo de lenguaje, persona revisora) con PROV-O, de
> modo que una herramienta de emparejamiento previo a la incorporación pueda sugerir contactos y,
> cuando la organización entre, seguir cada oferta hasta el activo o la app que la publica.

## 1. Why

AgoraOWL describes resources that already live in a data space. The step before that is not covered:
an organisation that is considering joining has no asset yet, only an intention ("we have ten years of
olive production data in Excel", "we are looking for harvest forecasts"). Tools that help organisations
find partners before onboarding (pre-onboarding matchmaking) need to record those intentions, compare
them and, later, follow each offering to the resource that publishes it.

The module adds that layer without touching the core.

## 2. Model

```mermaid
classDiagram
    class ParticipationProfile
    class ParticipationIntent
    class Offering
    class Need
    ParticipationProfile --> "1" Agent : describesParticipant
    ParticipationProfile --> "*" Concept : activitySector (NACE)
    ParticipationProfile --> "*" Concept : seeksRole
    ParticipationProfile --> "*" ParticipationIntent : declaresIntent
    ParticipationIntent <|-- Offering
    ParticipationIntent <|-- Need
    ParticipationIntent --> "1" Concept : intentKind
    ParticipationIntent --> "*" Concept : concerns (AGROVOC, EuroVoc)
    Offering --> "*" OutputProfile : refinedBy
    Need --> "*" InputProfile : refinedBy
    Offering --> "*" DataAsset_DataApp_or_Service : realizedBy
    Agent <|-- Organization
    Agent <|-- Person
    Membership --> "1" Agent : org member
    Membership --> "1" DataSpace : org organization
    Membership --> "*" Concept : org role
    DataSpace --|> OrganizationalCollaboration
    ParticipationIntent --> "*" Activity : prov wasGeneratedBy
    Activity --> "*" Agent_or_SoftwareAgent : prov wasAssociatedWith
    Agent --> "*" Concept : playsRole (attested, 1.6.0)
    Agent --> "*" Concept : activitySector (NACE, 1.6.0)
    VerifiableCredential <|-- ParticipantAttributesCredential
    ParticipantAttributesCredential --> "1" Agent : credentialSubject
```

| Term | Kind | Meaning |
| --- | --- | --- |
| `:ParticipationProfile` | class | What one agent declares: sector, roles sought, offerings and needs. |
| `:ParticipationIntent` | class | Disjoint union of `:Offering` and `:Need`. Exactly one `:intentKind`. |
| `:Offering` / `:Need` | classes | Something the participant can provide / is looking for. |
| `:describesParticipant` | functional | The `foaf:Agent` (usually `foaf:Organization`) the profile is about. |
| `:declaresIntent` | inverse-functional | Profile → intent. An intent belongs to one profile. |
| `:activitySector` | object property | Economic activity of a profile or, since 1.6.0, of an agent. Recommended: NACE Rev. 2.1 (`http://data.europa.eu/ux2/nace2.1/…`). |
| `:seeksRole` | object property | Values of `:ParticipationRoleScheme` (since 1.5.0: data provider, data consumer, data rights holder, service provider with its narrower application and infrastructure providers, intermediary, data space operator; `:DataRecipientRole` is deprecated in favour of `:DataConsumerRole`). The terms follow IDSA RAM 4, the DSSC Blueprint and Simpl-Open; see `src/1.5.0/README.md`. |
| `:playsRole` | object property | Since 1.6.0. A role the agent plays in a data space, as its authority attests (for example in a `:ParticipantAttributesCredential`). Same values as `:seeksRole`. |
| `:ParticipantAttributesCredential` | class | Since 1.6.0. Verifiable credential in which a data space authority attests a participant's roles (`:playsRole`), kind (`dct:type`, ADMS) and sectors (`:activitySector`, NACE Rev. 2.1 with every broader code). JSON Schema and JSON-LD context: `participant-attributes-credential.schema.json`, `participant-attributes-credential.context.jsonld`. |
| `:intentKind` | functional | Values of `:IntentKindScheme`: `:DataIntent`, `:ServiceIntent`, `:SoftwareIntent`, `:CollaborationIntent`. |
| `:concerns` | ⊑ `dct:subject` | The topic(s), external-first (AGROVOC, EuroVoc, EU Data Theme). |
| `:refinedBy` | object property | Optional detail as core profiles: Offering → `OutputProfile`, Need → `InputProfile`. |
| `:realizedBy` | object property | Offering → the `DataAsset`, `DataApp` or service (a `dcat:Dataset` with `dct:type dctype:Service`, since 1.7.0) that publishes it once the participant has joined. |
| `:DataSpace` | class | ⊑ `org:OrganizationalCollaboration`. The data space as a collaboration of organisations. Candidate to move to the core. |
| `org:Membership` | reused (W3C ORG) | Taking part in a data space: `org:member` (the agent), `org:organization` (the `:DataSpace`), `org:role` (a value of the role scheme, also typed `org:Role`), `org:memberDuring` (optional `time:Interval`). |
| `:participantId` | functional, ⊑ `dct:identifier` | On the membership: the DID or EDC participantId the member has in that data space. |
| `foaf:Organization` / `foaf:Person` | reused | The kind of agent. The kind of organisation (company, university, public body...) is `dct:type` with the ADMS publisher-type vocabulary (`http://purl.org/adms/publishertype/`). |
| `prov:wasGeneratedBy` → `prov:Activity` → `prov:wasAssociatedWith` | reused | Who proposed or reviewed an intent: `prov:SoftwareAgent` for a language model, `prov:Person` for a human. |
| `dct:created`, `dct:modified` | reused | Dates of the profile. `dct:description` on the profile holds the free text the organisation wrote. |
| `dct:format`, `dct:accrualPeriodicity`, `dct:spatial`, `dct:description` | reused | Optional hints (EU file-type and frequency NALs recommended). |

## 3. Design decisions

1. **Two levels of detail.** The generic level (kind + topic) is always enough to suggest a contact:
   "olive data" and "olive-harvest services" should meet even if nobody says units or formats. A data
   intent may be refined with the core's own profiles, and then it is matched exactly like a DataApp.
   Restricting the direction (Offering ↔ OutputProfile, Need ↔ InputProfile) is what makes the
   refinement reuse the core matchmaking semantics instead of inventing new ones.
2. **The generic level does not reuse `DataSpecification`.** The core requires exactly one
   FeatureOfInterest **and** one ObservableProperty per specification. Generic declarations usually
   name only the thing ("olives"), not what is measured, so forcing them into specifications would
   either violate the core or push users into inventing an observable property.
3. **Own properties, not `:topic` / `:hasDomainSector`.** Both core properties declare the domain
   `DataApp ⊔ ids:Resource`. Using them on an intention would make a reasoner infer that the intention
   is an IDS resource or an app. `:concerns` and `:activitySector` have no such side effect.
4. **`foaf:Agent`, not `ids:Participant`.** An organisation exploring a data space is not yet a
   participant in the IDS sense (no connector, no identity). FOAF is already used by the core.
5. **Minted SKOS schemes only where nothing authoritative exists.** Intent kinds and participation
   roles are minted as concepts; since 1.5.0 the role terms and definitions follow IDSA RAM 4, the DSSC
   Blueprint and Simpl-Open, but no external mapping is asserted, because none of them publishes stable
   IRIs to verify one against.
6. **SKOS structure stays annotation-level,** as in the core (`skos:inScheme` is an annotation property
   there). Declaring it as an object property here would be illegal punning in OWL 2 DL; ROBOT caught it
   during development.
7. **Discriminating axioms, each with a negative fixture.** Disjoint union Offering/Need; disjointness
   from the core structural layers (an intention is never the asset itself: use `:realizedBy`);
   functional `:intentKind` plus `owl:AllDifferent` over the kinds (without it, a reasoner merges two
   kinds instead of failing); inverse-functional `:declaresIntent`.
8. **No `Company` or `Person` class of our own.** FOAF already has `foaf:Organization` and
   `foaf:Person` under `foaf:Agent`, and DCAT-AP already types publishers with the ADMS
   publisher-type vocabulary (`Company`, `Academia-ScientificOrganisation`, `PrivateIndividual(s)`...).
   Minting our own would only add mappings to maintain.
9. **A profile is never the agent.** `:ParticipationProfile` and `:ParticipationIntent` are disjoint
   with `foaf:Agent`, `org:Membership` and `:DataSpace`. The typical mistake (an organisation used as its own
   profile, `:P :describesParticipant :P`) is a contradiction, proven by a negative fixture.
10. **From candidate to participant: W3C ORG.** Being a participant depends on the data space, has a
    period and an identifier per space (a different DID in each). Typing the organisation as
    `ids:Participant`, or giving it a functional identifier, breaks as soon as it joins a second data
    space. Instead joining is an `org:Membership`: the organisation keeps its IRI before and after
    onboarding, a candidate is an agent with a profile and no membership, and the identifier lives
    on the membership (`:participantId`). An IDS alignment, if wanted, belongs in `alignment.ttl`.
11. **Provenance reuses PROV-O.** Intents are increasingly proposed by a language model from free
    text, so the matcher must know whether a person has reviewed them. That is said with an activity
    and its associated agents; no new term is needed.
12. **Roles must be backed by intents (SHOULD).** Seeking the data provider role with no data
    offering, the data consumer role with no data need, or a service, application or infrastructure
    provider role with no service or software offering raises a `sh:Warning`, not a violation: wanting a role before knowing what
    to offer is legitimate, but it gives the matcher nothing to work with.
13. **Service or software: who runs it.** If the provider does the work and delivers a result it is a
    service; if the other party uses the tool themselves (installed, SaaS or API) it is software.
    Collaboration is symmetric: offering and needing it both mean being open to it.
14. **Separate JSON-LD context.** `context.jsonld` is used by EDC connectors to compact DSP messages;
    new terms are kept in `participation.context.jsonld` so this module cannot affect them.
15. **Attested attributes (1.6.0).** Once an organisation is in, the data space authority can attest
    what it is there in a `:ParticipantAttributesCredential` (a `cred:VerifiableCredential` whose subject
    is the participant's DID): the roles it plays (`:playsRole`, the attested counterpart of
    `:seeksRole`), its kind (`dct:type`, ADMS publisher type) and its sectors (`:activitySector`, NACE
    Rev. 2.1). Data offers can then require those attributes in their policies. Those policies compare
    values as text, so the credential carries full IRIs and every broader NACE code (35.12 → 35.1, 35,
    D), and a policy on a section, division or class matches. The credential has its own JSON Schema
    and JSON-LD context (`participant-attributes-credential.schema.json`,
    `participant-attributes-credential.context.jsonld`) and is disjoint with `foaf:Agent`: it is a
    statement about the participant, not the participant.

## 4. Matching semantics this model supports

Not normative yet; this is how the pre-onboarding matchmaker uses the module.

| A | B | Relation |
| --- | --- | --- |
| Offering, topic *t* | Need, topic *t* or broader than *t* | **A covers B** (strongest) |
| Offering (data), topic *t* | Offering (service or software), topic *t* | **Complementary**: data plus the service that uses it |
| Offering, topic *t* | Offering of the same kind, topic *t* | **Same domain**: possible consortium or competitor |
| Need, topic *t* | Need, topic *t* | **Shared need**: candidates for a joint request |
| Offering refined by OutputProfile | Need refined by InputProfile | Core matchmaking (FOI + observable property, units, constraints) |

"Same topic" means the same IRI, an `skos:exactMatch` (e.g. AGROVOC ↔ EuroVoc) or a
`skos:broader`/`skos:narrower` path between them.

## 5. Validation

* `participation.ttl` merged with the core, and with core + `alignment.ttl`: OWL 2 DL conformant
  (`robot validate-profile`) and consistent (HermiT). The DL check is part of `validate.yml` and
  `local-validate.sh`.
* `participation-example.ttl` conforms to every authoring shape and to the module shapes.
* Negative fixtures: 6 OWL (`owl-offering-and-need`, `owl-intent-is-asset`, `owl-intent-two-kinds`,
  `owl-need-refined-by-output`, `owl-profile-describes-itself`, `owl-credential-is-agent`) and 7 SHACL
  (`shacl-intent-without-kind`, `shacl-need-refined-by-output`, `shacl-service-intent-refined`,
  `shacl-topic-as-literal`, `shacl-profile-two-participants`, `shacl-membership-without-data-space`,
  `shacl-plays-role-out-of-scheme`).
* Warning fixtures, which must raise a `sh:Warning` and no violation: `warn-role-without-intent`,
  `warn-annotation-without-agent`. The conformance suite gained this third category so that
  SHOULD-level rules are tested instead of being ignored. A valid control that imports the module is accepted by HermiT,
  so the OWL fixtures fail because of the axioms, not because of an unresolved import.
* The JSON-LD context round-trips the example: Turtle → compact JSON-LD → RDF is isomorphic.

## 6. Worked example: from free text to a suggested contact

**1. The organisation writes free text.** *"Somos una cooperativa olivarera. Tenemos diez años de
producción de aceituna por parcela en Excel y nos interesa compartirlos."*

**2. A tool annotates it** (for example, a language model choosing among AGROVOC/EuroVoc candidates,
then a person reviewing) and publishes the profile with `participation.context.jsonld`:

```json
{
  "@context": "https://w3id.org/AgoraOWL/1.6.0/participation.context.jsonld",
  "@graph": [
    { "@id": "https://example.org/participation/SierraSur", "@type": "Organization",
      "name": { "@language": "es", "@value": "Cooperativa Olivarera Sierra Sur (ficticia)" },
      "type": "publishertype:Company" },
    { "@id": "https://example.org/participation/SierraSurProfile", "@type": "ParticipationProfile",
      "describesParticipant": "https://example.org/participation/SierraSur",
      "activitySector": ["nace:0126"], "seeksRole": ["DataProviderRole"], "created": "2026-12-01",
      "description": { "@language": "es", "@value": "Somos una cooperativa olivarera. Tenemos diez años de producción de aceituna por parcela en Excel y nos interesa compartirlos." },
      "declaresIntent": ["https://example.org/participation/OliveProductionData"] },
    { "@id": "https://example.org/participation/OliveProductionData", "@type": "Offering",
      "intentKind": "DataIntent", "concerns": ["agrovoc:c_12926", "agrovoc:c_2ac7c9e1"],
      "format": "filetype:XLSX",
      "wasGeneratedBy": "https://example.org/participation/OliveAnnotation" },
    { "@id": "https://example.org/participation/OliveAnnotation", "@type": "Activity",
      "wasAssociatedWith": ["https://example.org/participation/AnnotationModel",
                            "https://example.org/participation/Reviewer"] },
    { "@id": "https://example.org/participation/AnnotationModel", "@type": "SoftwareAgent" },
    { "@id": "https://example.org/participation/Reviewer", "@type": "prov:Person" }
  ]
}
```

**3. It is validated** with `shapes/participation-shapes.ttl`: a missing kind or a topic given as a
literal is a violation; a role sought with no intent that backs it, or an annotation that does not
say who took part, is a warning.

**4. It is matched** with the semantics of §4. The harvesting company in the example offers
mechanised harvest *services* on *olives* (`c_12926`), the same topic as the cooperative's *data*
offering, so it is suggested as **complementary**. The supermarket chain's `Need` is about *harvest
forecasts* (`c_10170`): no concept links it to olive production data, so it is not suggested for this
offering (a matchmaker may still relate them through `skos:broader` / `skos:related` paths, with a
lower score). A matchmaker should explain each suggestion with the concepts that linked the two
intents, and rank intents proposed by a model and not yet reviewed below reviewed ones.

**5. When the cooperative joins a data space**, an `org:Membership` records it (member, `:DataSpace`,
role, `:participantId` = its DID there), and the offering is linked to the `DataAsset` that publishes
it with `:realizedBy`. The organisation keeps its IRI; the candidate profile stays as history.

The complete example, with four organisations and one person, is `examples/participation-example.ttl`.

## 7. Status and roadmap

* **Proposal of use.** Published with 1.4.0 so that tools can rely on stable IRIs, but terms may
  still change in a minor release with the feedback of pre-onboarding matchmaking pilots.
* **Open questions:** mapping the role scheme to an authoritative vocabulary if the DSSC publishes
  stable IRIs; whether match suggestions themselves (score, explanation, provenance) deserve terms,
  out of scope today; whether `:DataSpace` should move to the core once the core describes data
  spaces.
