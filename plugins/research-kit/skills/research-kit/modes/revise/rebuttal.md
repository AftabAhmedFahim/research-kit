# revise: writing, fitting and checking the rebuttal

## Response modes

<!-- adapted from JeanDiable/academic-research-plugin@035709c:skills/rebuttal/SKILL.md and references/rebuttal_guidelines.md (MIT) -->
<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/rebuttal/SKILL.md (MIT) -->
For each point, take the **first** mode that honestly applies and record it in `points.json` (`response_mode`):

1. `direct_clarification`: the answer is already in the paper (or now is, after a `clarification` edit). Point to the location.
2. `grounded_evidence`: numbers already in the paper or the log answer it. Cite the table or log run.
3. `nearest_work_delta`: a novelty or related-work challenge. Name the closest work (a verified key from `refs.bib`) and state the exact difference.
4. `additional_result`: only for option (a), a result the user supplied and that is in `experimental_log.md`. If the venue forbids unsolicited new results, use it only where the reviewer asked for it.
5. `narrow_concession`: the reviewer is right; say so, narrow the claim, and point to the edited sentence or new limitation.
6. `future_work`: out of scope for this paper; give the scope reason. Never phrased as a promise for this version.

For a "this just reduces to X" attack, use `structural_distinction` only when there is a concrete mechanism to name (an equation, a component, a training signal X lacks); otherwise use 3 or 5.

**Per-point pattern** (same sources): the direct answer first, in one sentence; then 1-3 sentences of grounded evidence that cite a section, table, figure or equation; then one sentence on what it means for the reviewer's concern. Use one numerical anchor per point: the metric that answers this reviewer's question, not every metric in the paper. State non-obvious design choices up front (compute-matched vs epoch-matched comparison, seed protocol, which split chose the hyperparameters), and only when they are true.

**Disagreements and out-of-scope requests:** acknowledge what is valuable in the request, give the design or scope reason, offer the evidence that does exist, and soften the claim or add a limitation if that removes the reviewer's worry. Never give time, money or convenience as the main reason. A factual error by the reviewer is corrected politely with the location that shows it.

**Tone:** direct, specific, polite. No flattery, no apology spirals, no "we respectfully but strongly disagree", no evasive answers that don't say yes or no.

## `research/reviews/rebuttal.md` layout

```markdown
# Rebuttal, round <N> (<date>)
Venue: <venue, stage>. Limit: <limit and unit>, <per reviewer | total>, from <URL> (fetched <date>).
Readiness: <ready_to_submit | draft_with_placeholders | needs_author_input | blocked>
Counts: <id>: <chars>/<limit> ... (from the count check)

## General response
<!-- paste:general -->
<text exactly as it will be pasted>
<!-- /paste -->

## Reviewer R1
<!-- paste:R1 -->
**R1.1 (<short label>).** <answer> (revised paper: Sec. 4.2, p.5 l.231; Table 3)
**R1.2 ...**
<!-- /paste -->

## Notes for the authors (not for pasting)
- R2.1: [INSERT: extra-seed mean and SD for Table 2, once logged]. Points: R2.1, R3.2.
- Optional blocks cut for length: ...
```

Every answer starts with its point ID, so it links back to `points.json` and `revision_plan.md`. Locations refer to the **revised** PDF; if the venue doesn't accept a revised PDF at this stage, say "in the revised version, Sec. 4.2" and keep the edit done in `main.tex`. Use the Markdown or LaTeX the venue's text box renders (OpenReview renders Markdown and some LaTeX math; verify), and nothing in a plain-text field.

## Venue layouts

<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/rebuttal/SKILL.md (MIT) -->
<!-- adapted from JeanDiable/academic-research-plugin@035709c:skills/rebuttal/SKILL.md (MIT) -->
- **`single_document`** (one shared response): one plain paste version, plus a rich version in the notes section with `[OPTIONAL: cut if over limit]` blocks.
- **`per_reviewer_thread`** (one response per review, e.g. OpenReview): each block is self-contained, never "see our answer to Reviewer X"; a shared setup paragraph of at most 150 words may be repeated verbatim in each block. If the venue also has a general response, put cross-cutting points there and keep each reviewer block standalone anyway.
- **`one_page_pdf`** (e.g. CVPR-style rebuttals; verify): fetch the official rebuttal template from the venue's author kit into `research/reviews/rebuttal_pdf/` (never commit or ship it), write `rebuttal.tex` from `rebuttal.md`, compile with `po_tools.py compile`, and check the page count with `pdfinfo`. Respect the template's rules (no links, no new large experiments; verify).

## Length budget and compression

<!-- adapted from JeanDiable/academic-research-plugin@035709c:skills/rebuttal/SKILL.md and references/rebuttal_guidelines.md (MIT) -->
<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/rebuttal/SKILL.md (MIT) -->
For one shared document: about 10-15% opener, 75-80% per-reviewer answers (weight critical 3, major 2, minor 1), 5-10% closing. Per-reviewer threads get the per-reviewer limit each. Count exactly with the count check in the mode (characters including spaces and markup, unless the venue says otherwise).

Over the limit? Compress in this order, re-counting after each:
1. merge arguments repeated across answers (keep them in a general response if there is one);
2. cut filler and restated questions;
3. shorten answers to minor points, grouping typos into one line;
4. shorten the closing, then the opener.
Never drop an answer to a critical or major point. If it still doesn't fit, tell the user which answers are longest and let them choose.

## Fallback limits (only when the venue's rules can't be fetched; verify every row)

<!-- adapted from JeanDiable/academic-research-plugin@035709c:skills/rebuttal/references/rebuttal_guidelines.md (MIT) -->
These values were described upstream and change every year; some conflict with each other. Mark each one used as `TODO(research-kit): verify` and ask the user to confirm.

| Venue | Described upstream (verify against the current instructions) |
|---|---|
| NeurIPS | per-reviewer responses on OpenReview, about 5000 characters each |
| ICML | about 5000 characters, one response |
| ICLR | per-reviewer responses on OpenReview, no hard limit; revised PDF uploads usually allowed during discussion |
| ACL Rolling Review | seen on `aclrollingreview.org/authors` on 2026-12-03 (verify): one general response plus one response per review, at most 5000 characters each, text only, no external links, no unsolicited new results |
| CVPR / ICCV | upstream sources disagree: a 4000-character text field vs a one-page PDF on the official template. Check the current author guidelines |
| AAAI | about 4000 characters, one response |

## Lints and gates (run in step 10)

<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/rebuttal/SKILL.md (MIT) -->
Three gates; each must pass:
- **Provenance:** every factual sentence traces to `paper`, `review`, `user_confirmed_result`, `user_confirmed_derivation` or `future_work`. Check every decimal in the paste blocks against `experimental_log.md` and the reviews (a quick search per number); anything else is removed or becomes `[INSERT: ...]`.
- **Commitment:** every promise is `already_done`, `approved_for_rebuttal` or `future_work_only`. Search the paste blocks for "we will", "will add", "will release", "will run", "in the final version" and check each against `points.json`.
- **Coverage:** every point ID appears in the rebuttal and ends `answered`, `deferred` or `needs_user_input`.

Lints:
- every cited section, table, figure and equation exists in the revised PDF text; every quoted reviewer phrase exists in `comments_vN.md`;
- consistency: the same number, claim and promise wherever it appears, across reviewers;
- tone: no aggressive, submissive or evasive phrasing;
- undisclosed design choices a hostile reader would find (a test set used for tuning, fewer seeds for baselines);
- format: no links, images or tables where the venue forbids them; anonymity kept (no names, no identifying repository).

## Stress test

<!-- adapted from JeanDiable/academic-research-plugin@035709c:skills/rebuttal/SKILL.md (MIT) -->
<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/rebuttal/SKILL.md (MIT) -->
Read the paste blocks as a hostile area chair who has the reviews and the revised paper. List: concerns left unanswered or answered evasively; claims without support; promises the authors didn't approve; tone problems; and the one paragraph most likely to backfire. Verdict: `safe_to_submit` or `needs_revision`. Do at most one fix round, then hand back to the user with what remains.

## Readiness and QA

<!-- adapted from Galaxy-Dawn/claude-scholar@a37613c:skills/nature-response/references/qa-checklist.md (MIT) -->
- `ready_to_submit`: every point answered, every gate and lint passes, within the limit, no placeholders.
- `draft_with_placeholders`: complete except `[INSERT: ...]` items the user is producing.
- `needs_author_input`: some points are `needs_user_input` or a fact only the authors know is missing.
- `blocked`: a critical point has no honest answer yet (e.g. a central claim the evidence doesn't support and the user hasn't chosen to soften it).
Any point that isn't answered forbids `ready_to_submit`. Line numbers are never invented; use section names when lines are unknown.
