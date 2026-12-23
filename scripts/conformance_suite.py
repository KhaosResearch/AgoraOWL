#!/usr/bin/env python3
"""
AgoraOWL conformance suite.

Asserts both directions:

  * every positive example still conforms, and
  * every negative fixture is actually REJECTED by the layer that owns it, and
  * every warning fixture (warn-*.ttl) raises at least one sh:Warning and no sh:Violation, so
    SHOULD-level rules are tested too instead of being silently ignored, and
  * the examples use only terms that exist and are not deprecated, and between them use every property
    and class of the ontology (since 1.8.0).

The second half is the point. Until v1.3.0 the repository only contained
passing fixtures, so a validator that accepted everything would have looked
healthy: the ontology declared no disjointness, no functional properties and no
differentFrom axioms, which made `robot reason` incapable of failing on any
input whatsoever.

OWL fixtures are skipped (not failed) when ROBOT is unavailable. Point
AGORAOWL_ROBOT_JAR at robot.jar, or put `robot` on PATH, to run them.

Usage:
    python3 scripts/conformance_suite.py [--version 1.3.0]
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from pyshacl import validate
import owlrl
from rdflib import DCTERMS, Graph, Namespace, RDF, RDFS, OWL, URIRef
from rdflib.collection import Collection

SH = Namespace("http://www.w3.org/ns/shacl#")
ROOT = Path(__file__).resolve().parent.parent


def latest_version(src: Path) -> str:
    versions = [d.name for d in src.iterdir() if d.is_dir() and re.fullmatch(r"\d+\.\d+\.\d+", d.name)]
    return sorted(versions, key=lambda v: [int(p) for p in v.split(".")])[-1]


def load_shapes(paths: list[Path]) -> Graph:
    graph = Graph()
    for path in paths:
        if path.exists():
            graph.parse(path, format="turtle")
    return graph


def shacl_results(data_files: list[Path], shapes: Graph, ontology: Path | None, inference: str,
                  advanced: bool = True) -> Graph:
    graph = Graph()
    for data_file in data_files:
        graph.parse(data_file, format="turtle")
    if ontology is not None:
        graph.parse(ontology, format="turtle")
    conforms, results, _ = validate(graph, shacl_graph=shapes, inference=inference, advanced=advanced)
    if not hasattr(results, "subjects"):
        raise RuntimeError(f"SHACL engine failure on {[f.name for f in data_files]}")
    del conforms
    return results


def n_results(results: Graph, severity) -> int:
    # Top-level results only: nested sh:detail results (e.g. under sh:node) carry their own default
    # severity and would otherwise be counted as Violations of a Warning-level rule.
    top = set(results.objects(None, SH.result))
    return sum(1 for r in results.subjects(SH.resultSeverity, severity) if r in top)


def run_shacl(data_files: list[Path], shapes: Graph, ontology: Path | None, inference: str,
              advanced: bool = True) -> tuple[bool, int]:
    # Judge on Violations only: sh:Warning / sh:Info results also set conforms=False
    # in pyshacl, and several v1.3.0 shapes deliberately report at Warning level.
    violations = n_results(shacl_results(data_files, shapes, ontology, inference, advanced), SH.Violation)
    return not violations, violations


# Pairs that must never meet on one node although no vocabulary we load states it: a DSP dataset is
# not its own distribution. Before 1.4.0 the domain of :hasFieldMapping (dcat:Distribution) turned
# every EDC asset into one, because EDC attaches field mappings to the asset root.
EXTRA_DISJOINT = [(URIRef("http://www.w3.org/ns/dcat#Dataset"), URIRef("http://www.w3.org/ns/dcat#Distribution"))]


def disjoint_pairs(ontology: Graph) -> set[tuple[URIRef, URIRef]]:
    pairs = set(EXTRA_DISJOINT)
    for a, b in ontology.subject_objects(OWL.disjointWith):
        pairs.add((a, b))
    for node in ontology.subjects(RDF.type, OWL.AllDisjointClasses):
        members = list(Collection(ontology, ontology.value(node, OWL.members)))
        pairs.update((a, b) for i, a in enumerate(members) for b in members[i + 1:])
    return pairs


def inferred_clashes(data_file: Path, ontology: Graph, pairs) -> list[str]:
    """Nodes that RDFS inference with the core puts in two disjoint classes. Cheap, reasoner-free
    guard against domain/range axioms that silently re-type published data."""
    graph = Graph()
    graph.parse(data_file, format="turtle")
    subjects = set(graph.subjects())
    graph += ontology
    owlrl.DeductiveClosure(owlrl.RDFS_Semantics).expand(graph)
    clashes = []
    for node in subjects:
        types = set(graph.objects(node, RDF.type))
        clashes += [f"{node} is {a.n3()} and {b.n3()}" for a, b in pairs if a in types and b in types]
    return clashes


DCTYPE_SERVICE = URIRef("http://purl.org/dc/dcmitype/Service")
AGORAOWL_DATA_APP = URIRef("https://w3id.org/AgoraOWL/DataApp")


def services_made_data_apps(data_file: Path, ontology: Graph) -> list[str]:
    """Services (dct:type dctype:Service) that RDFS inference with the core types as :DataApp. Up to
    1.6.0 the domain of :hasInputProfile and its siblings was :DataApp alone, so describing a service's
    inputs or outputs turned it into a data app, which is software the consumer runs (1.7.0)."""
    graph = Graph()
    graph.parse(data_file, format="turtle")
    services = {s for s in graph.subjects(DCTERMS.type, DCTYPE_SERVICE)
                if (s, RDF.type, AGORAOWL_DATA_APP) not in graph}
    graph += ontology
    owlrl.DeductiveClosure(owlrl.RDFS_Semantics).expand(graph)
    return [str(s) for s in services if (s, RDF.type, AGORAOWL_DATA_APP) in graph]


AGORAOWL = "https://w3id.org/AgoraOWL/"


def terms_without_example(base: Path, examples: list[Path]) -> list[str]:
    """Properties and classes, not deprecated, that no positive example uses. A class counts when one of its
    subclasses is used, and when its individuals belong to the ontology (e.g. :ConstraintOperator) and one
    of them is."""
    ontology = Graph()
    for name in ("AgoraOWL.ttl", "participation.ttl", "alignment.ttl"):
        if (base / name).exists():
            ontology.parse(base / name, format="turtle")
    data = Graph()
    for example in examples:
        data.parse(example, format="turtle")
    used = set(data.predicates()) | set(data.objects())

    def is_term(node) -> bool:
        return isinstance(node, URIRef) and re.fullmatch(re.escape(AGORAOWL) + r"[A-Za-z][\w-]*", str(node)) is not None

    kinds = (OWL.ObjectProperty, OWL.DatatypeProperty, OWL.Class)
    terms = {s for kind in kinds for s in ontology.subjects(RDF.type, kind) if is_term(s)}
    missing = []
    for term in terms:
        if (term, OWL.deprecated, None) in ontology:
            continue
        below = set(ontology.transitive_subjects(RDFS.subClassOf, term))
        members = {m for c in below for m in ontology.subjects(RDF.type, c)}
        if not used & (below | members):
            missing.append(str(term)[len(AGORAOWL):])
    return sorted(missing)


def find_robot() -> list[str] | None:
    jar = os.environ.get("AGORAOWL_ROBOT_JAR")
    if jar and Path(jar).exists():
        return ["java", "-jar", jar]
    if shutil.which("robot"):
        return ["robot"]
    return None


def run_robot_reason(robot: list[str], fixture: Path, ontology: Path) -> bool:
    """Return True when the reasoner REJECTS the fixture (inconsistent/unsatisfiable)."""
    # Optional modules a fixture may owl:import, resolved to the files of the same version folder.
    modules = {"https://w3id.org/AgoraOWL/participation": ontology.parent / "participation.ttl"}
    with tempfile.TemporaryDirectory() as tmp:
        catalog = Path(tmp) / "catalog.xml"
        extra = "".join(
            f'  <uri name="{iri}" uri="file:{path.resolve()}"/>\n' for iri, path in modules.items() if path.exists()
        )
        catalog.write_text(
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<catalog xmlns="urn:oasis:names:tc:entity:xmlns:xml:catalog" prefer="public">\n'
            f'  <uri name="https://w3id.org/AgoraOWL/" uri="file:{ontology.resolve()}"/>\n'
            + extra
            + "</catalog>\n",
            encoding="utf-8",
        )
        result = subprocess.run(
            robot + ["reason", "--catalog", str(catalog), "--input", str(fixture),
                     "--reasoner", "hermit", "--output", str(Path(tmp) / "out.owl")],
            capture_output=True, text=True,
        )
        return result.returncode != 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--version", default=None, help="version folder under src/ (default: latest)")
    args = parser.parse_args()

    src = ROOT / "src"
    version = args.version or latest_version(src)
    base = src / version
    print(f"AgoraOWL conformance suite (v{version})")
    print("=" * 62)

    ontology = base / "AgoraOWL.ttl"
    dcat_ap_es = base / "shapes" / "compliance" / "dcat-ap-es" / "1.0.0"
    authoring = load_shapes([
        dcat_ap_es / "shacl_common_shapes.ttl", dcat_ap_es / "shacl_catalog_shape.ttl",
        dcat_ap_es / "shacl_dataset_shape.ttl", dcat_ap_es / "shacl_distribution_shape.ttl",
        dcat_ap_es / "shacl_dataservice_shape.ttl", dcat_ap_es / "shacl_mdr-vocabularies.shape.ttl",
        base / "shapes" / "edaan-shapes.ttl", base / "shapes" / "cred-alignment-shapes.ttl",
        base / "shapes" / "dcat-ap-alignment.ttl", base / "shapes" / "participation-shapes.ttl",
    ])
    connector = load_shapes([base / "shapes" / "edc-connector-shapes.ttl"])

    failures: list[str] = []
    skipped = 0

    print("\n-- positive: authoring examples MUST conform")
    for example in sorted((base / "examples").glob("*.ttl")):
        # advanced=False: the official DCAT-AP-ES shapes carry sh:sparql constraints
        # with no sh:prefixes block, so SHACL-SPARQL cannot resolve their prefixed
        # names. Those constraints are therefore never evaluated - by the upstream
        # profile's own construction, not by choice. AgoraOWL's own shapes are run
        # separately below with advanced=True so their SPARQL rules do execute.
        ok, count = run_shacl([example], authoring, ontology, "rdfs", advanced=False)
        print(f"   {'PASS' if ok else 'FAIL'}  {example.name}" + ("" if ok else f"  ({count} violations)"))
        if not ok:
            failures.append(f"positive {example.name}")

    print("\n-- positive: EDC connector projection MUST conform")
    projection = base / "examples" / "edc" / "dsp-catalog-dataset.ttl"
    if projection.exists():
        ok, count = run_shacl([projection], connector, None, "none")
        print(f"   {'PASS' if ok else 'FAIL'}  {projection.name}" + ("" if ok else f"  ({count} violations)"))
        if not ok:
            failures.append(f"positive {projection.name}")

    print("\n-- positive: AgoraOWL own shapes (SHACL-SPARQL enabled) MUST conform")
    own = load_shapes([base / "shapes" / "edaan-shapes.ttl", base / "shapes" / "participation-shapes.ttl"])
    for example in sorted((base / "examples").glob("*.ttl")):
        ok, count = run_shacl([example], own, ontology, "rdfs")
        print(f"   {'PASS' if ok else 'FAIL'}  {example.name}" + ("" if ok else f"  ({count} violations)"))
        if not ok:
            failures.append(f"positive(own) {example.name}")

    print("\n-- inference: RDFS + core MUST NOT put a node in two disjoint classes")
    core = Graph().parse(ontology, format="turtle")
    pairs = disjoint_pairs(core)
    for example in sorted((base / "examples").glob("*.ttl")) + [base / "examples" / "edc" / "dsp-catalog-dataset.ttl"]:
        if not example.exists():
            continue
        clashes = inferred_clashes(example, core, pairs)
        print(f"   {'PASS' if not clashes else 'FAIL'}  {example.name}" + ("" if not clashes else f"  ({clashes[0]})"))
        if clashes:
            failures.append(f"inference {example.name}: {len(clashes)} clash(es)")

    print("\n-- inference: RDFS + core MUST NOT make a service (dct:type dctype:Service) a :DataApp")
    for example in sorted((base / "examples").glob("*.ttl")):
        wrong = services_made_data_apps(example, core)
        print(f"   {'PASS' if not wrong else 'FAIL'}  {example.name}" + ("" if not wrong else f"  ({wrong[0]})"))
        if wrong:
            failures.append(f"inference {example.name}: {len(wrong)} service(s) inferred as :DataApp")

    usage_file = base / "shapes" / "term-usage-shapes.ttl"
    usage = load_shapes([usage_file])
    if usage_file.exists():  # since 1.8.0
        examples = sorted((base / "examples").glob("*.ttl")) + [projection]
        print("\n-- terms: the examples MUST NOT use unknown or deprecated terms")
        for example in examples:
            results = shacl_results([example], usage, None, "none")
            count = n_results(results, SH.Warning) + n_results(results, SH.Violation)
            print(f"   {'PASS' if not count else 'FAIL'}  {example.name}" + ("" if not count else f"  ({count} warnings)"))
            if count:
                failures.append(f"terms {example.name}: {count} unknown or deprecated term(s)")

        print("\n-- terms: every property and class that is not deprecated MUST appear in an example")
        missing = terms_without_example(base, examples)
        print(f"   {'PASS' if not missing else 'FAIL'}  {len(missing)} without an example" + (f": {', '.join(missing)}" if missing else ""))
        if missing:
            failures.append(f"terms without an example: {', '.join(missing)}")

    print("\n-- negative: SHACL fixtures MUST be rejected")
    combined = Graph()
    combined += own
    combined += connector
    combined += usage
    for fixture in sorted((base / "examples" / "negative").glob("shacl-*.ttl")):
        ok, count = run_shacl([fixture], combined, None, "rdfs")
        rejected = not ok
        print(f"   {'PASS' if rejected else 'FAIL'}  {fixture.name}"
              f"  ({count} violations)" + ("" if rejected else "  <-- NOT DETECTED"))
        if not rejected:
            failures.append(f"negative {fixture.name} was not detected")

    print("\n-- warning: warn-* fixtures MUST raise a Warning and no Violation")
    for fixture in sorted((base / "examples" / "negative").glob("warn-*.ttl")):
        results = shacl_results([fixture], combined, None, "rdfs")
        warnings, violations = n_results(results, SH.Warning), n_results(results, SH.Violation)
        ok = warnings > 0 and violations == 0
        print(f"   {'PASS' if ok else 'FAIL'}  {fixture.name}  ({warnings} warnings, {violations} violations)")
        if not ok:
            failures.append(f"warning {fixture.name}: expected warnings and no violations")

    print("\n-- negative: OWL fixtures MUST make the reasoner fail")
    robot = find_robot()
    if robot is None:
        print("   SKIP  ROBOT not found (set AGORAOWL_ROBOT_JAR or put `robot` on PATH)")
        skipped = len(list((base / "examples" / "negative").glob("owl-*.ttl")))
    else:
        for fixture in sorted((base / "examples" / "negative").glob("owl-*.ttl")):
            rejected = run_robot_reason(robot, fixture, ontology)
            print(f"   {'PASS' if rejected else 'FAIL'}  {fixture.name}"
                  + ("" if rejected else "  <-- reasoner accepted a graph it must reject"))
            if not rejected:
                failures.append(f"negative {fixture.name} was not detected")

    print("\n" + "=" * 62)
    if failures:
        print(f"[FAIL] {len(failures)} conformance failure(s):")
        for failure in failures:
            print(f"   - {failure}")
        return 1
    print(f"[OK] conformance suite passed" + (f" ({skipped} OWL fixture(s) skipped)" if skipped else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
