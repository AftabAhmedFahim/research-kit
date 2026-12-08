# experiment: statistics and error analysis (`research/experiments/analysis/`)

Analysis reads the run files (`metrics.json`, `predictions.jsonl`), writes its results as JSON under `research/experiments/analysis/`, and those results are then logged with their paths ([logging.md](logging.md)). Back to the mode: [../experiment.md](../experiment.md).

## 1. Aggregate over seeds

- Per configuration: every per-seed value, then **mean ± sample SD** (n−1) with n. Say SD, not "±" alone. SE = SD/√n; a 95% CI over seeds needs the t distribution (`scipy.stats.t.ppf(0.975, n-1) * SE`), and with n = 3 it is wide: say so rather than hide it.
- The seed spread is descriptive: with 3-5 seeds it shows stability, not significance.
- Differences are stated in the metric's own units ("+2.1 macro-F1 points"), never as an unlabelled percentage.

## 2. Which test

| Situation | Test | Notes |
|---|---|---|
| Two systems, same test set, corpus-level metric (macro-F1, BLEU, ROUGE, accuracy) | **paired bootstrap** over test examples (≥ 1,000 resamples, 10,000 preferred) | Report the 95% CI of the difference first, the p-value second |
| Same, when a p-value is the main output | **approximate randomization** (paired permutation, ≥ 10,000 shuffles) | Swaps the two systems' outputs per example |
| Two classifiers, same examples, per-example right/wrong | **McNemar** | Exact binomial when fewer than 25 discordant pairs, else χ² with continuity correction |
| Two systems over ≥ 6 paired seeds, folds or datasets | **Wilcoxon signed-rank** (`scipy.stats.wilcoxon`); paired t-test (`scipy.stats.ttest_rel`) only if the differences look roughly normal | With n = 5 pairs, a two-sided exact Wilcoxon can never reach p < 0.05 (minimum p = 0.0625); normality tests have almost no power at n = 3-5 |
| Many systems over many datasets | Friedman, then Nemenyi post-hoc, or Holm-corrected pairwise Wilcoxon | Needs enough datasets to mean anything |

**With 3-5 seeds** (the usual case): report the seed spread descriptively, and take significance from an example-level paired test run **for every seed** (A and B trained with the same seed), reporting all of them ("p < 0.01 on 3 of 3 seeds"). Never test only the seed that looks best.

**Unit of analysis**: say what is resampled (test examples, seeds, folds). Examples from the same document, speaker or conversation are not independent: resample whole groups (cluster bootstrap) or say the caveat.

## 3. Multiple comparisons

- Count the tests that support one claim (e.g. ours vs 3 baselines on 2 datasets = 6 tests).
- **Holm** by default (controls the family-wise error, more power than Bonferroni); Bonferroni for a handful of tests if the venue expects it; Benjamini-Hochberg (FDR) for many exploratory tests (`statsmodels.stats.multitest.multipletests(p, method="fdr_bh")`, optional dependency).
- Report raw and adjusted p, and the correction's name.

## 4. Effect sizes

The difference in metric units with its 95% CI is the main effect size. For seed-level comparisons add Cohen's d of the paired differences (mean ÷ SD of the differences; 0.2 / 0.5 / 0.8 are the conventional small / medium / large); for Wilcoxon, the rank-biserial correlation. A tiny p with a tiny difference is reported as a tiny difference.

## 5. Code → `research/experiments/scripts/sigtests.py` and `compare.py`

Standard library plus numpy; no scipy needed for these four. `sigtests.py`:

```python
import numpy as np
from math import comb, erfc, sqrt


def paired_bootstrap(gold, pred_a, pred_b, metric, n_resamples=10_000, seed=0):
    """95% CI of metric(A) - metric(B) by resampling test examples; two-sided p from the centred
    bootstrap distribution. Returns (observed difference, (low, high), p)."""
    gold, pred_a, pred_b = map(np.asarray, (gold, pred_a, pred_b))
    rng = np.random.default_rng(seed)
    obs = metric(gold, pred_a) - metric(gold, pred_b)
    diffs = np.empty(n_resamples)
    for i in range(n_resamples):
        idx = rng.integers(0, len(gold), len(gold))
        diffs[i] = metric(gold[idx], pred_a[idx]) - metric(gold[idx], pred_b[idx])
    low, high = np.percentile(diffs, [2.5, 97.5])
    p = (np.sum(np.abs(diffs - obs) >= abs(obs)) + 1) / (n_resamples + 1)
    return obs, (low, high), p


def paired_permutation(gold, pred_a, pred_b, metric, n_shuffles=10_000, seed=0):
    """Approximate randomization: swap A's and B's prediction per example at random. Two-sided p."""
    gold, pred_a, pred_b = map(np.asarray, (gold, pred_a, pred_b))
    rng = np.random.default_rng(seed)
    obs = abs(metric(gold, pred_a) - metric(gold, pred_b))
    hits = 0
    for _ in range(n_shuffles):
        swap = rng.random(len(gold)) < 0.5
        a, b = np.where(swap, pred_b, pred_a), np.where(swap, pred_a, pred_b)
        hits += abs(metric(gold, a) - metric(gold, b)) >= obs
    return (hits + 1) / (n_shuffles + 1)


def mcnemar(gold, pred_a, pred_b):
    """McNemar for two classifiers on the same examples. Returns (A-only right, B-only right, p)."""
    gold, pred_a, pred_b = map(np.asarray, (gold, pred_a, pred_b))
    a_ok, b_ok = pred_a == gold, pred_b == gold
    n01, n10 = int(np.sum(a_ok & ~b_ok)), int(np.sum(~a_ok & b_ok))
    n = n01 + n10
    if n == 0:
        return n01, n10, 1.0
    if n < 25:   # exact binomial, two-sided
        p = min(1.0, 2 * sum(comb(n, i) for i in range(min(n01, n10) + 1)) / 2 ** n)
    else:        # chi-squared with continuity correction, 1 df
        p = erfc(sqrt((abs(n01 - n10) - 1) ** 2 / n / 2))
    return n01, n10, p


def holm(pvals):
    """Holm-adjusted p-values, in the input order."""
    m, running = len(pvals), 0.0
    adjusted = [0.0] * m
    for rank, i in enumerate(sorted(range(m), key=lambda j: pvals[j])):
        running = max(running, min(1.0, (m - rank) * pvals[i]))
        adjusted[i] = running
    return adjusted


def macro_f1(gold, pred):
    """Macro-F1 in %, over the classes present in gold (matches sklearn's f1_score(average="macro") then)."""
    f1s = []
    for c in np.unique(gold):
        tp = np.sum((pred == c) & (gold == c))
        fp = np.sum((pred == c) & (gold != c))
        fn = np.sum((pred != c) & (gold == c))
        f1s.append(2 * tp / (2 * tp + fp + fn) if tp else 0.0)
    return 100 * float(np.mean(f1s))


def accuracy(gold, pred):
    return 100 * float(np.mean(gold == pred))
```

`compare.py` runs one paired comparison and writes `research/experiments/analysis/<name>.json` (run from the project root; it imports `sigtests.py` from its own folder):

```python
"""Paired comparison of two runs on the same test examples -> research/experiments/analysis/<name>.json

python research/experiments/scripts/compare.py --name norm_vs_raw_s13 \
    --a runs/lora8_norm_s13/predictions.jsonl --b runs/lora8_raw_s13/predictions.jsonl --metric macro_f1
"""
import argparse
import json
from pathlib import Path

import numpy as np

from sigtests import accuracy, macro_f1, mcnemar, paired_bootstrap, paired_permutation

ap = argparse.ArgumentParser()
ap.add_argument("--name", required=True)
ap.add_argument("--a", required=True, help="predictions.jsonl of system A (e.g. ours)")
ap.add_argument("--b", required=True, help="predictions.jsonl of system B (e.g. the baseline)")
ap.add_argument("--metric", choices=["macro_f1", "accuracy"], default="macro_f1")
ap.add_argument("--resamples", type=int, default=10_000)
ap.add_argument("--seed", type=int, default=0)
a = ap.parse_args()


def load(path):
    rows = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
    return {r["id"]: (r["gold"], r["pred"]) for r in rows}


A, B = load(a.a), load(a.b)
if set(A) != set(B) or any(A[i][0] != B[i][0] for i in A):
    raise SystemExit("the two runs do not cover the same examples with the same gold labels")
ids = sorted(A)
gold = np.array([A[i][0] for i in ids])
pa, pb = np.array([A[i][1] for i in ids]), np.array([B[i][1] for i in ids])
metric = {"macro_f1": macro_f1, "accuracy": accuracy}[a.metric]
diff, (low, high), p_boot = paired_bootstrap(gold, pa, pb, metric, a.resamples, a.seed)
result = {
    "a": a.a, "b": a.b, "n_examples": len(ids), "metric": a.metric,
    "metric_a": metric(gold, pa), "metric_b": metric(gold, pb), "difference": diff,
    "bootstrap": {"resamples": a.resamples, "seed": a.seed, "ci95": [low, high], "p_two_sided": p_boot},
    "permutation": {"shuffles": a.resamples, "seed": a.seed,
                    "p_two_sided": paired_permutation(gold, pa, pb, metric, a.resamples, a.seed)},
}
if a.metric == "accuracy":
    n01, n10, p = mcnemar(gold, pa, pb)
    result["mcnemar"] = {"a_only_correct": n01, "b_only_correct": n10, "p_two_sided": p}
out = Path("research/experiments/analysis") / f"{a.name}.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(result, indent=2, default=float), encoding="utf-8")
print(json.dumps(result, indent=2, default=float))
```

Then adjust the p-values of a family with `holm([...])`, save the adjusted values in the same analysis folder (e.g. `analysis/holm_main_table.json`), and log them with their paths. A different metric (e.g. BLEU) just needs a `metric(gold, pred)` function that recomputes it on a subset.

## 6. Minimum reporting package

<!-- adapted from Galaxy-Dawn/claude-scholar@a37613c:skills/results-analysis/references/statistical-reporting.md (MIT) -->
For every comparison that a claim rests on, the analysis file and the log entry carry:
- the metric and its direction; the unit of analysis; n (seeds, examples);
- per-seed values and mean ± SD (say SD or SE);
- the difference with its 95% CI;
- the test name, its statistic or resample count and seed, and p (raw and adjusted, with the correction);
- the effect size;
- what was *not* tested.

Wording follows three layers: **observation** (the measured number and its file) → **support** (the test and CI) → **boundary** (the datasets, seeds and metric it holds for). Measured trends stay separate from explanations: "the gain is largest on romanised inputs (69.5 vs 63.2, synthetic toy log)" is an observation; "because transliteration reduces vocabulary fragmentation" is a hypothesis, and is labelled as one unless an experiment tested it.

## 7. Error analysis → `research/experiments/analysis/errors_<run>.*`

From the saved predictions of the final configuration (and its strongest baseline):
1. **Confusion matrix and per-class precision, recall and F1** → `analysis/errors_<run>_per_class.json` (and a figure via `figures` if it supports a claim).
2. **Per-slice metrics** for slices the data defines: length buckets, source, domain, dialect or script (e.g. romanised vs native), label frequency → `analysis/errors_<run>_slices.json`. Slices are defined before looking at the results; small slices report n.
3. **Sample at least 50 errors** with a fixed seed (`random.Random(0).sample(errors, 50)`), read them, and put each in a category (e.g. negation, sarcasm, code-mixing, label noise). Save the sample with categories to `analysis/errors_<run>_sample.jsonl` and the counts to `analysis/errors_<run>_categories.json`. Categories are your judgment: say so, and ask the user to spot-check them.
4. Compare categories between ours and the baseline on the same examples where possible ("fixed", "introduced", "both wrong").

Keep out-of-sample predictions on disk; error analysis on training data is not error analysis.
