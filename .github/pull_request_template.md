# AgoraOWL Pull Request

## Type of Change

- [ ] 🚀 **New Version** (Major/Minor/Patch release)
- [ ] 🐛 **Bug Fix** (Non-breaking change which fixes an issue)
- [ ] ✨ **New Feature** (Non-breaking change which adds functionality)
- [ ] 📝 **Documentation** (Update to README, comments, diagrams, etc.)
- [ ] 🧹 **Maintenance** (Refactoring, dependency updates, scripts)

## Description

Please include a summary of the changes and the problem that is fixed.

- What is the goal of this PR?
- Any specific design decisions?

## Checklist (only if `src/X.Y.Z/` is new or changes)

The full steps are in [`CONTRIBUTING.md`](../CONTRIBUTING.md). CI checks most of them.

- [ ] The version folder was created with `python3 scripts/new_version.py X.Y.Z` and every `TODO(release)` is written.
- [ ] Shared vocabularies (`src/vocabularies/`) are not copied into the version folder. If one of them changed, its own version is the one of this release.
- [ ] The title of the PR is a Conventional Commit: `feat:` or `fix:` publish a release, `docs:`, `ci:` and `chore:` do not. `CHANGELOG.md` and the version number are written by release-please.
- [ ] `scripts/local-validate.sh` passes.
- [ ] New terms appear in an example, and new shapes have a case in `examples/negative/`.
- [ ] The diagrams still match the ontology (`images/agoraowl-architecture.svg` and the Mermaid ones in `docs/`).

## Checklist (General)

- [ ] My code follows the style guidelines of this project.
- [ ] I have performed a self-review of my own code.
- [ ] I have commented my code, particularly in hard-to-understand areas.
- [ ] I have made corresponding changes to the documentation.
- [ ] My changes generate no new warnings.

## Related Issues

Closes # (issue)
