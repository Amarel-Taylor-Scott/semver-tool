"""semver-tool CLI — work with semantic versions from the shell."""

from __future__ import annotations

import argparse
import json
import sys

from .__version__ import __version__
from .core import bump, compare, max_satisfying, parse, satisfies, sort_versions


def cmd_parse(args: argparse.Namespace) -> int:
    try:
        v = parse(args.version)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({
        "major": v.major, "minor": v.minor, "patch": v.patch,
        "prerelease": list(v.prerelease), "build": list(v.build),
        "normalized": str(v),
    }, indent=2))
    return 0


def cmd_compare(args: argparse.Namespace) -> int:
    try:
        c = compare(args.a, args.b)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(c)                     # -1, 0, or 1
    return 0


def cmd_sort(args: argparse.Namespace) -> int:
    try:
        ordered = sort_versions(args.versions, reverse=args.reverse)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    for v in ordered:
        print(v)
    return 0


def cmd_bump(args: argparse.Namespace) -> int:
    try:
        print(bump(args.version, args.part))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


def cmd_satisfies(args: argparse.Namespace) -> int:
    try:
        ok = satisfies(args.version, args.range)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print("true" if ok else "false")
    return 0 if ok else 1


def cmd_max(args: argparse.Namespace) -> int:
    try:
        best = max_satisfying(args.versions, args.range)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if best is None:
        print("(none)", file=sys.stderr)
        return 1
    print(best)
    return 0


def cmd_version(_: argparse.Namespace) -> int:
    print(f"semver-tool {__version__}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="semver", description="Semantic Versioning toolkit")
    p.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command")

    pp = sub.add_parser("parse", help="Parse a version into its parts (JSON)")
    pp.add_argument("version")
    pp.set_defaults(func=cmd_parse)

    pc = sub.add_parser("compare", help="Compare A and B -> -1 | 0 | 1")
    pc.add_argument("a")
    pc.add_argument("b")
    pc.set_defaults(func=cmd_compare)

    ps = sub.add_parser("sort", help="Sort versions ascending")
    ps.add_argument("versions", nargs="+")
    ps.add_argument("--reverse", action="store_true", help="Descending order")
    ps.set_defaults(func=cmd_sort)

    pb = sub.add_parser("bump", help="Bump major|minor|patch")
    pb.add_argument("version")
    pb.add_argument("part", choices=["major", "minor", "patch"])
    pb.set_defaults(func=cmd_bump)

    pt = sub.add_parser("satisfies", help="Does VERSION satisfy RANGE? (exit 0/1)")
    pt.add_argument("version")
    pt.add_argument("range")
    pt.set_defaults(func=cmd_satisfies)

    pm = sub.add_parser("max", help="Highest of VERSIONS that satisfies RANGE")
    pm.add_argument("range")
    pm.add_argument("versions", nargs="+")
    pm.set_defaults(func=cmd_max)

    sub.add_parser("version", help="Print version").set_defaults(func=cmd_version)
    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if not getattr(args, "command", None):
        parser.print_help()
        sys.exit(0)
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
