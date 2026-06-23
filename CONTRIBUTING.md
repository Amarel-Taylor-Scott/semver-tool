# Contributing

Thanks for helping improve **semver-tool**!

## Dev setup

```bash
pip install -e ".[dev]"
pytest -q                    # fully offline
```

## Where things live

- **Version, precedence, bump, ranges** -> `semver_tool/core.py`
- **CLI (`parse`/`compare`/`sort`/`bump`/`satisfies`/`max`/`version`)** -> `semver_tool/cli.py`

Keep it **dependency-free** (re + dataclasses + argparse).

## Design rules

- Follow the **SemVer 2.0.0 spec** precedence exactly (pre-release ordering, build metadata
  ignored). The spec's pre-release example chain is encoded in the tests — keep it green.
- Range expansion lives in small, testable helpers (`_caret`, `_tilde`, `_bare`, …). New
  range syntax comes with `satisfies` tests covering the boundaries (inclusive/exclusive).

## Reporting issues

Use the issue templates. For anything security-sensitive, see [SECURITY.md](SECURITY.md).
