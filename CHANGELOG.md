# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-06-23

### Added
- `Version` with full SemVer 2.0.0 parsing and precedence (pre-release ordering, build
  metadata ignored); immutable, hashable, fully ordered.
- `compare`, `sort_versions`, `bump` (major/minor/patch), and npm-style range matching:
  `^`, `~`, `x`/`*` wildcards, comparators, hyphen ranges, and `||` OR.
- `satisfies` and `max_satisfying`, with sensible pre-release exclusion.
- CLI `semver`: `parse`, `compare`, `sort`, `bump`, `satisfies` (exit 0/1), `max`.
- Pure-standard-library implementation (re + dataclasses + argparse), offline test suite
  (incl. the spec's pre-release precedence chain), and CI on Python 3.10–3.12.

[0.1.0]: https://github.com/Amarel-Taylor-Scott/semver-tool/releases/tag/v0.1.0
