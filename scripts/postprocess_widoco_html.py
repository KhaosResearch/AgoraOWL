#!/usr/bin/env python3
"""Fix the parts of the Widoco 1.4.25 pages that the ontology metadata cannot fix.

Widoco takes these from its own templates or from its config file, never from the
ontology, so they are rewritten here after generation:

* "Latest version" (only settable through Widoco's config file): inserted after
  "This version", pointing to the unversioned IRI given with --latest.
* The license: Widoco labels the badge with the license URL; known licenses get
  their name.
* The English header calls the creation date "Release"; it is "Created on", as the
  Spanish page already says ("Fecha de creación").
* The Spanish "Fecha de emisión" lacks the colon the other labels have.
* An empty "Changes from last version" section (the automatic comparison found no
  changes to classes or properties) gets a sentence saying so and a link to the
  release notes, instead of a bare heading.

Usage: postprocess_widoco_html.py --latest IRI FILE.html [FILE.html ...]
The language of each page is taken from its name (index-en.html, index-es.html).
"""
import argparse
import html
import re
import sys
from pathlib import Path

CHANGELOG_URL = "https://github.com/KhaosResearch/AgoraOWL/blob/main/CHANGELOG.md"

LICENSE_NAMES = {
    "https://www.apache.org/licenses/LICENSE-2.0": "Apache License 2.0",
    "http://www.apache.org/licenses/LICENSE-2.0": "Apache License 2.0",
}

TEXT = {
    "en": {
        "latest": "Latest version:",
        "no_changes": (
            "The automatic comparison with the previous version found no changes to "
            'classes or properties. See the <a href="{url}">release notes</a> for '
            "everything else that changed."
        ),
    },
    "es": {
        "latest": "&Uacute;ltima versi&oacute;n:",
        "no_changes": (
            "La comparaci&oacute;n autom&aacute;tica con la versi&oacute;n anterior no "
            "encontr&oacute; cambios en clases ni propiedades. El resto de cambios "
            'est&aacute; en las <a href="{url}">notas de la versi&oacute;n</a>.'
        ),
    },
}

THIS_VERSION_DT = re.compile(
    r"(<dt>(?:This version|Versi&oacute;n):</dt>\s*<dd>.*?</dd>)", re.S
)
LICENSE_BADGE = re.compile(
    r'(<a href="(?P<url>[^"]+)" target="_blank">)<img src="https://img\.shields\.io/badge/License-[^"]*" alt="[^"]*" />(</a>)'
)
EMPTY_CHANGELOG = re.compile(
    r'(<div id="changelog">\s*<h2 id="changes" class="list">[^<]*</h2>)(\s*</div>)'
)


def badge(name: str) -> str:
    label = name.replace("-", "--").replace("_", "__").replace(" ", "_")
    return (
        f'<img src="https://img.shields.io/badge/License-{label}-blue.svg" '
        f'alt="{html.escape(name)}" />'
    )


def process(page: str, lang: str, latest: str) -> str:
    t = TEXT[lang]
    if t["latest"] not in page:
        latest_html = (
            f'\n<dt>{t["latest"]}</dt>\n'
            f'<dd><a href="{html.escape(latest)}">{html.escape(latest)}</a></dd>'
        )
        page, n = THIS_VERSION_DT.subn(lambda m: m.group(1) + latest_html, page, count=1)
        if n != 1:
            raise ValueError('"This version" entry not found')

    def license_repl(m: re.Match) -> str:
        name = LICENSE_NAMES.get(m.group("url"))
        return m.group(0) if name is None else m.group(1) + badge(name) + m.group(3)

    page = LICENSE_BADGE.sub(license_repl, page)

    if lang == "en":
        page = page.replace("<h2>Release: ", "<h2>Created on: ", 1)
    else:
        page = page.replace("<dt>Fecha de emisi&oacute;n</dt>", "<dt>Fecha de emisi&oacute;n:</dt>")

    page = EMPTY_CHANGELOG.sub(
        lambda m: m.group(1) + "\n<p>" + t["no_changes"].format(url=CHANGELOG_URL) + "</p>" + m.group(2),
        page,
        count=1,
    )
    return page


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--latest", required=True, help="unversioned IRI of the ontology or module")
    ap.add_argument("files", nargs="+", type=Path)
    args = ap.parse_args()
    for f in args.files:
        m = re.search(r"-(en|es)\.html$", f.name)
        if not m:
            continue
        before = f.read_text(encoding="utf-8")
        after = process(before, m.group(1), args.latest)
        if after != before:
            f.write_text(after, encoding="utf-8")
            print(f"post-processed {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
