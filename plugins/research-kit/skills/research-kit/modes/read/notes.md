# read: the notes template

Layout for `research/lit/notes/<id>.md` and the optional `research/lit/notes/<id>_impl.md`. Every statement comes from the retrieved text; anything the paper doesn't say is written **not stated in the paper**. Shared rules: [../../shared/grounding.md](../../shared/grounding.md).

## Frontmatter

<!-- adapted from ultimatile/arxiv-skills@ade1336:skills/arxiv-doc-builder/references/output-format.md (MIT) -->
Every key is always present: unknown values are `null`, an empty list is `[]`. A filled `title` doesn't prove the metadata was fetched; `metadata_status` does.

```yaml
---
title: "<from the metadata>"
authors: ["<First Author>", "..."]
arxiv_id: "2106.09685"            # versionless; null if not on arXiv
version: "v2"                     # the exact version read
published: "2021-06-17"           # the paper's date (not the note's)
primary_category: "cs.CL"
categories: ["cs.CL", "cs.LG"]
doi: null                         # external (journal/conference) DOI only
arxiv_doi: "10.48550/arXiv.2106.09685"
journal: null                     # journal_ref or venue, if given
source_type: latex                # latex | html | pdf
metadata_status: ok               # ok | unavailable | not_requested
main_file: "main.tex"             # the LaTeX entry point read, or the PDF file name
read_on: "2026-12-03"
verification: null                # po_tools.py lookup status if checked: verified | check | not found
citation_key: null                # from registry.json once po_tools.py bib has run
abstract: "<from the metadata, verbatim>"
---
```

## Sections

Use these headings in this order. Keep each section short and factual; quote sparingly (a sentence or two at most) and paraphrase the rest.

**1. Problem.** The task, the setting and the gap the authors claim, with section pointers (`§1`). Label claims taken only from the abstract as *(abstract)*.

**2. Contributions (as claimed).** The authors' own list, marked as claims, not findings.

**3. Method.**
- One or two sentences on the core idea.
- Key equations copied from the LaTeX source, verbatim, as display math `$$ ... $$`, each with its location and label, e.g. `(Eq. 3, §3.2, \label{eq:lora})`. Add `\tag{3}` only when the printed number is known from the PDF or HTML; never guess a number.
- Symbol glossary: every symbol in those equations with its meaning as defined in the paper (cite where); paper-specific macros (`\newcommand`, `\DeclareMathOperator`) listed with their definitions instead of expanded.
- From a PDF: equations tagged *(from PDF; check against the original)*.

**4. Training details.** Objective, optimizer, learning rate and schedule, batch size, steps or epochs, regularization, initialization, precision, and anything about tuning: each with its source (`Tab. 7, App. B`), or **not stated in the paper**.

**5. Data.** Datasets with versions, splits and sizes, preprocessing, filtering, and license if stated. Data the authors created: how it was collected and whether it is released.

**6. Results.** The main table(s), numbers copied character for character from the source, never rounded or recomputed:

| setting | metric | value | where |
|---|---|---|---|
| <dataset, model> | <metric ↑/↓> | <as printed> | Tab. 2, §4.1 (`\label{tab:main}`) |

Copy what bold or underline means in the paper's own caption. Note the number of runs or seeds and the error bars if stated; otherwise "single run? not stated in the paper". Figures that were not extracted: `**Figure 3:** <caption> [not extracted; see PDF p. 6]`.

**7. Limitations.** Two lists, kept apart:
- *Stated by the authors* (with section pointer);
- *Our observations* (e.g. "only English", "no seeds reported", "baseline X tuned less"), each tied to something in the text.

**8. Reproduction checklist.** One row per item; status is `reported`, `inferred` (say from what) or `not stated in the paper`. Search the appendix and supplementary material before writing "not stated".

| item | value | where | status |
|---|---|---|---|
| code release (URL) | | | |
| checkpoints / weights | | | |
| datasets and splits | | | |
| preprocessing | | | |
| model size (parameters) | | | |
| optimizer and its settings | | | |
| learning rate and schedule, warmup | | | |
| batch size (and accumulation) | | | |
| steps / epochs | | | |
| sequence length or image resolution | | | |
| regularization (dropout, weight decay) | | | |
| seeds / number of runs | | | |
| hardware (GPU type, count) | | | |
| compute budget (GPU-hours, wall time) | | | |
| evaluation protocol (metric script, decoding settings) | | | |
| hyperparameter search (ranges, how chosen) | | | |

End with **What's missing to reproduce:** the `not stated` rows that matter most, and a rough feasibility note on the user's compute from `research/brief.md` if present (labelled an estimate).

**9. Relevance to our work.** Only if `research/brief.md` or `research/idea.md` exists: how this paper relates (baseline, component, competitor, background), one or two lines.

**10. Open questions.** What the paper leaves unclear, ambiguities in the method, and experiments it doesn't run. Questions, not claims.

**11. References worth reading.** Up to 5 papers from its reference list, by title and year as printed. They are unverified until checked with `po_tools.py lookup`; say so.

## `research/lit/notes/<id>_impl.md` (optional, on request)

An implementation plan built only from the notes and the source; gaps stay visible.

```markdown
# Implementation plan: <title> (<id>, <version>)
## Goal            (reproduce Table N row M / adapt the method to <our setting>)
## Components      (module → equation or section it implements → status: specified / underspecified)
## Data pipeline   (download, preprocessing, splits; license)
## Training loop   (objective, optimizer, schedule; every value from the checklist, with its status)
## Evaluation      (metric implementation, decoding settings, the number to match and where it is printed)
## Compute         (estimate for the user's GPU, labelled an estimate; what to cut if it doesn't fit)
## Unknowns        (every "not stated in the paper" item, with the default we'd try and why, marked ASSUMPTION)
## Milestones      (smoke test on a tiny subset → one full run → seeds → match the reported number within its stated variance)
## Existing code   (official or third-party repos found, with URLs; check their licenses before reuse)
```

Values the paper doesn't give are never written as if they were reported: they appear under Unknowns as `ASSUMPTION: <value> (<reason>)`.
