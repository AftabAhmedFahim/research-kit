# revise: turn real reviews into paper revisions and a point-by-point rebuttal

Take the reviewers' comments as received, split them into atomic points, classify each, agree a revision plan with the user, edit and recompile the paper, and write a rebuttal that answers every point, cites where each change is in the revised PDF, and fits the venue's limits. Nothing is promised that the user hasn't committed to, and no number is invented.

## Use when

- "We got our ARR reviews back. Help me write the author response."
- "Here are the three NeurIPS reviews (pasted). Plan the revisions and draft the rebuttal."
- "Reviewer 2 says we're missing a baseline. What do we say?"
- "Make the changes the reviewers asked for in main.tex and tell me where each one is."
- "CVPR rebuttal: one page, help me fit it."
- "The reviewer replied to our rebuttal; draft the follow-up."

## Inputs

Read first:
- [../shared/grounding.md](../shared/grounding.md) (always) and [../shared/venues.md](../shared/venues.md) (response rules).
- The reviews: pasted text, an uploaded file, or a path the user gives. These are the only source of reviewer content.
- `research/paper/main.tex` and `research/paper/main.pdf`: the submitted version.
- `research/experimental_log.md`: the only source of numbers.
- `research/brief.md`: venue, year, track. `research/refs.bib` and `research/citation_map.json`: the only citable keys.
- `research/reviews/points.json`, `rebuttal.md`, `worklog.json`: an earlier round, if any. Extend them; never start over silently.
- `research/reviews/review_vN.json` / `fixes_vN.md` from `review`: useful context, but simulated points are never answered in the rebuttal as if a reviewer had raised them.

Ask once, only for what's missing:
1. **The reviews**, complete, including any meta-review or AC/editor instructions, and which reviewer wrote what if the boundaries aren't clear.
2. **Venue, year and stage**: author response during discussion, rebuttal before a decision, or a revision after a decision (camera-ready, journal R&R, resubmission).
3. **The deadline** for the response, if the user wants it planned.

Never invent, edit or paraphrase a reviewer comment in a way that changes its meaning ([../shared/grounding.md](../shared/grounding.md) §1).

## Steps

1. **Save the reviews verbatim** → `research/reviews/comments_vN.md`. Each batch of reviewer text received is a new round `N` (initial reviews: 1; reviewer replies during discussion: 2, …). Header: date received, venue, stage, and how they arrived (pasted / file name). Then the text exactly as received under `## <reviewer id as the venue labels it>`, meta-review or AC text first. Keep typos and formatting. If reviewer boundaries are ambiguous, ask; don't guess. Never overwrite an existing `comments_v*.md`.

2. **Fetch the venue's response rules** with the web fetch or web search tool, from the current call for papers, author guidelines or reviewer/AC instructions (starting points in [../shared/venues.md](../shared/venues.md) and [revise/rebuttal.md](revise/rebuttal.md)). Record, with URL and date:
   - the length limit and what it applies to (per reviewer, per response, total; characters or words; whether Markdown/LaTeX markup counts);
   - the format (OpenReview text box, one-page PDF on an official template, CMT text field), and whether links, images or tables are allowed;
   - whether new results are allowed (some venues forbid unsolicited new results) and whether a revised PDF may be uploaded at this stage;
   - the page limit for the revised paper, if one is uploaded.
   If nothing can be reached, use the fallback table in [revise/rebuttal.md](revise/rebuttal.md), mark every value `TODO(research-kit): verify`, and ask the user to confirm the limit before step 10.

3. **Atomize and classify** → `research/reviews/points.json`, following [revise/points.md](revise/points.md):
   - IDs: AC or editor instructions first (`E.1 …`), then one ID per atomic concern (`R1.1`, `R1.2`, …). Split compound comments; cross-reference repeats instead of dropping them.
   - Each point gets a verbatim `quote` anchor (with its line range in `comments_vN.md`), a `class` (**clarification**, **missing experiment**, **disagreement**, **typo**), an `issue_type`, a `severity` (`critical` / `major` / `minor`) and a proposed `action`.
   - Check the quote anchors: every `quote` must appear in `comments_vN.md` exactly. Show the user the classified list as a table and ask them to correct any class they disagree with.

4. **Commitments from the user** (ask once, batched; store the answers in `points.json` with the date):
   - For each **missing experiment**, the user chooses one: (a) **a result they supply**: they give the numbers and the artifact path, or say the run will finish before the deadline; (b) **honest scoping**: narrow the claim and/or add a limitation; (c) **a question back**: the point stays `needs_user_input`. There is no fourth option: the rebuttal never promises an experiment the user hasn't committed to.
   - For each **disagreement**, the user confirms the authors' position and any evidence for it.
   - For each fact only the authors know (code release, data license, compute, an implementation detail not in the paper or the log), ask; never fill it in.
   A result in (a) is used only after it is in `research/experimental_log.md`: hand off to `experiment`, or append a `## Run <id> (<date>)` section yourself in the log format of [../shared/workspace.md](../shared/workspace.md) with the numbers exactly as the user gave them and the artifact path they named, show it, and get a yes. A run that hasn't finished stays an `[INSERT: ...]` placeholder until it is logged; if it fails or is inconclusive, that point switches to (b).

5. **Revision plan** → `research/reviews/revision_plan.md` ([revise/points.md](revise/points.md) has the layout): the response rules from step 2 with URL and date; then one line per atomic paper edit, with its point ID(s), the change, the place in `main.tex` (section and label), the commitment status, and `pending`; then the out-of-scope list (points that trigger no edit, with the reason). **Show the plan and get a yes before editing anything.** Edit only what the yes covers.

6. **Snapshot and edit:**
   ```
   cp research/paper/main.tex research/paper/main_pre_revision_vN.tex
   ```
   (If that file exists, stop and ask: never overwrite a snapshot.) Then make the planned edits in `research/paper/main.tex`, one plan line at a time, marking each `done` in `revision_plan.md` and recording `tex: main.tex:<line>` in the point's `edits`.
   - Numbers only from the log; citations only from `refs.bib` (a new reference goes through `cite` or `survey` first).
   - Narrowed claims use the wording the evidence supports; limitations added where the venue allows.
   - A misunderstanding still gets a small text fix where the paper invited it.
   - Keep the anonymity rules of the stage: no "as Reviewer 2 suggested", no mention of the earlier submission in a double-blind revision.

7. **Recompile and gate:**
   ```
   python3 SKILL_DIR/scripts/po_tools.py compile research/paper main.tex
   python3 SKILL_DIR/scripts/po_tools.py gates research/paper main.tex research/experimental_log.md --page-limit <N>
   ```
   (`--camera-ready` only for a de-anonymized final version.) Resolve every flag as `write` does: `decimals_not_found_in_log` traced or removed, `cite_keys_missing_from_bib` fixed, `anonymity_flags` and `review_mode_flags` cleared, `page_limit_status` `ok`. If over the page limit, shrink in this order: conclusion → hedging in the abstract and introduction → marginal figures to the appendix → proof or derivation details to the appendix → related-work prose to a compact table. Never delete experiments or citations to fit. List any leftover `\todo{}` or red text: `grep -n "\\\\todo\|\\\\textcolor{red}" research/paper/main.tex`. Show the user the change: `diff -u research/paper/main_pre_revision_vN.tex research/paper/main.tex` (or `latexdiff`, if installed and the venue wants a diff PDF).

8. **Locate every change in the revised PDF:**
   ```
   pdftotext -layout research/paper/main.pdf -
   ```
   Find each edited passage; record `pdf: "p.<page> l.<line>"` (line numbers only if the template prints them), plus the section, table, figure or equation number, in the point's `edits`. If a location can't be found, use the section name; never invent a line number.

9. **Draft `research/reviews/rebuttal.md`** following [revise/rebuttal.md](revise/rebuttal.md): pick the response mode per point (the first that applies), answer directly, ground the answer in the paper or the log, cite where each change is, and lay it out for the venue (one shared document, per-reviewer threads, or a one-page PDF). Results the user committed to but hasn't logged yet are `[INSERT: <what goes here>]`, never a number. Paste-ready blocks go between `<!-- paste:<id> -->` and `<!-- /paste -->`.

10. **Count check and lints.** Count every paste block against the limit from step 2:
    ```
    python3 - research/reviews/rebuttal.md <<'EOF'
    import re, sys
    t = open(sys.argv[1], encoding="utf-8").read()
    for name, body in re.findall(r"<!-- paste:(\S+) -->\n(.*?)<!-- /paste -->", t, re.S):
        body = body.strip()
        print(f"{name}: {len(body)} chars, {len(body.split())} words")
    EOF
    ```
    Over the limit: compress in the order in [revise/rebuttal.md](revise/rebuttal.md); never drop a critical or major answer, and if it still doesn't fit, tell the user. For a one-page PDF rebuttal, compile it (`python3 SKILL_DIR/scripts/po_tools.py compile research/reviews/rebuttal_pdf rebuttal.tex`) and check `pdfinfo research/reviews/rebuttal_pdf/rebuttal.pdf` shows `Pages: 1`. Then run the lints, the three gates (provenance, commitment, coverage) and the hostile-AC stress test in [revise/rebuttal.md](revise/rebuttal.md), with at most one fix round.

11. **Worklog and report.** Append to `research/reviews/worklog.json`:
    `{round: N, date, mode: "revise", addressed: [point ids], actions_taken: [{point, edit, tex, pdf}], scores_before: null, scores_after: null, decision: "<readiness label>", plan_approved: "<date>", commitments: {<point id>: "a|b|c"}, limits: {url, fetched, limit}}`.
    Reply briefly: points by class and status, edits made with locations, the gates result, the character count against the limit, every `[INSERT: ...]` and `needs_user_input` item, and the readiness label (`ready_to_submit` / `draft_with_placeholders` / `needs_author_input` / `blocked`). Remind the user that posting the response is their action, then the reminder line from [../shared/grounding.md](../shared/grounding.md) §7.

On a follow-up round, append the new comments verbatim (step 1), link each new concern to existing IDs, and draft only the delta reply. Concede where the reviewer is right; stop arguing where there is no new evidence.

## Outputs

- `research/reviews/comments_vN.md`: the reviews, verbatim
- `research/reviews/points.json`: atomic points with class, severity, action, commitment, status and edit locations
- `research/reviews/revision_plan.md`: response rules, planned edits, out-of-scope list
- `research/paper/main_pre_revision_vN.tex`: the snapshot before editing
- `research/paper/main.tex`, `research/paper/main.pdf`: revised and recompiled (only after the plan's yes)
- `research/reviews/rebuttal.md`: the point-by-point response with paste-ready blocks
- `research/reviews/rebuttal_pdf/`: only for venues that want a PDF rebuttal (the official template plus `rebuttal.tex`)
- `research/experimental_log.md`: appended only with results the user supplied and confirmed
- `research/reviews/worklog.json`: one entry appended

## Quality gates

Before handing back, check each and fix what fails:

- [ ] **Verbatim:** every `quote` in `points.json` appears exactly in `comments_vN.md`; no reviewer text was invented or reworded.
- [ ] **Coverage:** every point ends `answered`, `deferred` (with a reason the user approved) or `needs_user_input`; each appears in `rebuttal.md`; repeated concerns are cross-referenced.
- [ ] **No unapproved promises:** every promise in `rebuttal.md` is `already_done`, `approved_for_rebuttal` or `future_work_only`; every missing-experiment point is a logged result, an honest scoping, or a question to the user.
- [ ] **No invented numbers:** every number in `rebuttal.md` and the revised paper is in `experimental_log.md` or quoted from the reviews; results not yet logged are `[INSERT: ...]`. `po_tools.py gates` shows no `decimals_not_found_in_log`.
- [ ] **Plan ↔ rebuttal:** every change the rebuttal mentions is a `done` line in `revision_plan.md` with a location, and every `done` line is mentioned in the rebuttal.
- [ ] **Locations real:** every cited section, table, figure, equation, page or line exists in the revised PDF text; no line numbers made up.
- [ ] **Paper still passes:** `compile` exits 0; `gates` exits 0 or every remaining flag is explained; anonymity kept for the stage; snapshot saved.
- [ ] **Within limits:** the count check passes for every paste block (or the user was told it doesn't fit); format rules respected (text only, no links, one page, as fetched).
- [ ] **Tone:** direct, polite, not submissive or evasive; no arguing from time, money or convenience.
- [ ] **Readiness label** given; any open point forbids `ready_to_submit`. The §7 reminder given once.

## Hand-offs

- `experiment`: to log a result the user supplies, or to plan a run the user commits to.
- `figures`: for a figure a reviewer asked to fix or add, from logged numbers only.
- `cite`: to verify a reference a reviewer suggested before it is cited; to audit claims after large edits.
- `review`: a fresh simulated review of the revised PDF before submitting the response or the camera-ready.
- `polish`: for wording, after the content is settled (rerun the gates and the count check afterwards).
- `write`: for a larger rewrite (a resubmission to another venue), using `fixes_vN.md` and `points.json` as input.
- Interop ([../shared/interop.md](../shared/interop.md)): if ARS `/ars-revision-coach` is installed, offer it for a revision roadmap and response-letter skeleton; ask first, give it `comments_vN.md` and the PDF path, and bring anything back through this mode's rules (verbatim quotes, logged numbers, approved promises only). Record the hand-off in the worklog entry.

## Environment notes

- **Claude Code:** compiles locally if LaTeX is installed; `pdftotext` and `pdfinfo` come with poppler. The user posts the response on OpenReview, CMT or the venue's system themselves: never post, upload or email anything for them ([../shared/grounding.md](../shared/grounding.md) §6).
- **Claude app:** fine for planning and the rebuttal text; the user pastes or uploads the reviews and the PDF. LaTeX is usually missing: try `apt-get install -y latexmk texlive-latex-extra texlive-publishers poppler-utils`; if refused, deliver the edited `main.tex` and say the PDF locations must be checked after compiling elsewhere (cite sections, tables and figures instead of page/line until then). Offer the `research/` files as downloads.
- **Other agents:** same as Claude Code; without a web tool, ask the user for the response limits and format.
- On Windows, `python3` may be a Store alias: use `python` or `py -3` ([../shared/environments.md](../shared/environments.md)).

## Sources

- `wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/rebuttal/SKILL.md` (MIT): verbatim intake, atomized issue board, provenance/commitment/coverage gates, revision-plan checklist, venue layouts, per-point prose pattern, follow-up rounds (marked in [revise/points.md](revise/points.md) and [revise/rebuttal.md](revise/rebuttal.md)).
- `wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/resubmit-pipeline/SKILL.md` (MIT): the post-edit anonymity scan, leftover-marker scan and page-shrink order.
- `JeanDiable/academic-research-plugin@035709c:skills/rebuttal/SKILL.md`, `references/rebuttal_guidelines.md` (MIT): response-mode decision tree, character budget and compression order, lints, stress test, `[INSERT: ...]` placeholders, the fallback limits table (marked, together with the ARIS marker where the two overlap).
- `Galaxy-Dawn/claude-scholar@a37613c:skills/nature-response/SKILL.md`, `references/action-mapping.md`, `references/qa-checklist.md`, `references/comment-taxonomy.md`, `references/difficult-cases.md`, `references/source-basis.md` (MIT): IDs and tracker, action labels, readiness labels, QA gate, out-of-scope and conflicting-reviewer handling, venue instructions first (action labels and QA gate marked).
- `Galaxy-Dawn/claude-scholar@a37613c:skills/review-response/SKILL.md`, `references/review-classification.md`, `references/response-strategies.md` (MIT): the upstream classes mapped onto this mode's four, evidence anchors, the CVPR one-page note.
- Written fresh: the four-class taxonomy and its mapping table, the user-commitment step and its three options, logging supplied results before use, actually editing and recompiling the paper with a snapshot and gates, locating each change in the revised PDF, the run-time lookup of response rules, the paste-block count check, the `points.json` and `rebuttal.md` layouts, and the worklog entry.

Full notes: `docs/dev/sources.md` in the repository.
