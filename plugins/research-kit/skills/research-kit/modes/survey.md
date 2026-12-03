# survey: a verified literature survey and related-work draft

Turn a topic into a screened, verified set of papers, a taxonomy with gaps, a written survey and a related-work draft, with every paper checked against a bibliographic source and every count reported.

## Use when

- "Find the related work on low-resource Bengali sentiment analysis."
- "Survey parameter-efficient fine-tuning methods published 2021-2025."
- "What has been done on X? I need a literature review for my thesis chapter."
- "Build a bibliography for my paper on Y, only real papers."
- "Draft the Related Work section from what's out there."
- `idea` needs a quick survey pass because `research/lit/` is empty.

## Inputs

Read first, if present:
- [../shared/grounding.md](../shared/grounding.md) (always) and [../shared/citations.md](../shared/citations.md).
- `research/brief.md`: question, scope, venue, research cutoff.
- `research/idea.md`: the user's method, to aim the survey at what it must be compared with.
- `research/lit/`: an earlier survey. Extend it; never start over silently.

Ask once, only for what's missing:
1. **Topic and angle**: the question the survey must answer (e.g. "which methods work with < 5k labels?").
2. **Window**: publication years to cover (default: the last 5 years, plus a separate seminal pass).
3. **Research cutoff** (`YYYY-MM`): papers from this month on are concurrent work (default: the current month).
4. **Size**: quick (15-30 papers, for `idea` or one paragraph), standard (40-80) or full survey (80-200).

If the topic is as broad as "machine learning" or "NLP", ask the user to narrow it before searching: a survey of thousands of papers can only be shallow.

## Steps

1. **Query plan** → `research/lit/query_plan.md`. Write, before any search:
   - the question, the window, the cutoff and the size;
   - inclusion criteria (task, data type, method family, language) and exclusion criteria (e.g. no non-peer-reviewed blog posts, no papers without an evaluation);
   - 3-5 query variants for a quick survey, 5-8 for a full one: synonyms, sub-problems, method names, application angles. Split the paper budget evenly across them;
   - a seminal pass: 1-2 queries with a 5-10 year wider window for the foundational papers;
   - the sources to use: OpenAlex and arXiv always; DBLP for CS venues; Semantic Scholar if reachable.
   Show the plan to the user in a few lines and carry on unless they object.

2. **Search** with `SKILL_DIR/scripts/search.py`, one query and one source per call, sequentially (a source that is blocked or rate-limited on the first query is skipped for the rest of the run and named in the report):
   ```
   python3 SKILL_DIR/scripts/search.py openalex "<query>" --max 25 --from <Y1> --to <Y2> --json --log research/lit/search_log.jsonl
   python3 SKILL_DIR/scripts/search.py arxiv    "<query>" --max 25 --from <Y1> --to <Y2> --json --log research/lit/search_log.jsonl
   python3 SKILL_DIR/scripts/search.py dblp     "<query>" --max 25 --from <Y1> --to <Y2> --json --log research/lit/search_log.jsonl
   python3 SKILL_DIR/scripts/search.py s2       "<query>" --max 25 --from <Y1> --to <Y2> --json --log research/lit/search_log.jsonl
   ```
   - Wait about 3 seconds between arXiv calls (arXiv's rule).
   - Exit code 2 with `search.py: cannot reach <source>` means the source is blocked or rate-limited. Record it as `failed:<reason>`, never as "no results", and continue with the other sources. If **every** source fails, use the web search tool, and log each web search by hand in `search_log.jsonl` with `"source": "web"` and the URLs found. If nothing works at all, stop and say so; don't write a survey from memory.
   - Exit code 1 means no results: try at most 3 broader variants, then move on.
   - Keep each source's outcome per query (`ok`, `empty`, `failed:<reason>`) for the report.

3. **Merge and dedupe** into `research/lit/candidates.json`. Dedupe key order:
   1. versionless arXiv id,
   2. lowercased DOI,
   3. normalized title: `python3 SKILL_DIR/scripts/po_tools.py match "<a>" "<b>"` ≥ 92 means the same paper.
   Merge duplicates into one record: venue, year and DOI from the published record (OpenAlex, DBLP, S2); the arXiv id as a secondary field; `sources[]` lists every source that returned it. Never invent an id or DOI: unknown stays `null`.

4. **Screen** every candidate against the criteria from step 1, using its title and abstract only. Record `decision` (`keep` or `drop`) and a one-line `reason` for **every** candidate, drops included ("drop: speech, not text", "drop: no evaluation"). Drop anything dated on or after the cutoff from the comparison set; it may be listed as concurrent work.

5. **Verify** every kept paper, sequentially (about 3 s apart):
   ```
   python3 SKILL_DIR/scripts/po_tools.py lookup "<exact title>" --year <Y> --cutoff <YYYY-MM> [--doi <DOI>]
   ```
   Pass `--doi` whenever the candidate has one: Crossref's title search can rank a near-miss title above the real paper, and the DOI record settles it. Apply [../shared/citations.md](../shared/citations.md):
   - `verified` (≥ 92) → accept.
   - `check` → accept only after confirming the found title, first author and year are the candidate's. A `check` hit is often a *different* paper with a similar title (e.g. "Neural Architecture Search for Parameter-Efficient Fine-tuning..." for "Parameter-efficient fine-tuning of large-scale..."): then retry with `--doi`, or drop with a reason.
   - no hit, or exit code 2 → confirm through another source (OpenAlex/S2 record, publisher or arXiv page) and record `verified_by`; if nothing confirms it, keep it in `candidates.json` with `status: "check"` and a reason, out of the survey and out of `refs.bib`. Never delete it silently.
   - If more than 20% of the kept papers end up unconfirmed, the queries are pulling noise: say so, narrow the queries, and re-run before going on.
   Prefer the published version over the arXiv preprint when both exist (see citations.md).

6. **Registry and bibliography.** Append each accepted paper to `research/lit/registry.json` with `{title, year, authors, venue, journal?, doi?, arxiv_id?, abstract, found_in_section: "survey", reason, label, seminal, verified_by, sources}`, where `label` is `peer-reviewed`, `preprint` or `workshop` (never present a preprint as peer-reviewed). Then:
   ```
   python3 SKILL_DIR/scripts/po_tools.py bib research/lit/registry.json research --bib refs.bib
   ```
   This writes `research/refs.bib` and `research/citation_map.json`. Existing keys are kept.

7. **Per-paper notes**, inside `survey.md` or as `research/lit/notes/<id>.md` for key papers: problem, method, key result, relevance, each **only from retrieved text** (the abstract, or the paper if fetched). A paper with no abstract or text gets `no_evidence: cited as the source of <artifact> only`, never a method or result guessed from its title. For papers that need a deep read, hand off to `read`.

8. **Taxonomy and gaps** → `research/lit/taxonomy.md`.
   <!-- adapted from JeanDiable/academic-research-plugin@035709c:skills/survey-writing/SKILL.md (MIT) -->
   - State the organizing criterion (e.g. "by what is adapted: data, parameters, or architecture").
   - 2-4 levels; 3-6 top-level categories with 2-4 children each; every leaf holds at least 2 papers (merge single-paper leaves into the closest sibling).
   - Draw it as an ASCII tree with a paper count at each node. If a recent survey already proposes a taxonomy, start from it and cite it.
   - List at least 3 gaps. Type each one (missing combination of techniques, unexplored domain or language, open question, contradiction between papers, method not yet transferred), make it specific and actionable, and cite the papers that bound it. A gap means "we did not find work on X in these searches", never "no one has done X".

9. **Write `research/lit/survey.md`**:
   - Header: date, question, window, cutoff, queries used, sources and their outcomes (`ok` / `empty` / `failed:<reason>`), and the counts line (see Quality gates).
   - Sections: Introduction and scope → Background (seminal work) → one section per taxonomy category → Comparison → Gaps and open problems → Paper list.
   - Comparison tables only across papers that share a benchmark and metric; otherwise one table per benchmark. Copy numbers only from the papers' abstracts or text you retrieved, with the paper key next to each.
   - Separate foundational from recent work, and say where evidence is thin (one benchmark, simulation only, English only).
   - Cite with `[@Key]` using keys from `refs.bib` only.

10. **Related-work draft** → `research/lit/related_work.md`: LaTeX-ready paragraphs (one per top-level taxonomy node) with `\citep{...}` / `\citet{...}`, comparative and dense ("Several methods adapt X~\citep{A,B,C}..."), each ending with how the user's work (from `idea.md`, if present) differs. No claim of superiority over papers that aren't baselines in the log.

11. **Check and report.** Run:
    ```
    python3 SKILL_DIR/scripts/po_tools.py keys research/lit/survey.md research/lit/related_work.md --bib research/refs.bib
    ```
    Fix every missing key (exit code 1). Then give the user the counts, the gaps, the unreachable sources, the list of `check` papers, and the reminder line from grounding.md §7.

## Outputs

- `research/lit/query_plan.md`
- `research/lit/search_log.jsonl` (appended)
- `research/lit/candidates.json` (every candidate, with decision, reason and status)
- `research/lit/registry.json` (verified papers only)
- `research/refs.bib`, `research/citation_map.json`
- `research/lit/taxonomy.md`, `research/lit/survey.md`, `research/lit/related_work.md`
- `research/lit/notes/<id>.md` for papers given notes (optional)

Nothing outside `research/` is written. Existing files are extended, not replaced; if a rewrite is needed, say so first.

## Quality gates

Before handing back, check each and fix what fails:

- [ ] **Only verified papers** are in `survey.md`, `related_work.md` and `refs.bib`: every one has `verified` status or a recorded `verified_by` confirmation. `po_tools.py keys` exits 0.
- [ ] **Cutoff respected**: no paper dated on or after the cutoff is used as a baseline or compared in a table; concurrent work is labelled as such.
- [ ] **Counts reported** in the survey header and in the reply: `found <raw hits> → unique <after dedupe> → kept <after screening> → verified <in refs.bib>; dropped <n> (screening <a>, unverified <b>, after cutoff <c>)`. The numbers add up.
- [ ] **Every drop has a reason** in `candidates.json`; every source failure is named.
- [ ] **No invented content**: notes and tables come from retrieved text; papers without text are marked `no_evidence`.
- [ ] **Coverage**: every kept, verified paper appears in the survey or the paper list; anything left out is listed as `UNPROCESSED`, not quietly dropped.
- [ ] **Labels**: preprints are labelled as preprints.
- [ ] **Grounding** §4 (scoped claims, "we did not find" wording for gaps) and §7 (one reminder line).

## Hand-offs

- `read`: deep-read the 3-5 papers closest to the user's work, into `research/lit/notes/<id>.md`.
- `idea`: turn the gaps in `taxonomy.md` into candidate ideas.
- `write`: uses `refs.bib`, `citation_map.json` and `related_work.md` for the paper's Introduction and Related Work.
- `cite`: audits `refs.bib` and the claims that cite it.
- Interop ([../shared/interop.md](../shared/interop.md)): offer Claude Science `sci-core-lit-review` for a deeper review on the same query plan, or `deep-research` for broad web context, if installed.

## Environment notes

- **Claude Code / other agents:** full network. Set `S2_API_KEY` (Semantic Scholar) or `OPENALEX_API_KEY` if the user has them; `RESEARCH_KIT_MAILTO` joins Crossref's polite pool. On some networks arXiv's API returns 403 and DBLP serves a bot check: `search.py` says so in one line; carry on with the other sources and never try to bypass a bot check.
- **Claude app:** the sandbox may block scholarly APIs. When `search.py` or `po_tools.py lookup` can't reach a source, use the web search tool, log each search with `"source": "web"`, and confirm each paper on its publisher, ACL Anthology, OpenReview or arXiv page before accepting it. Offer the `research/` files as downloads at the end.
- Large surveys take many sequential calls (about 3 s apart for arXiv). For a full survey, tell the user it will take a while and report progress per query.

## Sources

Rules adapted (restated in our own words unless marked) from:
- `JeanDiable/academic-research-plugin@035709c:skills/literature-survey/SKILL.md` (MIT): query decomposition into variants, separate seminal pass, typed gap list, header with search metadata.
- `JeanDiable/academic-research-plugin@035709c:skills/survey-writing/SKILL.md` (MIT): scope gate, taxonomy rubric (marked above), comparison tables only over shared benchmarks, survey section order.
- `wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/research-lit/SKILL.md` (MIT): per-source outcome recording, dedupe key order and merge rule, retention rule for unverified papers, evidence-only notes, coverage receipt.
- `wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/shared-references/citation-discipline.md` lines 1-559 (MIT): the 20% unverified warning and "never count a rate-limited lookup as fabricated".
- `wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/comm-lit-review/SKILL.md` (MIT): peer-reviewed / preprint / workshop labels; foundational vs recent; saying where evidence is thin.
- `google-deepmind/science-skills@370f8f3:skills/literature_search_arxiv/`, `skills/literature_search_openalex/` (Apache-2.0): arXiv 3-second rule and query syntax, OpenAlex filters and budget, terms-of-use reminder. Used for `scripts/search.py`; no text copied.
- Written fresh: the counts pipeline and its gate, per-candidate screening reasons, the cutoff gate, the workspace schemas, `po_tools.py keys`, and the related-work draft format.

Full notes: `docs/dev/sources.md` in the repository.
