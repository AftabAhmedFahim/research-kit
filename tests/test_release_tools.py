"""Tests for tools/upstream_watch.py and tools/changelog_section.py (no network)."""
import changelog_section as cs
import upstream_watch as uw

ENTRIES = [
    {"repo": "a/one", "sha": "1" * 40, "license": "MIT", "used_in": ["survey"]},
    {"repo": "b/two", "sha": "2" * 40, "license": "Apache-2.0", "used_in": ["write", "figures"]},
    {"repo": "c/gone", "sha": "3" * 40, "license": "MIT", "used_in": ["idea"]},
]


def fake_ls_remote(repo):
    if repo == "c/gone":
        raise RuntimeError("repository not found")
    return {"a/one": "1" * 40, "b/two": "f" * 40}[repo]


def test_check_finds_moved_heads_and_errors():
    changed, errors = uw.check(ENTRIES, ls_remote=fake_ls_remote)
    assert [(e["repo"], head) for e, head in changed] == [("b/two", "f" * 40)]
    assert errors == [("c/gone", "repository not found")]


def test_issue_body_has_compare_links():
    changed, errors = uw.check(ENTRIES, ls_remote=fake_ls_remote)
    body = uw.issue_body(changed, errors, today="2026-12-03")
    assert f"https://github.com/b/two/compare/{'2' * 40}...{'f' * 40}" in body
    assert "write, figures" in body and "`c/gone`: repository not found" in body
    assert "a/one" not in body


def test_nothing_changed():
    changed, errors = uw.check(ENTRIES[:1], ls_remote=fake_ls_remote)
    assert changed == [] and errors == []


CHANGELOG = """# Changelog

## [Unreleased]

## [0.2.0] - 2027-01-10
### Added
- Something new.

## [0.1.0] - 2026-12-03
### Added
- First release.

[0.2.0]: https://github.com/x/y/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/x/y/releases/tag/v0.1.0
"""


def test_changelog_section():
    assert cs.section(CHANGELOG, "0.1.0") == "### Added\n- First release.\n"
    assert cs.section(CHANGELOG, "0.2.0") == "### Added\n- Something new.\n"
    assert cs.section(CHANGELOG, "9.9.9") is None
