# revise: atomic points, classes and the revision plan

## The four classes

Every atomic point gets exactly one class. The class decides the default action; the user can override it.

| Class | Use when | Default action | Never |
|---|---|---|---|
| `clarification` | The paper already has the answer but the reviewer missed it, or the text is unclear, or a definition, detail or citation is missing | Edit the text where the confusion arose, then answer by pointing to the location | Blame the reviewer for misreading |
| `missing_experiment` | The concern can only be settled by a result not in the paper (a baseline, an ablation, another dataset, more seeds, a significance test) | Ask the user: (a) a result they supply, logged first; (b) honest scoping or a limitation; (c) a question back | Promise a run the user hasn't committed to; write a number before it is logged |
| `disagreement` | The authors, after reading carefully, think the reviewer's reading or request is wrong or out of scope | Acknowledge the point, give the design or scope reason and any evidence in the paper or log, and narrow a claim or add a limitation where that helps | Argue from time, money or convenience; contradict the reviewer without evidence |
| `typo` | Spelling, grammar, notation slips, broken references, formatting | Fix it; answer in one line or in a grouped "minor issues" line | Spend rebuttal characters on it beyond one line |

Mapping from common reviewer labels (written fresh, from the upstream taxonomies listed in the mode's Sources):

| Upstream label | Class here |
|---|---|
| Typo, formatting, grammar | `typo` |
| Minor; Misunderstanding; "unclear"; missing detail or definition | `clarification` (a misunderstanding still gets a small text fix: the paper may have caused it) |
| Major, needs new evidence | `missing_experiment` |
| Major, authors contest it | `disagreement` |
| Missing reference | `clarification` with action `ADD_CITATION`, after the paper is verified |
| Novelty challenged by a named paper | `disagreement` (with a nearest-work comparison) or `clarification`, depending on whether the paper already makes the distinction |

## `research/reviews/points.json`

<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/rebuttal/SKILL.md (MIT) -->
A list of point objects, one per atomic concern:

```json
{
  "id": "R2.3",
  "round": 1,
  "reviewer": "R2",
  "quote": "<exact excerpt from comments_v1.md>",
  "source": "comments_v1.md lines 41-44",
  "class": "missing_experiment",
  "issue_type": "baseline_comparison",
  "severity": "major",
  "duplicates": ["R3.1"],
  "action": "AUTHOR_INPUT_NEEDED",
  "response_mode": null,
  "commitment": "none",
  "user_choice": {"option": "c", "date": "2026-12-03", "note": "no time to run before the deadline"},
  "status": "needs_user_input",
  "evidence": [{"kind": "paper", "ref": "Table 2"}],
  "edits": [{"plan_line": 7, "what": "...", "tex": "main.tex:212", "section": "Sec. 4.2", "pdf": "p.5 l.231"}]
}
```

Field values:
- `issue_type`: `novelty`, `empirical_support`, `baseline_comparison`, `assumptions`, `clarity`, `reproducibility`, `complexity`, `practical_significance`, `ethics`, `other`.
- `severity`: `critical` (the reviewer's decision hinges on it), `major` (changes how a result is read), `minor`.
- `commitment`: `none`, `already_done` (in the paper or the revised paper now), `approved_for_rebuttal` (the user approved saying it, with the date), `future_work_only` (stated as future work, not a promise for this version).
- `status`: `open`, `answered`, `deferred` (with an approved reason), `needs_user_input`.
- `evidence[].kind`: `paper` (submitted or revised PDF), `review` (another reviewer's text), `user_confirmed_result` (in the log), `user_confirmed_derivation` (computed from log numbers, code shown), `future_work`.
- `response_mode`: set in step 9 (see [rebuttal.md](rebuttal.md)).

<!-- adapted from Galaxy-Dawn/claude-scholar@a37613c:skills/nature-response/references/action-mapping.md (MIT) -->
Actions (`action`): `ACCEPT_TEXT`, `ACCEPT_ANALYSIS` (new analysis of logged results), `ACCEPT_EXPERIMENT` (only with option (a) and a logged result), `ACCEPT_FIGURE`, `CLARIFY_EXISTING`, `ADD_CITATION`, `SOFTEN_CLAIM`, `PARTIAL`, `DISAGREE`, `OUT_OF_SCOPE`, `AUTHOR_INPUT_NEEDED`, `BLOCKING`. Rules:
- "We revised it" with no location is `AUTHOR_INPUT_NEEDED` until a location exists.
- An unsupported central claim becomes `SOFTEN_CLAIM`, or `BLOCKING` if softening would remove the contribution; never confident compliance.
- `ACCEPT_EXPERIMENT` without a logged result is not allowed: use `AUTHOR_INPUT_NEEDED` until the log has it.
- Each point also carries a `risk` note when the answer could backfire (`low` / `medium` / `high`, with one line why).

## Order of work

Prioritize by severity, not by reviewer stance: `critical`, then `major`, then `minor`; within a level, points raised by several reviewers first. AC or editor instructions (`E.*`) always come first.

Conflicting reviewers: find the smallest edit that satisfies both; never promise one reviewer something incompatible with what another was told.

## `research/reviews/revision_plan.md`

<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/rebuttal/SKILL.md (MIT) -->
```markdown
# Revision plan, round <N> (<date>)
Venue: <venue, year, stage>. Response rules: <limit, format, links, new results, revised PDF>, from <URL> (fetched <date>).
Approved by the user: <date, or "pending">

## Paper edits
| # | Point(s) | Change | Where in main.tex | Commitment | Status |
|---|---|---|---|---|---|
| 1 | R1.2, R3.4 | Define the gating weight before Eq. 3 | Sec. 3.1 (\label{sec:method}) | already_done | pending |
| 2 | R2.3 | Scope the generality claim to English | Abstract, Sec. 5 | approved_for_rebuttal (2026-12-03) | pending |

## Waiting on the user
- R2.1: the user will supply the extra-seed results (option a); not used until logged.

## Out of scope (no paper edit)
- R3.6: asks for a different task; answered as future work; reason: outside the paper's stated scope (Sec. 1).
```

One atomic edit per line. Every edit the rebuttal mentions appears here, and every line here appears in the rebuttal. On a follow-up round, update this file in place and add the new lines with the new round number.
