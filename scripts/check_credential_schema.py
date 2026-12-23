#!/usr/bin/env python3
"""Validate the participant attributes credential example against its published JSON Schema.

Checks, for the latest version folder: the schema itself is a valid JSON Schema, the example conforms, and
copies of the example broken in one place each are rejected (a schema that accepts everything looks healthy).

Usage: python3 scripts/check_credential_schema.py [--version 1.7.0]
"""
import argparse
import copy
import json
import re
import sys
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent.parent
NAME = "participant-attributes-credential"


def latest_version(src: Path) -> str:
    versions = [d.name for d in src.iterdir() if d.is_dir() and re.fullmatch(r"\d+\.\d+\.\d+", d.name)]
    return sorted(versions, key=lambda v: [int(p) for p in v.split(".")])[-1]


def broken_copies(example: dict):
    """(what is wrong, credential) for each mistake the schema must catch."""
    def edit(change):
        broken = copy.deepcopy(example)
        change(broken)
        return broken
    yield "no issuer", edit(lambda c: c.pop("issuer"))
    yield "issuer is not a DID", edit(lambda c: c.update(issuer="https://authority.example.org"))
    yield "type without ParticipantAttributesCredential", edit(lambda c: c.update(type=["VerifiableCredential"]))
    yield "subject without id", edit(lambda c: c["credentialSubject"].pop("id"))
    yield "roles as one string", edit(lambda c: c["credentialSubject"].update(
        participantRoles="https://w3id.org/AgoraOWL/DataConsumerRole"))
    yield "repeated sector", edit(lambda c: c["credentialSubject"]["sector"].append(
        c["credentialSubject"]["sector"][0]))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--version", default=None)
    folder = ROOT / "src" / (parser.parse_args().version or latest_version(ROOT / "src"))
    schema = json.loads((folder / f"{NAME}.schema.json").read_text(encoding="utf-8"))
    example = json.loads((folder / "examples" / f"{NAME}.json").read_text(encoding="utf-8"))

    Draft202012Validator.check_schema(schema)
    validator = Draft202012Validator(schema)
    failures = [f"the example does not conform: {e.message}" for e in validator.iter_errors(example)]
    for what, broken in broken_copies(example):
        if validator.is_valid(broken):
            failures.append(f"accepted a credential that is wrong: {what}")
    for failure in failures:
        print(f"[FAIL] {folder.name}: {failure}")
    if not failures:
        print(f"[OK] {folder.name}: the credential example conforms to its schema, and broken copies are rejected")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
