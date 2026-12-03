#!/usr/bin/env python3
"""Print the CHANGELOG.md section for one version (used as GitHub Release notes).

Usage:
  python tools/changelog_section.py 0.1.0 [--changelog CHANGELOG.md]

Exit codes: 0 found, 1 no section for that version, 2 error. Standard library only.
"""
import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def section(text, version):
    """Body of the '## [version]' section (Keep a Changelog format), without its heading."""
    m = re.search(rf"^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[|^\[[^\]]+\]:|\Z)", text, re.M | re.S)
    return m.group(1).strip() + "\n" if m else None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("version")
    ap.add_argument("--changelog", default=os.path.join(ROOT, "CHANGELOG.md"))
    args = ap.parse_args(argv)
    try:
        with open(args.changelog, encoding="utf-8") as f:
            text = f.read()
    except OSError as ex:
        print(f"changelog_section: {ex}", file=sys.stderr)
        return 2
    body = section(text, args.version.lstrip("v"))
    if body is None:
        print(f"changelog_section: no '## [{args.version}]' section", file=sys.stderr)
        return 1
    sys.stdout.write(body)
    return 0


if __name__ == "__main__":
    sys.exit(main())
