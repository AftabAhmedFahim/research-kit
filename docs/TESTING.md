# Testing

How research-kit is tested, and the recorded results of the manual runs.

## 1. Automated checks (run on every push in CI)

| Check | Command | What it covers |
|---|---|---|
| Skill validator | `python tools/validate_skill.py` | Frontmatter keys and limits, router table vs mode files, the mode template headings, relative links, script paths, command files, upstream lock entries, no committed `.sty/.cls/.bst`, SYNTHETIC marks in `examples/` |
| Unit tests | `python -m pytest -q` | `po_tools.py` (title ratio, cutoff, statuses, DOI lookup, keys, bib output, gates incl. review mode and page limits), `search.py` (four parsers, request building, retries, blocked sources, CLI), `build_zip.py`, the validator itself |
| Plugin manifests | `claude plugin validate .` and `claude plugin validate ./plugins/research-kit` | Marketplace and plugin manifests; runs without a login |

No test touches the network: parsers run against fixtures in `tests/fixtures/` (see its README for which were recorded live).

Run locally:

```bash
python -m venv .venv && .venv/bin/pip install pytest      # Windows: .venv\Scripts\pip
.venv/bin/python tools/validate_skill.py
.venv/bin/python -m pytest -q
claude plugin validate .
```

## 2. Pilot dry run: `survey` on the toy project (2026-12-03)

**Setup.** Claude Code (Opus) on Windows 11, following `plugins/research-kit/skills/research-kit/modes/survey.md` step by step on the synthetic toy project's topic (`examples/toy-project/research/brief.md`), at "quick" size. Scripts run from the repo; mechanical merging and screening bookkeeping were done with short throwaway scripts, as an agent would.

**Result.** All outputs are in `examples/toy-project/research/lit/` and `examples/toy-project/research/refs.bib`.

| Stage | Count |
|---|---|
| Queries | 6 (4 main, 2 seminal) |
| Raw hits | 125 (OpenAlex 72, arXiv 53) |
| Unique after dedupe | 101 |
| Kept after screening | 28 (73 dropped, each with a reason: 41 off-topic or out of scope, 25 budget, 7 no abstract) |
| Verified and in `refs.bib` | 28 of 28 (15 confirmed by DOI record, 19 by Crossref title, 20 by arXiv; 20 by more than one source) |
| `po_tools.py keys` on survey.md, related_work.md, taxonomy.md | 28 keys cited, 0 missing, 0 unused |
| Validator / tests | pass |

**Sources.** OpenAlex: ok. arXiv: ok on 2026-12-03 (it returned 403 on 2026-12-02 from the same network). DBLP: bot-check page on every call, skipped after the first query. Semantic Scholar: 429 without a key, skipped after the first query.

**Bugs the dry run found, all fixed and covered by tests:**

1. `search.py`: arXiv ANDs every query term and a stopword term (`all:of`, `all:at`) matches nothing, so "low-rank adaptation **of** large language models" returned 0 results. Stopwords are now dropped from arXiv queries.
2. `po_tools.py lookup`: Crossref's title search never surfaced "Parameter-efficient fine-tuning of large-scale pre-trained language models" (Nature Machine Intelligence) and offered a different paper at 78 ("Neural Architecture Search for Parameter-Efficient Fine-tuning..."). Added `lookup --doi`, which checks the DOI's own Crossref record against the title. The survey mode now passes `--doi` whenever a candidate has one.
3. `po_tools.py lookup`: for XLM-R ("Unsupervised Cross-lingual Representation Learning **at Scale**"), Crossref returned a 2019 ACL tutorial titled "Unsupervised Cross-Lingual Representation Learning", and the title ratio rounded to exactly 92, so it was marked `verified`. Now a hit whose title is a strict word-prefix (or extension) of the query is `check`, and `lookup` adds a `conflict` note when Crossref and arXiv return different papers. `shared/citations.md` now says to take metadata only from a hit that is the same paper (verified title + matching first author and year).
4. `po_tools.py bib`: the key for "Josip Jukić" was `Juki2023...`; keys now fold accents (`Jukic2023...`).

**Mode wording improved after the run:** skip a blocked source for the rest of the run after the first failure; pass `--doi` when known; a `check` hit is often a different paper with a similar title.

**Known limitations seen:** venue years from OpenAlex can be the arXiv year (LoRA shows ICLR 2021), which the survey lists under "Check before use" for the user; some source abstracts contain encoding damage; the toy paper was not compiled because LaTeX isn't installed on the build machine.

## 3. Manual trigger cases

`tests/trigger_cases.yaml` lists 3 example prompts per mode with the expected mode. They are run by hand (not in CI), because each run uses a Claude account:

```bash
claude -p --plugin-dir ./plugins/research-kit --allowedTools "Read,Glob,Grep,Skill" --   "<prompt>

(Trigger test: do not do the task. Decide which research-kit mode handles this request, then reply with exactly one line: MODE: <mode name>.)" < /dev/null
```

(Put the prompt after `--`: `--allowedTools` takes a list and would swallow it. Redirect stdin when looping, or `claude -p` reads the rest of the loop's input.)

**Run of 2026-12-08** (Claude Code 2.1.332, plugin loaded with `--plugin-dir`, all 12 modes built):

| Expected | Answer | Prompt |
|---|---|---|
| survey | survey | Find the related work on parameter-efficient fine-tuning for multilingual encoders, 2021-2025, only real papers. |
| read | read | Deep-read arXiv 2106.09685 and give me a reproduction checklist. |
| review | review | What would reviewers attack in this draft? Give me a prioritized fix list. |
| cite | cite | Some of my citations might be hallucinated. Verify them. |
| polish | polish | Remove filler and overclaiming from my abstract and show me a diff. |
| experiment | experiment | I ran three seeds of each config; compute mean and std and tell me if the difference is significant. |

6 of 6 correct, across 6 modes. Caveat: each answer took about 5 seconds, so the model most likely routed from the skill's description (which names every mode) rather than by reading the router table; the test confirms routing from a plain request, not that the mode file was then followed. The other 30 cases in the YAML file have not been run yet.

## 4. Release verification log

### v0.1.0 (2026-12-08)

Release: https://github.com/AftabAhmedFahim/research-kit/releases/tag/v0.1.0, assets `research-kit.zip` (68 files, single top-level folder `research-kit/`) and `SHA256SUMS` (`85d3bde2…5fe7fd4`, re-checked after download).

All run against the live, public repository from clean temporary homes on Windows 11 (Git Bash, Windows PowerShell 5.1, Claude Code 2.1.332):

| Check | Result |
|---|---|
| `curl -fsSL .../main/install.sh \| bash` (temporary `HOME`) | pass: downloaded latest release, checksum ok, installed 0.1.0 |
| `irm .../main/install.ps1 \| iex` (temporary `RESEARCH_KIT_HOME`) | pass: same |
| `claude plugin marketplace add AftabAhmedFahim/research-kit` + `claude plugin install research-kit@research-kit` (temporary `CLAUDE_CONFIG_DIR`) | pass over SSH, and over HTTPS with `CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1`; `plugin list` shows 0.1.0 enabled; `plugin details` lists the skill + 12 shortcuts |
| `npx skills add AftabAhmedFahim/research-kit --list` | pass: "Found 1 skill: research-kit" (no `--skill` needed) |
| CI on the release commit | pass: tests (3.9, 3.12), installers (ubuntu, macos, windows), shellcheck, lychee, `claude plugin validate` |
| Release workflow | pass: tag matched plugin.json, tests ran, ZIP and SHA256SUMS attached |
| Upstream watch (manual run) | pass: opened issue #1 "Upstream changes to review" (google-research/paper-orchestra and huggingface/skills moved since the pins) |
| Claude app ZIP upload | **not tested by the build** (needs the maintainer's Claude account in a browser) |

Installer behaviour on Linux and macOS is covered by the CI installer matrix (`tests/test_installers.py`, from a locally built ZIP).
