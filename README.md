# semver-tool

A small, dependency-free toolkit for **Semantic Versioning 2.0.0** — parse, compare, sort,
bump, and test versions against npm-style ranges, from the shell or as a library.

```bash
$ semver compare 1.0.0 1.0.0-rc.1     # release outranks its pre-release
1
$ semver sort 1.2.0 0.9.9 1.0.0-rc.1 1.0.0
0.9.9
1.0.0-rc.1
1.0.0
1.2.0
$ semver bump 1.2.3 minor
1.3.0
$ semver satisfies 1.9.0 "^1.2.3"; echo $?
true
0
$ semver max "^1.0.0" 1.0.0 1.2.0 1.9.9 2.0.0
1.9.9
```

It implements the real SemVer **precedence rules** — including pre-release ordering
(`1.0.0-alpha < 1.0.0-alpha.1 < 1.0.0-beta < 1.0.0`) and ignoring build metadata — not a
naive tuple compare.

## Why

- **Shell scripting / CI.** `semver satisfies "$v" "^1.2.0"` as a gate; `semver max` to pick
  the newest compatible tag; `semver bump` in a release script.
- **Correct comparisons.** Pre-release and build-metadata rules are easy to get wrong by
  hand — this gets them right per the spec.
- **No dependencies.** Drop the package in anywhere; nothing to install.

## Install

```bash
pip install -e .
```

(Or copy the `semver_tool/` package — no dependencies.)

## CLI (`semver`)

| Command | Example | Result |
|---------|---------|--------|
| `parse` | `semver parse 1.2.3-rc.1+b2` | JSON of major/minor/patch/prerelease/build |
| `compare` | `semver compare 1.2.0 1.10.0` | `-1` / `0` / `1` |
| `sort` | `semver sort 1.0.0 0.9.0 --reverse` | sorted list |
| `bump` | `semver bump 1.2.3 patch` | `1.2.4` |
| `satisfies` | `semver satisfies 1.5.0 "^1.0.0"` | `true`/`false` + exit 0/1 |
| `max` | `semver max "~1.2" 1.2.1 1.2.9 1.3.0` | highest match |

## Supported ranges

| Syntax | Means |
|--------|-------|
| `1.2.3` | exactly `1.2.3` |
| `1.2` / `1.2.x` | `>=1.2.0 <1.3.0` |
| `1` / `1.x` / `*` | `>=1.0.0 <2.0.0` / any |
| `^1.2.3` | `>=1.2.3 <2.0.0` (caret: left-most non-zero) — `^0.2.3` → `>=0.2.3 <0.3.0` |
| `~1.2.3` | `>=1.2.3 <1.3.0` (tilde: patch-level) |
| `>=1.2.3 <2.0.0` | comparators AND-ed |
| `1.2.3 - 2.3.4` | inclusive hyphen range |
| `^1 \|\| ^2` | OR of ranges |

Pre-releases are excluded from a range unless a comparator explicitly pins the same
`major.minor.patch` with a pre-release (so `2.0.0-alpha` does **not** satisfy `^1.0.0`).

## Library

```python
from semver_tool import parse, compare, bump, satisfies, max_satisfying, sort_versions

parse("1.2.3-rc.1").prerelease          # ('rc', '1')
compare("1.0.0", "1.0.0-rc.1")          # 1
str(bump("1.2.3", "major"))             # '2.0.0'
satisfies("1.9.0", "^1.2.3")            # True
str(max_satisfying(["1.0.0","1.9.9","2.0.0"], "^1.0.0"))   # '1.9.9'
sorted_objs = sort_versions(["1.10.0", "1.9.0"])           # [Version(1.9.0), Version(1.10.0)]
```

`Version` objects are immutable, hashable, and fully ordered (`<`, `<=`, `==`, …).

## Notes & limits

- Strict SemVer parsing: `1.2.3` is valid, `v1.2.3`, `1.2`, and `01.2.3` are not.
- Range support is a **practical subset** of node-semver (the table above) — it doesn't
  implement every advanced edge (e.g. `>=1.2.3-0` pre-release range inheritance across
  comparators). For the full grammar use the JS `semver` package; for everyday CI checks
  this covers it.

## License

[MIT](LICENSE) © 2026 Amarel Taylor Scott
