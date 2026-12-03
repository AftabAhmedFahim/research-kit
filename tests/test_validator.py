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


def _mini_repo(tmp_path, mode_text, skill_extra=""):
    import json as _json
    skill = tmp_path / "plugins" / "research-kit" / "skills" / "research-kit"
    (skill / "modes").mkdir(parents=True)
    (tmp_path / ".claude-plugin").mkdir()
    (tmp_path / "plugins" / "research-kit" / ".claude-plugin").mkdir()
    (tmp_path / ".claude-plugin" / "marketplace.json").write_text(_json.dumps(
        {"name": "research-kit", "owner": {"name": "x"},
         "plugins": [{"name": "research-kit", "source": "./plugins/research-kit"}]}), encoding="utf-8")
    (tmp_path / "plugins" / "research-kit" / ".claude-plugin" / "plugin.json").write_text(
        _json.dumps({"name": "research-kit", "version": "0.1.0"}), encoding="utf-8")
    (skill / "SKILL.md").write_text(
        "---\nname: research-kit\ndescription: d\nlicense: MIT\n" + skill_extra + "---\n\n"
        "| mode | use it when | file |\n|---|---|---|\n| survey | x | `modes/survey.md` |\n", encoding="utf-8")
    (skill / "modes" / "survey.md").write_text(mode_text, encoding="utf-8")
    return str(tmp_path)


GOOD_MODE = "# survey: x\n" + "".join(f"{h}\n\ntext\n\n" for h in vs.MODE_HEADINGS)


def test_minimal_repo_passes(tmp_path):
    assert vs.main(["--root", _mini_repo(tmp_path, GOOD_MODE), "--quiet"]) == 0


def test_missing_heading_fails(tmp_path, capsys):
    bad = GOOD_MODE.replace("## Quality gates\n", "## Checks\n")
    assert vs.main(["--root", _mini_repo(tmp_path, bad)]) == 1
    assert "missing heading '## Quality gates'" in capsys.readouterr().out


def test_disallowed_frontmatter_key_fails(tmp_path, capsys):
    assert vs.main(["--root", _mini_repo(tmp_path, GOOD_MODE, "argument-hint: x\n")]) == 1
    assert "keys the Claude app rejects" in capsys.readouterr().out


def test_upstream_script_paths_are_not_kit_scripts(tmp_path):
    text = GOOD_MODE + "\nSources: `owner/repo@abc1234:skills/x/scripts/upstream_tool.py` (MIT)\n"
    assert vs.main(["--root", _mini_repo(tmp_path, text), "--quiet"]) == 0


def test_broken_link_and_missing_script_fail(tmp_path, capsys):
    text = GOOD_MODE + "\nSee [x](../shared/nope.md) and run SKILL_DIR/scripts/ghost.py\n"
    assert vs.main(["--root", _mini_repo(tmp_path, text)]) == 1
    out = capsys.readouterr().out
    assert "broken relative link" in out and "scripts/ghost.py does not exist" in out
