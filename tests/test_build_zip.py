"""Tests for tools/build_zip.py."""
import hashlib
import zipfile

import build_zip as bz


def test_zip_has_single_top_level_folder(tmp_path):
    zpath, digest = bz.build(str(tmp_path))
    assert bz.check(zpath) == []
    names = zipfile.ZipFile(zpath).namelist()
    assert "research-kit/SKILL.md" in names
    assert "research-kit/scripts/po_tools.py" in names and "research-kit/scripts/search.py" in names
    assert any(n.startswith("research-kit/shared/") for n in names)
    assert "research-kit/LICENSE.txt" in names
    assert not any("__pycache__" in n for n in names)


def test_sha256sums_matches_and_build_is_deterministic(tmp_path):
    zpath, digest = bz.build(str(tmp_path / "a"))
    line = (tmp_path / "a" / "SHA256SUMS").read_text(encoding="utf-8")
    assert line == f"{digest}  research-kit.zip\n"
    assert hashlib.sha256(open(zpath, "rb").read()).hexdigest() == digest
    _, digest2 = bz.build(str(tmp_path / "b"))
    assert digest2 == digest


def test_check_flags_wrong_layout(tmp_path):
    bad = tmp_path / "bad.zip"
    with zipfile.ZipFile(bad, "w") as zf:
        zf.writestr("SKILL.md", "x")
    problems = bz.check(str(bad))
    assert any("top-level" in p for p in problems) and any("SKILL.md missing" in p for p in problems)
