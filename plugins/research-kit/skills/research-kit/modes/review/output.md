# review: `review_vN.json` and `fixes_vN.md`

## `research/reviews/review_vN.json`

One JSON object. The base fields come first and keep the names, order and scales of `write`'s refinement review ([../write/refine.md](../write/refine.md)), so `refine_v<N>.json` and `review_vN.json` can be compared. They hold the AC's reconciled values.

```json
{
  "Summary": "...",
  "Strengths": ["..."],
  "Weaknesses": ["..."],
  "Originality": 3, "Quality": 2, "Clarity": 3, "Significance": 2,
  "Questions": ["..."],
  "Limitations": "...",
  "Ethical Concerns": false,
  "Soundness": 2, "Presentation": 3, "Contribution": 2,
  "Overall": 5,
  "Confidence": 4,
  "Decision": "Reject",

  "version": 2,
  "date": "2026-12-03",
  "disclaimer": "Simulated review. Scores are a heuristic for ranking fixes, never a prediction of acceptance.",
  "paper": {"pdf": "research/paper/main.pdf", "pages": 9, "references_start_page": 9, "line_numbers": true},
  "venue": {
    "name": "ACL Rolling Review", "year": 2027, "track": "long",
    "form": {
      "form_source": "venue",
      "form_urls": ["https://aclrollingreview.org/reviewform"],
      "fetched": "2026-12-03",
      "fields": [{"name": "Soundness", "type": "score", "scale": "<as printed>", "labels": {}}]
    }
  },
  "isolation": "subagents",
  "neutral_map": {"question": "...", "data": "...", "method": "...", "baselines": ["..."], "metrics": ["..."],
                  "claims": [{"id": "C1", "text": "...", "location": "p.1 l.18"}]},
  "personas": {
    "domain_expert": {"raw": "<verbatim output>", "venue_form": {"Soundness": 3}, "base": {"Overall": 6},
                      "comments": [], "missing_related_work": [{"title": "...", "lookup_status": "verified"}]},
    "methods_skeptic": {"raw": "<verbatim output>", "venue_form": {}, "base": {}, "comments": [],
                        "claim_evidence_matrix": [], "checklist": {}, "memo": "<~200 words, verbatim>"},
    "area_chair": {"raw": "<verbatim output>", "rulings": [
                     {"id": "AC.1", "from": ["SKP.memo", "EXP.W2"], "point": "...", "ruling": "still_unresolved",
                      "location": "Table 2", "severity": "critical", "fix": "..."}],
                   "disagreements": [], "uncovered_claims": [], "venue_form": {}, "score_reasons": {},
                   "meta_review": "...", "readiness": "needs moderate revision"}
  },
  "comparison": {"previous": "review_v1.json", "score_changes": {}, "explained_by": [], "side_by_side": null},
  "fixes": "research/reviews/fixes_v2.md",
  "interop": []
}
```

Rules:
- `Decision` is kept for compatibility only: the simulated reviewer's lean on the rubric. The reply never repeats it as a forecast.
- `venue_form` objects use the field names exactly as fetched; for the generic form, they repeat the base fields plus `Reproducibility`.
- A score with no evidence in the text is `null` with a note in `score_reasons`, never 0.
- `comments` entries have the fields in [checklist.md](checklist.md); `claim_evidence_matrix` rows have its columns.
- `raw` fields are the personas' outputs exactly as returned. When a field differs from its raw text, the raw text wins.
- `side_by_side`, when run, is `{runs: [{order: "old-new", better: "new"}, {order: "new-old", better: "new"}], result: "new" | "old" | "tie"}`.
- `interop` lists hand-offs, e.g. `{"skill": "/ars-reviewer", "date": "...", "output": "<where the user saved it>"}`.

## `research/reviews/fixes_vN.md`

```markdown
# Fix list v<N> (<date>), from review_v<N>.json
Simulated review on <venue form URL, fetched YYYY-MM-DD | generic fallback form>.
Scores are a heuristic for ranking fixes, never a prediction of acceptance.
```

<!-- adapted from Galaxy-Dawn/claude-scholar@a37613c:skills/paper-self-review/references/FINAL-VERDICT.md (MIT) -->
Then a short header:
- **Readiness:** `ready with minor edits` | `needs moderate revision` | `not ready` (the AC's bucket).
- **Top 3 blocking issues:** one line each, with their fix IDs.
- **Top 3 polish issues:** one line each.
- **Missing evidence or citations:** what the paper needs that isn't in it.
- **Figure and table risks:** unreadable, unreferenced, inconsistent with the text, no error bars.

Then three sections, in this order: `## Must-fix`, `## Should-fix`, `## Could-fix`.

- **Must-fix:** `critical` points ruled `still_unresolved` or `partially_answered`; `important` points `still_unresolved`; matrix rows `unsupported` for a principal claim; anonymity or format breaches.
- **Should-fix:** other `important` points; `partly_supported` claims; missing reproducibility details.
- **Could-fix:** `minor` points, presentation, typos.

Each item:

```markdown
- [ ] **F3. Narrow the generality claim** (from AC.2, SKP.M1, matrix C2; Abstract l.9, Sec. 5)
  - Problem: the abstract claims results "across languages"; Table 3 covers English only.
  - Minimum fix: reframe. Scope the abstract and Sec. 5 to English, add the language gap to Limitations.
  - Evidence that would resolve it: results on at least one more language with the same protocol.
  - Evidence status: needs new run: ask the user (no non-English run in experimental_log.md).
```

`Evidence status` is one of: `in log: <run id or section>` (report it now), `derivable: <formula over log numbers>` (compute it in code, show the code), `needs new run: ask the user`, `text only` (clarification, no evidence needed), or `user decision` (e.g. a disagreement with the reviewer's reading). A number appears in a fix item only if it is quoted from the paper or the log.
