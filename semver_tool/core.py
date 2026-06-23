"""Semantic Versioning 2.0.0 — parse, compare, sort, bump, and range matching.

Implements the SemVer 2.0.0 precedence rules (including pre-release ordering and
ignoring build metadata) plus a practical subset of npm-style ranges:

    ^1.2.3   ~1.2.3   1.2.x   1.x   *   >=1.2.3   <2.0.0   1.2.3 - 2.3.4
    a || b   (OR)     a b     (AND / intersection)

Pure stdlib, no dependencies.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_SEMVER_RE = re.compile(
    r"^(?P<major>0|[1-9]\d*)\.(?P<minor>0|[1-9]\d*)\.(?P<patch>0|[1-9]\d*)"
    r"(?:-(?P<prerelease>[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+(?P<build>[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$"
)
_NUMERIC_RE = re.compile(r"^(0|[1-9]\d*)$")


def _ident_key(ident: str):
    # numeric identifiers compare numerically and rank below alphanumeric ones
    if _NUMERIC_RE.match(ident):
        return (0, int(ident), "")
    return (1, 0, ident)


@dataclass(frozen=True)
class Version:
    major: int
    minor: int
    patch: int
    prerelease: tuple[str, ...] = ()
    build: tuple[str, ...] = ()

    @classmethod
    def parse(cls, text: str) -> "Version":
        m = _SEMVER_RE.match(text.strip())
        if not m:
            raise ValueError(f"invalid semantic version: {text!r}")
        pre = tuple(m.group("prerelease").split(".")) if m.group("prerelease") else ()
        build = tuple(m.group("build").split(".")) if m.group("build") else ()
        return cls(int(m.group("major")), int(m.group("minor")), int(m.group("patch")),
                   pre, build)

    def __str__(self) -> str:
        s = f"{self.major}.{self.minor}.{self.patch}"
        if self.prerelease:
            s += "-" + ".".join(self.prerelease)
        if self.build:
            s += "+" + ".".join(self.build)
        return s

    def _key(self):
        # release (no prerelease) ranks ABOVE a prerelease of the same core version
        has_no_pre = 1 if not self.prerelease else 0
        return (self.major, self.minor, self.patch, has_no_pre,
                tuple(_ident_key(p) for p in self.prerelease))

    def __eq__(self, other) -> bool:           # build metadata ignored for precedence
        return isinstance(other, Version) and self._key() == other._key()

    def __hash__(self) -> int:
        return hash(self._key())

    def __lt__(self, other: "Version") -> bool:
        return self._key() < other._key()

    def __le__(self, other: "Version") -> bool:
        return self._key() <= other._key()

    def __gt__(self, other: "Version") -> bool:
        return self._key() > other._key()

    def __ge__(self, other: "Version") -> bool:
        return self._key() >= other._key()


def parse(text: str) -> Version:
    return Version.parse(text)


def compare(a: str | Version, b: str | Version) -> int:
    va = a if isinstance(a, Version) else parse(a)
    vb = b if isinstance(b, Version) else parse(b)
    return (va > vb) - (va < vb)


def sort_versions(versions, *, reverse: bool = False) -> list[Version]:
    parsed = [v if isinstance(v, Version) else parse(v) for v in versions]
    return sorted(parsed, reverse=reverse)


def bump(version: str | Version, part: str) -> Version:
    v = version if isinstance(version, Version) else parse(version)
    if part == "major":
        return Version(v.major + 1, 0, 0)
    if part == "minor":
        return Version(v.major, v.minor + 1, 0)
    if part == "patch":
        # bumping a prerelease to its release does not increment patch
        if v.prerelease:
            return Version(v.major, v.minor, v.patch)
        return Version(v.major, v.minor, v.patch + 1)
    raise ValueError(f"unknown part {part!r} (use major|minor|patch)")


# ---------------------------------------------------------------------------
# Ranges
# ---------------------------------------------------------------------------
@dataclass
class Comparator:
    op: str            # one of < <= > >= =
    version: Version

    def test(self, v: Version) -> bool:
        c = compare(v, self.version)
        return {
            "<": c < 0, "<=": c <= 0, ">": c > 0, ">=": c >= 0, "=": c == 0,
        }[self.op]


def _partial(text: str) -> tuple[int, int | None, int | None]:
    """Parse a (possibly partial / wildcard) version like '1', '1.2', '1.2.x'."""
    parts = text.split(".")
    out: list[int | None] = []
    for p in parts[:3]:
        if p in ("x", "X", "*", ""):
            out.append(None)
        else:
            out.append(int(p))
    while len(out) < 3:
        out.append(None)
    return out[0] or 0, out[1], out[2]


def _expand_simple(token: str) -> list[Comparator]:
    token = token.strip()
    if token in ("", "*", "x", "X"):
        return [Comparator(">=", Version(0, 0, 0))]

    op_match = re.match(r"^(>=|<=|>|<|=)", token)
    if op_match:
        op = op_match.group(1)
        ver = parse(_fill(token[len(op):].strip()))
        return [Comparator(op, ver)]

    if token.startswith("^"):
        return _caret(token[1:])
    if token.startswith("~"):
        return _tilde(token[1:])

    # bare version, possibly partial / wildcard
    return _bare(token)


def _fill(text: str) -> str:
    """Fill a partial version with zeros so it parses ('1.2' -> '1.2.0')."""
    core, _, rest = text.partition("-")
    nums = core.split(".")
    while len(nums) < 3:
        nums.append("0")
    nums = ["0" if n in ("x", "X", "*", "") else n for n in nums[:3]]
    filled = ".".join(nums)
    return f"{filled}-{rest}" if rest else filled


def _bare(token: str) -> list[Comparator]:
    major, minor, patch = _partial(token.split("-")[0])
    if minor is None:                              # "1" or "1.x"
        return [Comparator(">=", Version(major, 0, 0)),
                Comparator("<", Version(major + 1, 0, 0))]
    if patch is None:                              # "1.2" or "1.2.x"
        return [Comparator(">=", Version(major, minor, 0)),
                Comparator("<", Version(major, minor + 1, 0))]
    return [Comparator("=", parse(_fill(token)))]  # exact


def _caret(text: str) -> list[Comparator]:
    major, minor, patch = _partial(text.split("-")[0])
    lower = parse(_fill(text))
    if major > 0 or minor is None:
        upper = Version(major + 1, 0, 0)
    elif minor > 0 or patch is None:
        upper = Version(0, minor + 1, 0)
    else:
        upper = Version(0, 0, patch + 1)
    return [Comparator(">=", lower), Comparator("<", upper)]


def _tilde(text: str) -> list[Comparator]:
    major, minor, patch = _partial(text.split("-")[0])
    lower = parse(_fill(text))
    if minor is None:
        upper = Version(major + 1, 0, 0)
    else:
        upper = Version(major, minor + 1, 0)
    return [Comparator(">=", lower), Comparator("<", upper)]


def _expand_group(group: str) -> list[Comparator]:
    group = group.strip()
    # hyphen range: "1.2.3 - 2.3.4"
    hyphen = re.match(r"^(\S+)\s+-\s+(\S+)$", group)
    if hyphen:
        low = parse(_fill(hyphen.group(1)))
        hi_major, hi_minor, hi_patch = _partial(hyphen.group(2))
        if hi_minor is None:
            high_cmp = Comparator("<", Version(hi_major + 1, 0, 0))
        elif hi_patch is None:
            high_cmp = Comparator("<", Version(hi_major, hi_minor + 1, 0))
        else:
            high_cmp = Comparator("<=", parse(_fill(hyphen.group(2))))
        return [Comparator(">=", low), high_cmp]

    comparators: list[Comparator] = []
    for token in group.split():
        comparators.extend(_expand_simple(token))
    return comparators


@dataclass
class Range:
    raw: str
    groups: list[list[Comparator]] = field(default_factory=list)

    @classmethod
    def parse(cls, text: str) -> "Range":
        groups = [_expand_group(g) for g in text.split("||")]
        return cls(raw=text.strip(), groups=groups)

    def test(self, version: str | Version) -> bool:
        v = version if isinstance(version, Version) else parse(version)
        for group in self.groups:
            if not group:
                continue
            if all(c.test(v) for c in group):
                # a prerelease only matches if a comparator pins the same core version
                if v.prerelease and not _pre_allowed(v, group):
                    continue
                return True
        return False


def _pre_allowed(v: Version, group: list[Comparator]) -> bool:
    for c in group:
        cv = c.version
        if cv.prerelease and (cv.major, cv.minor, cv.patch) == (v.major, v.minor, v.patch):
            return True
    return False


def satisfies(version: str | Version, range_text: str) -> bool:
    return Range.parse(range_text).test(version)


def max_satisfying(versions, range_text: str) -> Version | None:
    rng = Range.parse(range_text)
    ok = [v if isinstance(v, Version) else parse(v) for v in versions]
    ok = [v for v in ok if rng.test(v)]
    return max(ok) if ok else None
