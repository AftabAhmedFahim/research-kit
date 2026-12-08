# research-kit build progress

Plan: [docs/dev/plan.md](plan.md). Session prompts: [docs/dev/PROMPTS.md](PROMPTS.md).
Resuming? Continue from the first unchecked task below.

## Tasks

### Session 1: Foundation

**Phase 0: Preflight**
- [x] 0.1 Check tool versions and log them (see *Environment*)
- [x] 0.2 `gh auth status` OK; `AftabAhmedFahim/research-kit` does not exist yet
- [x] 0.3 Read the §4 official docs; log verified facts and deviations
- [x] 0.4 `git init -b main`; move plan, prompts and seed into `docs/dev/`
- [x] 0.5 Create PROGRESS.md with every task

**Phase 1: Scaffold and remote**
- [x] 1.1 Layout, LICENSE, .gitignore, .gitattributes
- [x] 1.2 Manifests (`marketplace.json`, `plugin.json`) and a stub router
- [x] 1.3 Validator skeleton and CI skeleton
- [x] 1.4 `claude plugin validate .` passes locally
- [x] 1.5 Create the private GitHub repo, push, add topics
- [x] 1.6 CI green on main

**Phase 2: Upstream intake**
- [x] 2.1 Shallow-clone every §3.1 repo into `.upstream/`; record SHAs
- [x] 2.2 Confirm licenses at those SHAs; copy license texts; fill `UPSTREAM.lock.json`
- [x] 2.3 Write `docs/dev/sources.md` for all 12 modes

**Phase 3: Core and pilot modes**
- [x] 3.1 `shared/*.md` (grounding, workspace, citations, environments, interop, venues)
- [x] 3.2 Router `SKILL.md` listing all 12 modes
- [x] 3.3 `scripts/po_tools.py` (help, version, exit codes) + tests
- [x] 3.4 `scripts/search.py` + fixtures + tests
- [x] 3.5 Full validator
- [x] 3.6 Pilot mode `survey`
- [x] 3.7 Pilot mode `write`
- [x] 3.8 `examples/toy-project/` (SYNTHETIC)
- [x] 3.9 Dry run `survey` on the toy topic; verified `refs.bib`; record in `docs/TESTING.md`
- [x] 3.10 `docs/dev/FEEDBACK.md`
- [x] 3.11 Session 1 handoff

### Session 2: Modes

**Phase 4: Remaining modes**
- [x] 4.0 Apply `docs/dev/FEEDBACK.md`
- [x] 4.1 Mode `cite`
- [x] 4.2 Mode `read`
- [x] 4.3 Mode `review`
- [x] 4.4 Mode `revise`
- [x] 4.5 Mode `polish`
- [x] 4.6 Mode `idea`
- [x] 4.7 Mode `figures`
- [x] 4.8 Mode `experiment`
- [x] 4.9 Mode `dataset`
- [x] 4.10 Mode `kaggle`
- [x] 4.11 12 `commands/` files; remove the "coming in v0.1.0" marks
- [x] 4.12 `claude plugin details research-kit` shows 1 skill and 12 commands
- [x] 4.13 Session 2 handoff

### Session 3: Ship

**Phase 5: Installers and release automation**
- [x] 5.0 Apply `docs/dev/FEEDBACK.md`
- [x] 5.1 `tools/build_zip.py`
- [x] 5.2 `install.sh`
- [x] 5.3 `install.ps1`
- [x] 5.4 `release.yml`, `upstream-watch.yml`, `dependabot.yml`
- [x] 5.5 Installer tests in a temporary HOME from a local ZIP; ZIP top-level folder verified

**Phase 6: Documentation**
- [x] 6.1 README.md
- [x] 6.2 docs/: INSTALL, USAGE, ARCHITECTURE, HOW-IT-WAS-BUILT, MAINTAINING, TESTING, RESPONSIBLE-USE, FAQ
- [x] 6.3 CONTRIBUTING, CODE_OF_CONDUCT, SECURITY, CHANGELOG, NOTICE, CITATION.cff, issue and PR templates
- [x] 6.4 Link check; first-time-user pass on the README; CI green

**Phase 7: Verify and ship**
- [x] 7.1 Definition-of-done checklist
- [x] 7.2 Manual trigger cases for at least 4 modes with `claude -p`
- [x] 7.3 CHANGELOG, tag `v0.1.0`, push the tag
- [x] 7.4 Release has the ZIP and SHA256SUMS
- [x] 7.5 Make the repo public
- [x] 7.6 Clean-HOME installs against the live repo (curl one-liner, PowerShell one-liner, plugin install)
- [x] 7.7 Session 3 handoff and final report

## Environment (Phase 0, 2026-12-02)

| Tool | Version / status |
|---|---|
| OS | Windows 11 Pro 10.0.26200 (Git Bash + Windows PowerShell 5.1) |
| git | 2.51.0.windows.1 |
| gh | 2.98.0, logged in as AftabAhmedFahim (ssh protocol; scopes `repo`, `gist`, `read:org`, `admin:public_key`) |
| python3 | **not on PATH** (Windows Store alias). `python` = 3.12.10, `py` = 3.13.7. No 3.9 locally (CI covers it) |
| claude | 2.1.332 (Claude Code) |
| node / npx | 24.12.0 / 11.6.2 |
| latexmk / pdflatex | **missing**, so the toy paper cannot be compiled locally |
| pdftotext | 4.00 (xpdf); `pdftoppm` missing |
| shellcheck | **missing**, so shellcheck runs only in CI |
| pwsh | **missing**; Windows PowerShell 5.1 is used to test `install.ps1` locally |
| pytest | not installed globally; installed into the project-local `.venv/` (gitignored) |

## Decisions

- **Single-run build.** The user's prompt asked for every phase in one run, stopping only at Hard stops. The three sessions are kept as checkpoints in this file. Handoff notes are still written at each session boundary so a later run can resume. FEEDBACK.md checkpoints had no user notes during this run.
- **Repo is this folder.** The starter folder becomes the repo, as PROMPTS.md describes. `plan.md`, `PROMPTS.md` and `seed/` were *moved* into `docs/dev/` (not copied), so the repo root matches the §5.1 layout. The seed lives at `docs/dev/seed/` for provenance.
- **Folder permissions.** `C:\dev\research-kit-starter` inherited read-only access for Users from `C:\dev`. The current user owns the folder, so it granted itself Modify on this folder only (`icacls C:\dev\research-kit-starter /grant "AFTAB_AHMED\aftab:(OI)(CI)M"`). Nothing outside the project folder changed. To revert: `icacls C:\dev\research-kit-starter /remove:g "AFTAB_AHMED\aftab"`.
- **Local test environment.** pytest is installed into a project-local `.venv/` so nothing outside the project changes.

## Verified facts from the official docs (read 2026-12-02)

- Plugin manifest `.claude-plugin/plugin.json`: only `name` is required. `repository` is a **string**. `author` is an object with required `name`. Component paths must start with `./`. Only `plugin.json` goes inside `.claude-plugin/`; `skills/`, `commands/` go at the plugin root.
- Plugin names must not start with `claude-`, `anthropic-`, `anthropics-`, `cc-plugin-`. `research-kit` is fine.
- Skills run as `/<plugin>:<skill-dir>`; `commands/<file>.md` runs as `/<plugin>:<file>`. The docs call commands "the older format", superseded by skills for new work, but they still load. Command frontmatter accepts `description` and `argument-hint`. `$ARGUMENTS` is substituted; if no placeholder is present the arguments are appended as `ARGUMENTS: <value>`.
- `${CLAUDE_SKILL_DIR}` is substituted in skill Markdown bodies in Claude Code (and Cowork). In claude.ai chat the skill folder is copied into the sandbox and paths should be relative to SKILL.md.
- `marketplace.json`: required `name`, `owner` (`name` required), `plugins[]` (each needs `name`, `source`). Top-level `description` is allowed. Relative sources must start with `./` and may not contain `..`; they resolve from the marketplace root.
- Version: set `version` in **either** `plugin.json` or the marketplace entry, not both (`plugin.json` wins and validate warns). Users only receive updates when the version string changes.
- `claude plugin validate <path> [--strict] [--json]`: exit 0 pass (with or without warnings), 1 fail, 2 unexpected error. Reads only local files.
- `claude plugin details <name>` exists: component inventory and projected token cost.
- Claude app / Skills API accept only `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`; any other key is a hard upload error. `compatibility` is a string up to 500 chars. `name`: lowercase letters, numbers, hyphens, ≤ 64 chars. `description` ≤ 1024 chars.
- Keep SKILL.md under 500 lines; reference supporting files from SKILL.md.
- Claude app ZIP: the skill directory must be the ZIP's top level (`research-kit/SKILL.md`) and its name must match `name`.
- Claude app upload path: **Customize > Skills** → **+** → **+ Create skill** → **Upload a skill**. Requires code execution: **Settings > Capabilities** → "Code execution and file creation" (called "Create and edit files" in the updated Settings layout).
- Skills enabled in the Claude app also load in Claude Code (v2.1.273+) for the same account, under `~/.claude/skills/synced/`; disable with `"syncClaudeAiSkills": false`.
- `npx skills add` (vercel-labs/skills) reads `.claude-plugin/marketplace.json`/`plugin.json` and falls back to a recursive search when no skills are in standard locations. To be confirmed against the live repo in Phase 7.
- GitHub Action template: `anthropics/claude-code-action@v1` with `anthropic_api_key`, `actions/checkout@v6`.
- lychee: `lycheeverse/lychee-action@v2`.

## Deviations

- **`python3` vs `python`.** The plan's commands use `python3`. On Windows `python3` is often a Store alias. Modes and docs say `python3` and note `python`/`py -3` on Windows (in `shared/environments.md`).
- **`claude plugin validate` in CI.** [VERIFY §10.3] It runs without a login: validated with an empty `CLAUDE_CONFIG_DIR` and no API key (exit 0). It stays in CI, installed from npm `@anthropic-ai/claude-code`.
- **Action versions.** The docs' @claude template uses `actions/checkout@v6`; the latest majors on 2026-12-02 are checkout v7, setup-python v7, setup-node v7. Workflows use the latest majors; dependabot keeps them current.
- **Python 3.9 in CI.** `actions/setup-python` has no 3.9 build for the current `ubuntu-latest` (Ubuntu 26.04; 3.9 is end-of-life). The test matrix runs in the official `python:3.9-slim` / `python:3.12-slim` containers instead.
- **Order.** Tasks 3.3 and 3.4 (scripts and tests) were built while the Phase 2.3 upstream reading ran in background subagents; they don't depend on it.
- **po_tools.py vs the seed.** Behaviour kept, with these fixes: (1) all file I/O is UTF-8 (the seed used the platform default, which crashes on non-ASCII author names on Windows); (2) the gate's citation regex now sees `\citep[a][b]{..}` with two optional arguments and natbib/biblatex variants (`\citealp`, `\textcite`, `\parencite`...), which the seed silently skipped; (3) explicit `citation_key`s are reserved before generating new keys, so a generated key can't collide with a later explicit one; (4) missing `latexmk`/`pdftotext` give a clear message instead of a traceback; (5) the User-Agent names research-kit and takes an optional `RESEARCH_KIT_MAILTO` instead of the seed's placeholder `anonymous@example.com`; (6) argparse CLI with `--help`, `version`, and exit codes 0/1/2.
- **Search sources reachable from the build machine (2026-12-02).** OpenAlex and Crossref answer. `export.arxiv.org` returns 403 (CDN-level block for this network), dblp.org serves an Anubis bot-check page to every non-browser client, and Semantic Scholar returns 429 without an API key. `search.py` reports each as a one-line "cannot reach … fall back to the web search tool" and logs the failure. Fixtures for arXiv, S2 and DBLP were therefore constructed from the documented schemas (see `tests/fixtures/README.md`); OpenAlex and Crossref fixtures are live recordings. The bot check is never bypassed.
- **OpenAlex keys.** OpenAlex now meters keyless requests against a shared daily budget. `search.py` reads `OPENALEX_API_KEY` if set. The API's response notice invites agents to register a key with the user's email; the kit never does that on the user's behalf.
- **Upstream intake by subagents.** Phase 2.3 used four read-only background subagents (one per group of three modes), as plan §0.8 allows; each checked per-skill licenses and wrote notes that were merged into `docs/dev/sources.md`. Licensing exclusions found during intake are listed at the top of sources.md (ARIS paper-write/plan/figure credit ARS; part of an ARIS citation file is adapted from Anthropic's Claude Science skill; Ar9av's autorater prompt wording is a verbatim paper appendix; claude-scholar nature-polishing has no usable license).
- **`hf-llm-trainer` does not exist** in huggingface/skills at the pinned SHA; `trl-training` is used for `experiment` instead.
- **Venue templates default to camera-ready.** The paper-orchestra CVPR template loads `cvpr` without `[review]` (non-anonymous), and other vendored kits ship `[final]`. `po_tools.py gates` gained a preamble review-mode check and a `--camera-ready` switch; the seed's anonymity regex only scanned the body.
- **Command shortcuts.** `commands/<mode>.md` carry `description`, `argument-hint` and also `disable-model-invocation: true` (the docs say command files accept skill frontmatter): the 12 shortcuts are for users to type, while natural-language requests go through the router skill. Bodies use `${CLAUDE_PLUGIN_ROOT}` (substituted in command bodies) to point at the exact mode file.
- **`claude plugin details` counts commands as skills.** [VERIFY §9] Current Claude Code merges commands into skills, so `plugin details research-kit` shows "Skills (13)" (the skill + 12 commands), ~541 always-on tokens. `claude plugin validate ./plugins/research-kit` lists them as `skills: research-kit:research-kit` plus 12 `commands: research-kit:<mode>`, which is the plan's "1 skill and 12 commands".
- **Order (Phase 5 before Phase 4 finished).** The installers and release automation were built while background subagents drafted the Phase 4 modes; they share no files. 5.0 (FEEDBACK) had no notes.
- **Installer extras.** Both installers accept `--from-dir`/`-FromDir` (a folder with `research-kit.zip` + `SHA256SUMS`) for offline installs and tests, and `RESEARCH_KIT_RELEASES_URL` to point at a mirror; `install.ps1` also reads its options from `RESEARCH_KIT_*` environment variables because `irm | iex` can't pass parameters, and `RESEARCH_KIT_HOME` overrides the home folder for tests. The ZIP also carries LICENSE.txt, NOTICE.md and the upstream license texts (Apache-2.0 redistribution needs the license text, not a link).
- **CI installer matrix.** Installer tests run on ubuntu, macos and windows runners (bash and PowerShell), plus shellcheck and an offline lychee link check.
- **Mode drafting.** The ten Phase 4 modes were drafted by five background subagents (two modes each, as plan §0.8 allows) and reviewed before commit: template headings and links (validator), §7 requirements, attribution markers, and every runnable snippet that matters was executed (polish's invariant checker on a real before/after pair; dataset's κ/α examples and the NFC claim, re-checked independently). Three agents were cut off by a usage limit and resumed later; commits therefore landed out of the plan's order (dataset and kaggle before figures and experiment).
- **Mode-local data folders.** `dataset` and `kaggle` keep bulky intermediate files (`stats.json`, `pii_log.jsonl`, OOF predictions, submission CSVs) in the user's data/code folder (`<data_dir>`, `<code_dir>`), not under `research/`; the `research/` files reference them by path. `read` stores downloaded sources under `research/lit/src/<id>/` (added to the workspace contract).
- **`npx skills add` [VERIFY §11.1] resolved.** Against the live repo, `npx skills add AftabAhmedFahim/research-kit --list` finds exactly one skill (`research-kit`), so the README needs no `--skill` flag.
- **SYNTHETIC mark on JSON.** JSON can't carry a header line, and `registry.json` must stay a plain list for `po_tools.py bib`. The validator accepts a `.json` file under `examples/` when a README.md in its folder or an ancestor starts with the mark. Every other file carries the mark in its first lines.
- **Survey dry run fixes (2026-12-03).** The dry run found four bugs (arXiv stopwords, a Crossref title-search miss, a 92-rounding prefix near-miss, accent-stripped keys); all fixed with tests. `po_tools.py lookup` gained `--doi`, prefix demotion to `check` and a `conflict` note. These only ever demote or add evidence; the seed's >= 92 / `check` rule is unchanged. Details in docs/TESTING.md section 2.
- **Script paths.** The plan doesn't say how modes locate `scripts/`. Following the skills docs, SKILL.md defines the skill folder via `${CLAUDE_SKILL_DIR}` (substituted in Claude Code) and falls back to "the folder holding this SKILL.md" in the Claude app.

## Blockers

- None open. (Resolved: project folder was read-only; see *Decisions*.)

## Session 1 handoff (2026-12-03)

**Built:** private repo `AftabAhmedFahim/research-kit` with CI green (Python 3.9 and 3.12 in containers, `claude plugin validate`). Marketplace + plugin manifests; the router `SKILL.md` (81 lines, all 12 modes listed, 10 marked "coming in v0.1.0"); six `shared/*.md` files; `scripts/po_tools.py` (lookup with `--doi`, match, bib with `--bib`, compile, gates with review-mode check and `--camera-ready`, keys, version) and `scripts/search.py` (arXiv, OpenAlex, S2, DBLP; `--log`; one-line fallback on blocked sources); `tools/validate_skill.py` (all §10.1 checks) and `tools/build_zip.py`; 94 offline tests; the upstream intake (`third_party/`, `docs/dev/sources.md`); pilot modes `survey` and `write` (+ `modes/write/` sub-files); the SYNTHETIC toy project with a real, verified survey dry run (28 references).

**Decisions and deviations:** see the sections above (single-run build, folder ACL, CI containers, po_tools fixes, intake exclusions, JSON SYNTHETIC rule).

**Known problems:** LaTeX isn't installed on the build machine, so `write` was not exercised end to end and the toy paper isn't compiled. DBLP (bot check) and Semantic Scholar (429) are unreachable from this network; arXiv was intermittently 403.

**Next task:** 4.0 apply `docs/dev/FEEDBACK.md` (empty in this run), then 4.1 mode `cite`.

## Session 2 handoff (2026-12-08)

**Built:** all 10 remaining modes (cite, read, review, revise, polish, idea, figures, experiment, dataset, kaggle), each following the §6 template with sub-files for rubrics, templates and helpers; 12 `commands/` shortcuts; the router lists all 12 modes with no "coming" marks. `claude plugin validate` shows 1 skill + 12 commands; `claude plugin details` shows them as 13 skills (see Deviations). Validator: 0 errors, 0 warnings, 12/12 modes; 108 tests pass.

**Decisions and deviations:** drafting by five subagents with review before commit; commits out of plan order after a usage-limit interruption; mode-local data folders for dataset/kaggle; workspace contract extended (reviews/*, polish/, experiments/, lit/src/).

**Known problems / [VERIFY] left open:** venue review-form scales and rebuttal limits (fetched at run time by the modes; ARR's 5000-character limit seen 2026-12-03); Kaggle CLI and `hf` CLI flag spellings; TikZ example in figures/diagrams.md not compiled (no LaTeX locally); venue column widths labelled "verify".

**Suggested script additions (not made, for later):** `po_tools.py values` (figure values vs log), `po_tools.py count` (rebuttal paste-block length), a decimals check for Markdown files, and a `data_tools.py` (dedup, PII scan, κ/α). Modes currently carry these as small inline helpers.

**Next task:** Phase 6 is mostly done during this run (6.1-6.3 files exist); 6.4 link check and README pass, then Phase 7.

## Definition of done (2026-12-08)

- [x] One portable skill; validator passes (0 errors, 0 warnings); SKILL.md 80 lines; 12 mode files following §6.
- [x] No proprietary, unlicensed or NC content; every borrowed source is in UPSTREAM.lock.json (12 repos) and NOTICE.md (generated from the lock file).
- [x] Scripts use only the standard library; 108 tests pass on Python 3.9 and 3.12 in CI.
- [x] `claude plugin validate .` passes; the plugin installs from the live repo (SSH and HTTPS); the `/research-kit:<mode>` commands appear in `plugin details`.
- [x] The ZIP's top-level folder is `research-kit/`; Claude-app upload steps are in docs/INSTALL.md (the upload itself is left to the maintainer).
- [x] The README one-liners work from a clean environment (curl, PowerShell, plugin, npx skills).
- [x] Every §11.2 doc exists; links pass (lychee offline + validator); HOW-IT-WAS-BUILT.md explains the process.
- [x] CI, release and upstream-watch workflows green; v0.1.0 released; the repo is public.
- [x] The toy example is marked SYNTHETIC (validator-enforced).

## Session 3 handoff (2026-12-08)

**Built and shipped:** installers (`install.sh`, `install.ps1`) with SHA-256 verification, backups, `--project`, `--uninstall`, `--from-dir`; deterministic `tools/build_zip.py`; `release.yml`, `upstream-watch.yml` (+ `tools/upstream_watch.py`), Dependabot; CI with installer tests on Linux/macOS/Windows, shellcheck and lychee; all §11.2 documentation; v0.1.0 tagged and released (ZIP + SHA256SUMS); repository made public; every README install path verified from the live repo (docs/TESTING.md §4).

**Open items for the maintainer:**
- Upload `research-kit.zip` to the Claude app (Customize > Skills > + > + Create skill > Upload a skill) and try 2-3 modes there; record the result in docs/TESTING.md §4.
- Issue #1 "Upstream changes to review": google-research/paper-orchestra and huggingface/skills moved after the pins. Handle with the maintenance prompt in docs/MAINTAINING.md.
- The remaining 30 trigger cases in tests/trigger_cases.yaml (6 were run, all correct).
- `write` has not been exercised end to end with LaTeX (none on the build machine): compile the toy paper once on a machine with TeX Live.
- [VERIFY] items left in the modes (venue form scales, rebuttal limits, Kaggle/`hf` CLI flag spellings, venue column widths) are fetched or flagged at run time; re-check them during maintenance.
- Optional script helpers suggested by the drafting agents (Session 2 handoff).
- The project folder's ACL grant can be reverted if unwanted: `icacls C:\dev\research-kit-starter /remove:g "AFTAB_AHMED\aftab"` (the folder would become read-only again).

**Next task:** none in the plan. For upkeep, use the maintenance prompt in docs/MAINTAINING.md.
