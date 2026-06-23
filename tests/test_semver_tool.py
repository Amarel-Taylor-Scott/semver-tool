"""Offline tests for the semver toolkit."""

from __future__ import annotations

from semver_tool import (Version, bump, compare, max_satisfying, parse,
                         satisfies, sort_versions)


def test_parse_components():
    v = parse("1.2.3-alpha.1+build.5")
    assert (v.major, v.minor, v.patch) == (1, 2, 3)
    assert v.prerelease == ("alpha", "1")
    assert v.build == ("build", "5")
    assert str(v) == "1.2.3-alpha.1+build.5"


def test_parse_invalid():
    for bad in ["1", "1.2", "1.2.3.4", "v1.2.3", "1.2.x", "01.2.3", ""]:
        try:
            parse(bad)
            assert False, f"expected invalid: {bad}"
        except ValueError:
            pass


def test_precedence_core():
    assert compare("1.0.0", "2.0.0") == -1
    assert compare("2.1.0", "2.0.9") == 1
    assert compare("1.2.3", "1.2.3") == 0


def test_precedence_prerelease():
    # release > prerelease of same core
    assert compare("1.0.0", "1.0.0-rc.1") == 1
    # spec example chain
    chain = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta",
             "1.0.0-beta", "1.0.0-beta.2", "1.0.0-beta.11", "1.0.0-rc.1", "1.0.0"]
    for a, b in zip(chain, chain[1:]):
        assert compare(a, b) == -1, f"{a} should be < {b}"


def test_build_metadata_ignored():
    assert compare("1.0.0+a", "1.0.0+b") == 0
    assert Version.parse("1.0.0+x") == Version.parse("1.0.0+y")


def test_sort():
    vs = ["1.0.0", "1.0.0-rc.1", "0.9.9", "1.2.0", "1.0.1"]
    assert [str(v) for v in sort_versions(vs)] == \
        ["0.9.9", "1.0.0-rc.1", "1.0.0", "1.0.1", "1.2.0"]


def test_bump():
    assert str(bump("1.2.3", "major")) == "2.0.0"
    assert str(bump("1.2.3", "minor")) == "1.3.0"
    assert str(bump("1.2.3", "patch")) == "1.2.4"
    # bumping patch on a prerelease releases it (no increment)
    assert str(bump("1.2.3-rc.1", "patch")) == "1.2.3"


def test_satisfies_caret():
    assert satisfies("1.2.3", "^1.2.3")
    assert satisfies("1.9.0", "^1.2.3")
    assert not satisfies("2.0.0", "^1.2.3")
    assert satisfies("0.2.5", "^0.2.3")
    assert not satisfies("0.3.0", "^0.2.3")
    assert satisfies("0.0.3", "^0.0.3")
    assert not satisfies("0.0.4", "^0.0.3")


def test_satisfies_tilde():
    assert satisfies("1.2.9", "~1.2.3")
    assert not satisfies("1.3.0", "~1.2.3")
    assert satisfies("1.2.0", "~1.2")
    assert not satisfies("1.3.0", "~1.2")


def test_satisfies_comparators_and_wildcards():
    assert satisfies("1.5.0", ">=1.2.3 <2.0.0")
    assert not satisfies("2.0.0", ">=1.2.3 <2.0.0")
    assert satisfies("1.4.7", "1.4.x")
    assert not satisfies("1.5.0", "1.4.x")
    assert satisfies("3.1.4", "*")
    assert satisfies("1.0.0", "1.x")
    assert not satisfies("2.0.0", "1.x")


def test_satisfies_hyphen_and_or():
    assert satisfies("1.5.0", "1.2.3 - 1.9.0")
    assert not satisfies("2.0.0", "1.2.3 - 1.9.0")
    assert satisfies("2.0.0", "^1.0.0 || ^2.0.0")
    assert not satisfies("3.0.0", "^1.0.0 || ^2.0.0")


def test_prerelease_not_matched_by_plain_range():
    # 2.0.0-alpha must NOT satisfy ^1.0.0 (different core, has prerelease)
    assert not satisfies("2.0.0-alpha", "^1.0.0")
    # but a prerelease matches when the comparator pins the same core version
    assert satisfies("1.2.3-beta.1", ">=1.2.3-alpha <1.3.0")


def test_max_satisfying():
    vs = ["1.0.0", "1.2.0", "1.9.9", "2.0.0", "1.5.0"]
    assert str(max_satisfying(vs, "^1.0.0")) == "1.9.9"
    assert max_satisfying(["2.0.0", "3.0.0"], "^1.0.0") is None
