# kaggle: file templates and standing rules

Skeletons for the four files in `research/kaggle/<competition>/`, the code-competition flow, and the rules that apply at every step. Dates are absolute and in UTC. Every number names its artifact ([../../shared/grounding.md](../../shared/grounding.md)); unknowns stay `TODO(research-kit): ...`.

## Standing rules

<!-- adapted from NVIDIA/nvidia-kaggle@2b78cf2:skills/nvidia-kaggle-skill/SKILL.md (MIT) -->
- Credentials live in the user's environment (`~/.kaggle/kaggle.json` or environment variables). Check that they exist before a CLI call; never print, log, echo or commit them, `kaggle.json` or a `.env`.
- Ask before every submission, dataset upload and change of a dataset to public: each submission spends a daily slot, and uploads have outside effects.
- Accepting the competition rules belongs to the user. For private or restricted content, ask the user for access; never work around a restriction.
- Keep API retries bounded. Evidence that couldn't be fetched is labelled unavailable, not filled in.

## `context.md`

```markdown
# <Competition title> (<slug>)
https://www.kaggle.com/competitions/<slug>, read YYYY-MM-DD

## Overview
Task, input, target, prediction unit, submission format (columns, rows).

## Rules (from the user's reading of the rules page, YYYY-MM-DD)
| rule | answer | quote or section |
|---|---|---|
| External data allowed? Conditions (public, free, posted in forum)? | | |
| Pretrained models / external APIs allowed? Licenses? | | |
| Private sharing outside the team | prohibited | |
| Team size limit; merger deadline | | |
| Daily submission limit; final submissions | | |
| Code competition? Runtime, GPU, internet, output file | | |
| Data license / allowed uses | | |
| Winner obligations | | |

## Metric
Exact definition (formula, averaging, weights, clipping, ties). Local implementation: `<code_dir>/src/metric.py`. Checks: perfect = <value>, sample_submission = <value> (file), toy case = <value>.

## Timeline (UTC)
Start, entry deadline, merger deadline, final submission deadline.

## Data
Files and sizes (`kaggle competitions files <slug>` output saved to <path>), columns, target distribution, group and time columns, train/test overlap of ids and dates.
```

## `cv.md`

```markdown
# CV: <slug>

## How the test set seems to be drawn
<random | unseen groups (column) | later period | stratified>, because: <evidence>.

## Scheme
<GroupKFold k=5 on user_id | time folds | StratifiedKFold>, seed <s>, folds file `<code_dir>/folds/folds.csv`. Fixed on YYYY-MM-DD; never regenerated.

## Leakage audit
Features checked, target encoding inside folds, adversarial validation AUC <value> (`<file>`).

## CV ↔ LB
| run | CV mean ± std (file) | public LB (submissions file) |
|---|---|---|
Pearson <r>, Spearman <rho>, n = <pairs> (computed by <script>, YYYY-MM-DD).
```

## `log.md`

One entry per run, appended, never rewritten. Numbers are copied from the named files.

```markdown
## Run r07 (YYYY-MM-DD)
- Change from r05: ...
- Code: <repo>@<commit>, config: <path>; folds: folds/folds.csv
- CV: <mean> ± <std> over 5 folds; per fold ...  (oof/r07_cv.json)
- OOF: oof/r07.csv
- Submitted: yes, YYYY-MM-DD HH:MM UTC, subs/r07.csv, user confirmed; public LB <score> (subs/submissions_YYYY-MM-DD.csv)
- Error analysis: ...
- Next: ...

## Sources
| what | link | author | read on | license | used for |
|---|---|---|---|---|---|

## Final selection (YYYY-MM-DD)
Submission 1: <run>, reason. Submission 2: <run>, reason.
```

When citing public work, follow these rules:
<!-- adapted from NVIDIA/nvidia-kaggle@2b78cf2:skills/nvidia-kaggle-skill/research-brief.md (MIT) -->
- Votes show attention, not rank. A score in a notebook title is the author's claim until it is reproduced; label it "claimed".
- Cite only material actually read, with its real link.
- A ladder from baseline to strong to top approach has a source on every rung; a missing score is written as missing.
- Plots (2-4, each with a one-line takeaway): every plotted number traces to data gathered here; measured scores and claimed scores look different; labels are readable names, not ids; show score distributions, not popularity.

Optional per-competition knowledge note (for a past competition similar to this one, in the Sources section or a separate note):
<!-- adapted from Galaxy-Dawn/claude-scholar@a37613c:skills/kaggle-learner/SKILL.md (MIT) -->
- Brief: task, data scale, metric.
- Top solutions: rank, team, a one-line approach each.
- 3-6 key techniques per solution, with the implementation details that matter.
- Pitfalls the solutions report.
- Source links and the date read.

## `writeup.md`

```markdown
# <Competition>: our solution (private LB <rank or score> from <file>, YYYY-MM-DD)

## Problem and metric
## Validation
Scheme and why; CV ↔ LB correlation (n, from cv.md).
## What worked
| change | CV (file) | public (file) | private (file) |
|---|---|---|---|
## What didn't work
## Final submissions
What was chosen, why, and how each did on the private LB.
## Compute
GPU type, hours, Kaggle quota used.
## Sources and credits
Public notebooks, discussions, datasets and models used, with links and licenses.
## Code
Released only as the rules allow (link, license) or "not released".
```

Keep claims to what was run: "X improved CV by 0.004 on our folds", not "X is the best approach".

## Code competitions

<!-- adapted from NVIDIA/nvidia-kaggle@2b78cf2:skills/nvidia-kaggle-skill/kernel-setup.md (MIT) -->
Local reproduction layout in `<code_dir>`: `input/` (data, mirroring `/kaggle/input/...`), `tmp/`, `src/`, `working/` (outputs, mirroring `/kaggle/working/`). `kernel-metadata.json` is the authoritative list of inputs; a small link script maps `/kaggle/input/<source>` paths to `input/<source>`. A README records each input source, its local path and status, and the notebook's GPU and internet settings. Dependencies are listed in `requirements.txt` for the user to install; the mode doesn't install them.

`kernel-metadata.json` (create with `kaggle kernels init -p <dir>`; verify the fields with `kaggle --help` and the Kaggle API docs):

```json
{
  "id": "<username>/<notebook-slug>",
  "title": "<Notebook Title>",
  "code_file": "notebook.ipynb",
  "language": "python",
  "kernel_type": "notebook",
  "is_private": true,
  "enable_gpu": true,
  "enable_internet": false,
  "competition_sources": ["<slug>"],
  "dataset_sources": [],
  "model_sources": []
}
```

Flow, each step shown to the user first, the submit step only after a yes:
1. `kaggle kernels push -p <dir>`: uploads and runs a new version.
2. `kaggle kernels status <username>/<notebook-slug>`: poll with a bounded number of checks. If the run failed, report the status and the log (`kaggle kernels output <username>/<notebook-slug> -p <dir>`); don't retry automatically.
3. Submit the version's output file (a file name inside `/kaggle/working/`, e.g. `submission.csv`), from the notebook's page on the website or with `kaggle competitions submit <slug> -k <username>/<notebook-slug> -v <version> -f submission.csv -m "<msg>"` (verify with `kaggle --help`; older CLIs can't submit notebooks).
4. Poll the submissions list and log the score with its file, as in the main mode.
