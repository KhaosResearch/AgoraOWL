# How to Contribute

Thank you for your interest in contributing to AgoraOWL!

## Reporting Issues

If you find a bug, inconsistency, or have a feature request, please [open an Issue](https://github.com/KhaosResearch/AgoraOWL/issues) in the repository.

## Submitting Changes (General Contributions)

For minor fixes or feature additions that don't constitute a new version:

1.  **Fork & Branch:** Fork the repository and create a descriptive branch from the `main` branch.

    ```bash
    # Make sure your main is up to date
    git checkout main
    git pull origin main

    # Create your new branch (e.g., feature/new-metrics)
    git checkout -b feature/new-metrics
    ```

2.  **Make Changes:** Modify the necessary `.ttl` files _within the latest version's folder_ (the highest `src/X.Y.Z/`).
3.  **Run Validation:** Execute `bash scripts/local-validate.sh` and `python scripts/conformance_suite.py` (positive examples must conform, negative fixtures must be rejected).
4.  **Commit & Push:** Commit your changes following [Conventional Commits](https://www.conventionalcommits.org/).
5.  **Open a Pull Request:** Submit a PR against the `main` branch.

---

## Automated Release Process (Release Please)

We use [Google Release Please](https://github.com/google-github-actions/release-please-action) to automate versioning and changelog generation.

### How it works

1.  **Commit Messages**: All commits must follow [Conventional Commits](https://www.conventionalcommits.org/).
    - `feat:` → Minor version bump (e.g., 0.5.0 → 0.6.0)
    - `fix:` → Patch version bump (e.g., 0.5.0 → 0.5.1)
    - `feat!:` or `BREAKING CHANGE:` → Major version bump
    - `docs:`, `chore:`, `ci:`, `build:`, `test:`, `refactor:`, `style:` → No release, and hidden from the changelog (see `.github/release-please-config.json`)

2.  **Release PR**: When changes are merged into the `main` branch, the **release-please** bot automatically checks commits since the last release.
    - If there are user-facing changes (`feat`, `fix`), it opens a **Release PR**.
    - This PR contains:
      - Updated `CHANGELOG.md`
      - Updated `.release-please-manifest.json` versions

3.  **Publishing**:
    - **Review** the Release PR created by the bot.
    - **Merge** the Release PR.
    - Only then will the bot:
      - Create a GitHub Release tag (`vX.Y.Z`).
      - Trigger the `deploy-docs.yml` workflow to build/publish documentation.

### Developer Workflow

You do **NOT** need to manually update `CHANGELOG.md` or version numbers. Just write good commit messages!

```bash
git commit -m "feat: add support for new bigowl components"
git commit -m "fix: correct typo in owl:imports"
git commit -m "docs: update contributor guide"
```

---

## External Vocabulary Strategy (v0.5.0+)

> [!IMPORTANT]
> **AgoraOWL follows an external-first strategy.** Use external standardized URIs directly whenever possible, and use local bridge vocabularies only when they add value through aliases, acronyms, explicit mappings, or missing concepts.

### Why External-First Vocabularies?

1. **Maintenance burden**: Local vocabularies require constant updates
2. **Interoperability**: External URIs are recognized across data spaces
3. **Authority**: FAO, EU, OGC maintain authoritative vocabularies
4. **Alignment**: External vocabularies already have SKOS mappings

### Recommended Vocabularies

| Domain      | Vocabulary        | URI Pattern                                                     |
| ----------- | ----------------- | --------------------------------------------------------------- |
| Agriculture | AGROVOC           | `http://aims.fao.org/aos/agrovoc/c_*`                           |
| Data Themes | EU Data Theme NAL | `http://publications.europa.eu/resource/authority/data-theme/*` |
| Data Types  | BIGOWL Data       | `https://w3id.org/BIGOWLData/*`                                 |
| Quality     | W3C DQV           | `http://www.w3.org/ns/dqv#*`                                    |
| CRS         | OGC EPSG          | `http://www.opengis.net/def/crs/EPSG/0/*`                       |

### What About Local Vocabulary Files?

These files are **bridge or reference documents**:

- `src/X.Y.Z/vocabularies/observed-properties.ttl` - Local bridge concepts for observable properties with labels, acronyms, and alignments to external vocabularies
- `src/vocabularies/siex.ttl` - The official SIEX catalogues (FEGA, Spain) as SKOS. A *shared* vocabulary: it has its own version and is not copied to every release. See [`src/vocabularies/README.md`](src/vocabularies/README.md) before changing it

Metric types, constraint operators and enforcement policies are individuals of the core ontology itself (`AgoraOWL.ttl`).

They are NOT owl:imported by the main ontology unless a future release explicitly states otherwise.

### For Examples & SHACL Validation

Add stub definitions for external concepts:

```turtle
agrovoc:c_ce585e0d a skos:Concept ;
    skos:prefLabel "NDVI"@en .

bigdat:TabularDataSet a owl:Class ;
    rdfs:subClassOf bigdat:Data .
```

---

## Versioning Checklist (Quick Reference)

Start every release with the script, which makes the mechanical edits:

```bash
python3 scripts/new_version.py X.Y.Z [--date YYYY-MM-DD]   # default date: today
```

It copies the latest `src/` folder to `src/X.Y.Z/` and updates the version IRIs, `owl:versionInfo`,
`owl:priorVersion`, the Widoco metadata (`dct:issued`, `dct:modified`, the citation), the JSON Schemas'
`$id`, the version paths of the folder's README, `src/X.Y.Z/index.html`, the versions page
(`src/index.html`), `CITATION.cff`, `SECURITY.md` and the root README. What it cannot write is marked
`TODO(release)`. `scripts/check_release_consistency.py` (run by `local-validate.sh` and by CI) fails
while any `TODO(release)` is left or any of those places disagrees with the latest folder.

X.Y.Z must be the version release-please will compute from the commits (`feat:` minor, `fix:` patch,
`feat!:` major); otherwise `deploy-docs` finds no folder for the release.

What stays manual:

```markdown
- [ ] Every `TODO(release)`: core abstract and "What's new" (en, es), theme of `src/X.Y.Z/README.md`, card on the versions page, root README summary, CITATION.cff abstract
- [ ] `src/X.Y.Z/README.md`: rest of the README reviewed (it is carried over from the previous version)
- [ ] The release itself: ontology terms, `shapes/*.ttl`, `examples/*.ttl`, negative fixtures (and their row in `examples/negative/README.md`)
- [ ] `docs/`: updated where the release changes what they describe (`ARCHITECTURE.md` "What changed", `participation-module.md`...)
- [ ] Diagrams consistent with the ontology: `images/agoraowl-architecture.svg` and the Mermaid ones in `docs/`
- [ ] Validation passes: `bash scripts/local-validate.sh`
```

`CHANGELOG.md` is written by release-please. For the Widoco metadata: authors and publisher go in
`schema:creator` / `schema:publisher` on the owl:Ontology (their names in `schema:name`), and
`dct:issued` stays a plain literal, because a typed `xsd:date` on a data property is not OWL 2 DL.
