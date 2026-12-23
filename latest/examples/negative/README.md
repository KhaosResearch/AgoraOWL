# Negative conformance fixtures (since v1.3.0)

Up to v1.2.1 every fixture in this repository was expected to PASS. A suite that
only contains passing cases cannot distinguish a working validator from a
vacuous one: when these fixtures were first written, `robot reason` could not
fail on *any* input because the ontology declared no disjointness, no functional
properties and no `differentFrom` axioms.

Each file below is a known-bad graph together with the layer that must reject it
and the expected message. Files named `warn-*` are graphs that must conform but
produce a SHACL Warning: they check advice that must not block publication. `scripts/conformance_suite.py` asserts that the
positive examples still conform AND that every fixture here is rejected.

| Fixture | Layer | Must be rejected because |
| --- | --- | --- |
| `owl-disjoint-layers.ttl` | OWL (HermiT) | one node is both a `DataSpecification` and a `FieldMapping` |
| `owl-two-specifications.ttl` | OWL (HermiT) | a `FieldMapping` maps to two provably different specifications |
| `owl-metric-type-as-measurement.ttl` | OWL (HermiT) | `:hasMetric :Completeness`: a metric definition used where a measurement belongs (1.4.0) |
| `owl-two-operators.ttl` | OWL (HermiT) | a constraint with two operators; the operators are `owl:AllDifferent` since 1.4.0 |
| `owl-denormalised-semantics.ttl` | OWL (HermiT) | `hasObservableProperty` copied onto the asset; its domain is `DataSpecification` since 1.4.0 |
| `owl-two-iris-same-specification.ttl` | OWL (HermiT) | two specification IRIs for the same (FOI, OP) declared different; the pair is an `owl:hasKey` since 1.4.0 |
| `shacl-spec-without-property.ttl` | SHACL | a `DataSpecification` with no `hasObservableProperty` |
| `shacl-mapping-without-field.ttl` | SHACL | a `FieldMapping` with no `mapsField` |
| `shacl-metric-out-of-scale.ttl` | SHACL | a completeness metric published as `93` instead of `0.93` |
| `shacl-non-canonical-unit.ttl` | SHACL | `hasUnit` pointing at `http://www.qudt.org/...` instead of `http://qudt.org/...` |
| `shacl-denormalised-semantics.ttl` | SHACL | `mapsField` copied up to the dataset node for search faceting |
| `shacl-threshold-without-operator.ttl` | SHACL | a `constraintValue` with no `constraintOperator` |
| `owl-offering-and-need.ttl` | OWL (HermiT) | one intent is both an `:Offering` and a `:Need` (participation module) |
| `owl-intent-is-asset.ttl` | OWL (HermiT) | a declared intention typed as the published `:DataAsset` itself (participation module) |
| `owl-intent-two-kinds.ttl` | OWL (HermiT) | one intent with two kinds; `:intentKind` is functional and the kinds are all different |
| `owl-need-refined-by-output.ttl` | OWL (HermiT) | a `:Need` refined by an `:OutputProfile` |
| `shacl-intent-without-kind.ttl` | SHACL | an intent with no `:intentKind` |
| `shacl-need-refined-by-output.ttl` | SHACL | a need refined by an `OutputProfile` (caught without a reasoner) |
| `shacl-service-intent-refined.ttl` | SHACL | a service intent refined by an AgoraOWL profile; only data intents can be |
| `shacl-topic-as-literal.ttl` | SHACL | `:concerns "aceituna"` instead of a concept IRI |
| `shacl-profile-two-participants.ttl` | SHACL | a profile describing two participants, one of them without `foaf:name` |
| `owl-profile-describes-itself.ttl` | OWL (HermiT) | an organisation used as its own profile; profiles are disjoint with `foaf:Agent` |
| `shacl-membership-without-data-space.ttl` | SHACL | an `org:Membership` whose `org:organization` is the data space's name as a literal |
| `owl-credential-is-agent.ttl` | OWL (HermiT) | one node typed both `:ParticipantAttributesCredential` and `foaf:Organization`; the credential is a statement about the participant, disjoint with `foaf:Agent` (1.6.0) |
| `shacl-plays-role-out-of-scheme.ttl` | SHACL | `:playsRole` with a NACE sector instead of a concept of `:ParticipationRoleScheme` (1.6.0) |
| `warn-role-without-intent.ttl` | SHACL, Warning | seeks the data provider role but only declares a need (must warn, not fail) |
| `warn-annotation-without-agent.ttl` | SHACL, Warning | an annotation activity that names no model or person (must warn, not fail) |
| `warn-service-without-api.ttl` | SHACL, Warning | a service (`dct:type dctype:Service`) with no `dct:conformsTo` to its API description (1.7.0) |
| `warn-data-app-without-software-type.ttl` | SHACL, Warning | a `:DataApp` without `dct:type dctype:Software` (1.7.0) |
| `warn-service-typed-data-app.ttl` | SHACL, Warning | a service that runs at the provider also typed `:DataApp` (1.7.0) |
| `warn-profiled-resource-without-type.ttl` | SHACL, Warning | a resource with an input profile that says neither `dctype:Service` nor `dctype:Software` (1.7.0) |
| `warn-unknown-term.ttl` | SHACL, Warning | a misspelled property, class and individual of AgoraOWL (1.8.0) |
| `warn-deprecated-term.ttl` | SHACL, Warning | `:profileCRS`, deprecated in favour of `:hasCRS` (1.8.0) |
| `warn-column-share-as-percentage.ttl` | SHACL, Warning | `:nullPercentage` 2.5 and `:uniquenessRatio` 87 instead of proportions (1.8.0) |
| `warn-geometry-without-crs.ttl` | SHACL, Warning | a dataset of `locn:Geometry` without `:hasCRS` (1.8.0) |
