# review: comment anatomy, claim–evidence matrix and checklist

Used by the domain expert and the methods skeptic ([personas.md](personas.md)); the AC checks that the checklist was covered. Everything is judged from the PDF text only.

## Comment anatomy

<!-- adapted from K-Dense-AI/scientific-agent-skills@4c84072:skills/peer-review/assets/review_scaffold_template.md (MIT) -->
Every major and minor comment has five fields. A comment that can't name a location in the PDF text is dropped.

| Field | What goes in it |
|---|---|
| `location` | `p.4 l.212`, `Sec. 3.2`, `Table 2`, `Fig. 3`, `Eq. 5`, or two locations for an inconsistency |
| `observation` | What the text says or shows, neutrally |
| `evidence` | The criterion or the contrasting evidence: a number elsewhere in the paper, a missing standard element, a verified reference |
| `why_it_matters` | Which claim or interpretation it affects |
| `requested_action` | The minimum change: clarify, reframe or narrow a claim, add an analysis of existing results, add an experiment (only when a central claim needs it) |

Each comment also carries `id` (`EXP.W1`, `SKP.M2`, `SKP.m4` …), `kind` (`major` / `minor`), `severity` (`critical` / `important` / `minor`) and `label`:
- `not_reported`: the PDF doesn't say. Never assume it was or wasn't done.
- `possible_problem`: a design or analysis choice that could bias the result.
- `inconsistency`: two locations in the PDF contradict each other (give both).

Comments meant for the AC only (e.g. a suspected anonymity breach, a possible dual-submission) go in `confidential_to_ac`, stated as observable evidence plus uncertainty, never as an accusation.

## Claim–evidence matrix

<!-- adapted from K-Dense-AI/scientific-agent-skills@4c84072:skills/peer-review/assets/claim_evidence_matrix_template.csv (MIT) -->
One row per principal claim (the abstract's and the contribution list's claims at least):

| Column | Values |
|---|---|
| `claim_id` | `C1 …` |
| `claim` | Quoted or closely paraphrased, with its location |
| `claim_type` | `performance`, `efficiency`, `generality`, `novelty`, `mechanism/explanation`, `resource` (a dataset, model or tool) |
| `evidence_ids` | The tables, figures and sections offered as support |
| `support_level` | `supported`, `partly_supported`, `unsupported`, `not_assessed` |
| `alignment_issue` | What's missing between claim and evidence (e.g. "one dataset, claim says 'across languages'") |
| `verdict` | `keep`, `weaken`, `revise`, `remove` |
| `suggested_wording` | For `weaken`/`revise`: the claim the current evidence does support |
| `requested_action` | As in the comment anatomy |

Every row that isn't `supported` becomes at least one fix in `fixes_vN.md`.

## Checklist

Answer each item `yes` / `no` / `not_reported` / `n/a` with a location. Each `no` or `not_reported` that matters becomes a comment.

**Claims vs evidence**
- Every principal claim has a matrix row; the title and abstract claim no more than the body shows.
- "State of the art", "first", "significantly better", "generalizes" are backed by exactly that evidence; "significant" comes with a named test.
- Comparisons with papers that weren't run as baselines are framed as related work, not wins.

**Baselines**
- The baselines are the ones the subfield would expect and are current for the paper's date.
- Comparisons are fair: same data, same tuning effort, comparable compute or parameter budget, stated.
- Baseline numbers taken from other papers are marked as such, with the same evaluation setup.

**Ablations**
- One ablation per claimed component; the full model and each ablation use the same protocol.
- Negative or null ablation results are reported, not omitted.
- Sensitivity to the key hyperparameters is shown, or its absence is a limitation.

**Statistics**
- Number of runs or seeds per number; what the error bars or ± mean (SD, SE, CI).
- Differences smaller than the run-to-run spread aren't called improvements.
- Claims of "no difference" or "equivalent" come with an interval, not only a non-significant test.
- More than one dataset where the claim is general; failure cases or error analysis shown.

**Reproducibility**
- Hyperparameters and how they were chosen (on which split); training procedure; data splits, sizes, versions and preprocessing.
- Compute: hardware, hours; seeds; library versions.
- Code and data availability as the PDF states it. The review never says results were reproduced: nothing was run.

**Limitations**
- A limitations section or paragraph exists where the venue allows or requires one (ARR requires it).
- The stated limitations are the real ones the matrix found, not only generic ones.

**Ethics** (ML-specific items written for this kit)
- Dataset licenses and terms of use for every dataset used or released; scraped data respects the source's terms.
- Personal data: PII in scraped text or images, consent, de-identification.
- Human annotators or participants: pay, consent, IRB or equivalent approval where applicable.
- Model or data release risks: dual use, harmful generations, bias across groups or languages, and what mitigation is described.
- Environmental cost for large training runs, where the venue asks for it.
Concerns are written as what the PDF shows plus uncertainty. Set `Ethical Concerns` (or the venue's ethics flag) only for a concrete issue, never as a default.

**Presentation (brief)**
- Each figure and table is referenced and readable; units and metric directions given.
- Notation and acronyms defined at first use; the method can be followed without the appendix.
