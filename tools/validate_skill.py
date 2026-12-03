#!/usr/bin/env python3
"""Repo-specific checks for research-kit (plan section 10.1).

Usage:
  python tools/validate_skill.py [--root DIR] [--quiet]

Exit codes: 0 = all checks passed (warnings allowed), 1 = at least one error,
2 = the validator itself could not run.

Standard library only; Python >= 3.9.
"""
import argparse
import json
import os
import re
import sys

SKILL_NAME = "research-kit"
PLUGIN_NAME = "research-kit"
ALLOWED_FRONTMATTER = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
MODE_HEADINGS = [
    "## Use when",
    "## Inputs",
    "## Steps",
    "## Outputs",
    "## Quality gates",
    "## Hand-offs",
    "## Environment notes",
    "## Sources",
]
PENDING_MARK = "coming in v0.1.0"
SYNTHETIC_MARK = "SYNTHETIC EXAMPLE: not real results"
SKIP_DIRS = {".git", ".upstream", ".venv", "venv", "node_modules", "dist", "__pycache__", ".pytest_cache"}
FORBIDDEN_TEMPLATE_EXT = (".sty", ".cls", ".bst")


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []

    def error(self, msg):
        self.errors.append(msg)

    def warn(self, msg):
        self.warnings.append(msg)


# ---------------------------------------------------------------- frontmatter
def split_frontmatter(text):
    """Return (frontmatter_text, body) or (None, text) if there is none."""
    if not text.startswith("---\n") and not text.startswith("---\r\n"):
        return None, text
    lines = text.splitlines()
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return "\n".join(lines[1:i]), "\n".join(lines[i + 1:])
    return None, text


def _scalar(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    return v


def parse_frontmatter(fm):
    """Parse the small YAML subset used in SKILL.md / command frontmatter.

    Supports `key: value`, quoted scalars, `>`/`|` block scalars, and one level
    of nested mappings or lists. Raises ValueError on anything else.
    """
    data = {}
    lines = fm.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        m = re.match(r"^([A-Za-z0-9_-]+):(?:\s+(.*))?$", line)
        if not m or line[0].isspace():
            raise ValueError(f"cannot parse frontmatter line: {line!r}")
        key, val = m.group(1), (m.group(2) or "").strip()
        i += 1
        if val in (">", ">-", "|", "|-"):
            block = []
            while i < len(lines) and (not lines[i].strip() or lines[i][0].isspace()):
                block.append(lines[i].strip())
                i += 1
            sep = " " if val.startswith(">") else "\n"
            data[key] = sep.join(b for b in block if b) if sep == " " else "\n".join(block).strip("\n")
        elif val == "":
            nested_map, nested_list = {}, []
            while i < len(lines) and (not lines[i].strip() or lines[i][0].isspace()):
                sub = lines[i].strip()
                i += 1
                if not sub:
                    continue
                if sub.startswith("- "):
                    nested_list.append(_scalar(sub[2:]))
                else:
                    sm = re.match(r"^([A-Za-z0-9_.-]+):\s*(.*)$", sub)
                    if not sm:
                        raise ValueError(f"cannot parse nested line: {sub!r}")
                    nested_map[sm.group(1)] = _scalar(sm.group(2))
            data[key] = nested_list if nested_list else nested_map
        else:
            data[key] = _scalar(val)
    return data


# ---------------------------------------------------------------- helpers
def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def strip_code(text):
    """Remove fenced code blocks and inline code so example links are not checked."""
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    text = re.sub(r"~~~.*?~~~", "", text, flags=re.S)
    return re.sub(r"`[^`\n]*`", "", text)


LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def relative_links(text):
    for target in LINK_RE.findall(strip_code(text)):
        if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("#"):
            continue
        yield target.split("#", 1)[0]


def walk_files(root):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            yield os.path.join(dirpath, fn)


# ---------------------------------------------------------------- checks
def check_frontmatter(skill_dir, rep):
    path = os.path.join(skill_dir, "SKILL.md")
    if not os.path.exists(path):
        rep.error(f"missing {path}")
        return None
    text = read(path)
    fm, body = split_frontmatter(text)
    if fm is None:
        rep.error("SKILL.md: frontmatter must start on line 1 with '---'")
        return None
    try:
        data = parse_frontmatter(fm)
    except ValueError as ex:
        rep.error(f"SKILL.md frontmatter: {ex}")
        return None
    extra = set(data) - ALLOWED_FRONTMATTER
    if extra:
        rep.error(f"SKILL.md frontmatter has keys the Claude app rejects: {sorted(extra)}")
    name = data.get("name", "")
    if not re.match(r"^[a-z0-9-]{1,64}$", name):
        rep.error(f"name {name!r} must match ^[a-z0-9-]{{1,64}}$")
    if "claude" in name or "anthropic" in name:
        rep.error("name must not contain 'claude' or 'anthropic'")
    if name != os.path.basename(os.path.normpath(skill_dir)):
        rep.error(f"name {name!r} must equal its folder name {os.path.basename(skill_dir)!r}")
    desc = data.get("description", "")
    if not desc:
        rep.error("description is missing")
    if len(desc) > 1024:
        rep.error(f"description is {len(desc)} chars (max 1024)")
    if "<" in desc or ">" in desc:
        rep.error("description must not contain '<' or '>'")
    comp = data.get("compatibility")
    if comp is not None and (not isinstance(comp, str) or len(comp) > 500):
        rep.error("compatibility must be a string of at most 500 chars")
    meta = data.get("metadata")
    if meta is not None and not isinstance(meta, dict):
        rep.error("metadata must be a mapping")
    n = len(text.splitlines())
    if n > 500:
        rep.error(f"SKILL.md has {n} lines (hard cap 500)")
    elif n > 200:
        rep.warn(f"SKILL.md has {n} lines (target <= 200)")
    return data, body


def router_modes(body):
    """Return {mode: (file, pending)} from the 'Pick a mode' table."""
    modes = {}
    for line in body.splitlines():
        m = re.match(r"^\|\s*`?([a-z0-9-]+)`?\s*\|.*\|\s*\[?`?(modes/[a-z0-9-]+\.md)`?\]?(?:\([^)]*\))?\s*\|\s*$", line)
        if m:
            modes[m.group(1)] = (m.group(2), PENDING_MARK in line)
    return modes


def check_modes(skill_dir, body, rep):
    table = router_modes(body)
    if not table:
        rep.error("SKILL.md: no 'mode | use it when | file' table found")
        return table
    mode_dir = os.path.join(skill_dir, "modes")
    on_disk = {f[:-3] for f in os.listdir(mode_dir) if f.endswith(".md")} if os.path.isdir(mode_dir) else set()
    for mode, (rel, pending) in sorted(table.items()):
        if rel != f"modes/{mode}.md":
            rep.error(f"router row '{mode}' points at {rel}, expected modes/{mode}.md")
        path = os.path.join(skill_dir, rel)
        if not os.path.exists(path):
            if pending:
                rep.warn(f"mode '{mode}' is marked '{PENDING_MARK}' and has no file yet")
            else:
                rep.error(f"router lists mode '{mode}' but {rel} does not exist")
            continue
        if pending:
            rep.warn(f"mode '{mode}' has a file but is still marked '{PENDING_MARK}'")
        text = read(path)
        first = next((l for l in text.splitlines() if l.strip()), "")
        if not first.startswith(f"# {mode}:"):
            rep.error(f"{rel}: first heading must be '# {mode}: <purpose>'")
        heads = [l.strip() for l in text.splitlines() if l.startswith("## ")]
        pos = []
        for h in MODE_HEADINGS:
            if h not in heads:
                rep.error(f"{rel}: missing heading '{h}'")
            else:
                pos.append(heads.index(h))
        if pos and pos != sorted(pos):
            rep.error(f"{rel}: section headings are out of the template order")
        lines = len(text.splitlines())
        if lines > 400:
            rep.warn(f"{rel}: {lines} lines (template target 150-300; move detail to modes/{mode}/)")
    for mode in sorted(on_disk - set(table)):
        rep.error(f"modes/{mode}.md exists but is not in the router table")
    return table


def check_links(root, rep):
    for path in walk_files(root):
        if not path.endswith(".md"):
            continue
        rel = os.path.relpath(path, root).replace(os.sep, "/")
        if rel.startswith("docs/dev/seed/") or rel == "docs/dev/plan.md":
            continue  # frozen inputs, kept verbatim
        text = read(path)
        for target in relative_links(text):
            if not target:
                continue
            dest = os.path.normpath(os.path.join(os.path.dirname(path), target))
            if not os.path.exists(dest):
                rep.error(f"{rel}: broken relative link -> {target}")


def check_script_refs(skill_dir, rep):
    # SKILL_DIR/scripts/x.py, or a standalone scripts/x.py; not upstream paths like owner/repo@sha:skills/a/scripts/x.py
    pat = re.compile(r"(?:SKILL_DIR/|(?<![\w/:.@-]))(scripts/[A-Za-z0-9_./-]+\.py)")
    for path in walk_files(skill_dir):
        if not path.endswith(".md"):
            continue
        for ref in set(pat.findall(read(path))):
            if not os.path.exists(os.path.join(skill_dir, ref)):
                rep.error(f"{os.path.relpath(path, skill_dir)}: script {ref} does not exist")


def check_commands(plugin_dir, table, rep):
    cmd_dir = os.path.join(plugin_dir, "commands")
    if not os.path.isdir(cmd_dir):
        return
    for fn in sorted(os.listdir(cmd_dir)):
        if not fn.endswith(".md"):
            continue
        mode = fn[:-3]
        if mode not in table:
            rep.error(f"commands/{fn} has no matching mode in the router")
        fm, body = split_frontmatter(read(os.path.join(cmd_dir, fn)))
        try:
            data = parse_frontmatter(fm or "")
        except ValueError as ex:
            rep.error(f"commands/{fn}: {ex}")
            continue
        for key in ("description", "argument-hint"):
            if not data.get(key):
                rep.error(f"commands/{fn}: frontmatter needs '{key}'")
        if "$ARGUMENTS" not in body:
            rep.error(f"commands/{fn}: body must pass $ARGUMENTS")
        if f"modes/{mode}.md" not in body:
            rep.error(f"commands/{fn}: body must point at modes/{mode}.md")
    built = [m for m, (_, pending) in table.items() if not pending]
    have = {f[:-3] for f in os.listdir(cmd_dir) if f.endswith(".md")}
    if built and len(built) == len(table):
        for mode in sorted(set(table) - have):
            rep.error(f"mode '{mode}' has no commands/{mode}.md shortcut")


def check_manifests(root, skill_meta, rep):
    try:
        mkt = json.loads(read(os.path.join(root, ".claude-plugin", "marketplace.json")))
        plug = json.loads(read(os.path.join(root, "plugins", PLUGIN_NAME, ".claude-plugin", "plugin.json")))
    except (OSError, ValueError) as ex:
        rep.error(f"manifest unreadable: {ex}")
        return
    entries = {p.get("name"): p for p in mkt.get("plugins", [])}
    if PLUGIN_NAME not in entries:
        rep.error(f"marketplace.json has no plugin entry named {PLUGIN_NAME!r}")
    else:
        src = entries[PLUGIN_NAME].get("source", "")
        if not (isinstance(src, str) and src.startswith("./") and ".." not in src):
            rep.error("marketplace source must be a ./relative path without '..'")
        elif not os.path.isdir(os.path.join(root, src)):
            rep.error(f"marketplace source {src} does not exist")
        if "version" in entries[PLUGIN_NAME]:
            rep.error("set version in plugin.json only, not in the marketplace entry")
    if plug.get("name") != PLUGIN_NAME:
        rep.error(f"plugin.json name must be {PLUGIN_NAME!r}")
    ver = plug.get("version")
    meta_ver = (skill_meta or {}).get("metadata", {}).get("version") if isinstance((skill_meta or {}).get("metadata"), dict) else None
    if ver and meta_ver and ver != meta_ver:
        rep.error(f"plugin.json version {ver} != SKILL.md metadata.version {meta_ver}")
    changelog = os.path.join(root, "CHANGELOG.md")
    if ver and os.path.exists(changelog) and f"[{ver}]" not in read(changelog):
        rep.warn(f"CHANGELOG.md has no [{ver}] section yet")


def check_upstream_lock(root, rep):
    lock = os.path.join(root, "third_party", "UPSTREAM.lock.json")
    if not os.path.exists(lock):
        rep.warn("third_party/UPSTREAM.lock.json not found")
        return
    try:
        entries = json.loads(read(lock))
    except ValueError as ex:
        rep.error(f"UPSTREAM.lock.json: {ex}")
        return
    if isinstance(entries, dict):
        entries = entries.get("sources", [])
    for e in entries:
        repo = e.get("repo", "")
        for k in ("repo", "sha", "paths", "license", "used_in", "last_reviewed"):
            if k not in e:
                rep.error(f"UPSTREAM.lock.json entry {repo or '?'} lacks '{k}'")
        lic = os.path.join(root, "third_party", "licenses", repo.replace("/", "__") + ".txt")
        if repo and not os.path.exists(lic):
            rep.error(f"no license file for {repo} (expected {os.path.relpath(lic, root)})")


def check_no_templates(root, rep):
    for path in walk_files(root):
        if path.lower().endswith(FORBIDDEN_TEMPLATE_EXT):
            rep.error(f"third-party LaTeX style file committed: {os.path.relpath(path, root)}")


def check_synthetic(root, rep):
    ex = os.path.join(root, "examples")
    if not os.path.isdir(ex):
        return
    for path in walk_files(ex):
        if path.lower().endswith((".png", ".pdf", ".zip", ".jpg")):
            continue
        if path.lower().endswith(".json"):
            # JSON has no comments: a README.md with the mark in this folder or an ancestor covers it.
            d, covered = os.path.dirname(path), False
            while os.path.abspath(d).startswith(os.path.abspath(ex)) and not covered:
                readme = os.path.join(d, "README.md")
                covered = os.path.exists(readme) and SYNTHETIC_MARK in "\n".join(read(readme).splitlines()[:3])
                d = os.path.dirname(d)
            if not covered:
                rep.error(f"{os.path.relpath(path, root)}: JSON needs a README.md marked '{SYNTHETIC_MARK}' above it")
            continue
        try:
            head = "\n".join(read(path).splitlines()[:3])
        except UnicodeDecodeError:
            continue
        if SYNTHETIC_MARK not in head:
            rep.error(f"{os.path.relpath(path, root)}: first lines must say '{SYNTHETIC_MARK}'")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    ap.add_argument("--quiet", action="store_true", help="print only errors")
    args = ap.parse_args(argv)
    root = os.path.abspath(args.root)
    plugin_dir = os.path.join(root, "plugins", PLUGIN_NAME)
    skill_dir = os.path.join(plugin_dir, "skills", SKILL_NAME)
    rep = Report()
    res = check_frontmatter(skill_dir, rep)
    meta, table = None, {}
    if res:
        meta, body = res
        table = check_modes(skill_dir, body, rep)
    check_script_refs(skill_dir, rep)
    check_commands(plugin_dir, table, rep)
    check_manifests(root, meta, rep)
    check_upstream_lock(root, rep)
    check_links(root, rep)
    check_no_templates(root, rep)
    check_synthetic(root, rep)
    if not args.quiet:
        for w in rep.warnings:
            print(f"WARN  {w}")
    for e in rep.errors:
        print(f"ERROR {e}")
    built = sum(1 for _, p in table.values() if not p)
    print(f"validate_skill: {len(rep.errors)} error(s), {len(rep.warnings)} warning(s); "
          f"{built}/{len(table)} modes built")
    return 1 if rep.errors else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as ex:  # the validator itself failed
        print(f"validate_skill: internal error: {type(ex).__name__}: {ex}", file=sys.stderr)
        sys.exit(2)
