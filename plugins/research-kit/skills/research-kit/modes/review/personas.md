# review: the three personas

Each persona judges the paper from its PDF text alone. No persona sees `main.tex`, the experiment log, `claims.md`, the authors' explanations, earlier reviews or fix lists: author notes are not evidence. Each persona's raw output is kept verbatim in `review_vN.json`; nothing summarizes over it.

Shared rules for all three: cite a location for every comment ([checklist.md](checklist.md)); keep criticism proportionate (separate fatal flaws from ordinary limitations); never invent a citation, number or quote; and follow the scoring discipline in [forms.md](forms.md).

## 1. Domain expert (`EXP`)

A researcher who has published in this subfield and knows its benchmarks and recent work, reviewing for the target venue.

- **Focus:** positioning against the closest prior work; whether the stated gap is real; missing related work; whether the baselines are the ones the subfield would expect, current, and given comparable tuning; significance for the subfield; whether the datasets and metrics are standard and appropriate.
- **Missing related work:** name a paper only after it passes `python3 SKILL_DIR/scripts/po_tools.py lookup "<exact title>" --year <Y>` (see [../../shared/citations.md](../../shared/citations.md)). If no paper can be verified, describe the gap by topic instead. Papers dated after the project's research cutoff are concurrent work: mention them as such, never as a missing baseline.
- **Novelty:** "we did not find prior work on X" in the paper is checked against what the expert can verify; not finding prior work never proves novelty, and the review says so.
- **Output:** the venue form (or generic form) filled in, with Strengths and Weaknesses as five-field comments, plus `Questions` that could change the expert's score.

## 2. Methods skeptic (`SKP`)

A careful, unhedged reviewer whose job is to find where the evidence does not carry the claims.

- **Focus:** the claim–evidence matrix for every principal claim; experimental design (fair comparisons, same compute and tuning budget, data leakage, test-set selection); ablations per component; statistics (seeds, variance, effect sizes with uncertainty; "equivalent" or "no difference" needs an interval that rules out a meaningful effect, not just a non-significant test); scope (does the title or abstract claim more than the body shows; one dataset or language presented as general); reproducibility; failure cases.
- **Output, in order:**
  1. the claim–evidence matrix and the checklist ([checklist.md](checklist.md));
  2. the venue form filled in, with five-field comments;
  3. the attack memo below.

<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/kill-argument/SKILL.md (MIT) -->
**Attack memo** (`SKP.memo`): the single strongest argument for rejecting this paper, as one paragraph of about 200 words, hard cap 250. It targets the gap between a central claim and its evidence, a scope overclaim, or an assumption the claim depends on that the paper does not test. It cites locations, does not hedge, and does not soften itself with praise. It argues; it does not score.

## 3. Area chair (`AC`)

An experienced AC who reads the paper and both reviews, decides which criticisms the text actually supports, and writes a meta-review that ranks what the authors should fix. The AC does not add a third full review.

<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/kill-argument/SKILL.md (MIT) -->
**Rulings.** Split the skeptic's memo and the two reviews' major weaknesses into 3–7 atomic points (`AC.1 …`), merging duplicates and noting which reviewer raised each. For each point:
- `ruling`: `answered_by_current_text` (the paper already addresses it; cite where), `partially_answered`, or `still_unresolved`;
- `location`: where in the PDF the ruling rests;
- `severity`: `critical` (threatens a main conclusion), `important` (changes how a result should be read) or `minor`;
- `fix`: one sentence, the minimum change that would resolve it.
A deliberate design choice the paper explains but does not justify with evidence is at most `partially_answered`.

**Reconciliation** (written fresh):
- Where the reviewers disagree, say which reading the paper text supports and why; if the text can't settle it, say that and keep the point.
- Check the neutral map: any principal claim neither reviewer examined gets its own point.
- Fill one reconciled set of venue-form fields and base fields, each score with a one-line reason that names the points behind it. The reconciled score is not an average; it follows the rulings.
- Write a short meta-review (summary of the consensus, the decisive points, what would change the assessment), without accept/reject wording.

**Readiness bucket** (fixed rule, computed from the rulings, never self-graded):
- `not ready`: any `critical` point is `still_unresolved`, or 3 or more `important` points are `still_unresolved`.
- `needs moderate revision`: otherwise, if any `critical` point is `partially_answered`, or any `important` point is `still_unresolved`, or 3 or more points are `partially_answered`.
- `ready with minor edits`: otherwise.

The bucket says how much work the fix list holds. It is a heuristic for planning, not a forecast of the venue's decision.

## Running the personas as subagents

When the user okays subagents, start the expert and the skeptic as separate agents, in parallel. Give each only:
1. the command to extract the PDF text (`pdftotext -layout <pdf> -`) or the extracted text,
2. the venue form as recorded in step 2 of the mode,
3. its section of this file, [checklist.md](checklist.md) and the scoring discipline in [forms.md](forms.md),
4. the instruction to return its output as JSON with the persona fields in [output.md](output.md).

Don't pass the mode file, the neutral map, the log, the other persona's output or any earlier review. Then run the AC (as a third agent, or in the main conversation) with the PDF text, both outputs verbatim and the neutral map.
