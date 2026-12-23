#!/usr/bin/env python3
"""Check that every place that names the current version agrees with it.

A release touches many files besides the ontology: the version folder's README and
landing page, the versions page, CITATION.cff, SECURITY.md, the root README and the
documentation metadata Widoco reads. They are easy to forget, and nothing else
notices: the published pages simply show stale data. This check fails the PR
instead. `scripts/new_version.py` makes these edits; this script verifies them.

The latest folder under src/ is the version being checked (L); the one before it
is the previous release (P).

Checks:
  1. Ontologies of src/L (core, modules, vocabularies): owl:versionInfo is L, the
     version IRI ends in L, owl:priorVersion names P (or an existing earlier
     folder for a module that did not exist in P).
  2. Widoco metadata on the core and the modules: dct:issued, dct:modified and a
     citation that says "Version L".
  3. JSON Schemas of src/L: their $id is under /AgoraOWL/L/.
  4. Landing pages: src/L/index.html shows L and links to P; for every version
     folder from 1.0.0 on, "View previous version" points to the folder released
     just before it.
  5. src/index.html: hero, button and the single "Latest" card are L; every version
     folder has a card.
  6. CITATION.cff version is L; SECURITY.md lists L's minor line; the root README
     badge and links point to src/L.
  7. src/L/README.md: title and documentation links are L.
  8. src/L/examples/negative/README.md lists exactly the fixtures in that folder.
  9. No "TODO(release)" left by new_version.py in the files above.
 10. L is not older than the version in .github/.release-please-manifest.json.
 11. Our shapes files (src/L/shapes/*.ttl) that declare owl:versionInfo say L, and no description in the
     core or the modules names another version. The publication does not rewrite the files.
 12. Shared vocabularies (src/vocabularies/): the version is a release up to L, versionInfo and versionIRI
     agree, L has no copy of them, and the content is the one released with that version.

Usage: python3 scripts/check_release_consistency.py
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from rdflib import Graph, Literal, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
BASE = "https://w3id.org/AgoraOWL/"
TODO = "TODO(release)"
MODULES = {"AgoraOWL.ttl": "", "participation.ttl": "participation/", "alignment.ttl": "alignment/"}


def vkey(v: str):
    return [int(p) for p in v.split(".")]


def versions() -> list:
    found = [d.name for d in SRC.iterdir() if d.is_dir() and re.fullmatch(r"\d+\.\d+\.\d+", d.name)]
    return sorted(found, key=vkey)


class Checker:
    def __init__(self):
        self.errors = []

    def fail(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def expect(self, cond, where, msg):
        if not cond:
            self.fail(where, msg)


def ontology_node(g: Graph):
    nodes = list(g.subjects(RDF.type, OWL.Ontology))
    return nodes[0] if len(nodes) == 1 else None


def check_ontologies(c: Checker, L: str, P: str, all_versions: list):
    folder = SRC / L
    files = [folder / f for f in MODULES if (folder / f).exists()]
    files += sorted((folder / "vocabularies").glob("*.ttl"))
    for f in files:
        where = f.relative_to(ROOT)
        g = Graph().parse(f, format="turtle")
        onto = ontology_node(g)
        if onto is None:
            c.fail(where, "expected exactly one owl:Ontology")
            continue
        info = [str(o) for o in g.objects(onto, OWL.versionInfo)]
        c.expect(info == [L], where, f"owl:versionInfo is {info}, expected ['{L}']")
        viri = [str(o) for o in g.objects(onto, OWL.versionIRI)]
        c.expect(len(viri) == 1 and re.search(rf"/{re.escape(L)}(/|$)", viri[0]), where,
                 f"owl:versionIRI {viri} does not carry {L}")

        if f.name in MODULES:
            prior = [str(o) for o in g.objects(onto, OWL.priorVersion)]
            prefix = BASE + MODULES[f.name]
            if (SRC / P / f.name).exists():
                c.expect(prior == [prefix + P], where, f"owl:priorVersion is {prior}, expected <{prefix + P}>")
            else:
                ok = len(prior) <= 1 and all(
                    p.startswith(prefix) and p[len(prefix):] in all_versions and vkey(p[len(prefix):]) < vkey(L)
                    for p in prior)
                c.expect(ok, where, f"owl:priorVersion {prior} does not name an earlier released folder")

            # Widoco reads the bibliographic metadata from the ontology IRI used as an individual.
            subj = URIRef(str(onto))
            c.expect(any(isinstance(o, Literal) for o in g.objects(subj, DCTERMS.issued)), where,
                     "no dct:issued on the ontology IRI (Widoco's 'Issued on')")
            c.expect(any(isinstance(o, Literal) for o in g.objects(subj, DCTERMS.modified)), where,
                     "no dct:modified on the ontology IRI")
            cites = [str(o) for o in g.objects(subj, DCTERMS.bibliographicCitation)]
            c.expect(any(f"Version {L}" in x for x in cites), where, f'dct:bibliographicCitation does not say "Version {L}"')


def check_schemas(c: Checker, L: str):
    for f in sorted((SRC / L).glob("*.schema.json")):
        sid = json.loads(f.read_text(encoding="utf-8")).get("$id", "")
        c.expect(sid.startswith(f"{BASE}{L}/"), f.relative_to(ROOT), f"$id {sid!r} is not under {BASE}{L}/")


PREV_LINK = re.compile(r'href="\.\./([0-9.]+)/"[^>]*>\s*View previous version \(v([0-9.]+)\)', re.S)


def check_landing_pages(c: Checker, L: str, all_versions: list):
    for i, v in enumerate(all_versions):
        page = SRC / v / "index.html"
        # Pages before 1.0.0 use an older layout without a "previous version" link.
        if not page.exists() or i == 0 or vkey(v) < vkey("1.0.0"):
            continue
        where = page.relative_to(ROOT)
        html = page.read_text(encoding="utf-8")
        expected_prev = all_versions[i - 1]
        m = PREV_LINK.search(html)
        if m is None:
            c.fail(where, "no 'View previous version' link")
        else:
            c.expect(m.group(1) == expected_prev and m.group(2) == expected_prev, where,
                     f"'View previous version' points to {m.group(1)} (v{m.group(2)}), expected {expected_prev}")
        if v == L:
            c.expect(f"<title>AgoraOWL v{L} " in html, where, f"<title> does not name v{L}")
            c.expect(re.search(rf">\s*v{re.escape(L)}\s*</span", html) is not None, where, f"version badge is not v{L}")


def check_versions_page(c: Checker, L: str, all_versions: list):
    f = SRC / "index.html"
    where = f.relative_to(ROOT)
    html = f.read_text(encoding="utf-8")
    c.expect(re.search(rf"Latest Stable Release:\s*v{re.escape(L)}\b", html) is not None, where, f"hero badge is not v{L}")
    c.expect(f'href="{L}/" class="cta-button"' in html, where, f"'Read Documentation' does not link {L}/")
    latest_cards = re.findall(r'href="([0-9.]+)/"(?:(?!</a>).)*?<span class="badge latest">Latest</span>', html, re.S)
    c.expect(latest_cards == [L], where, f"cards marked Latest: {latest_cards}, expected ['{L}']")
    for v in all_versions:
        if (SRC / v / "index.html").exists() and vkey(v) >= vkey("1.0.0"):
            c.expect(f'href="{v}/"' in html, where, f"no card for {v}")


def check_root_files(c: Checker, L: str):
    cff = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    m = re.search(r"^version:\s*\"?([0-9.]+)\"?\s*$", cff, re.M)
    c.expect(m is not None and m.group(1) == L, "CITATION.cff", f"version is {m.group(1) if m else None}, expected {L}")

    minor = ".".join(L.split(".")[:2]) + ".x"
    sec = (ROOT / "SECURITY.md").read_text(encoding="utf-8")
    c.expect(re.search(rf"^\|\s*{re.escape(minor)}\s*\|", sec, re.M) is not None, "SECURITY.md",
             f"no row for {minor} in Supported Versions")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    c.expect(f"badge/stable-{L}-" in readme, "README.md", f"'stable' badge is not {L}")
    stale = sorted(set(re.findall(r"\]\(src/([0-9.]+)/\)", readme)) - {L})
    c.expect(not stale, "README.md", f"badges link to src/{stale} instead of src/{L}/")
    c.expect(f"(src/{L}/README.md)" in readme, "README.md", f"no link to src/{L}/README.md")


def check_version_readme(c: Checker, L: str):
    f = SRC / L / "README.md"
    where = f.relative_to(ROOT)
    text = f.read_text(encoding="utf-8")
    c.expect(text.startswith(f"# AgoraOWL v{L}\n"), where, f"title is not '# AgoraOWL v{L}'")
    stale = sorted(set(re.findall(r"khaosresearch\.github\.io/AgoraOWL/([0-9.]+)/", text)) - {L})
    c.expect(not stale, where, f"documentation links point to {stale} instead of {L}")


def check_negative_fixtures(c: Checker, L: str):
    folder = SRC / L / "examples" / "negative"
    readme = folder / "README.md"
    if not readme.exists():
        return
    listed = set(re.findall(r"^\|\s*`([^`]+\.ttl)`", readme.read_text(encoding="utf-8"), re.M))
    present = {p.name for p in folder.glob("*.ttl")}
    where = readme.relative_to(ROOT)
    c.expect(not (present - listed), where, f"fixtures missing from the table: {sorted(present - listed)}")
    c.expect(not (listed - present), where, f"table lists files that do not exist: {sorted(listed - present)}")


def check_todos(c: Checker, L: str):
    candidates = [ROOT / "README.md", ROOT / "CITATION.cff", ROOT / "SECURITY.md", SRC / "index.html"]
    candidates += [p for p in (SRC / L).rglob("*") if p.is_file() and p.suffix in {".ttl", ".md", ".html", ".json", ".jsonld"}]
    for f in candidates:
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if TODO in line:
                c.fail(f"{f.relative_to(ROOT)}:{n}", f"{TODO} left to fill in: {line.strip()[:100]}")


def check_manifest(c: Checker, L: str):
    f = ROOT / ".github" / ".release-please-manifest.json"
    released = json.loads(f.read_text(encoding="utf-8")).get(".")
    if released:
        c.expect(vkey(L) >= vkey(released), f.relative_to(ROOT),
                 f"latest folder src/{L} is older than the released version {released}")


def check_shapes_and_prose(c: Checker, L: str):
    for f in sorted((SRC / L / "shapes").glob("*.ttl")):
        info = re.findall(r'owl:versionInfo\s+"([^"]+)"', f.read_text(encoding="utf-8"))
        c.expect(set(info) <= {L}, f.relative_to(ROOT), f"owl:versionInfo is {info}, expected {L}")
    for name, path in MODULES.items():
        f = SRC / L / name
        if not f.exists():
            continue
        g = Graph().parse(f, format="turtle")
        for o in g.objects(URIRef(BASE + path), DCTERMS.description):
            named = set(re.findall(r"[Vv]ersi(?:on|ón) ([0-9]+\.[0-9]+\.[0-9]+)", str(o)))
            c.expect(named <= {L}, f.relative_to(ROOT), f"dct:description ({o.language}) names version {sorted(named)}")


def body(path: Path) -> str:
    """The file without its version: what must not change unless the version does."""
    text = path.read_text(encoding="utf-8")
    text = re.sub(r'owl:versionInfo\s+"[^"]+"', "", text, count=1)
    return re.sub(r"owl:versionIRI\s+<[^>]+>", "", text, count=1)


def released_copy(name: str, version: str):
    """The content released with that version: from its folder (up to 1.7.0) or from its git tag."""
    own = SRC / version / "vocabularies" / name
    if own.exists():
        return body(own)
    show = subprocess.run(["git", "-C", str(ROOT), "show", f"v{version}:src/vocabularies/{name}"], capture_output=True)
    if show.returncode != 0:
        return None
    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp) / name
        copy.write_bytes(show.stdout)
        return body(copy)


def check_shared_vocabularies(c: Checker, L: str, all_versions: list):
    for f in sorted((SRC / "vocabularies").glob("*.ttl")):
        where = f.relative_to(ROOT)
        head = "".join(line for _, line in zip(range(60), f.open(encoding="utf-8")))
        info = re.search(r'owl:versionInfo\s+"([0-9.]+)"', head)
        viri = re.search(r"owl:versionIRI\s+<([^>]+)>", head)
        if not info or not viri:
            c.fail(where, "no owl:versionInfo or owl:versionIRI in the ontology header")
            continue
        v = info.group(1)
        c.expect(viri.group(1) == f"{BASE}{v}/vocabularies/{f.stem}", where,
                 f"owl:versionIRI is {viri.group(1)}, expected {BASE}{v}/vocabularies/{f.stem}")
        c.expect(v in all_versions, where, f"version {v} is not a folder under src/")
        if vkey(L) > vkey("1.7.0"):
            c.expect(not (SRC / L / "vocabularies" / f.name).exists(), where, f"src/{L}/vocabularies/ has a copy of it")
        released = released_copy(f.name, v)
        if released is not None:
            c.expect(body(f) == released, where, f"the content differs from the one released with {v}: set "
                     "owl:versionInfo and owl:versionIRI to the version that will publish the change")
        elif v != L:
            print(f"[warn] {where}: no v{v} to compare with (shallow clone?)")


def main() -> int:
    all_versions = versions()
    L = all_versions[-1]
    P = all_versions[-2]
    c = Checker()
    check_ontologies(c, L, P, all_versions)
    check_schemas(c, L)
    check_landing_pages(c, L, all_versions)
    check_versions_page(c, L, all_versions)
    check_root_files(c, L)
    check_version_readme(c, L)
    check_negative_fixtures(c, L)
    check_todos(c, L)
    check_manifest(c, L)
    check_shapes_and_prose(c, L)
    check_shared_vocabularies(c, L, all_versions)
    if c.errors:
        print(f"[FAIL] release consistency of {L} (previous {P}): {len(c.errors)} problem(s)")
        for e in c.errors:
            print(f"   - {e}")
        return 1
    print(f"[OK] every place that names the current version agrees with src/{L} (previous {P})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
