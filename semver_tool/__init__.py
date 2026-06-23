"""semver-tool — parse, compare, sort, bump, and range-match SemVer 2.0.0 (pure stdlib)."""

from __future__ import annotations

from .__version__ import __version__
from .core import (Comparator, Range, Version, bump, compare, max_satisfying,
                   parse, satisfies, sort_versions)

__all__ = [
    "__version__", "Version", "Range", "Comparator",
    "parse", "compare", "sort_versions", "bump", "satisfies", "max_satisfying",
]
