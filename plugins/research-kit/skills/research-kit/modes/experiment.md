# experiment: plan, run, log and analyse experiments and ablations

Turn a hypothesis into a claim-driven plan with baselines, an ablation matrix and a compute budget; fixed seeds and configs; run scripts the user approves and runs on their own hardware; an append-only experiment log whose every number is copied by script from a file; and an analysis with seed statistics, significance tests and error analysis.

## Use when

- "Plan the experiments for my idea: baselines, ablations, how many seeds."
- "Write the training and run scripts for LoRA on a single 16 GB GPU."
- "The runs finished; log the results from `runs/`."
- "Is my method significantly better than the baseline? I have predictions from 3 seeds."
- "Do an error analysis of the final model."
- `write` or `figures` needs a number that isn't in `research/experimental_log.md` yet.

## Inputs

| Input | Required | Where | Notes |
|---|---|---|---|
| Idea or proposal | yes (planning) | `research/idea.md`, `research/proposal.md` | Method, contributions, the claims to test |
| Brief | no | `research/brief.md` | `Compute:`, `Deadline:`, `Scope:`; sets the budget |
| Existing plan and log | no | `research/experiments/plan.md`, `research/experimental_log.md` | Extend them; never start over silently |
| User's code | no | the user's repo, or `research/experiments/scripts/` | Propose paths before writing into a repo |
| Run outputs | yes (logging, analysis) | `runs/<run_id>/metrics.json`, `predictions.jsonl`, `train.log`, `env.json` | Or uploaded files in the Claude app |
| Related work | no | `research/lit/`, `research/lit/notes/` | Baseline candidates and their reported numbers |

Read [../shared/grounding.md](../shared/grounding.md) first; §3 (every number traces to evidence) and §4 (scoped claims) govern this mode.

Ask once, only for what's missing:
1. **Claim**: the one sentence the experiments must support (if `idea.md` doesn't state it).
2. **Compute**: GPU model and memory, hours available, deadline (if `brief.md` lacks them).
3. **Data**: dataset, version and splits; the official evaluation script, if the benchmark has one.
4. **Code**: where the training code lives, and its entry point and output format.
5. **Seeds**: 3 by default (13, 42, 1234), 5 for headline numbers; confirm before the first run.

## Steps

1. **Plan → `research/experiments/plan.md`**, following [experiment/plan.md](experiment/plan.md):
   - claims: one primary, at most one supporting, and an anti-claim to rule out;
   - hypothesis → decisive metric (direction, official script) → baselines (≤ 3 families, re-run in the user's pipeline);
   - one experiment block per experiment (claim, data, systems, setup, success criterion decided now, meaning if negative, target table or figure, MUST-RUN or NICE-TO-HAVE, cost);
   - the ablation matrix (`what it tests`, `expected if the component matters`, config-only first, explicit cuts when over budget);
   - the compute budget against `brief.md` (single 16 GB GPU: LoRA/QLoRA, gradient accumulation, bf16 where supported, gradient checkpointing, paged 8-bit AdamW), the run order sanity → baselines → main → ablations → polish with stop/go gates, the seed list, and a tracker table.
   Show the plan and its total GPU-hours to the user and get a yes before writing code.

2. **Configs and seeds → `research/experiments/configs/<exp_id>.json`**, following [experiment/runs.md](experiment/runs.md): every varied hyperparameter is a config field; seeds fixed before the first run; the determinism recipe (`random`, `numpy`, `torch`, CUDA seeds, `cudnn.deterministic`, `use_deterministic_algorithms`, `CUBLAS_WORKSPACE_CONFIG`, `PYTHONHASHSEED`, DataLoader `generator` and `worker_init_fn`) goes into the training code, and each run records whether it ran deterministically.

3. **Run scripts → `research/experiments/scripts/`** (or the user's repo, at paths you proposed and they accepted):
   - `env_info.py` (records GPU, VRAM, CUDA, library versions, git commit and dirty flag) and `run_<exp_id>.sh` (loops over the seeds, sets the environment, tees `train.log`, keeps failed seeds), from [experiment/runs.md](experiment/runs.md);
   - the training code writes `metrics.json` and `predictions.jsonl` per run; with Hugging Face, `peft` for LoRA/QLoRA and `trl`'s `SFTTrainer` for supervised fine-tuning (settings in runs.md);
   - walk the pre-launch checklist and run the sanity stage first.

4. **Run (Claude Code only, after approval).** Show the exact command, the GPU (`nvidia-smi --query-gpu=index,name,memory.used,memory.total --format=csv,noheader`), the log paths and the time estimate; wait for the user's yes. Long runs go in the background or the user's terminal. Watch training health (stop on NaN/Inf or sustained divergence; record why), flag runs taking over 2× their estimate, and stop debugging after the bounded budget in runs.md. In the Claude app, stop at step 3: the user runs the scripts and uploads `runs/`.

5. **Log every run → `research/experimental_log.md`**, following [experiment/logging.md](experiment/logging.md):
   ```
   python3 research/experiments/scripts/log_runs.py --id <ids> --purpose "<claim>" --config <config> \
       --data "<dataset, version, split>" --metric <key> [--metric <key> ...] <run folders>
   ```
   Show the printed entry, then rerun with `--write` to append it. Every number is copied by the script from `metrics.json` and followed by its path; failed and missing runs go into "Failures / anomalies". Never type a number into the log, never edit a past entry (corrections are new entries). Update the plan's tracker.

6. **Evidence pre-check:** `python3 research/experiments/scripts/check_log.py` must exit 0 (every `value (`artifact`)` pair in the log is found in its file) before any analysis or hand-off.

7. **Analyse → `research/experiments/analysis/`**, following [experiment/stats.md](experiment/stats.md):
   - mean ± sample SD over seeds per configuration, with n and every per-seed value;
   - significance with `sigtests.py` / `compare.py`: paired bootstrap (CI of the difference) or approximate randomization for corpus metrics, McNemar for two classifiers' right/wrong, Wilcoxon only with ≥ 6 paired seeds or datasets; with 3-5 seeds, an example-level test per seed; Holm across the tests behind one claim;
   - effect sizes and the minimum reporting package;
   - error analysis: confusion matrix, per-class and per-slice metrics, ≥ 50 sampled errors in categories, counts saved.
   Log each analysis result as its own section with its analysis file path (same script discipline).

8. **Audit and verdicts** ([experiment/audit.md](experiment/audit.md)): integrity checks A-F and the evaluation type's claim ceiling → `research/experiments/analysis/audit.md`; one Claim Candidate block per claim (yes / partial / no, allowed and forbidden wording) → `research/experiments/analysis/claims.md`.

9. **Report** to the user: runs done, failed and cut; the headline comparisons with mean ± SD, CI and corrected p; each claim's verdict and allowed wording; negative results; a stop / continue / next-test decision with its cost; and the reminder line from grounding.md §7.

## Outputs

- `research/experiments/plan.md`: claims, blocks, ablation matrix, budget, run order, seeds, tracker
- `research/experiments/configs/<exp_id>.json`
- `research/experiments/scripts/`: `env_info.py`, `run_<exp_id>.sh`, `log_runs.py`, `check_log.py`, `sigtests.py`, `compare.py` (or the agreed paths in the user's repo)
- `research/experimental_log.md`: appended entries only
- `research/experiments/analysis/`: `<comparison>.json`, `errors_<run>_*.json[l]`, `audit.md`, `claims.md`
- Run outputs (`runs/<run_id>/...`) are written by the user's runs, outside `research/`

The user's code is changed only at paths they accepted. Past log entries are never edited. Nothing is deleted.

## Quality gates

Before handing back, check each and fix what fails:

- [ ] **No hand-edited numbers**: every number in new log entries was written by `log_runs.py` or an analysis script; `check_log.py` exits 0 (grounding §3).
- [ ] **Every logged number names its artifact path**; derived numbers (mean, SD, CI, p) name the script that computed them and its output file.
- [ ] **Failures and negative results are logged**: crashed, OOM, stopped and cut runs, null ablations.
- [ ] **Seeds** fixed before running, all reported; no best-seed reporting; aggregates say SD or SE and n.
- [ ] **Significance claims** come from a test in the analysis folder, with the unit of analysis, CI, raw and corrected p; "significant" is not used otherwise (grounding §4).
- [ ] **Baselines** were run in the same pipeline; reported-only numbers are labelled and kept apart.
- [ ] **Audit** A-F recorded; each claim has a verdict, and no allowed wording exceeds its evidence or its evaluation type's ceiling.
- [ ] **Approval**: no training run started without the user's yes on the exact command; none in the Claude app.
- [ ] Reminder line given once (grounding §7).

## Hand-offs

- **Before:** `idea` (writes `idea.md` / `proposal.md`), `read` (reproduction checklists for baselines in `research/lit/notes/`), `dataset` (splits and leakage checks), `survey` (baseline candidates).
- **After:** `figures` plots from the log (it reads only logged numbers); `write` turns the log and `analysis/claims.md` into the paper; `review` checks the claims against the evidence.
- `kaggle` has its own CV-and-submission loop; use it for competitions instead of this mode.
- Interop ([../shared/interop.md](../shared/interop.md)): no experiment-specific skill is listed; if the user has a training or tracking skill installed (e.g. for Weights & Biases), offer it, and still log numbers here from files.

## Environment notes

- **Claude Code:** runs on the user's machine and GPU. Training starts only after the user approves the exact command; long runs go in the background or the user's terminal, and results are read from files when the user says they finished. Needs `torch` (+ `transformers`, `peft`, `trl` for HF workflows); the log and check scripts need only the standard library, the significance helpers numpy.
- **Claude app:** no GPU, no long runs. Write the plan, configs and scripts, and analyse `metrics.json` / `predictions.jsonl` files the user uploads (numpy is usually available). Offer `research/experiments/` as a download.
- **Windows:** run the `.sh` scripts in Git Bash or WSL, or use the PowerShell form in [experiment/runs.md](experiment/runs.md); use `python` or `py -3` if `python3` is a Store alias ([../shared/environments.md](../shared/environments.md)).
- Remote GPUs, paid cloud instances and multi-GPU job queues are out of scope: never rent or start paid compute. If the user runs elsewhere, they copy `runs/` back and the logging steps are the same.
- Never put API keys (W&B, HF) on a command line or in a file; they come from the user's own login.

## Sources

Rules adapted (restated in our own words unless marked) from:
- `wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/experiment-plan/SKILL.md` (MIT): claims and anti-claim first, experiment-block fields and run order with stop/go gates (both marked in [experiment/plan.md](experiment/plan.md)), at most 3 baseline families, the tracker.
- `wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/ablation-planner/SKILL.md` (MIT): ablation table columns and ordering (marked), explicit cuts, negative ablations as findings.
- `wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/experiment-audit/SKILL.md`, `skills/shared-references/experiment-integrity.md` (MIT): audit A-F and the evaluation-type claim ceilings (marked in [experiment/audit.md](experiment/audit.md)).
- `wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/shared-references/evidence-precheck.md`, `skills/result-to-claim/SKILL.md` (MIT): numeric matching in `check_log.py` (marked in [experiment/logging.md](experiment/logging.md)); yes/partial/no verdicts.
- `wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/experiment-bridge/SKILL.md`, `skills/run-experiment/SKILL.md`, `skills/training-check/SKILL.md`, `skills/analyze-results/SKILL.md` (MIT): sanity stage, pre-launch checks, bounded debugging, GPU pre-flight and tee logging, the 2× time flag, training-health signals, units and trend-vs-explanation. Their remote/cloud, cross-model reviewer and act-without-asking parts are not used.
- `Orchestra-Research/AI-Research-SKILLs@773a529:10-optimization/ml-training-recipes/SKILL.md` and `references/experiment-loop.md`, `03-fine-tuning/peft/SKILL.md` and `references/troubleshooting.md`, `06-post-training/trl-fine-tuning/SKILL.md`, `11-evaluation/lm-evaluation-harness/SKILL.md` and `references/benchmark-guide.md` (MIT): OOM ladder, precision, hyperparameter priority, a row for every run, LoRA/QLoRA defaults and memory figures, benchmark logging and red flags. The destructive `git reset` discard step is not used.
- `huggingface/skills@6d0f085:skills/trl-training/SKILL.md` (Apache-2.0): the `SFTTrainer` settings that matter (used in place of the plan's "hf-llm-trainer", which doesn't exist at that SHA).
- `Galaxy-Dawn/claude-scholar@a37613c:skills/results-analysis/SKILL.md` and `references/{statistical-methods,statistical-reporting,common-pitfalls,analysis-depth}.md`, `skills/results-report/` references (MIT): the Claim Candidate block and final QA (marked in [experiment/audit.md](experiment/audit.md)), the minimum reporting package (marked in [experiment/stats.md](experiment/stats.md)), test choice, corrections, effect sizes, observation → support → boundary wording, no claim upgrade between analysis and paper, stop/continue/next-test closing.
- Written fresh: the Claude-app/Claude-Code run gate; the append-only log entry, `log_runs.py`, `env_info.py`, `check_log.py`; the determinism recipe; example-level tests (paired bootstrap, approximate randomization, McNemar) with `sigtests.py`/`compare.py`, the Wilcoxon n = 5 caveat and Holm default; the single-16 GB-GPU budget; the error-analysis procedure.

Full notes: `docs/dev/sources.md` in the repository.
