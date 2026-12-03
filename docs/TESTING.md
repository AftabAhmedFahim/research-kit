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

`tests/trigger_cases.yaml` lists example prompts per mode with the expected mode. They are run by hand (not in CI) with `claude -p`; results are recorded in section 4 once run.

## 4. Release verification log

Filled in at each release (installers, plugin install from the live repo, trigger cases).
