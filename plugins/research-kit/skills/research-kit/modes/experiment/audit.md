# experiment: integrity audit and claim verdicts

Run this before handing results to `figures` or `write`, after `check_log.py` passes. It decides what the logged numbers are allowed to support. Back to the mode: [../experiment.md](../experiment.md).

## 1. Integrity audit (A-F)

<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/experiment-audit/SKILL.md (MIT) -->
Check each item by reading the code and the files, and record the result (pass / fail / not applicable, with one line of evidence) in `research/experiments/analysis/audit.md`:

- **A. Ground truth** comes from the dataset split, not from model outputs or another model's labels. Any proxy (LLM-judged labels, silver data) is labelled a proxy everywhere it is reported.
- **B. Normalization**: no score is normalized by statistics of the model's own outputs; when a normalized score is shown, the raw one is shown next to it.
- **C. Phantom results**: every claimed number exists in its cited file and matches it (`check_log.py` passes, and every number in the analysis files comes from a run that exists).
- **D. Dead code**: every metric function the paper names is actually called in the evaluation path (trace it from the entry point; a metric defined but never called is a red flag), and the test split is the one loaded.
- **E. Scope words**: "comprehensive", "robust", "general", "across languages" match the real number of datasets, languages, model sizes and seeds.
- **F. Evaluation type** is declared, with its claim ceiling (below).

Also check: no test-set use for model selection or early stopping; no overlap between train and test (exact and near-duplicate); baselines got the same tuning budget as ours; the same preprocessing for every system.

## 2. Evaluation type and claim ceiling

<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/shared-references/experiment-integrity.md (MIT) -->
| Evaluation type | What it is | Strongest allowed claim |
|---|---|---|
| `real_gt` | Human or dataset ground truth on a held-out split | Performance on that benchmark and split, with its metric |
| `synthetic_proxy` | Generated or silver labels | Performance on the proxy, labelled as such; no claim about the real task without a real-label check |
| `self_supervised_proxy` | Agreement with the model's own or another model's outputs | Consistency only; no accuracy claim |
| `simulation_only` | A simulator or synthetic environment | "In simulation"; no real-world claim |
| `human_eval` | Ratings by people | Only with the number of raters, items, the protocol and inter-rater agreement (e.g. Cohen's or Fleiss' κ) reported |

## 3. Claim verdicts

For each claim in the plan, give a verdict from the logged evidence only:

- **yes**: the success criterion was met on every planned setting, with the test (if one was planned) passing after correction.
- **partial**: met on some settings, or the effect is real but smaller or narrower than stated. Never round partial up to yes.
- **no**: not met, or the anti-claim explains the result.

One dataset never supports a general claim. Low confidence means "run more" or "weaken the wording", not "argue harder". An integrity failure (section 1) downgrades the verdict until it is fixed.

<!-- adapted from Galaxy-Dawn/claude-scholar@a37613c:skills/results-analysis/SKILL.md (MIT) -->
Write one Claim Candidate block per claim in `research/experiments/analysis/claims.md`:

```markdown
### Claim C2: <sentence from the plan>
- Verdict: yes | partial | no
- Source evidence: <log sections and analysis files, e.g. `## Run r10-r12`, research/experiments/analysis/norm_vs_raw_s13.json>
- Allowed wording: <what the evidence supports, scoped to data, metric and seeds>
- Forbidden stronger wording: <e.g. "significantly", "state of the art", "across languages">
- Uncertainty: <seed spread, CI width, n, untested settings>
- Next check: <the run that would raise confidence, or "none needed">
- Decision: keep | weaken | revise | discard
```

`write` turns these blocks into its claim ledger (`research/paper/claims.md`); a claim must not get stronger on the way from analysis to paper.

## 4. Final QA before hand-off

- [ ] `check_log.py` exits 0, or every hand-checked entry is listed.
- [ ] Every comparison a claim rests on has the minimum reporting package ([stats.md](stats.md) §6).
- [ ] Audit items A-F recorded; no unresolved fail.
- [ ] Failures, crashes and negative results are in the log.
- [ ] Each claim has a verdict and allowed wording; none is stronger than its evidence.

## 5. Closing questions for the user

End the analysis with a decision, not just numbers: **stop** (the evidence answers the question), **continue** (which planned run next, and its cost), or **next test** (a new experiment, with the claim it would settle and its cost against the remaining budget in `research/brief.md`).
