"""UNG node adapters for semver-tool — JSON-in/JSON-out SemVer 2.0.0 operations.

Pure top-level functions over the documented public API (``parse``, ``compare``,
``sort_versions``, ``bump``, ``satisfies``, ``max_satisfying``).  Each function
returns a dict keyed by its declared output port names; all values are plain
JSON types (``Version`` objects are rendered back to strings/parts).
"""
from __future__ import annotations

from semver_tool import (bump, compare, max_satisfying, parse, satisfies,
                         sort_versions)


def parse_version(version: str) -> dict:
    """Parse a SemVer string into its major/minor/patch/prerelease/build parts."""
    v = parse(version)
    return {"report": {
        "major": v.major, "minor": v.minor, "patch": v.patch,
        "prerelease": list(v.prerelease), "build": list(v.build),
        "text": str(v),
    }}


def compare_versions(a: str, b: str) -> dict:
    """Compare two SemVer strings by spec precedence: -1, 0, or 1."""
    return {"report": {"result": compare(a, b)}}


def sort_semvers(versions: list[str], reverse: bool = False) -> dict:
    """Sort SemVer strings by spec precedence (pre-release rules included)."""
    return {"versions": [str(v) for v in sort_versions(versions, reverse=bool(reverse))]}


def bump_version(version: str, part: str) -> dict:
    """Bump the major, minor, or patch part of a SemVer string."""
    return {"text": str(bump(version, part))}


def range_match(version: str, range_text: str) -> dict:
    """Test whether a version satisfies an npm-style range expression."""
    return {"verdict": {"satisfies": bool(satisfies(version, range_text))}}


def max_satisfying_version(versions: list[str], range_text: str) -> dict:
    """Pick the highest version satisfying an npm-style range (found=False if none)."""
    best = max_satisfying(versions, range_text)
    return {"report": {"version": None if best is None else str(best),
                       "found": best is not None}}


_TAGS = ["license.mit", "runtime.python", "dependency-free"]

NODES = [
    {
        "fn": parse_version,
        "id": "amarel.semvertool.parse-version",
        "capabilities": ["semver.parse"],
        "summary": "Parse a SemVer 2.0.0 string into major/minor/patch/prerelease/build parts.",
        "inputs": [
            {"name": "version", "type_id": "amarel.types.text",
             "description": "SemVer string, e.g. '1.2.3-rc.1+b2'."},
        ],
        "outputs": [
            {"name": "report", "type_id": "amarel.types.report",
             "description": "{major, minor, patch, prerelease: [..], build: [..], text}."},
        ],
        "parameters": [],
        "effects": [],
        "determinism": "deterministic",
        "idempotency": "idempotent",
        "tags": _TAGS,
    },
    {
        "fn": compare_versions,
        "id": "amarel.semvertool.compare-versions",
        "capabilities": ["semver.compare"],
        "summary": "Compare two SemVer strings by spec precedence (pre-release aware): -1/0/1.",
        "inputs": [
            {"name": "a", "type_id": "amarel.types.text", "description": "Left version."},
            {"name": "b", "type_id": "amarel.types.text", "description": "Right version."},
        ],
        "outputs": [
            {"name": "report", "type_id": "amarel.types.report",
             "description": "{'result': -1|0|1} per SemVer precedence."},
        ],
        "parameters": [],
        "effects": [],
        "determinism": "deterministic",
        "idempotency": "idempotent",
        "tags": _TAGS,
    },
    {
        "fn": sort_semvers,
        "id": "amarel.semvertool.sort-versions",
        "capabilities": ["semver.sort"],
        "summary": "Sort a list of SemVer strings by spec precedence.",
        "inputs": [
            {"name": "versions", "type_id": "amarel.types.vector",
             "description": "List of SemVer strings."},
        ],
        "outputs": [
            {"name": "versions", "type_id": "amarel.types.vector",
             "description": "The same versions sorted ascending (or descending)."},
        ],
        "parameters": [
            {"name": "reverse", "value_type": "boolean", "default": False,
             "required": False},
        ],
        "effects": [],
        "determinism": "deterministic",
        "idempotency": "idempotent",
        "tags": _TAGS,
    },
    {
        "fn": bump_version,
        "id": "amarel.semvertool.bump-version",
        "capabilities": ["semver.bump"],
        "summary": "Bump the major, minor, or patch part of a SemVer string.",
        "inputs": [
            {"name": "version", "type_id": "amarel.types.text",
             "description": "SemVer string to bump."},
        ],
        "outputs": [
            {"name": "text", "type_id": "amarel.types.text",
             "description": "The bumped version string."},
        ],
        "parameters": [
            {"name": "part", "value_type": "string", "required": True,
             "choices": ["major", "minor", "patch"]},
        ],
        "effects": [],
        "determinism": "deterministic",
        "idempotency": "idempotent",
        "tags": _TAGS,
    },
    {
        "fn": range_match,
        "id": "amarel.semvertool.range-match",
        "capabilities": ["semver.range-match"],
        "summary": "Test whether a version satisfies an npm-style range (^ ~ x-ranges, ||, hyphen).",
        "inputs": [
            {"name": "version", "type_id": "amarel.types.text",
             "description": "SemVer string to test."},
            {"name": "range_text", "type_id": "amarel.types.text",
             "description": "npm-style range expression, e.g. '^1.2.3' or '>=1.0 <2.0'."},
        ],
        "outputs": [
            {"name": "verdict", "type_id": "amarel.types.verdict",
             "description": "{'satisfies': bool}."},
        ],
        "parameters": [],
        "effects": [],
        "determinism": "deterministic",
        "idempotency": "idempotent",
        "tags": _TAGS,
    },
    {
        "fn": max_satisfying_version,
        "id": "amarel.semvertool.max-satisfying",
        "capabilities": ["semver.max-satisfying"],
        "summary": "Pick the highest of the given versions that satisfies an npm-style range.",
        "inputs": [
            {"name": "versions", "type_id": "amarel.types.vector",
             "description": "List of SemVer strings."},
            {"name": "range_text", "type_id": "amarel.types.text",
             "description": "npm-style range expression."},
        ],
        "outputs": [
            {"name": "report", "type_id": "amarel.types.report",
             "description": "{'version': str|null, 'found': bool}."},
        ],
        "parameters": [],
        "effects": [],
        "determinism": "deterministic",
        "idempotency": "idempotent",
        "tags": _TAGS,
    },
]
