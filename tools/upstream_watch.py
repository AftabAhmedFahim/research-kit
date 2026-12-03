#!/usr/bin/env python3
"""Compare each upstream in third_party/UPSTREAM.lock.json with its current HEAD.

Usage:
  python tools/upstream_watch.py [--lock third_party/UPSTREAM.lock.json] [--out body.md]

Writes a Markdown issue body listing every upstream whose HEAD moved, with a compare link
https://github.com/<repo>/compare/<pinned-sha>...<head-sha>.

Exit codes: 0 nothing changed, 1 changes found (body written), 2 error (could not check any repo).
Uses `git ls-remote` only (no API token needed). Standard library only; Python >= 3.9.
"""
import argparse
import datetime as _dt
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TITLE = "Upstream changes to review"


def git_ls_remote_head(repo):
    out = subprocess.run(["git", "ls-remote", f"https://github.com/{repo}.git", "HEAD"], capture_output=True,
                         text=True, timeout=60)
    if out.returncode != 0 or not out.stdout.strip():
        raise RuntimeError(out.stderr.strip() or "no HEAD returned")
    return out.stdout.split()[0]


def check(entries, ls_remote=git_ls_remote_head):
    """Return (changed, errors): changed = [(entry, head)], errors = [(repo, message)]."""
    changed, errors = [], []
    for e in entries:
        try:
            head = ls_remote(e["repo"])
        except Exception as ex:  # network, missing repo
            errors.append((e["repo"], str(ex)))
            continue
        if head != e["sha"]:
            changed.append((e, head))
    return changed, errors


def issue_body(changed, errors, today=None):
    today = today or _dt.date.today().isoformat()
    lines = [f"Checked on {today} by `.github/workflows/upstream-watch.yml` against `third_party/UPSTREAM.lock.json`.", ""]
    if changed:
        lines += ["| Upstream | Used in modes | Compare |", "|---|---|---|"]
        for e, head in changed:
            link = f"https://github.com/{e['repo']}/compare/{e['sha']}...{head}"
            lines.append(f"| `{e['repo']}` ({e.get('license', '?')}) | {', '.join(e.get('used_in', []))} | {link} |")
        lines += ["", "How to handle this issue: see the maintenance prompt in `docs/MAINTAINING.md`. For each link, "
                  "read the diff of the paths listed in the lock file, check the license is still permissive, adapt "
                  "anything that improves a mode, update `sha` and `last_reviewed`, and close this issue with a summary."]
    if errors:
        lines += ["", "Could not check:"] + [f"- `{r}`: {m}" for r, m in errors]
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--lock", default=os.path.join(ROOT, "third_party", "UPSTREAM.lock.json"))
    ap.add_argument("--out", help="write the issue body here (default: stdout)")
    args = ap.parse_args(argv)
    with open(args.lock, encoding="utf-8") as f:
        entries = json.load(f)
    changed, errors = check(entries)
    body = issue_body(changed, errors)
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as f:
            f.write(body)
    else:
        sys.stdout.write(body)
    print(f"upstream_watch: {len(changed)} changed, {len(errors)} unreachable, {len(entries)} checked", file=sys.stderr)
    if errors and len(errors) == len(entries):
        return 2
    return 1 if changed else 0


if __name__ == "__main__":
    sys.exit(main())
