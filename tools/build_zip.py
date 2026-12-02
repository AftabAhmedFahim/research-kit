#!/usr/bin/env python3
"""Build dist/research-kit.zip (Claude app upload / installer payload) and dist/SHA256SUMS.

Usage:
  python tools/build_zip.py [--out DIR]

The ZIP's single top-level folder is `research-kit/` (it must match the skill's
`name`). It contains the portable skill folder plus LICENSE.txt, NOTICE.md and the
upstream license texts under `licenses/`. The build is deterministic: sorted
entries, fixed timestamps (SOURCE_DATE_EPOCH or 1980-01-01) and fixed permissions,
so the same commit always gives the same SHA-256.

Exit codes: 0 ok, 2 error. Standard library only; Python >= 3.9.
"""
import argparse
import hashlib
import json
import os
import sys
import time
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = "research-kit"
SKILL_DIR = os.path.join(ROOT, "plugins", SKILL, "skills", SKILL)
EXCLUDE_DIRS = {"__pycache__", ".pytest_cache"}
EXCLUDE_EXT = (".pyc", ".pyo")


def zip_time():
    epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if epoch and epoch.isdigit():
        t = time.gmtime(max(int(epoch), 315532800))
        return (t.tm_year, t.tm_mon, t.tm_mday, t.tm_hour, t.tm_min, t.tm_sec)
    return (1980, 1, 1, 0, 0, 0)


def payload(root=ROOT, skill_dir=SKILL_DIR):
    """Return a sorted list of (archive_name, source_path)."""
    items = []
    for dirpath, dirnames, filenames in os.walk(skill_dir):
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDE_DIRS)
        for fn in filenames:
            if fn.endswith(EXCLUDE_EXT):
                continue
            src = os.path.join(dirpath, fn)
            rel = os.path.relpath(src, skill_dir).replace(os.sep, "/")
            items.append((f"{SKILL}/{rel}", src))
    extras = [("LICENSE", "LICENSE.txt"), ("NOTICE.md", "NOTICE.md")]
    for src_rel, name in extras:
        src = os.path.join(root, src_rel)
        if os.path.exists(src):
            items.append((f"{SKILL}/{name}", src))
    lic_dir = os.path.join(root, "third_party", "licenses")
    if os.path.isdir(lic_dir):
        for fn in os.listdir(lic_dir):
            items.append((f"{SKILL}/licenses/{fn}", os.path.join(lic_dir, fn)))
    return sorted(items)


def build(out_dir, root=ROOT, skill_dir=SKILL_DIR):
    if not os.path.exists(os.path.join(skill_dir, "SKILL.md")):
        raise FileNotFoundError(f"no SKILL.md in {skill_dir}")
    os.makedirs(out_dir, exist_ok=True)
    zpath = os.path.join(out_dir, f"{SKILL}.zip")
    stamp = zip_time()
    with zipfile.ZipFile(zpath, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for arcname, src in payload(root, skill_dir):
            info = zipfile.ZipInfo(arcname, date_time=stamp)
            info.compress_type = zipfile.ZIP_DEFLATED
            mode = 0o755 if arcname.endswith((".py", ".sh")) else 0o644
            info.external_attr = (0o100000 | mode) << 16
            with open(src, "rb") as f:
                data = f.read()
            if arcname.endswith((".md", ".py", ".txt", ".json", ".sh", ".yaml", ".yml")):
                data = data.replace(b"\r\n", b"\n")  # LF everywhere, whatever the checkout
            zf.writestr(info, data)
    digest = hashlib.sha256(open(zpath, "rb").read()).hexdigest()
    with open(os.path.join(out_dir, "SHA256SUMS"), "w", encoding="utf-8", newline="\n") as f:
        f.write(f"{digest}  {SKILL}.zip\n")
    return zpath, digest


def check(zpath):
    """Return a list of problems with a built ZIP (empty list = fine)."""
    problems = []
    with zipfile.ZipFile(zpath) as zf:
        names = zf.namelist()
        tops = {n.split("/", 1)[0] for n in names}
        if tops != {SKILL}:
            problems.append(f"top-level entries must be exactly '{SKILL}/', found {sorted(tops)}")
        if f"{SKILL}/SKILL.md" not in names:
            problems.append(f"{SKILL}/SKILL.md missing")
        bad = [n for n in names if "__pycache__" in n or n.endswith(EXCLUDE_EXT)]
        if bad:
            problems.append(f"build junk in ZIP: {bad[:3]}")
    return problems


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.path.join(ROOT, "dist"))
    args = ap.parse_args(argv)
    try:
        zpath, digest = build(args.out)
    except OSError as ex:
        print(f"build_zip: {ex}", file=sys.stderr)
        return 2
    problems = check(zpath)
    for p in problems:
        print(f"build_zip: {p}", file=sys.stderr)
    if problems:
        return 2
    with open(os.path.join(ROOT, "plugins", SKILL, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
        version = json.load(f).get("version", "?")
    n = len(zipfile.ZipFile(zpath).namelist())
    print(f"built {zpath} (v{version}, {n} files, {os.path.getsize(zpath)} bytes)\nsha256 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
