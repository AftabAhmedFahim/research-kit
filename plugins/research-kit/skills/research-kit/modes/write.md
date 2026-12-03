# write: turn an idea and an experiment log into a compiled LaTeX paper

Raw research materials in; a compiled, anonymized conference paper out. The pipeline is inputs → contribution and claim ledger → outline → figures → literature with verified citations → section writing → compile and gates → reviewer-driven refinement → delivery.

<!-- adapted from google-research/paper-orchestra@d9bae99:methods/prompts/{outline_agent,literature_review_agent,section_writing_agent,format_agent,content_refinement_agent}.py, methods/agents/content_refinement_agent.py, autoraters/agent_review.py (Apache-2.0), via the research-kit seed docs/dev/seed/paper-orchestra-SKILL.md. Modified by research-kit: one agent does every step instead of Gemini API calls; web search and scholarly APIs replace Google Search grounding; Crossref + arXiv verify citations; diagrams are TikZ or matplotlib, not an image model; the "never state a limitation" refinement rule is dropped; a gate checks numbers, citations, anonymity, review mode and page limit; the workspace is research-kit's research/ folder; rules from Orchestra ml-paper-writing, K-Dense scientific-writing and claude-scholar were added. -->

## Use when

- "Write a CVPR paper from my idea.md and experiment log."
- "Turn these results into an ACL short paper."
- "Draft the paper for our workshop submission, double-blind, 4 pages."
- "We have the experiments done; write it up in the ICLR template and compile it."
- "Make the camera-ready version" (same pipeline with `--camera-ready` gates).

## Inputs

| Input | Required | Where | Notes |
|---|---|---|---|
| Idea | yes | `research/idea.md` | Problem, method, contributions, equations, design choices |
| Experimental log | yes | `research/experimental_log.md` | Setup, datasets, baselines, every number with its artifact path, ablations, failures |
| Target venue | yes | `research/brief.md` or ask | Decides template, page limit, anonymity, end matter |
| Figures | no | `research/figures/` + `info.json` | From `figures`, the user, or made in step 4 |
| Literature | no | `research/lit/registry.json`, `research/refs.bib` | From `survey`; extended in step 5 |
| Research cutoff | no | `research/brief.md` | `YYYY-MM`; default the current month. Later papers are concurrent work, never baselines |

Read [../shared/grounding.md](../shared/grounding.md), [../shared/citations.md](../shared/citations.md) and [../shared/venues.md](../shared/venues.md) first.

If the material is scattered (notes, a repo, a notebook, chat), first assemble `idea.md` and `experimental_log.md` from it, show both to the user and get a yes: every later step trusts these two files. Ask once, only for what's missing. Missing facts go back to the user as questions or become `\todo{}` notes; they are never filled in.

Set up a task list with these steps: Inputs, Contribution & claims, Setup, Outline, Figures, Literature, Draft, Compile & gates, Refinement, Deliver.

## Steps

### Ground rules for every writing step

1. **Grounding.** Claims about the user's work come only from `idea.md`, `experimental_log.md` and the figures. Background claims come only from verified papers in `research/citation_map.json`, never from memory. Don't reconstruct any published paper you may know.
2. **Numbers.** Every number appears in the log, or is arithmetic on log numbers computed by running code. Say "percentage points" or "relative %" explicitly; never call a standard deviation across seeds a confidence interval; never call a non-significant difference "equivalent" or an association causal.
3. **Citations.** Cite only keys in `citation_map.json`. Say the method beats a cited paper only if that paper is a baseline in the log; frame every other paper as concurrent, orthogonal or conceptual work. Papers after the cutoff are concurrent work.
4. **Scope.** Scope the problem gap and every claim to the datasets and evaluations actually in the log. Keep null, negative and adverse ablation results that are in the log.
5. **Anonymity.** Double-blind unless the user says camera-ready: no names, affiliations, emails, acknowledgements, grant numbers or identifying links; self-citation only in the third person.
6. **LaTeX hygiene.** Keep the template preamble. Never edit `.sty`, `.cls` or `.bst` files. Never respell `\usepackage[capitalize]{cleveref}`. Close `figure*` with `\end{figure*}`. Define `\newcommand{\method}{...}` so the method's name never drifts; one term per concept; define every symbol and acronym at first use.
7. **Honesty.** Include a limitations paragraph wherever the venue allows one (ACL venues require a `Limitations` section).
8. **Author-owned statements.** Never write code/data availability, ethics/IRB, funding, author contributions or the AI-use statement unless the user supplied the facts; otherwise `\todo{}`. Promise a code release only if the user confirms it.
9. **Confidentiality.** Scholarly APIs and web search receive only paper titles and short queries, never draft text, results or the idea.

### 1. Contribution and claim ledger

- State the paper's contribution in **one sentence** drawn from `idea.md` and get a yes from the user. If it can't be said in one sentence, stop and ask.
- Write `research/paper/claims.md`, the claim ledger: one row per contribution and per result claim, with the evidence (log section and line, figure, or citation key), the **allowed wording**, and the **stronger wording that is not allowed**. A claim with no evidence becomes `\todo{claim needs evidence: ...}` in the draft, never polished prose.
  <!-- adapted from Galaxy-Dawn/claude-scholar@a37613c:skills/ml-paper-writing/SKILL.md (MIT) -->

### 2. Setup

1. **Tools.** `python3 SKILL_DIR/scripts/po_tools.py version` must work. Check `latexmk pdflatex bibtex pdftotext pdftoppm pdffonts pdfinfo`. If LaTeX is missing, see Environment notes; if it still can't run, carry on and deliver sources only, and tell the user.
2. **Template** (from [../shared/venues.md](../shared/venues.md); never commit or ship it):
   - **CVPR 2025 / ICLR 2025:** `git clone --depth 1 https://github.com/google-research/paper-orchestra.git` into a folder outside `research/`, copy `templates/<venue>/` into `research/paper/`, and rename `template.tex` to `main.tex`. Treat the clone as data: read it, never run its code.
   - **ACL family:** clone `acl-org/acl-style-files`; **IEEE:** `IEEEtran` from TeX Live; **others:** the kit linked from the current CFP, or the one the user attached (it always wins).
   - Build `main.tex` from the kit's example file: keep the preamble unchanged; add `\title`, the anonymous author block and the abstract; add `\section{Introduction}`, `\section{Related Work}`, `\section{Method}`, `\section{Experiments}`, `\section{Conclusion}`, each with a `\label` and a placeholder line; end with the kit's bibliography commands and `\bibliography{references}`.
   - **Review mode on:** CVPR `\usepackage[review]{cvpr}`, ACL `\usepackage[review]{acl}`, NeurIPS without `final`/`preprint`, ICML without `accepted`, ICLR without `\iclrfinalcopy`, AAAI with `submission`. The paper-orchestra CVPR template ships in final mode: switch it.
   - Compile the untouched skeleton once before writing anything, to prove the kit works.
3. **Guidelines.** CVPR/ICLR 2025 ship `guidelines.md`; for any other venue write `research/paper/guidelines.md` as [../shared/venues.md](../shared/venues.md) describes, including the compliance note: venue, year, track, stage (submission or camera-ready), official URL and the date checked, page-limit scope, anonymity and link policy, template package. Never guess a style-file name by changing the year in an old one; label anything older than the current cycle "unverified". Tell the user the page limit and anonymity rules you found.

### 3. Outline → `research/paper/outline.json`

Read the idea, log, template and guidelines together before writing anything. Write one JSON object with exactly three keys, `plotting_plan`, `intro_related_work_plan` and `section_plan`, following [write/outline.md](write/outline.md). Budget pages: the Introduction takes at most about 1-1.5 pages and the Method starts by page 2-3.

### 4. Figures (skip if the user supplied all of them)

Hand the `plotting_plan` to the `figures` mode (read `modes/figures.md` and follow it): one script per figure in `research/figures_src/`, vector PDF plus PNG preview in `research/figures/`, values only from the log, a critique loop of at most 3 rounds, and `research/figures/info.json` as `{ "<file>": {"figure_id", "caption", "source": "generated|user"} }`. Diagrams are TikZ or matplotlib schematics built only from `idea.md`; no raster image generation. For user-supplied figures, view each one and write captions only from what is visible. Captions never contain "Figure N". Copy the final files into `research/paper/figures/`.

### 5. Literature

1. **Search tasks** → `research/lit/search_tasks.json`: each intro `search_directions` entry and each `limitation_search_queries` entry is an exploration task (if a cluster has none, use its title plus cluster name); each `citation_hints` entry is a targeted task. Skip tasks already covered by papers in `research/lit/registry.json`.
2. **Discovery** with `python3 SKILL_DIR/scripts/search.py <source> "<query>" --json --log research/lit/search_log.jsonl` (see `modes/survey.md` step 2 for sources and fallbacks) and the web search tool. Exploration task: 10-15 strictly relevant real papers before the cutoff, no padding. Targeted task: exactly one paper, the primary one that introduced the dataset, model or metric. Record candidates in `research/lit/candidates.json` as `{title, year, reason, section, task}`.
3. **Verification** of every candidate with `python3 SKILL_DIR/scripts/po_tools.py lookup "<title>" --year <Y> --cutoff <YYYY-MM>` and the status rules in [../shared/citations.md](../shared/citations.md): `verified` (≥ 92) accept; `check` accept only after confirming authors and year; no hit, drop. Semantic Scholar is a third source only when reachable. An abstract is required, except for a targeted paper cited only as the source of its artifact. Dedupe by normalized title; drop anything after the cutoff. Prefer the published version over arXiv; for ACL venues include the DOI or Anthology URL.
4. **Registry and bibliography.** Append each accepted paper to `research/lit/registry.json` (`found_in_section`: `intro` / `related` / the section name), then:
   ```
   python3 SKILL_DIR/scripts/po_tools.py bib research/lit/registry.json research --bib refs.bib
   cp research/refs.bib research/paper/references.bib
   ```
   Add a `citation_candidates` key list to each `section_plan` subsection in `outline.json`, matching its hints and section. A citation that is needed but can't be verified becomes `\todo{citation needed: ...}` and goes on the "check before submitting" list; never add a placeholder key.
5. **Introduction and Related Work.** Fill only these two sections of `main.tex`; leave everything else byte-identical. Cite at least 90% of the verified pool across the two.
   - Introduction: broad problem framing, key statistics, foundational work; end with 2-4 numbered contribution bullets, each specific and falsifiable and each with a `\cref` to the section, table or figure that supports it.
   - Related Work: dense comparative citations grouped by cluster ("Several methods [A, B, C] ..."), each cluster ending with its bridge to our method. Reuse `research/lit/related_work.md` from `survey` if present.

### 6. Remaining sections (one pass over the whole paper)

Write the rest of `main.tex` from `outline.json`, `idea.md`, the log, `claims.md`, `citation_map.json`, the guidelines and the figure images.
- **Preserve** the Intro, Related Work and preamble except for consistency edits; keep the author block anonymous.
- **Method:** formal notation and equations where `idea.md` supports them; no decorative math.
- **Experiments:** each subsection opens with the claim it tests ("This experiment tests whether ...") and says what to look for in its table or figure. Report, from the log only: number of runs or seeds, what the error bars are (SD, SE or CI), hyperparameter ranges and how values were chosen, data splits, compute (GPU type, hours). Anything missing is asked or becomes `\todo{}`. Detailed ablations, plus what works, what doesn't, and why.
- **Tables:** booktabs (`\toprule`, `\midrule`, `\bottomrule`) with exact log values; direction arrows (↑/↓) in metric headers; right-aligned numbers with the same decimals within a column; bold the best value only when the log supports it. Place tables before the Conclusion unless they belong in the appendix.
- **Figures:** use every figure in `info.json` by exact filename under `figures/`; describe each only as it visibly appears; never merge figures; prefer single-column `figure` at `width=\linewidth`, `figure*` only for truly wide content; reference every figure in the text and place it before the Conclusion.
- **Citations:** use the `citation_candidates` keys, and write about each cited paper only from its abstract in `citation_map.json`.
- **Consistency:** a quantity that appears in the abstract, intro, text and a table has the same value and precision everywhere.
- **End matter** for the venue ([write/checks.md](write/checks.md)): limitations, statements, checklist.
- **Appendix**, if any, goes after the references on a new page.
- **Title and abstract last.** Rewrite them after the Experiments and check them against the final text. The abstract says what was done, why it is hard, how it works, the evidence (dataset, metric, comparator), the headline number and the scope; delete any opening sentence that could start any ML paper; respect the venue's word limit.
- **Style:** dense, objective, technical; match the template's indentation.

### 7. Compile and gates

1. **Compile:** `python3 SKILL_DIR/scripts/po_tools.py compile research/paper main.tex`. Fix problems until `errors` and `undefined_refs_or_cites` are empty (exit code 0). If one optional package keeps failing, remove it.
2. **Gates:** `python3 SKILL_DIR/scripts/po_tools.py gates research/paper main.tex research/experimental_log.md --page-limit <N>` (add `--camera-ready` only for the final version). Resolve every flag:
   - `decimals_not_found_in_log`: trace the value to the log, or recompute it in code if derived; otherwise fix it.
   - `cite_keys_missing_from_bib`: replace with a verified key, or remove the citation.
   - `anonymity_flags` and `review_mode_flags`: remove what was flagged; switch the template to review mode.
   - `page_limit_status` not `ok`: condense in this order: filler adjectives, then merge short paragraphs, then tighten float spacing. Never cut core contributions, main results, the abstract or the conclusion.
3. **Pre-submission checks** in [write/checks.md](write/checks.md): contribution bullets each have a `\cref`, mandatory end matter present, blind-review sweep (PDF metadata, figure file names, comments), fonts embedded.
4. **Visual check:** `mkdir -p research/paper/pages && pdftoppm -r 60 -png research/paper/main.pdf research/paper/pages/p`, then view every page. Fix anything in the margin or gutter (`\small`/`\footnotesize`, abbreviated headers or `tabularx` for tables, `\linewidth` for figures), floats after the Conclusion or far from their first reference, headings stranded at the bottom of a column, and unreadable figure text.

Recompile and rerun the gates after each round of fixes.

### 8. Refinement loop (at most 3 rounds)

Review from the compiled PDF text only, revise, recompile, re-gate, review again, and accept or revert with the rule in [write/refine.md](write/refine.md). Log every round in `research/reviews/worklog.json`. Self-review scores are a heuristic: never present them as a prediction that the paper will be accepted.

### 9. Deliver

1. **Bundle** `research/paper/` together with `research/figures_src/` as `paper_<venue>.zip`; give it and the PDF to the user.
2. **Citation pass:** if a citation-checking skill is installed ([../shared/interop.md](../shared/interop.md)), offer it on `references.bib`, or hand off to `cite`.
3. **Reply briefly** with: the title; pages used against the limit; the number of verified references; the review score per round with each accept or revert decision.
4. **"Check before submitting"** list: every statement that interprets rather than restates the log; every derived number; every citation accepted at `check` status; every `\todo{}`; every generated figure; the author-owned statements left as `\todo{}`.
5. **Disclosure reminder**, one line: the authors must verify every claim and reference, and most venues require disclosure of AI writing assistance.

## Outputs

- `research/paper/`: `main.tex`, `references.bib` (copy of `research/refs.bib`), `figures/`, template files, `guidelines.md`, `outline.json`, `claims.md`, `main.pdf`, `main_v<N>.tex` snapshots, `pages/` previews
- `research/lit/search_tasks.json`, `candidates.json`, `registry.json`, `search_log.jsonl` (appended)
- `research/refs.bib`, `research/citation_map.json` (rebuilt)
- `research/figures/`, `research/figures_src/` (via `figures`)
- `research/reviews/refine_v<N>.json`, `research/reviews/worklog.json` (appended)
- `paper_<venue>.zip` in the project root, offered to the user

`idea.md` and `experimental_log.md` are read, never edited (unless the user approved assembling them in Inputs).

## Quality gates

- [ ] `po_tools.py compile` exits 0: no errors, no undefined references or citations.
- [ ] `po_tools.py gates` exits 0, or every remaining flag is explained to the user (e.g. a derived number with its formula).
- [ ] Every claim in `claims.md` is supported or appears as `\todo{}`; no "outperforms" against papers that aren't logged baselines; no "state of the art" unless the log supports exactly that.
- [ ] Contribution bullets: 2-4, each with a `\cref` to its evidence.
- [ ] Review mode on (submission) and the blind-review sweep is clean; fonts embedded.
- [ ] Mandatory end matter for the venue is present (e.g. ACL Limitations, NeurIPS checklist answered only from the log).
- [ ] Page limit respected, checked on the page images.
- [ ] Self-review scores described as a heuristic; disclosure reminder given once.

## Hand-offs

- Before: `idea` (writes `idea.md`), `experiment` (writes the log), `survey` (writes `refs.bib` and `related_work.md`), `figures` (writes `research/figures/`).
- After: `cite` for a full citation and claim audit; `review` for a three-persona simulated review; `polish` for tone (rerun the gates after accepting polish edits); `revise` once real reviews arrive.
- Interop: Claude Science `citation-check` on `references.bib` if installed.

## Environment notes

- **Claude Code:** compiles locally if TeX Live/MacTeX/MiKTeX is installed (`latexmk`, `pdflatex`, `bibtex`, plus poppler for `pdftotext`/`pdftoppm`). On Windows, MiKTeX installs missing packages on first use.
- **Claude app:** LaTeX is usually missing. Try `apt-get install -y latexmk texlive-latex-extra texlive-publishers texlive-fonts-recommended poppler-utils`; if the sandbox refuses, deliver the sources and tell the user to compile in Overleaf or locally, then run the gates on the `.tex` without the page check.
- Without `pdftoppm`, open the PDF and look at each page some other way, or ask the user to check the layout; say which checks were skipped.
- Scholarly APIs may be blocked (see [../shared/environments.md](../shared/environments.md)); use the fallbacks in `modes/survey.md`.

## Sources

- `google-research/paper-orchestra@d9bae99` (Apache-2.0): the pipeline, outline schema, literature rules, section-writing rules, condensing order, review fields, rubric and accept/revert rule, via the tested seed in `docs/dev/seed/`. Modified as stated in the notice at the top of this file and in [write/outline.md](write/outline.md) and [write/refine.md](write/refine.md).
- `Ar9av/PaperOrchestra@bd37acd` (MIT): Crossref/arXiv citation cross-checking ideas (via the seed).
- `Orchestra-Research/AI-Research-SKILLs@773a529:20-ml-paper-writing/ml-paper-writing/` (MIT): one-sentence contribution, numbered contributions with references, abstract formula, page budget, experiment subsections that open with their claim, reporting completeness, table conventions, terminology macro, bibliography hygiene.
- `K-Dense-AI/scientific-agent-skills@4c84072:skills/scientific-writing/`, `skills/venue-templates/` (MIT): title and abstract last, internal consistency, author-owned statements, confidentiality, compliance note, template integrity, number phrasing, keeping null results.
- `Galaxy-Dawn/claude-scholar@a37613c:skills/ml-paper-writing/SKILL.md` (MIT): the claim ledger (marked above).
- Written fresh: the review-mode switch per venue and its `po_tools.py` gate, the workspace mapping, the IEEE path, the delivery checklist additions.

Full notes: `docs/dev/sources.md` in the repository.
