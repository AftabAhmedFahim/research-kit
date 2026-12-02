import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "plugins", "research-kit", "skills", "research-kit", "scripts")
FIXTURES = os.path.join(ROOT, "tests", "fixtures")

for p in (SCRIPTS, os.path.join(ROOT, "tools")):
    if p not in sys.path:
        sys.path.insert(0, p)


def fixture(*parts):
    with open(os.path.join(FIXTURES, *parts), encoding="utf-8") as f:
        return f.read()
