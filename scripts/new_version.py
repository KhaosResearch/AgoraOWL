#!/usr/bin/env python3
"""Prepare a new AgoraOWL version: every mechanical edit of the release checklist.

    python3 scripts/new_version.py 1.7.0 [--date 2027-01-15]

Copies the latest folder src/P to src/NEW and updates:

* the ontologies (core, modules, vocabularies): owl:versionIRI, owl:versionInfo,
  owl:priorVersion, the header comments (also of our shapes), and the metadata Widoco reads
  (dct:issued, dct:modified, the citation's version and year);
* the JSON Schemas' $id, and the version paths of src/NEW/README.md;
* src/NEW/index.html (badge and "View previous version"), src/index.html (hero,
  button and a new "Latest" card), CITATION.cff, SECURITY.md and the root README.

What it cannot write is marked "TODO(release)": the core abstract, a "What's new"
section in the core introduction (en and es), the theme of src/NEW/README.md, the
description of the new card, the summary in the root README and CITATION.cff.
scripts/check_release_consistency.py fails while any of them is left, so a release
cannot go out with them.

NEW must be the version release-please will compute from the commits (feat: minor,
fix: patch, feat! or BREAKING CHANGE: major); otherwise deploy-docs finds no folder
for the release.
"""
import argparse
import datetime as dt
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
BASE = "https://w3id.org/AgoraOWL/"
TODO = "TODO(release)"
MODULES = ("AgoraOWL.ttl", "participation.ttl", "alignment.ttl")


def vkey(v):
    return [int(p) for p in v.split(".")]


def versions():
    found = [d.name for d in SRC.iterdir() if d.is_dir() and re.fullmatch(r"\d+\.\d+\.\d+", d.name)]
    return sorted(found, key=vkey)


def sub_once(pattern, repl, text, where, flags=0):
    new, n = re.subn(pattern, repl, text, count=1, flags=flags)
    if n != 1:
        raise SystemExit(f"{where}: pattern not found: {pattern}")
    return new


def sub_all(pattern, repl, text):
    return re.sub(pattern, repl, text)


def update_ontology(path, P, NEW, date, is_module):
    t = path.read_text(encoding="utf-8")
    where = path.relative_to(ROOT)
    # Prior version first (it still names the version before P), then this version.
    if is_module:
        t = sub_once(r"(owl:priorVersion\s+<https://w3id\.org/AgoraOWL/(?:participation/|alignment/)?)[0-9]+\.[0-9]+\.[0-9]+>",
                     rf"\g<1>{P}>", t, where)
    t = sub_once(rf"(owl:versionIRI\s+<https://w3id\.org/AgoraOWL/(?:participation/|alignment/)?){re.escape(P)}((?:/vocabularies/[\w-]+)?>)",
                 rf"\g<1>{NEW}\g<2>", t, where)
    t = sub_once(rf'owl:versionInfo(\s+)"{re.escape(P)}"', rf'owl:versionInfo\g<1>"{NEW}"', t, where)
    t = re.sub(rf"^# AgoraOWL {re.escape(P)} ", f"# AgoraOWL {NEW} ", t, count=1, flags=re.M)
    if is_module:
        t = sub_once(r'(dct:issued\s+)"[0-9]{4}-[0-9]{2}-[0-9]{2}"', rf'\g<1>"{date}"', t, where)
        t = sub_once(r'(dct:modified\s+)"[0-9]{4}-[0-9]{2}-[0-9]{2}"(\^\^xsd:date)', rf'\g<1>"{date}"\g<2>', t, where)
        t = sub_once(r'(dct:bibliographicCitation\s+"[^"]*?\()[0-9]{4}(\)[^"]*?Version )[0-9]+\.[0-9]+\.[0-9]+',
                     rf"\g<1>{date[:4]}\g<2>{NEW}", t, where)
    path.write_text(t, encoding="utf-8")


def stub_core_prose(path, P, NEW):
    """The abstract and the 'What's new' of the core describe one release: mark them."""
    t = path.read_text(encoding="utf-8")
    where = path.relative_to(ROOT)

    def first_sentence(text):
        return text.split(". ", 1)[0].rstrip(".") + "."

    def stub(m):
        en = f"{first_sentence(m.group(2))} {TODO}: what {NEW} changes, in one or two sentences."
        es = f"{first_sentence(m.group(4))} {TODO}: qué cambia en la {NEW}, en una o dos frases."
        return f'{m.group(1)}"{en}"@en{m.group(3)}"{es}"@es'

    t, n = re.subn(r'(dct:abstract\s+)"([^"]*)"@en(\s*,\s*)"([^"]*)"@es', stub, t, count=1)
    if n != 1:
        raise SystemExit(f"{where}: expected a dct:abstract with an English and a Spanish literal")
    t = sub_once(rf"### Novedades de la v{re.escape(P)}\n",
                 f"### Novedades de la v{NEW}\n- {TODO}: novedades de la {NEW}.\n\n### Novedades de la v{P}\n", t, where)
    t = sub_once(rf"### What's new in v{re.escape(P)}\n",
                 f"### What's new in v{NEW}\n- {TODO}: what is new in {NEW}.\n\n### What's new in v{P}\n", t, where)
    path.write_text(t, encoding="utf-8")


def update_version_folder(P, NEW, date):
    dst = SRC / NEW
    # Shared vocabularies (src/vocabularies/) have their own version: not copied to the version folders.
    shared = [f.name for f in (SRC / "vocabularies").glob("*.ttl")]
    shutil.copytree(SRC / P, dst, ignore=shutil.ignore_patterns("__pycache__", *shared))

    for name in MODULES:
        if (dst / name).exists():
            update_ontology(dst / name, P, NEW, date, is_module=True)
    for vocab in sorted((dst / "vocabularies").glob("*.ttl")):
        update_ontology(vocab, P, NEW, date, is_module=False)
    stub_core_prose(dst / "AgoraOWL.ttl", P, NEW)

    # Our own shapes, not the third-party profiles under shapes/compliance/.
    for shapes in sorted((dst / "shapes").glob("*.ttl")):
        t = shapes.read_text(encoding="utf-8")
        t = re.sub(rf'owl:versionInfo(\s+)"{re.escape(P)}"', rf'owl:versionInfo\g<1>"{NEW}"', t, count=1)
        t = re.sub(rf"^(#+\s.*AgoraOWL ){re.escape(P)}\b", rf"\g<1>{NEW}", t, count=1, flags=re.M)
        shapes.write_text(t, encoding="utf-8")

    for example in sorted((dst / "examples").glob("*.ttl")):
        t = example.read_text(encoding="utf-8")
        example.write_text(re.sub(rf"\(AgoraOWL {re.escape(P)},", f"(AgoraOWL {NEW},", t, count=1), encoding="utf-8")

    for schema in sorted(dst.glob("*.schema.json")):
        t = schema.read_text(encoding="utf-8")
        schema.write_text(t.replace(f"{BASE}{P}/", f"{BASE}{NEW}/"), encoding="utf-8")

    readme = dst / "README.md"
    t = readme.read_text(encoding="utf-8")
    t = sub_once(rf"^# AgoraOWL v{re.escape(P)}\n", f"# AgoraOWL v{NEW}\n\n> {TODO}: theme and changes of {NEW}; review the rest of this README, carried over from {P}.\n", t, readme)
    t = t.replace(f"khaosresearch.github.io/AgoraOWL/{P}/", f"khaosresearch.github.io/AgoraOWL/{NEW}/")
    t = t.replace(f"{BASE}{P}/", f"{BASE}{NEW}/")
    t = t.replace(f"src/{P}/", f"src/{NEW}/")
    readme.write_text(t, encoding="utf-8")

    page = dst / "index.html"
    t = page.read_text(encoding="utf-8")
    m = re.search(r'href="\.\./([0-9.]+)/"[^>]*>\s*View previous version \(v([0-9.]+)\)', t, re.S)
    if m is None:
        raise SystemExit(f"{page}: no 'View previous version' link")
    old_prev = m.group(1)
    t = t.replace(f'href="../{old_prev}/"', f'href="../{P}/"').replace(f"View previous version (v{old_prev})", f"View previous version (v{P})")
    t = t.replace(f"v{P}", f"v{NEW}").replace(f"View previous version (v{NEW})", f"View previous version (v{P})")
    page.write_text(t, encoding="utf-8")


CARD = """            <!-- Latest Version -->
            <a
              href="{v}/"
              class="version-card"
              style="border-color: var(--accent-primary)"
            >
              <div
                style="
                  display: flex;
                  justify-content: space-between;
                  align-items: start;
                "
              >
                <span class="version-number">v{v}</span>
                <span class="badge latest">Latest</span>
              </div>
              <div class="version-date">{month}</div>
              <p
                style="
                  color: var(--text-secondary);
                  margin-top: 12px;
                  font-size: 0.95rem;
                "
              >
                {todo}: one-paragraph summary of {v}.
              </p>
            </a>

"""


def update_versions_page(P, NEW, date):
    f = SRC / "index.html"
    t = f.read_text(encoding="utf-8")
    t = sub_once(rf"(Latest Stable Release:\s*)v{re.escape(P)}\b", rf"\g<1>v{NEW}", t, f)
    t = sub_once(rf'href="{re.escape(P)}/" class="cta-button"', f'href="{NEW}/" class="cta-button"', t, f)
    # The current latest card becomes a regular one.
    t = sub_once(r"(            )<!-- Latest Version -->\n", rf"\g<1><!-- v{P} -->\n", t, f)
    t = sub_once(rf'(href="{re.escape(P)}/"\n\s*class="version-card")\n\s*style="border-color: var\(--accent-primary\)"', r"\g<1>", t, f)
    t = sub_once(rf'(<span class="version-number">v{re.escape(P)}</span>)\n\s*<span class="badge latest">Latest</span>', r"\g<1>", t, f)
    month = dt.date.fromisoformat(date).strftime("%B %Y")
    t = sub_once(r'(<div class="versions-grid">\n)', r"\g<1>" + CARD.format(v=NEW, month=month, todo=TODO).replace("\\", "\\\\"), t, f)
    f.write_text(t, encoding="utf-8")


def update_root_files(P, NEW, date):
    cff = ROOT / "CITATION.cff"
    t = cff.read_text(encoding="utf-8")
    t = sub_once(r"^version:.*$", f"version: {NEW}", t, cff, re.M)
    t = sub_once(r"^date-released:.*$", f"date-released: {date}", t, cff, re.M)
    t = sub_once(r'^(abstract: ".*?)"\s*$', rf'\g<1> {TODO}: add what {NEW} changes."', t, cff, re.M)
    cff.write_text(t, encoding="utf-8")

    sec = ROOT / "SECURITY.md"
    t = sec.read_text(encoding="utf-8")
    minor = ".".join(NEW.split(".")[:2]) + ".x"
    if not re.search(rf"^\|\s*{re.escape(minor)}\s*\|", t, re.M):
        t = sub_once(r"(\|-+:?\|:?-+:?\|\n)", rf"\g<1>| {minor:<8} | ✅        |\n", t, sec)
        sec.write_text(t, encoding="utf-8")

    readme = ROOT / "README.md"
    t = readme.read_text(encoding="utf-8")
    t = sub_once(rf"badge/stable-{re.escape(P)}-", f"badge/stable-{NEW}-", t, readme)
    t = t.replace(f"](src/{P}/)", f"](src/{NEW}/)").replace(f"(src/{P}/shapes/", f"(src/{NEW}/shapes/").replace(f"(src/{P}/AgoraOWL.ttl)", f"(src/{NEW}/AgoraOWL.ttl)")
    t = sub_once(rf"\*\*\[Version-specific README \(v{re.escape(P)}\)\]\(src/{re.escape(P)}/README\.md\)\*\*: [^\n]*",
                 f"**[Version-specific README (v{NEW})](src/{NEW}/README.md)**: {TODO}: what {NEW} changes "
                 f"(previous: [v{P}](src/{P}/README.md)).", t, readme)
    readme.write_text(t, encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("version", help="the new version, X.Y.Z")
    ap.add_argument("--date", default=dt.date.today().isoformat(), help="release date, YYYY-MM-DD (default: today)")
    args = ap.parse_args()
    NEW, date = args.version, args.date
    if not re.fullmatch(r"\d+\.\d+\.\d+", NEW):
        raise SystemExit(f"{NEW!r} is not X.Y.Z")
    dt.date.fromisoformat(date)
    all_versions = versions()
    P = all_versions[-1]
    if vkey(NEW) <= vkey(P):
        raise SystemExit(f"{NEW} is not newer than the latest folder src/{P}")
    if (SRC / NEW).exists():
        raise SystemExit(f"src/{NEW} already exists")
    major, minor, patch = vkey(P)
    nexts = {f"{major}.{minor}.{patch + 1}", f"{major}.{minor + 1}.0", f"{major + 1}.0.0"}
    if NEW not in nexts:
        print(f"warning: {NEW} is not the next patch, minor or major of {P} ({', '.join(sorted(nexts, key=vkey))})")

    update_version_folder(P, NEW, date)
    update_versions_page(P, NEW, date)
    update_root_files(P, NEW, date)
    # Its messages name the version, and its list comes from the ontology.
    subprocess.run([sys.executable, str(ROOT / "scripts" / "generate_term_usage_shapes.py"), "--version", NEW], check=True)

    print(f"src/{NEW} prepared from src/{P} (date {date}).")
    print(f"Fill in every {TODO} (python3 scripts/check_release_consistency.py lists them), then:")
    print("  - add to src/{0}/ what the release changes, and its shapes, examples and negative fixtures;".format(NEW))
    print("  - update docs/ where the release changes what they describe (ARCHITECTURE.md 'What changed');")
    print("  - bash scripts/local-validate.sh, and commit with the type that makes release-please compute "
          f"{NEW} (feat: minor, fix: patch, feat!: major).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
