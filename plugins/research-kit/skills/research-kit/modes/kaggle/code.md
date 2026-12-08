# kaggle: helper code

Standard-library Python 3.9+, tested on toy data (the correlation functions agree with `statistics.correlation` on Python 3.10+). pandas, numpy and scikit-learn are optional; where they help, the sklearn equivalent is named. Save what the user needs under `<code_dir>/src/`. Rules for using the numbers: [../../shared/grounding.md](../../shared/grounding.md).

## A local metric (pattern: quadratic weighted kappa)

Write the competition's metric from its evaluation page in the same style: one pure function, explicit about averaging, weights, clipping and ties. Check it on perfect predictions, on `sample_submission.csv`, and on a toy case computed by hand.

```python
from collections import Counter

def quadratic_weighted_kappa(y_true, y_pred, n_classes):
    """QWK for integer labels 0..n_classes-1 (sklearn: cohen_kappa_score(..., weights="quadratic"))."""
    O = [[0] * n_classes for _ in range(n_classes)]
    for t, p in zip(y_true, y_pred):
        O[t][p] += 1
    n = len(y_true)
    rt, rp = Counter(y_true), Counter(y_pred)
    num = den = 0.0
    for i in range(n_classes):
        for j in range(n_classes):
            w = (i - j) ** 2 / (n_classes - 1) ** 2
            num += w * O[i][j]
            den += w * rt[i] * rp[j] / n
    return 1.0 if den == 0 else 1 - num / den

assert quadratic_weighted_kappa([0, 1, 2, 3], [0, 1, 2, 3], 4) == 1.0
```

If the competition publishes its own metric code (many do, as a notebook or in the data tab), use it as the reference and test your version against it.

## Group folds (when the test set holds unseen groups)

```python
import random
from collections import Counter

def group_folds(groups, k=5, seed=42):
    """Assign whole groups to k folds, balancing item counts. groups: one group id per row.
    Returns one fold number per row. (sklearn: GroupKFold, or StratifiedGroupKFold to also stratify.)"""
    sizes = Counter(groups)
    order = sorted(sizes, key=str)
    random.Random(seed).shuffle(order)        # random order within equal sizes
    order.sort(key=lambda g: -sizes[g])       # stable sort: largest groups first
    load, fold_of = [0] * k, {}
    for g in order:
        f = min(range(k), key=lambda i: load[i])
        fold_of[g] = f
        load[f] += sizes[g]
    return [fold_of[g] for g in groups]
```

- Write the result once to `<code_dir>/folds/folds.csv` (`id,fold`) with the seed in `cv.md`; every model reads it.
- Check: no group appears in two folds; fold sizes and label distributions are close.
- Time-ordered data: use expanding-window folds (train on periods before the validation period; sklearn: `TimeSeriesSplit`), with a gap if the target looks ahead.

## Adversarial validation (optional, needs scikit-learn)

Label train rows 0 and test rows 1, train a classifier (e.g. gradient boosting) with 5-fold CV on the features only, and report the ROC AUC (`sklearn.metrics.roc_auc_score`). AUC near 0.5: train and test look alike. Well above 0.5: list the top features by importance, check them for ids, dates or leakage, and consider validating on the train rows the classifier finds most test-like. Record the AUC and the file it came from in `cv.md`.

## CV summary (the artifact every CV number cites)

```python
import json, statistics
from collections import defaultdict

def cv_summary(y_true, y_pred, folds, metric, out_path):
    """Score every fold with the local metric and write the file that log.md cites."""
    by = defaultdict(lambda: ([], []))
    for t, p, f in zip(y_true, y_pred, folds):
        by[f][0].append(t)
        by[f][1].append(p)
    per_fold = {str(f): metric(*by[f]) for f in sorted(by)}
    vals = list(per_fold.values())
    res = {"per_fold": per_fold, "mean": statistics.mean(vals),
           "std": statistics.stdev(vals) if len(vals) > 1 else 0.0,
           "oof_overall": metric(list(y_true), list(y_pred)), "n": len(y_true)}
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)
    return res
```

For a metric that takes extra arguments, wrap it: `cv_summary(y, p, folds, lambda t, q: quadratic_weighted_kappa(t, q, 4), "oof/r07_cv.json")`. Report "CV mean ± std over k folds" and, where it differs meaningfully, the pooled OOF score; say which one you mean.

## Today's submissions (from the saved CLI output)

```python
import csv, io
from datetime import datetime, timezone

def submissions_today(csv_text, today=None):
    """Count today's (UTC) submissions in the saved output of `kaggle competitions submissions <slug> -v`."""
    today = today or datetime.now(timezone.utc).strftime("%Y-%m-%d")
    lines = csv_text.splitlines()
    start = next(i for i, l in enumerate(lines) if "date" in l.lower() and "," in l)  # skip warning lines
    rows = list(csv.DictReader(io.StringIO("\n".join(lines[start:]))))
    if not rows:
        return 0
    key = next(c for c in rows[0] if c.strip().lower() == "date")
    return sum(r[key].strip()[:10] == today for r in rows)
```

It assumes the CLI prints dates in UTC as `YYYY-MM-DD ...` (TODO(research-kit): verify on the user's CLI version by comparing with the website). The list shows the latest page only; pass `--page-size` large enough to cover today. If the parse fails, report "count unknown" and let the user check the website.

## CV ↔ LB correlation

```python
def pearson(x, y):
    n = len(x); mx = sum(x) / n; my = sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x); syy = sum((b - my) ** 2 for b in y)
    return sxy / (sxx * syy) ** 0.5

def ranks(v):
    order = sorted(range(len(v)), key=v.__getitem__)
    r = [0.0] * len(v); i = 0
    while i < len(v):
        j = i
        while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1     # average rank for ties
        i = j + 1
    return r

def spearman(x, y):
    return pearson(ranks(x), ranks(y))
```

Build `x` (CV means) and `y` (public LB) from the `log.md` entries' artifact files, not by retyping them. Report n with both coefficients; with fewer than 5 pairs say the correlation is not yet informative. Pearson is undefined when all CV or all LB values are equal.
