"""Tests for tools/validate_skill.py."""
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import validate_skill as vs  # noqa: E402


def test_repo_passes_validator():
    proc = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "validate_skill.py"), "--quiet"],
                          capture_output=True, text=True)
    assert proc.returncode == 0, proc.stdout + proc.stderr


def test_parse_frontmatter_nested_and_quoted():
    data = vs.parse_frontmatter('name: x\ndescription: "a b"\nmetadata:\n  version: "0.1.0"\n  homepage: h\n')
    assert data == {"name": "x", "description": "a b", "metadata": {"version": "0.1.0", "homepage": "h"}}


def test_parse_frontmatter_block_scalar():
    data = vs.parse_frontmatter("description: >\n  one\n  two\n")
    assert data["description"] == "one two"


def test_parse_frontmatter_rejects_garbage():
    with pytest.raises(ValueError):
        vs.parse_frontmatter("  indented: nope\n")


def test_router_modes_reads_table():
    body = "| mode | use it when | file |\n|---|---|---|\n| survey | lit (coming in v0.1.0) | modes/survey.md |\n" \
           "| write | paper | [modes/write.md](modes/write.md) |\n"
    modes = vs.router_modes(body)
    assert modes == {"survey": ("modes/survey.md", True), "write": ("modes/write.md", False)}


def test_relative_links_skip_code_and_urls():
    text = "[a](x.md) [b](https://e.com) `[c](y.md)` [d](#top) [e](z.md#sec)\n```\n[f](w.md)\n```"
    assert list(vs.relative_links(text)) == ["x.md", "z.md"]
