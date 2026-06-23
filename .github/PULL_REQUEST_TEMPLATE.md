## What does this PR do?

<!-- Precedence fix? new range syntax? CLI command? -->

## Checklist

- [ ] Tests added/updated and `pytest -q` passes (offline)
- [ ] `python -m compileall semver_tool` is clean
- [ ] SemVer 2.0.0 precedence preserved (the spec pre-release chain test stays green)
- [ ] Stays dependency-free (re + dataclasses + argparse)
