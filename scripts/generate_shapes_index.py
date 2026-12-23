#!/usr/bin/env python3
"""Page that lists the SHACL shapes of a version, published as <version>/shapes/index.html.

GitHub Pages does not list folders, so without it https://w3id.org/AgoraOWL/shapes/ has nowhere to land.

Usage: python3 scripts/generate_shapes_index.py [--version 1.7.0] [--out build/shapes-index]
"""
import argparse
import html
import sys
from pathlib import Path

from rdflib import RDF, Graph, URIRef
from rdflib.namespace import SH

from generate_vocab_docs import ROOT, STYLE, latest_version

# What each file is for. A file missing here is still listed, without a description.
ABOUT = {
    "edaan-shapes.ttl": "Authoring shapes: assets, data apps, services, profiles, field mappings, metrics and "
                        "governance metadata.",
    "edc-connector-shapes.ttl": "What a dataset published by a data space connector must carry in the Dataspace "
                                "Protocol catalogue.",
    "participation-shapes.ttl": "The optional participation module: profiles, offerings, needs, memberships and "
                                "attested attributes.",
    "idsa-shapes.ttl": "Alignment with the IDSA Information Model.",
    "cred-alignment-shapes.ttl": "Alignment with the CRED model of the Spanish Data Office.",
    "dcat-ap-alignment.ttl": "Alignment with DCAT-AP.",
    "term-usage-shapes.ttl": "Warnings about AgoraOWL terms that do not exist (usually a typo) or are deprecated.",
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--version", default=None)
    parser.add_argument("--out", default=str(ROOT / "build" / "shapes-index"))
    args = parser.parse_args()
    version = args.version or latest_version(ROOT / "src")
    folder = ROOT / "src" / version / "shapes"
    if not folder.is_dir():
        print(f"[shapes-index] no shapes under src/{version}")
        return 0

    cards = ""
    for path in sorted(folder.glob("*.ttl")):
        graph = Graph().parse(path, format="turtle")
        count = len({s for s in graph.subjects(RDF.type, SH.NodeShape) if isinstance(s, URIRef)})
        cards += (f'<section class="concept"><h3><a href="./{html.escape(path.name)}">{html.escape(path.name)}</a></h3>'
                  f"<p>{html.escape(ABOUT.get(path.name, ''))}</p><p class='hint'>{count} node shapes</p></section>")
    official = "".join(
        f"<li><a href='./{html.escape(str(p.relative_to(folder)))}'>{html.escape(str(p.relative_to(folder)))}</a></li>"
        for p in sorted((folder / "compliance").rglob("*.ttl")))
    page = (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>AgoraOWL {version} SHACL shapes</title><style>{STYLE}</style></head><body><main>"
        f"<h1>AgoraOWL SHACL shapes</h1><p class='sub'>Formas SHACL de AgoraOWL · {version}</p>"
        "<p>Each file can be used on its own with any SHACL engine. Violations must be fixed; warnings are advice.</p>"
        + cards
        + (f"<h2>Third-party profiles</h2><p class='hint'>Copies of the official shapes, with their own versions.</p>"
           f"<ul>{official}</ul>" if official else "")
        + "</main></body></html>")
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(page, encoding="utf-8")
    print(f"[shapes-index] {version}: written to {out / 'index.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
