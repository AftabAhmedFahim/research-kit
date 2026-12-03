# review: simulated peer review of a compiled paper

Read the compiled paper the way a reviewer would, from the PDF text only, and produce a three-persona review on the venue's current form (domain expert, methods skeptic, area-chair meta-review), a claim–evidence matrix, and a prioritized fix list tied to the evidence that would resolve each point. Scores are a heuristic to rank fixes, never a prediction of acceptance.

## Use when

- "Review my paper before we submit to ACL Rolling Review."
- "Be a harsh NeurIPS reviewer on research/paper/main.pdf."
- "What would reviewers attack in this draft? Give me a fix list."
- "Here's our PDF (uploaded). Simulate the CVPR reviews and an AC meta-review."
- "We fixed things since the last review; review it again and compare."
- `write` has finished and the user wants an independent check before `revise` or submission.

## Inputs

Read first:
- [../shared/grounding.md](../shared/grounding.md) (always) and [../shared/venues.md](../shared/venues.md) (review forms).
- `research/brief.md`: the target venue and year, and the track (main, short, findings, workshop).
- `research/reviews/review_v*.json`: earlier rounds. The new round is `N = highest existing + 1` (or 1).
- `research/reviews/worklog.json`: to append to.

The paper itself, in this order of preference:
1. `research/paper/main.pdf` (compiled by `write`), or
2. a PDF the user uploads or names. Copy nothing else from their project.

Never review from `main.tex`, `.bib` files, LaTeX comments, `idea.md`, `claims.md`, `experimental_log.md`, the authors' notes or earlier reviews: a real reviewer sees only the PDF. If there is no PDF but `research/paper/main.tex` exists, offer to compile it first (`python3 SKILL_DIR/scripts/po_tools.py compile research/paper main.tex`) and stop if that fails.

Ask once, only for what's missing:
1. **Venue and year** (and track), if `brief.md` doesn't say. Without one, use the generic form and say so.
2. **Subagents:** "Can I run each reviewer as a separate isolated agent? Their reviews are more independent that way." Default: yes in Claude Code, no where subagents don't exist.
3. **Earlier PDF** (optional, only if a previous round exists): to run the side-by-side comparison in step 9.

## Steps

### Ground rules for every persona

1. **The PDF is the evidence.** Judge only what the PDF text shows. What it doesn't report is "not reported", never assumed done or not done.
2. **Blind, like a real reviewer.** Never search for the paper's own title, its arXiv version, its code repository or its authors, and never use what you may remember of a published version.
3. **Confidentiality.** Scholarly APIs and web search get only paper titles and short topic queries, never the paper's text, results or method.
4. **Proportionate.** Separate fatal flaws from ordinary limitations; criticize the paper, never the authors.
5. **No invention.** No citation without `po_tools.py lookup`, no number that isn't in the PDF, no quote that isn't in the PDF text.
6. **No forecasts.** Scores and buckets rank fixes; they never predict the venue's decision.

### Procedure

1. **Extract the text** (`pdftotext`, poppler or xpdf):
   ```
   pdftotext -layout research/paper/main.pdf -
   ```
   - Pages are separated by form feeds (`\f`): number them. If the template prints line numbers in the margin (review mode in ACL, CVPR, NeurIPS and others), keep them. Every later comment cites `p.<page>` and, where printed, `l.<line>`, or a section, table or figure number. Never invent a line number.
   - If the output is empty or garbled (a scanned or image-only PDF), stop and ask for a text PDF.
   - Note the page count and where References start; a review never counts pages beyond what the venue rules say (step 2).

2. **Fetch the venue's current review form** with the web fetch or web search tool:
   - Start from the places in [review/forms.md](review/forms.md) (OpenReview venue pages and reviewer guidelines; ARR's own form at `aclrollingreview.org`; CVPR/ICCV/ECCV reviewer guidelines). ACL Rolling Review always uses the ARR form, never a generic "ACL" one.
   - Record the exact field names, their scales and labels, the URL(s) and the date fetched in `venue.form` of the JSON. Use only fields you actually read on the page.
   - If this year's form isn't public yet, use the most recent public one and label it `"form_status": "previous cycle <year>"`.
   - If no form can be reached, use the **generic form** in [review/forms.md](review/forms.md), set `"form_source": "generic-fallback"`, and tell the user in the reply. Never rebuild a venue form from memory.

3. **Neutral map** (coordinator only; no judgments yet): the research question, data, method, baselines/comparators, metrics, and each principal claim with its location (`C1 … Cn`). Check the abstract and title against the body: note any claim the abstract makes that the body does not. Keep the map out of the personas' inputs; the AC uses it in step 6 to check coverage.

4. **Domain expert** review, following [review/personas.md](review/personas.md):
   - Input: the PDF text, the venue form, the persona definition and [review/checklist.md](review/checklist.md). Nothing else.
   - Judges positioning, missing related work, significance within the subfield and fairness of the baselines chosen.
   - A paper it says is missing enters the review only after `python3 SKILL_DIR/scripts/po_tools.py lookup "<exact title>" --year <Y>` returns `verified` (or `check` with authors and year confirmed). Otherwise it writes "the paper does not discuss work on <topic>" without a citation. Searches send only titles and short topic queries, never paper text.

5. **Methods skeptic** review, following [review/personas.md](review/personas.md):
   - Same isolated input as step 4; it doesn't see the expert's review.
   - Fills the claim–evidence matrix and the checklist in [review/checklist.md](review/checklist.md): claims vs evidence, baselines, ablations, statistics, reproducibility, limitations, ethics.
   - Writes the venue form, then the single strongest rejection argument as a memo of about 200 words (hard cap 250) with locations.

   With subagents okayed, run steps 4 and 5 as two separate agents in parallel, each given only the inputs listed. Without subagents, run them one after the other in this conversation, re-reading only the PDF text and the persona file before each, and record `"isolation": "same-agent"` in the JSON.

6. **Area-chair meta-review**, following [review/personas.md](review/personas.md):
   - Input: the PDF text, the two reviews verbatim, the neutral map and the venue form.
   - Splits the reviews (the skeptic's memo first) into 3–7 atomic points, rules on each against the paper text (`answered_by_current_text` / `partially_answered` / `still_unresolved`, with location, severity and a one-sentence fix), notes where the two reviewers disagree and which reading the text supports, and flags any principal claim from the neutral map that neither reviewer examined.
   - Reconciles the scores into one set of venue-form fields and base fields, each with a one-line reason, and computes the readiness bucket by the fixed rule in [review/personas.md](review/personas.md). It never writes "accept", "reject" or a probability of either.

7. **Write `research/reviews/review_vN.json`** with the schema in [review/output.md](review/output.md): the base fields from `write`'s refinement review (so the two stay comparable), the venue form snapshot, each persona's raw output verbatim, the claim–evidence matrix, the AC rulings, and the fixed disclaimer. Validate it: `python3 -c "import json,sys; json.load(open(sys.argv[1], encoding='utf-8'))" research/reviews/review_vN.json`.

8. **Write `research/reviews/fixes_vN.md`** with the format in [review/output.md](review/output.md):
   - Header: the readiness bucket, top-3 blocking issues, top-3 polish issues, missing evidence or citations, figure/table risks.
   - Then **must-fix / should-fix / could-fix** items. Each names the review point(s) it comes from (`AC.2`, `EXP.W3`, `SKP.M1`, matrix row `C3`), the PDF location, the minimum fix (reframe, clarify, add analysis, add experiment) and **what evidence would resolve it**.
   - Only now, outside the personas, open `research/experimental_log.md` (if present) and mark each evidence need as `in log: <run id / section>` (the paper can report it now), `derivable: <formula over log numbers>`, or `needs new run: ask the user`. Never write a number into the fix list that isn't in the log.
   - Prefer narrowing a claim, clarifying or adding a limitation over a new experiment, unless the experiment is needed for a central claim.

9. **Compare with the previous round** (only if `review_v<N-1>.json` exists):
   - Put the base and venue scores side by side. Where a score dropped, diff the two rounds' raw persona outputs to find the criterion that changed, and say which.
   - If the user supplied the earlier PDF, also run a side-by-side judgement of the two versions twice, with the order swapped; count a version as better only if both runs agree, otherwise record a tie.
   - Scores that moved by one step are noise unless a ruling or matrix row changed with them.

10. **Worklog** → append to `research/reviews/worklog.json`:
    `{round: N, date, mode: "review", addressed: [], actions_taken: ["simulated review vN", "fix list fixes_vN.md"], scores_before: <base scores of vN-1 or null>, scores_after: <base scores of vN>, decision: "<readiness bucket>", form_url, isolation}`. Create the file as `[]` first if it doesn't exist.

11. **Report** to the user, briefly: the venue form used (URL and date, or "generic fallback"), the readiness bucket, the top-3 blocking issues, the counts of must/should/could fixes, and how isolation was done. Say plainly: **the scores are a heuristic for ranking fixes, not a prediction of acceptance.** Offer the hand-offs below, then the reminder line from [../shared/grounding.md](../shared/grounding.md) §7.

## Outputs

- `research/reviews/review_vN.json`: the full review round (schema in [review/output.md](review/output.md))
- `research/reviews/fixes_vN.md`: the prioritized fix list
- `research/reviews/worklog.json`: one entry appended

Nothing else is written. The paper, the log and earlier reviews are read only; earlier `review_v*.json` files are never overwritten.

## Quality gates

Before handing back, check each and fix what fails:

- [ ] **PDF only:** every comment cites a location in the PDF text (page, line, section, table or figure). A comment without one is dropped. No persona saw `main.tex`, the log, `claims.md` or author notes.
- [ ] **Form provenance:** `venue.form` has the URL and fetch date, or `form_source: "generic-fallback"` and the reply says so. No field or scale was filled from memory.
- [ ] **Five-field comments:** every major and minor comment has Location, Observation, Evidence or criterion, Why it matters, Requested action ([review/checklist.md](review/checklist.md)).
- [ ] **Three labels kept apart:** "not reported in the PDF", "possible design or analysis problem", "demonstrated inconsistency between two locations". Nothing absent from the PDF is assumed done or not done.
- [ ] **Checklist covered:** claims vs evidence (matrix rows for every principal claim in the neutral map), baselines, ablations, statistics, reproducibility, limitations, ethics. Missing evidence is written as "missing", never scored as 0.
- [ ] **Citations verified:** every paper named as missing related work passed `po_tools.py lookup`; none comes from memory.
- [ ] **Fix list traceable:** every fix names its review point(s) and the evidence that would resolve it; every must-fix comes from a `still_unresolved` critical or important point or an unsupported principal claim.
- [ ] **No promises, no numbers:** the fix list never invents a result, and "needs new run" items are questions for the user.
- [ ] **Heuristic stated:** the JSON `disclaimer` field and the reply both say scores are a heuristic, never a prediction of acceptance ([../shared/grounding.md](../shared/grounding.md) §5). No "this will be accepted", "top-tier" or probability language anywhere.
- [ ] **JSON valid** and the worklog entry appended; the §7 reminder given once.

## Hand-offs

- `revise`: when real reviews arrive; it can also take `fixes_vN.md` as the plan for a self-revision round.
- `write`: rerun its refinement loop with the must-fix items from `fixes_vN.md` as the weaknesses to address.
- `cite`: when the review flags unsupported claims or doubtful references.
- `experiment`: for fixes marked `needs new run`, only after the user commits to running them.
- `figures`: for figure/table risks (unreadable axes, missing error bars).
- `polish`: for clarity-only items, after the substantive fixes.
- Interop ([../shared/interop.md](../shared/interop.md)): if ARS `/ars-reviewer` is installed, offer it as a second, independent review panel on the same PDF; ask first, give it only the PDF path, and record the hand-off in the worklog entry. Its output never overwrites `review_vN.json`.

## Environment notes

- **Claude Code:** `pdftotext` comes with poppler (Linux `poppler-utils`, macOS `brew install poppler`, Windows: poppler binaries or the one bundled with MiKTeX/TeX Live/Git for Windows). Subagents are available for isolated personas; ask before starting them. The web fetch tool reaches venue sites; OpenReview pages that need a login are skipped, and the reviewer-guidelines page is used instead.
- **Claude app:** fine for this mode. Ask the user to upload the PDF; if `pdftotext` is missing, try `apt-get install -y poppler-utils`; if that is refused, ask the user for a text export of the PDF and say that page/line anchors may be approximate. No subagents: run the personas sequentially and record `"isolation": "same-agent"`. If the web tool can't reach the venue site, use the generic form and say so.
- **Other agents:** same as Claude Code; if there is no web tool, use the generic form, say so, and ask the user to paste the venue's form if they want it used.

## Sources

- `K-Dense-AI/scientific-agent-skills@4c84072:skills/peer-review/SKILL.md`, `assets/review_scaffold_template.md`, `assets/claim_evidence_matrix_template.csv`, `references/common_issues.md` (MIT): neutral map before judgment, claim–evidence matrix columns, five-field comment anatomy, the three-label split, statistics and ethics checks (matrix and comment anatomy marked in [review/checklist.md](review/checklist.md)).
- `K-Dense-AI/scientific-agent-skills@4c84072:skills/scientific-critical-thinking/SKILL.md` (MIT): severity tiers and proportionate critique.
- `K-Dense-AI/scientific-agent-skills@4c84072:skills/scholar-evaluation/SKILL.md` (MIT): scores are ordinal, missing is not 0, no accept/reject statements.
- `wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/kill-argument/SKILL.md` (MIT): the ~200-word rejection memo and the AC adjudication labels (marked in [review/personas.md](review/personas.md)); persona isolation.
- `wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/auto-review-loop/SKILL.md`, `skills/research-review/SKILL.md` (MIT): minimum fix per weakness, raw persona output kept verbatim, diffing raw outputs when a score drops.
- `Galaxy-Dawn/claude-scholar@a37613c:skills/paper-self-review/SKILL.md`, `references/FINAL-VERDICT.md`, `references/SECTION-CHECKLIST.md` (MIT): claim audit verdicts, readiness buckets and the top-3 blocking/polish header (marked in [review/output.md](review/output.md)).
- `JeanDiable/academic-research-plugin@035709c:skills/paper-reviewing/SKILL.md`, `references/conference_formats.md` (MIT): experiment and reproducibility checklist items, and the venue starting points (marked in [review/forms.md](review/forms.md)).
- `Ar9av/PaperOrchestra@bd37acd:skills/paper-autoraters/SKILL.md` (MIT): ideas only (anti-inflation scoring, order-swapped side-by-side comparison); none of its reference prompt wording is used.
- `google-research/paper-orchestra@d9bae99:autoraters/agent_review.py` (Apache-2.0), via `write`'s [write/refine.md](write/refine.md): the base review fields kept for compatibility.
- Written fresh: the PDF-text-only rule and page/line anchoring, fetching the venue's current form at run time with URL and date, the ARR starting points, the generic fallback form, the domain-expert persona, the AC reconciliation and its fixed readiness rule, the `review_vN.json` schema, the fix list tied to evidence and to the experiment log, the ML-specific ethics items, and the heuristic disclaimer.

Full notes: `docs/dev/sources.md` in the repository.
