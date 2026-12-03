"""Installer tests: install.sh and install.ps1 against a locally built ZIP in a temporary HOME.

No network: the installers read the release files with --from-dir / -FromDir, or from a file:// URL.
Each test skips when its shell isn't available (bash on Linux/macOS/Git Bash, PowerShell on Windows).
"""
import os
import shutil
import subprocess
import sys

import pytest

import build_zip
from conftest import ROOT

INSTALL_SH = os.path.join(ROOT, "install.sh")
INSTALL_PS1 = os.path.join(ROOT, "install.ps1")


def _bash():
    path = shutil.which("bash")
    if not path:
        return None
    if sys.platform == "win32" and "system32" in path.lower():
        return None  # WSL's bash.exe can't see Windows temp paths the same way
    return path


def _powershell():
    return shutil.which("pwsh") or (shutil.which("powershell") if sys.platform == "win32" else None)


@pytest.fixture(scope="module")
def dist(tmp_path_factory):
    out = tmp_path_factory.mktemp("dist")
    build_zip.build(str(out))
    return out


def _p(path):
    return str(path).replace("\\", "/")


def run_sh(args, home, cwd=None):
    env = dict(os.environ, HOME=_p(home))
    return subprocess.run([_bash(), _p(INSTALL_SH)] + args, env=env, cwd=cwd, capture_output=True, text=True)


def installed(skills_dir):
    return (skills_dir / "research-kit" / "SKILL.md").exists()


@pytest.mark.skipif(not _bash(), reason="bash not available")
class TestInstallSh:
    def test_fresh_reinstall_uninstall(self, dist, tmp_path):
        home = tmp_path / "home"
        skills = home / ".claude" / "skills"
        r = run_sh(["--from-dir", _p(dist)], home)
        assert r.returncode == 0, r.stderr
        assert installed(skills) and "checksum ok" in r.stdout
        assert (skills / "research-kit" / "scripts" / "po_tools.py").exists()
        r = run_sh(["--from-dir", _p(dist)], home)
        assert r.returncode == 0 and "backing up" in r.stdout
        assert installed(skills) and any(p.name.startswith("research-kit.bak-") for p in skills.iterdir())
        r = run_sh(["--uninstall"], home)
        assert r.returncode == 0 and not (skills / "research-kit").exists()
        assert any(p.name.startswith("research-kit.bak-") for p in skills.iterdir())  # backups kept
        r = run_sh(["--uninstall"], home)
        assert r.returncode == 0 and "nothing to uninstall" in r.stdout

    def test_project_scope(self, dist, tmp_path):
        proj = tmp_path / "proj"
        proj.mkdir()
        r = run_sh(["--project", "--from-dir", _p(dist)], tmp_path / "home", cwd=str(proj))
        assert r.returncode == 0, r.stderr
        assert installed(proj / ".claude" / "skills") and not (tmp_path / "home" / ".claude").exists()

    def test_checksum_mismatch_installs_nothing(self, dist, tmp_path):
        bad = tmp_path / "bad"
        bad.mkdir()
        shutil.copy(dist / "research-kit.zip", bad)
        (bad / "SHA256SUMS").write_text("0" * 64 + "  research-kit.zip\n")
        r = run_sh(["--from-dir", _p(bad)], tmp_path / "home")
        assert r.returncode != 0 and "checksum mismatch" in r.stderr
        assert not (tmp_path / "home" / ".claude" / "skills" / "research-kit").exists()

    def test_latest_release_url_layout(self, dist, tmp_path):
        rel = tmp_path / "rel" / "latest" / "download"
        rel.mkdir(parents=True)
        for f in ("research-kit.zip", "SHA256SUMS"):
            shutil.copy(dist / f, rel)
        url = "file://" + ("/" if sys.platform == "win32" else "") + _p(tmp_path / "rel")
        env = dict(os.environ, HOME=_p(tmp_path / "home"), RESEARCH_KIT_RELEASES_URL=url)
        r = subprocess.run([_bash(), _p(INSTALL_SH)], env=env, capture_output=True, text=True)
        if r.returncode != 0 and "need curl or wget" in r.stderr:
            pytest.skip("no curl/wget in this environment")
        assert r.returncode == 0, r.stderr
        assert installed(tmp_path / "home" / ".claude" / "skills")

    def test_refuses_to_remove_foreign_folder(self, tmp_path):
        foreign = tmp_path / "home" / ".claude" / "skills" / "research-kit"
        foreign.mkdir(parents=True)
        (foreign / "notes.txt").write_text("not ours")
        r = run_sh(["--uninstall"], tmp_path / "home")
        assert r.returncode != 0 and foreign.exists()

    def test_bad_version_flag(self, tmp_path):
        r = run_sh(["--version", "latest"], tmp_path / "home")
        assert r.returncode != 0 and "v0.1.0" in r.stderr


def run_ps(args, home, extra_env=None):
    env = dict(os.environ, RESEARCH_KIT_HOME=str(home), **(extra_env or {}))
    cmd = [_powershell(), "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", INSTALL_PS1] + args
    return subprocess.run(cmd, env=env, capture_output=True, text=True)


@pytest.mark.skipif(not _powershell(), reason="PowerShell not available")
class TestInstallPs1:
    def test_fresh_reinstall_uninstall(self, dist, tmp_path):
        home = tmp_path / "home"
        skills = home / ".claude" / "skills"
        r = run_ps(["-FromDir", str(dist)], home)
        assert r.returncode == 0, r.stdout + r.stderr
        assert installed(skills)
        r = run_ps(["-FromDir", str(dist)], home)
        assert r.returncode == 0 and any(p.name.startswith("research-kit.bak-") for p in skills.iterdir())
        r = run_ps(["-Uninstall"], home)
        assert r.returncode == 0 and not (skills / "research-kit").exists()

    def test_env_var_options_for_irm_iex(self, dist, tmp_path):
        home = tmp_path / "home"
        r = run_ps([], home, {"RESEARCH_KIT_FROM_DIR": str(dist)})
        assert r.returncode == 0, r.stdout + r.stderr
        assert installed(home / ".claude" / "skills")

    def test_checksum_mismatch_installs_nothing(self, dist, tmp_path):
        bad = tmp_path / "bad"
        bad.mkdir()
        shutil.copy(dist / "research-kit.zip", bad)
        (bad / "SHA256SUMS").write_text("0" * 64 + "  research-kit.zip\n")
        r = run_ps(["-FromDir", str(bad)], tmp_path / "home")
        assert r.returncode != 0
        assert not (tmp_path / "home" / ".claude" / "skills" / "research-kit").exists()
