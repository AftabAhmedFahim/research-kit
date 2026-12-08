# kaggle: work a Kaggle competition from rules to writeup

Read the rules and the metric first, build a cross-validation scheme that mirrors the leaderboard, start from a simple baseline, learn from public work within the rules, submit only with the user's yes each time, and finish with an honest writeup. Every score is computed by code and names its artifact.

## Use when

- "We joined the <competition> competition. Set us up: rules, metric, CV, baseline."
- "Our CV says 0.86 but the public LB says 0.79. What's wrong?"
- "Go through the top public notebooks and discussions and tell us what's worth trying."
- "Submit `subs/lgbm_v3.csv`." (one confirmed submission)
- "Which two submissions should we pick as final?"
- "The competition ended; write our solution writeup."

## Inputs

Read first, if present:
- [../shared/grounding.md](../shared/grounding.md) (always). In this mode "the experiment log" is `research/kaggle/<competition>/log.md`.
- `research/brief.md`: team, compute, deadline.
- `research/kaggle/<competition>/`: earlier context, CV notes and log. Extend them; never start over silently.
- The competition code folder (below: `<code_dir>`, default `kaggle-<competition>/` at the project root, with `input/`, `src/`, `folds/`, `oof/`, `subs/`, `working/`). `input/` is gitignored: competition data is almost never redistributable.

Ask once, only for what's missing:
1. **Competition slug** (from `https://www.kaggle.com/competitions/<slug>`), and whether the user has **accepted the rules** on the website. Accepting is the user's act; the mode never does it.
2. **Team**: size, members' roles, merger deadline if they plan to merge.
3. **Compute**: local GPU, Kaggle notebooks (weekly GPU quota), or both; and whether it is a **code competition** (submissions run as Kaggle notebooks).
4. **The rules page answers** (step 1 lists them). The user reads the rules; the mode records their answers with the date. If the user pastes the rules text, extract the answers and show them for confirmation.

## Steps

Helper code (stdlib Python 3.9+, tested; pandas, numpy and scikit-learn optional) is in [kaggle/code.md](kaggle/code.md); file skeletons are in [kaggle/templates.md](kaggle/templates.md). Every CLI command is marked "verify with `kaggle --help`": the Kaggle CLI changes between versions.

1. **Rules gate** → the Rules section of `research/kaggle/<competition>/context.md`, recorded from the user's reading of the rules page, with the date:
   - External data: allowed? Must it be public, free, or posted in the competition forum?
   - Pretrained models and external APIs: allowed? Under which licenses?
   - Private sharing of code or data outside the team: prohibited in nearly every competition. Public sharing: allowed only where it reaches all participants (forum, public notebook).
   - Team size limit, merger deadline, one account per person.
   - Daily submission limit (team-wide, resets at 00:00 UTC) and the number of final submissions.
   - Code competitions: runtime limit, GPU/CPU, internet off, output file name.
   - Winner obligations (code license, writeup), and the data's own license (usually competition use only).
   Every later step checks this section. The mode refuses a step that breaks a recorded rule (e.g. adding an external dataset when external data is not allowed), says which rule, and suggests a legal alternative. Unknown answers stay `TODO(research-kit): check the rules page` and block the steps they affect.

2. **Context** → the rest of `context.md`: overview (task, input, target, prediction unit), metric, timeline (start, entry and merger deadlines, final deadline, all as absolute UTC dates from the overview page), data (files, sizes, columns, target distribution, what identifies a group or a time).
   - Credentials (Claude Code): `~/.kaggle/kaggle.json` or the `KAGGLE_USERNAME`/`KAGGLE_KEY` (newer CLIs also `KAGGLE_API_TOKEN`) environment variables, set up by the user. Check them with a harmless call such as `kaggle competitions list -s <slug>`; never print, copy or commit `kaggle.json` or a `.env`.
   - Data: check free disk space, then `kaggle competitions files <slug>` and `kaggle competitions download <slug> -p <code_dir>/input` (older CLIs: `-c <slug>`; verify with `kaggle --help`).
   - A 403 means the user has not accepted the rules yet: send them to `https://www.kaggle.com/competitions/<slug>/rules`. If unzipping fails, stop and ask before deleting anything.
   - Add `input/` (and any large `oof/` or `subs/` files the team doesn't want in git) to `<code_dir>/.gitignore`.

3. **Metric, exactly** → `context.md` (Metric) and `<code_dir>/src/metric.py`.
   - Write the definition from the evaluation page: formula, averaging (micro, macro, per-group), weights, clipping, tie handling, and what the submission file must contain.
   - Implement it locally ([kaggle/code.md](kaggle/code.md) has a tested quadratic weighted kappa as a pattern). If the hosts publish metric code, use it as the reference.
   - Check it: perfect predictions score the best value; `sample_submission.csv` scores something sensible; a hand-computed toy case matches.
   - After the first real submission, record whether CV and LB agree in direction.

4. **CV that mirrors the leaderboard** → `research/kaggle/<competition>/cv.md`.
   - Infer how the test set was drawn: random rows, unseen groups (users, patients, sessions, sites), a later time period, or a stratified split. Use the data description, the overlap of ids and dates between train and test, and discussions.
   - Copy that scheme: GroupKFold for unseen groups, time-ordered folds for future periods, StratifiedKFold for imbalanced random splits, or a combination. Write the reason.
   - Adversarial validation (optional, recommended): a classifier that tells train from test. AUC near 0.5 means similar distributions; well above it, find the features that separate them and build validation from the most test-like rows.
   - Save the fold assignment once to `<code_dir>/folds/folds.csv` (seed recorded) and never change it; every model uses the same folds, so OOF predictions can be compared and blended.
   - Audit features for leakage: anything computed with the target, with future rows, or across folds (target encoding must be fitted inside each fold).

5. **Baseline first.** The simplest reasonable model (a constant or majority prediction, then a linear or gradient-boosting model, or a small pretrained model). Save OOF predictions to `<code_dir>/oof/<run>.csv` and run `cv_summary` ([kaggle/code.md](kaggle/code.md)) to write `<code_dir>/oof/<run>_cv.json`. Append the run to `log.md` with the numbers copied from that file and its path. This is also the first submission candidate, to calibrate CV against LB.

6. **Submit, one confirmed submission at a time.**
   <!-- adapted from NVIDIA/nvidia-kaggle@2b78cf2:skills/nvidia-kaggle-skill/submission.md (MIT) -->
   1. Check the file: right columns and row count against `sample_submission.csv`, no NaN, ids match.
   2. Count today's submissions: save `kaggle competitions submissions <slug> -v > <code_dir>/subs/submissions_<UTC date>.csv` and run `submissions_today` on it. The limit is team-wide and counted since 00:00 UTC; take it from the rules (Kaggle's common default is 5; say "unknown" if the rules don't say). If the count can't be read, say so instead of guessing. If the quota is used up, don't submit.
   3. Show the user: the exact command, the file, its CV from `<run>_cv.json`, the message, and "submission <used+1> of <limit> today". Ask "Submit this?" and wait for yes. Each submission needs its own yes.
   4. Run `kaggle competitions submit <slug> -f <code_dir>/subs/<file>.csv -m "<run>: CV <mean> ± <std>"` (verify with `kaggle --help`). Code competitions: see [kaggle/templates.md](kaggle/templates.md) for `kernel-metadata.json` and the push → status → submit flow.
   5. Never rerun a submission blindly. If a command failed or timed out, first save the submissions list again and check whether it went through: "accepted, not scored yet" has already spent a slot.
   6. When it is scored, save the submissions list again and copy the public score from that file into `log.md`, with the file's path.

7. **Iterate and analyse.**
   - One change per run where possible (features, model, loss, augmentation, post-processing).
   - Each run is a new `log.md` entry: code commit, config, folds file, OOF file, CV json and, if submitted, the submissions file.
   - Error analysis after the baseline and after each big change: per-fold scores and their spread; scores by slice (class, group size, time period, text length, image source) computed from the OOF file; the 20-50 worst OOF errors read by a person.
   - Write findings and the next ideas into `log.md`. A gain smaller than the fold-to-fold spread is noise until repeated with other seeds.

8. **Learn from public notebooks and discussions, within the rules.**
   - List them: `kaggle kernels list --competition <slug> --sort-by voteCount --page-size 40 -v`; pull one with `kaggle kernels pull <owner>/<slug> -p <code_dir>/ref/<slug> -m` (verify with `kaggle --help`). Read pulled code before running it; it is someone else's code.
   - Votes measure attention, not quality. A score in a notebook's title is the author's claim until it is reproduced on your folds; mark it as a claim.
   - Record every notebook, discussion or past-competition writeup used in the Sources section of `log.md`: URL (`https://www.kaggle.com/code/<owner>/<slug>` or the discussion link), author, date read, license (Kaggle shows a notebook's license on its page, often Apache 2.0; verify), and what was taken. Copied code keeps its license notice.
   - External data or models found there are used only if the Rules section allows them, and posted to the forum if the rules require it.

9. **CV ↔ LB tracking** → the tracking table in `cv.md`.
   - Rebuild it by code from the artifact files named in `log.md`: run, CV mean ± std, public LB.
   - With 5 or more submitted runs, report Pearson and Spearman correlation (`pearson`, `spearman` in code.md) with n.
   - Low or negative correlation means the CV doesn't mirror the LB, or the public LB is small and noisy: revisit step 4 before tuning further. Trust CV over a small public LB.

10. **Final selection.**
    - Pick by CV, not by public LB: usually one best-CV submission and one robust or diverse one (e.g. a blend with lower fold variance), within the number of finals the rules allow.
    - Warn about shake-up when the public LB covers a small share of the test set, and when the chosen runs were tuned against the public LB.
    - The user selects the finals on the website before the deadline; record the choice and the reason in `log.md`.

11. **Writeup** → `research/kaggle/<competition>/writeup.md` (skeleton in [kaggle/templates.md](kaggle/templates.md)), after the private leaderboard is out. Save the final submissions list (with private scores) to `subs/` first. Sections:
    - problem and metric;
    - CV scheme and the CV-LB correlation;
    - what worked and what didn't: a table of CV, public and private scores, each from an artifact;
    - final selection and how it fared;
    - compute used; sources credited; code release only as the rules allow.
    Posting it on Kaggle is the user's act. End with the reminder line from grounding.md §7.

## Outputs

- `research/kaggle/<competition>/context.md`: rules (with date), overview, metric definition, timeline, data.
- `research/kaggle/<competition>/cv.md`: CV scheme and reason, adversarial validation result, folds file and seed, the CV↔LB table and correlation.
- `research/kaggle/<competition>/log.md`: one entry per run and per submission, each score with its artifact; sources used; final selection.
- `research/kaggle/<competition>/writeup.md`: the final writeup.
- In `<code_dir>` (outside `research/`): `src/metric.py`, `folds/folds.csv`, `oof/`, `subs/` (submission files and saved submissions lists), `ref/` (pulled notebooks). Data in `input/` is never committed or uploaded.

## Quality gates

Before handing back, check each and fix what fails:

- [ ] **Rules followed**: every external dataset, pretrained model and shared piece of code is allowed by the Rules section; nothing was shared privately outside the team; competition data is not committed, uploaded or posted.
- [ ] **Every score names its artifact**: each CV number in `log.md` comes from an `oof/<run>_cv.json`, each LB number from a saved submissions file; none is typed from memory or from a notebook title (grounding §3).
- [ ] **Each submission confirmed**: command, file, CV and quota were shown and the user said yes; no blind reruns; the daily count was read, not guessed.
- [ ] **Metric checked**: the local metric passed the perfect-prediction, sample-submission and toy-case checks.
- [ ] **CV mirrors the test split**: the reason is written in `cv.md`; folds are fixed; target encoding and similar steps are fitted inside folds.
- [ ] **Sources cited** in `log.md` with URL, author, license and what was used; title scores marked as claims.
- [ ] **Credentials** were never printed, copied or committed (grounding §6).
- [ ] **Writeup** claims are scoped to what was run; scores are not predictions of rank (grounding §4, §5); one reminder line at the end (§7).

## Hand-offs

- `experiment`: for a larger ablation study (seeds, significance) or a model to reuse after the competition.
- `figures`: CV-vs-LB scatter, per-fold or per-slice plots for the writeup, values from the log.
- `dataset`: hosting a derived dataset on Kaggle or the Hub, if the rules and the data license allow it (private unless the user asks).
- `survey` / `read`: papers behind a technique seen in the discussions.
- `write`: turning a strong solution into a paper (the log becomes the experiment log).
- Interop ([../shared/interop.md](../shared/interop.md)): no Kaggle skill is listed there; if the user has one installed, ask before handing off and keep this mode's confirmation and logging rules.

## Environment notes

- **Claude Code:** runs `kaggle` with the user's own credentials, after the gates above. Training runs in the background or in another terminal: the mode writes the command and the output paths, then reads `oof/<run>_cv.json` when the user says the run finished. Kaggle-notebook GPU time has a weekly quota; plan runs around it.
- **Claude app:** no credentials, no downloads, no submissions, no GPU. Works on files the user uploads (a sample of the data, OOF files, saved submissions lists), writes code and commands for the user to run, and fills the four `research/kaggle/<competition>/` files. Offer them as downloads.
- **Other agents:** same as Claude Code; if the agent can't run Python, the user runs the helpers and pastes or uploads the output files.
- The CLI comes from `pip install -U kaggle` (the user installs it). Subcommands and flags differ between versions: every command here is marked "verify with `kaggle --help`", and some actions (code submissions, kernel status) may be easier on the website.

## Sources

- `NVIDIA/nvidia-kaggle@2b78cf2:skills/nvidia-kaggle-skill/SKILL.md` (MIT): context before modeling, credential handling, confirmation before every submission or upload, rules acceptance belongs to the user, disk-space and bounded-retry rules (confirmation and secret rules marked in templates.md).
- `NVIDIA/nvidia-kaggle@2b78cf2:skills/nvidia-kaggle-skill/submission.md` and the `submission_quota.py` helper in the same skill (MIT, read as data): team-wide daily quota since 00:00 UTC, never rerun blindly, local submission log, code-competition push → status → submit flow (marked above).
- `NVIDIA/nvidia-kaggle@2b78cf2:skills/nvidia-kaggle-skill/research-brief.md` and `kernels.md` (MIT): honest use of public notebooks (votes are not rank, title scores are claims, real links only), competition-scoped kernel listing, lineage, writeup plot rules (marked in templates.md).
- `NVIDIA/nvidia-kaggle@2b78cf2:skills/nvidia-kaggle-skill/kernel-setup.md` (MIT): local reproduction folders and the 403-means-accept-the-rules rule (layout marked in templates.md).
- `NVIDIA/nvidia-kaggle@2b78cf2:skills/nvidia-kaggle-skill/writeups.md` (MIT): studying top solution writeups with a summary table.
- `Galaxy-Dawn/claude-scholar@a37613c:skills/kaggle-learner/SKILL.md` (MIT): the per-competition knowledge note (marked in templates.md).
- `Galaxy-Dawn/claude-scholar@a37613c:skills/kaggle-learner/references/knowledge/tabular/amp-parkinsons-2021.md` and `.../time-series/hms-2024.md` (MIT): group k-fold by entity, time-ordered splits, trust CV over a small public LB, use all folds (rules only; none of the numbers).
- Written fresh: the rules gate and its refusal rule, metric checks and the tested metric code, the LB-mirroring CV procedure with adversarial validation, the CV↔LB correlation table and code, the artifact rule for every score, the per-submission confirmation script, final selection, the four workspace files and their templates, and the writeup structure.

Full notes: `docs/dev/sources.md` in the repository.
