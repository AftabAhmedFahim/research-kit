# Architecture

## One skill, a router and twelve modes

```
research-kit/                      the portable skill folder (what the ZIP and installers ship)
├── SKILL.md                       router: frontmatter, mode table, always-on rules, pointers (< 200 lines)
├── modes/<mode>.md  × 12          one workflow each, loaded only when that mode runs
├── modes/<mode>/*.md              rubrics, templates and helpers a mode links to
├── shared/*.md                    rules every mode follows
└── scripts/po_tools.py, search.py standard-library Python 3.9+
```

```mermaid
flowchart LR
  U[User request] --> R[SKILL.md router]
  R -->|reads only one| M[modes/&lt;mode&gt;.md]
  M --> S[shared/grounding.md, workspace.md, citations.md ...]
  M --> T[scripts/po_tools.py, search.py]
  M <--> W[(research/ workspace in the user's project)]
```

**Why a router.** An agent loads a skill's `name` and `description` into every session; the body is loaded only when the skill is used, and supporting files only when the body points to them. Twelve separate skills would put twelve descriptions in every session and compete with each other for triggering. One skill keeps the always-on cost to one description (about 230 tokens), and the router loads exactly one mode file (150-300 lines) per task. Shared rules live in one place instead of twelve copies.

**Why modes are plain Markdown.** The same folder must work in the Claude app, Claude Code and other agents. Markdown instructions plus standard-library scripts are the common denominator: no package installs, no MCP server, no agent-specific API.

## The workspace contract

Every mode reads and writes one folder, `research/`, in the user's project, with fixed file names and formats ([shared/workspace.md](../plugins/research-kit/skills/research-kit/shared/workspace.md)). That is what lets modes chain without talking to each other: `survey` writes `refs.bib`, `write` cites from it, `cite` audits it; `experiment` appends to `experimental_log.md`, `figures` plots from it, `po_tools.py gates` checks the paper's numbers against it. Each mode declares exactly what it reads and writes; none overwrites a user's file without asking, and none deletes anything.

## Integrity is enforced, not just stated

`shared/grounding.md` states the rules; the scripts make several of them checkable:

| Rule | Mechanism |
|---|---|
| Citations are verified | `po_tools.py lookup` (Crossref + arXiv, `--doi`): `verified` only at title match ≥ 92, prefix near-misses demoted to `check`, a `conflict` note when sources disagree |
| Only verified papers are cited | `refs.bib` is generated from `registry.json` (never hand-edited); `po_tools.py keys` and `gates` flag keys missing from the `.bib` |
| Numbers trace to the log | `po_tools.py gates` flags every decimal in the paper not found in `experimental_log.md` |
| Double-blind submissions | `gates` flags emails, GitHub handles, "our previous work", and template options that build a camera-ready version |
| Absence claims are honest | `search.py --log` writes every search (and every failed one) to `search_log.jsonl`, which "we did not find" statements cite |
| Polish keeps meaning | `polish` runs an invariant check on numbers, citation keys, refs and LaTeX commands before proposing a diff |

## Frontmatter limits

The Claude app and the Skills API accept only `name`, `description`, `license`, `compatibility`, `metadata` and `allowed-tools` in `SKILL.md`, and reject the upload otherwise. Claude Code accepts more (e.g. `argument-hint`, `disable-model-invocation`) but the portable skill uses only the six. `name` is lowercase letters, digits and hyphens, at most 64 characters, and must equal the folder name; `description` is at most 1024 characters with no angle brackets. `tools/validate_skill.py` enforces all of this.

Script paths: in Claude Code the router's `${CLAUDE_SKILL_DIR}` is replaced with the skill's absolute path, so modes call `python3 SKILL_DIR/scripts/po_tools.py`. In the Claude app the folder is copied into the sandbox and the placeholder stays literal; the router tells the agent to use the folder that holds `SKILL.md`.

## Why the commands are thin shortcuts

The Claude Code plugin adds `commands/<mode>.md`, so `/research-kit:survey <topic>` starts a mode directly. Each command is a few lines: it passes `$ARGUMENTS` and points at `${CLAUDE_PLUGIN_ROOT}/skills/research-kit/modes/<mode>.md`. All the logic stays in the portable skill, so the Claude app and other agents get identical behaviour without commands. Commands carry `disable-model-invocation: true`: they're for users to type, and natural-language requests go through the router. (Current Claude Code treats commands as skills, so `claude plugin details` lists 13 "skills"; `claude plugin validate` lists 1 skill and 12 commands.)

## Distribution

| Channel | What it installs | Built by |
|---|---|---|
| Claude Code marketplace | `plugins/research-kit/` (skill + commands) from this repo | `.claude-plugin/marketplace.json` → `./plugins/research-kit` |
| Release ZIP | `research-kit/` skill folder + LICENSE, NOTICE, upstream licenses | `tools/build_zip.py` in `release.yml` (deterministic; `SHA256SUMS`) |
| `install.sh` / `install.ps1` | the ZIP's folder into `~/.claude/skills/` | verify SHA-256, back up, never sudo |
| `npx skills add` | the skill folder, for other agents | the skills CLI reads the marketplace manifest |

The version lives in `plugin.json` and the SKILL.md `metadata.version` (kept equal by the validator); Claude Code users receive an update only when it changes.

## Interop

[shared/interop.md](../plugins/research-kit/skills/research-kit/shared/interop.md) lists skills the kit hands off to when they are installed (Claude Science `citation-check` and literature, PDF and figure skills; ARS `/ars-reviewer` and `/ars-revision-coach`; `deep-research`). The kit names them only; it contains none of their text, because their licenses don't permit copying (source-available, non-commercial, or unconfirmed).

## [VERIFY] facts this design depends on

Re-check these against the official docs during maintenance (last checked 2026-12-02/03):

- Allowed frontmatter keys for Claude app uploads and the Skills API (the six above).
- ZIP layout for the Claude app: the skill folder at the ZIP's top level, named like `name`.
- Claude app menu path: **Customize > Skills > + > + Create skill > Upload a skill**; code execution in **Settings > Capabilities**.
- Plugin skills run as `/<plugin>:<skill>`; `commands/<file>.md` as `/<plugin>:<file>`; `$ARGUMENTS` substitution; `${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_SKILL_DIR}` substitution in Markdown bodies.
- `claude plugin validate` runs without a login.
- Marketplace entries: relative `source` starting with `./`, no `..`; version in plugin.json only.
- Skills enabled in the Claude app sync into Claude Code (v2.1.273+); `syncClaudeAiSkills: false` turns it off.
- `npx skills add <owner>/<repo>` finds the nested skill through `.claude-plugin/marketplace.json`.
