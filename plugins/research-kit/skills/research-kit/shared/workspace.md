# The workspace contract

All modes share one folder, `research/`, at the root of the user's project, so their outputs chain together: `idea` → `survey` → `experiment` → `figures` → `write` → `cite` → `review` → `revise` → `polish`.

```
research/
  brief.md               project one-pager: question, scope, venue, deadline, compute, cutoff   (idea)
  ideas.md               candidate ideas with scores                                            (idea)
  proposal.md            the chosen proposal                                                    (idea)
  idea.md                method and contributions: the input to write                           (idea / user)
  experimental_log.md    setup, hardware, seeds, EVERY number, ablations, failures              (experiment)
  lit/
    query_plan.md        scope, inclusion/exclusion criteria, queries, sources, years           (survey)
    search_log.jsonl     one line per search (search.py --log, or web searches logged by hand)  (survey / idea)
    candidates.json      every candidate paper with its screening decision                      (survey)
    registry.json        verified papers only: the input to po_tools.py bib                     (survey / cite)
    survey.md            the written survey                                                     (survey)
    related_work.md      related-work draft                                                     (survey)
    taxonomy.md          the taxonomy and gap analysis                                          (survey)
    notes/<id>.md        deep-reading notes, one per paper (+ <id>_impl.md, optional plan)      (read)
    src/<id>/            downloaded paper source/PDF for reading (data only, never executed)  (read)
  refs.bib               single source of truth for citations                                   (survey / cite)
  citation_map.json      key -> title, year, authors, venue, abstract                           (survey / cite)
  experiments/           plan.md, configs/, scripts/, analysis/                                 (experiment)
  figures/               final figures (vector PDF + PNG preview), plan.md, info.json           (figures)
  figures_src/           one script per figure                                                  (figures)
  paper/                 the LaTeX project (main.tex, references.bib copy, figures/,            (write / revise)
                         main_v<N>.tex and main_pre_revision_v<N>.tex snapshots)
  reviews/
    review_vN.json       simulated review, round N                                              (review)
    fixes_vN.md          prioritized fix list for review N                                      (review)
    cite_audit.md        reference verification and claim-evidence audit                        (cite)
    comments_vN.md       the real reviewers' comments, as received                              (revise / user)
    points.json          atomic review points with class and status                             (revise)
    revision_plan.md     what will change, where, and why                                       (revise)
    rebuttal.md          point-by-point response                                                (revise)
    rebuttal_pdf/        LaTeX for venues that want a one-page PDF rebuttal                     (revise)
    worklog.json         one entry per round of any mode that edits the paper                   (write / review / revise / cite / polish)
  polish/                <stem>.proposed.<ext>, <stem>.diff, <stem>.changes.md                  (polish)
  datasets/<name>/       datasheet.md guidelines.md splits.md card.md                           (dataset)
  kaggle/<competition>/  context.md cv.md log.md writeup.md                                     (kaggle)
```

## Rules

1. **Each mode states exactly what it reads and writes.** It touches nothing else.
2. **Never overwrite a file the user wrote without saying so first.** If a file exists, read it, then either append, or show what will change and get a yes. When in doubt, write a new version (`proposal_v2.md`) instead.
3. **Never delete anything.** Superseded files are renamed with a version suffix or left in place.
4. **Create folders lazily.** A mode creates only the paths it writes. If `research/` doesn't exist, create it and say so.
5. **Mark synthetic or placeholder content.** Anything that is not real (examples, mock data) starts with `SYNTHETIC EXAMPLE: not real results.`
6. **Dates are absolute** (`2026-12-02`), never "today" or "last week".

## File formats

**`brief.md`**: headed fields, one per line, so any mode can read them:

```markdown
# Brief: <project title>
- Question: ...
- Scope: ...            (tasks, languages, datasets in and out of scope)
- Venue: ...            (target venue and year, or course / competition)
- Deadline: YYYY-MM-DD
- Compute: ...          (e.g. one 16 GB GPU, 40 GPU-hours)
- Research cutoff: YYYY-MM   (papers from this month on are concurrent work)
- Team: ...             (optional; never put names in a double-blind paper)
```

**`lit/search_log.jsonl`**: one JSON object per line. `search.py --log` writes `{ts, source, query, from, to, max, n_results, results[{title, year, ids}]}` or `{..., error}`. Searches done with a web search tool are logged by hand in the same shape with `"source": "web"` and the URLs found.

**`lit/candidates.json`**: a list of `{title, year, source, ids, query, decision: "keep"|"drop", reason, status}`, where `status` is the `po_tools.py lookup` result (`verified`, `check`, `not found`).

**`lit/registry.json`**: a list of verified papers `{title, year, authors, venue, journal?, doi?, arxiv_id?, abstract, found_in_section, reason, citation_key?}`. `po_tools.py bib research/lit/registry.json research --bib refs.bib` turns it into `refs.bib` + `citation_map.json` and writes the keys back.

**`experimental_log.md`**: one section per run, appended, never rewritten:

```markdown
## Run <id> (YYYY-MM-DD)
- Purpose / hypothesis:
- Code: <repo>@<commit>, config: <path>
- Data: <dataset, split, version>
- Hardware: <GPU, count, hours>
- Seeds: 13, 42, 1234
- Results: (table; each number followed by its artifact path, e.g. `runs/r12/metrics.json`)
- Failures / anomalies:
```

**`reviews/review_vN.json`**: the fields in `modes/review.md`. `reviews/worklog.json` is a list of `{round, date, mode, addressed, actions_taken, scores_before, scores_after, decision}`; a mode may add its own fields (e.g. `form_url`, `plan_approved`, `commitments`), and readers ignore fields they don't know.
