# Shared vocabularies

Vocabularies that change less often than the ontology live here once, instead of being copied to every
`src/X.Y.Z/vocabularies/` folder. Up to 1.7.0 each version folder carried its own copy; those folders are
kept as released.

| File | Version | What it is |
| --- | --- | --- |
| `siex.ttl` | 1.3.0 | The official SIEX catalogues (FEGA, Spain) as SKOS concepts |

A shared vocabulary has its own version: **the AgoraOWL release in which its content last changed**. So
`siex.ttl` stays at 1.3.0 until its content changes, whatever the AgoraOWL version.

**Where it is published.** Always under `/latest/vocabularies/`, where its IRI
(`https://w3id.org/AgoraOWL/vocabularies/siex`) resolves, and also in the folder of the release that
changed it, where its `owl:versionIRI` resolves. Other version folders only carry a small page that sends
the browser to the latest one, keeping the concept in the URL.

**Changing it.** Edit the file and set `owl:versionInfo` and `owl:versionIRI` to the AgoraOWL version that
will publish it, and the table above. `scripts/check_release_consistency.py` fails when the content changes
and the version does not.
