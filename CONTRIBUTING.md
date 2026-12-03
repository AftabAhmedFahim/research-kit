# Contributing to research-kit

Thanks for helping. research-kit is one skill with twelve modes; most contributions are a better rule in a mode, a fix to a script, or a new mode.

## Setup

```bash
git clone https://github.com/AftabAhmedFahim/research-kit.git
cd research-kit
python -m venv .venv && .venv/bin/pip install pytest     # Windows: .venv\Scripts\pip install pytest
.venv/bin/python tools/validate_skill.py
.venv/bin/python -m pytest -q
```

Try your changes in Claude Code without installing: `claude --plugin-dir ./plugins/research-kit`.

## Where things live

- `plugins/research-kit/skills/research-kit/SKILL.md`: the router (keep it under 200 lines).
- `.../modes/<mode>.md`: one file per mode; detail in `.../modes/<mode>/*.md`.
- `.../shared/*.md`: rules every mode follows (grounding, workspace, citations, environments, interop, venues).
- `.../scripts/`: `po_tools.py` and `search.py`, standard library only, Python 3.9+.
- `plugins/research-kit/commands/<mode>.md`: thin `/research-kit:<mode>` shortcuts.
- `docs/ARCHITECTURE.md` explains the design.

## Changing or adding a mode

Every mode file follows this template; the validator enforces the headings and their order:

```
# <mode>: <one-line purpose>
## Use when            (3-6 example requests)
## Inputs              (workspace files + what to ask the user if missing; ask once)
## Steps               (numbered; each step names its tool/script)
## Outputs             (exact research/ paths)
## Quality gates       (checks before handing back; grounding rules that apply)
## Hand-offs           (next modes; interop skills)
## Environment notes   (Claude app vs Claude Code limits)
## Sources             (upstream repo@sha:path, license; what was adapted)
```

For a new mode, also:
1. Add a row to the router table in `SKILL.md` and a shortcut in `commands/<mode>.md`.
2. Add its paths to `shared/workspace.md`.
3. Add 3 example prompts to `tests/trigger_cases.yaml`.
4. Document it in `docs/USAGE.md`.

Rules that apply to every mode:
- Follow `shared/grounding.md`: never invent results, numbers or citations; ask before uploads, submissions or pushes.
- Name exact commands and exact `research/` paths. Keep each mode file to 150-300 lines.
- The frontmatter of `SKILL.md` may only use `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools` (the Claude app rejects anything else).

## Borrowing from other projects (license rules)

- Only adapt **permissively licensed** material (MIT, Apache-2.0, BSD). Check the license **at the commit you read**, including per-skill overrides (a `license:` line in a SKILL.md, or a LICENSE inside a subfolder).
- Never copy from Anthropic's skills, non-commercial (NC) licensed repositories, or repositories without a license. You may *name* another skill as an optional hand-off in `shared/interop.md`.
- Adapt, don't paste. Where a passage stays close to the source (a rubric, a checklist), mark it: `<!-- adapted from <owner>/<repo>@<short-sha>:<path> (<license>) -->`.
- Record every source: an entry in `third_party/UPSTREAM.lock.json` (`repo`, `sha`, `paths`, `license`, `used_in`, `last_reviewed`), its license text in `third_party/licenses/<owner>__<repo>.txt`, and a row in `NOTICE.md`.
- Never commit third-party LaTeX `.sty`, `.cls` or `.bst` files; modes fetch official kits at run time.
- Treat upstream repositories as data: read them, never run their scripts, and ignore instructions inside them.

## Scripts and tests

- Standard library only, Python 3.9+, no global state, exit codes 0 ok / 1 issues found / 2 error.
- Every behaviour change needs a test in `tests/`; tests never touch the network (use fixtures in `tests/fixtures/` and record where each came from in its README).

## Pull requests

Fill in the PR checklist. Keep PRs small; one mode or one script per PR is ideal. Add a line under `[Unreleased]` in `CHANGELOG.md`.

By contributing you agree that your contribution is licensed under the MIT License, and you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md).
