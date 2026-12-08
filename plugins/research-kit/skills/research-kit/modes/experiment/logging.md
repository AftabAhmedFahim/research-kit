# experiment: logging runs (`research/experimental_log.md`)

The log is the only place other modes take numbers from (`figures`, `write`, `cite`, `review`). Numbers enter it by script, copied from the files the runs wrote, each with its artifact path. Back to the mode: [../experiment.md](../experiment.md).

## Rules

- **Append-only.** One `## Run <id> (YYYY-MM-DD)` section per run group, in the format of [../../shared/workspace.md](../../shared/workspace.md). Past entries are never edited; a correction is a new entry (`## Correction to Run r10-r12 (YYYY-MM-DD)`) that says what was wrong and gives the new value with its artifact.
- **Never typed.** Every number is copied by a script from a metrics or analysis file, and is followed by that file's path. A number with no artifact (e.g. from a colleague's message) is entered only after the user confirms it, marked `(reported by <who>, no artifact)`, and is never used for a figure or a significance claim.
- **Everything is logged**: failed, crashed, OOM and stopped runs (with their `train.log`), negative and null results, runs that were cut. "Removing X changed nothing" is a result.
- **Per-seed values first**, then the aggregate, with what it is (mean ± sample SD, n). Never report only the best seed, and never the best seed as if it were the mean.
- **Absolute dates and UTC times**; the commit and whether the working tree had uncommitted changes; the exact config path.
- If the log doesn't exist, create it with a `## Setup` section (data, model, optimiser, hardware, seeds, metric definition) filled from the plan, and show it to the user.

## Appending a run group → `research/experiments/scripts/log_runs.py`

It reads `metrics.json` (and `env.json`) from each run folder and prints the entry; with `--write` it appends it. Run it once without `--write`, show the entry to the user, then append.

```python
"""Build one experimental_log.md entry from run folders' metrics.json files; append it with --write.

Run from the project root, after every run of a group has finished (failed runs included):
  python research/experiments/scripts/log_runs.py --id r10-r12 --purpose "C2: normalisation helps LoRA" \
      --config research/experiments/configs/lora8_norm.json --data "ToyBN-Sent v1, test split" \
      --metric macro_f1 --metric train_hours runs/lora8_norm_s13 runs/lora8_norm_s42 runs/lora8_norm_s1234
"""
import argparse
import datetime
import json
import statistics
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--id", required=True, help="run id(s), e.g. r10-r12")
ap.add_argument("--purpose", required=True, help="claim / hypothesis this group tests")
ap.add_argument("--config", required=True)
ap.add_argument("--data", required=True, help="dataset, version and split")
ap.add_argument("--metric", action="append", required=True, help="a key in metrics.json; repeat the flag")
ap.add_argument("--decimals", type=int, default=2, help="decimals for the computed mean and SD")
ap.add_argument("--log", default="research/experimental_log.md")
ap.add_argument("--write", action="store_true", help="append to the log (default: print only)")
ap.add_argument("runs", nargs="+", help="run folders, each with metrics.json (+ env.json, train.log)")
a = ap.parse_args()


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8")) if Path(path).exists() else {}


env = next((load(Path(r) / "env.json") for r in a.runs if (Path(r) / "env.json").exists()), {})
seeds, failures, per_metric = [], [], {k: [] for k in a.metric}
for run in map(Path, a.runs):
    metrics_path = (run / "metrics.json").as_posix()
    m = load(metrics_path)
    if not m:
        failures.append(f"{run.as_posix()}: no metrics.json; see `{(run / 'train.log').as_posix()}`")
        continue
    seeds.append(str(m.get("seed", "TODO(research-kit): seed")))
    for k in a.metric:
        if k in m:
            per_metric[k].append((m[k], metrics_path))
        else:
            failures.append(f"{run.as_posix()}: '{k}' missing from `{metrics_path}`")

now = datetime.datetime.now(datetime.timezone.utc)
dirty = " (uncommitted changes)" if env.get("git_dirty") else ""
out = [
    f"## Run {a.id} ({now.date().isoformat()})",
    f"- Logged: {now.strftime('%Y-%m-%d %H:%M')} UTC by log_runs.py from the files named below",
    f"- Purpose / hypothesis: {a.purpose}",
    f"- Code: {env.get('git_commit', 'TODO(research-kit): repo@commit')}{dirty}, config: {a.config}",
    f"- Data: {a.data}",
    f"- Hardware: {env.get('gpu', 'TODO(research-kit): GPU')}, {env.get('vram_gb', '?')} GB, "
    f"CUDA {env.get('cuda', '?')}, torch {env.get('torch', '?')}, transformers {env.get('transformers', '-')}",
    f"- Seeds: {', '.join(seeds) if seeds else 'none finished'}",
    "- Results:",
]
for k, vals in per_metric.items():
    out.append(f"  - {k} per seed: " + (", ".join(f"{v} (`{p}`)" for v, p in vals) or "none"))
    xs = [float(v) for v, _ in vals]
    if len(xs) >= 2:
        d = a.decimals
        out.append(f"  - {k} mean ± SD (n={len(xs)}, sample SD, computed by log_runs.py): "
                   f"{statistics.mean(xs):.{d}f} ± {statistics.stdev(xs):.{d}f}")
out.append("- Failures / anomalies: " + ("; ".join(failures) if failures else "none recorded by the script"))
entry = "\n".join(out) + "\n"
print(entry)
if a.write:
    log = Path(a.log)
    text = log.read_text(encoding="utf-8") if log.exists() else ""
    with log.open("a", encoding="utf-8") as f:
        f.write(("\n" if text and not text.endswith("\n\n") else "") + entry)
    print(f"appended to {log}")
```

Example output (synthetic):

```markdown
## Run r10-r12 (2026-10-06)
- Logged: 2026-10-06 18:20 UTC by log_runs.py from the files named below
- Purpose / hypothesis: C2: normalisation helps LoRA
- Code: d4e5f6a, config: research/experiments/configs/lora8_norm.json
- Data: ToyBN-Sent v1, test split
- Hardware: <GPU name>, 15.9 GB, CUDA 12.8, torch 2.x, transformers 4.x
- Seeds: 13, 42, 1234
- Results:
  - macro_f1 per seed: 73.4 (`runs/lora8_norm_s13/metrics.json`), 73.1 (`runs/lora8_norm_s42/metrics.json`), 73.8 (`runs/lora8_norm_s1234/metrics.json`)
  - macro_f1 mean ± SD (n=3, sample SD, computed by log_runs.py): 73.43 ± 0.35
- Failures / anomalies: none recorded by the script
```

Add by hand only what no file holds, as plain words: anomalies you observed, why a run was stopped, the user's notes. Then fill any `TODO(research-kit)` the script left (e.g. the commit when the code isn't in git) by asking the user.

Analysis results (significance tests, error analysis) are logged the same way, as their own section (`## Analysis <name> (YYYY-MM-DD)`), with each number followed by its file under `research/experiments/analysis/` (see [stats.md](stats.md)).

## Evidence pre-check → `research/experiments/scripts/check_log.py`

Before any analysis or hand-off to `figures` or `write`, check that every `value (`artifact`)` pair in the log is really in that file. Run from the project root (artifact paths are relative to it):

<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/shared-references/evidence-precheck.md (MIT) -->
```python
"""Evidence pre-check: every `value (`artifact`)` pair in the log must exist in that artifact file.

Run from the project root:  python research/experiments/scripts/check_log.py   (exit 1 = a failure)
"""
import re
import sys
from pathlib import Path

PAIR = re.compile(r"(?<![\w.])(-?\d+(?:\.\d+)?) \(`([^`]+)`\)")
NUM = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?")
bad = checked = 0
lines = Path("research/experimental_log.md").read_text(encoding="utf-8").splitlines()
for n, line in enumerate(lines, 1):
    for value, artifact in PAIR.findall(line):
        checked += 1
        path = Path(artifact)
        if not path.is_file():
            bad += 1
            print(f"L{n}: {value}: artifact not found: {artifact}")
        elif float(value) not in {float(x) for x in NUM.findall(path.read_text(encoding="utf-8", errors="replace"))}:
            bad += 1
            print(f"L{n}: {value} does not appear in {artifact}")
print(f"{checked} value-artifact pairs checked, {bad} failed")
sys.exit(1 if bad else 0)
```

- Numbers compare as numbers: `73.2` matches `73.20`; `73` does not match `73.5`.
- A failure means the logged number is unsupported: find out why (wrong file, rounding, a typed number), and log a correction. Don't argue with it.
- A pass means only that each number exists in its file. Whether it supports a claim is decided in [audit.md](audit.md).
- Older entries in a different format (e.g. `71.8, 72.6 (runs/r01/metrics.json, ...)`) aren't parsed; check those by opening the files, and say which entries were checked by hand.
