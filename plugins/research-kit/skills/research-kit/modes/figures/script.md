# figures: the per-figure script and the values check

Every generated plot is one standalone Python script, `research/figures_src/<figure_id>.py`, that reads its numbers from `research/experimental_log.md`, records where each one came from, and saves the figure. A second script, `research/figures_src/check_values.py`, re-checks every recorded value against the log. Back to the mode: [../figures.md](../figures.md).

## Contract for every figure script

- **Reads** numbers from the log with a regex scoped to one `## ` section. Never a number typed into the script, never one taken from a screenshot, an earlier figure or memory. The log is append-only, so a recorded line number stays valid.
- **Fails loudly**: if a section or pattern matches zero lines or more than one, the script exits with a message instead of plotting something.
- **Derived values** (mean, SD, SE over seeds) are computed in the script from logged values, with the formula and input labels recorded. If the log also states the rounded value, the script checks that the two agree at the log's precision.
- **Writes** three files: `research/figures/<figure_id>.pdf` (vector), `research/figures/<figure_id>.png` (preview) and `research/figures_src/<figure_id>.values.json` (every plotted value with `label`, `value`, `kind` = `logged` | `artifact` | `derived` | `label`, and `source` = `research/experimental_log.md:L<n>` or the formula and inputs).
- **Prints** each value and its source, so the provenance shows in the transcript.
- Uses only the standard library plus matplotlib. Run it from the project root: `python3 research/figures_src/<figure_id>.py`.
- If a value the figure needs is not in the log, don't plot a placeholder: ask the user, or hand off to `experiment` to log it.

## Template

The example reads the synthetic toy log in `examples/toy-project/research/experimental_log.md` (lines such as `- Macro-F1 per seed: 71.8, 72.6, 72.1 (runs/...)` and `- Mean ± std: 72.17 ± 0.40`). Replace `FIG_ID`, `WIDTH_IN`, `ASPECT`, the patterns, `CONFIGS` and the plotting block; keep the helpers as they are.

```python
"""fig_main_results: test macro-F1 with and without normalisation, full fine-tuning vs LoRA (claim C2).

Data: research/experimental_log.md, sections "Run r01-r03" ... "Run r10-r12" (per-seed values, read below).
Run from the project root:  python research/figures_src/fig_main_results.py
"""
import json
import re
import statistics
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # no window; works headless
import matplotlib.pyplot as plt

FIG_ID = "fig_main_results"
WIDTH_IN = 3.03    # target width in inches, from research/figures/plan.md (verify against the template)
ASPECT = 4 / 3     # width / height

ROOT = Path(__file__).resolve().parents[2]          # research/figures_src/<file> -> project root
LOG_PATH = "research/experimental_log.md"
LINES = (ROOT / LOG_PATH).read_text(encoding="utf-8").splitlines()
VALUES = []                                          # every plotted value and where it came from


def section(heading):
    """0-based [start, end) line range of the one '## ' log section whose heading starts with `heading`."""
    starts = [i for i, line in enumerate(LINES) if line.startswith("## ") and line[3:].startswith(heading)]
    if len(starts) != 1:
        sys.exit(f"{FIG_ID}: expected 1 log section starting {heading!r}, found {len(starts)}")
    end = next((i for i in range(starts[0] + 1, len(LINES)) if LINES[i].startswith("## ")), len(LINES))
    return starts[0], end


def from_log(heading, pattern, labels):
    """Read the regex groups of the one line in a log section that matches `pattern`; record each value.

    `labels` names the groups in order; a None label skips that group."""
    start, end = section(heading)
    hits = [i for i in range(start, end) if re.search(pattern, LINES[i])]
    if len(hits) != 1:
        sys.exit(f"{FIG_ID}: {pattern!r} matched {len(hits)} lines in {heading!r}, expected 1")
    m = re.search(pattern, LINES[hits[0]])
    out = []
    for label, raw in zip(labels, m.groups()):
        if label is None:
            continue
        VALUES.append({"label": label, "value": raw, "kind": "logged",
                       "source": f"{LOG_PATH}:L{hits[0] + 1}", "log_text": LINES[hits[0]].strip()})
        out.append(float(raw))
    return out


def derived(label, formula, inputs, logged=None):
    """Compute mean / sd (sample, n-1) / se of logged values and record the formula and inputs.

    `logged` = (heading, pattern, group) points at the log's own rounded value for the same quantity;
    the script stops if the two disagree at the log's precision."""
    xs = [float(v["value"]) for name in inputs for v in VALUES if v["label"] == name]
    fn = {"mean": statistics.mean, "sd": statistics.stdev,
          "se": lambda x: statistics.stdev(x) / len(x) ** 0.5}[formula]
    rec = {"label": label, "value": fn(xs), "kind": "derived", "formula": formula, "inputs": inputs}
    if logged:
        heading, pattern, group = logged
        from_log(heading, pattern, [None] * (group - 1) + [f"{label} (as logged)"])
        raw = VALUES[-1]["value"]
        decimals = len(raw.split(".")[1]) if "." in raw else 0
        if abs(rec["value"] - float(raw)) > 0.5 * 10 ** -decimals + 1e-9:
            sys.exit(f"{FIG_ID}: {label} computes to {rec['value']:.4f} but the log says {raw}")
        rec["logged_as"] = f"{label} (as logged)"
    VALUES.append(rec)
    return rec["value"]


# ---- data: read from the log by regex, nothing typed ----
SEED_LINE = r"Macro-F1 per seed: (\d+\.\d+), (\d+\.\d+), (\d+\.\d+) \("
MEAN_LINE = r"Mean ± std: (\d+\.\d+) ± (\d+\.\d+)"
CONFIGS = [  # (log section heading prefix, method, normalisation)
    ("Run r01-r03", "Full FT", "raw"), ("Run r04-r06", "Full FT", "norm"),
    ("Run r07-r09", "LoRA r=8", "raw"), ("Run r10-r12", "LoRA r=8", "norm"),
]
SEEDS = ["13", "42", "1234"]   # the log's Setup section lists the seeds in this order
stats = {}
for heading, method, norm in CONFIGS:
    names = [f"{method} {norm} seed {s}" for s in SEEDS]
    from_log(heading, SEED_LINE, names)
    stats[(method, norm)] = (derived(f"{method} {norm} mean", "mean", names, (heading, MEAN_LINE, 1)),
                             derived(f"{method} {norm} sd", "sd", names, (heading, MEAN_LINE, 2)))

(ROOT / "research" / "figures_src" / f"{FIG_ID}.values.json").write_text(
    json.dumps({"figure_id": FIG_ID, "error_bars": "SD over 3 seeds", "values": VALUES}, indent=2,
               ensure_ascii=False), encoding="utf-8")
for v in VALUES:
    print(f"{v['label']:>26} = {float(v['value']):7.3f}  <- {v.get('source') or v['formula'] + str(v['inputs'])}")

# ---- style: modes/figures/style.md ----
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "mathtext.fontset": "stix", "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 8,
    "ytick.labelsize": 8, "legend.fontsize": 8, "axes.linewidth": 0.6, "xtick.major.width": 0.6,
    "ytick.major.width": 0.6, "xtick.major.size": 3, "ytick.major.size": 3, "lines.linewidth": 1.5,
    "lines.markersize": 4, "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
    "savefig.facecolor": "white", "pdf.fonttype": 42, "ps.fonttype": 42,
})
SERIES = {"raw": ("No normalisation", "#D55E00", "s", -0.08), "norm": ("Normalisation", "#0072B2", "o", 0.08)}

fig, ax = plt.subplots(figsize=(WIDTH_IN, WIDTH_IN / ASPECT), layout="constrained")
methods = ["Full FT", "LoRA r=8"]
for norm, (label, color, marker, dx) in SERIES.items():
    xs = [i + dx for i in range(len(methods))]
    ys = [stats[(m, norm)][0] for m in methods]
    es = [stats[(m, norm)][1] for m in methods]
    ax.errorbar(xs, ys, yerr=es, fmt=marker, color=color, label=label, capsize=2, elinewidth=0.8)
ax.set_xticks(range(len(methods)), methods)
ax.set_xlim(-0.5, len(methods) - 0.5)
ax.set_ylabel("Macro-F1 (test, %)")
ax.legend(loc="lower left", ncol=1)
# no ax.set_title(): the caption carries the title

out = ROOT / "research" / "figures"
out.mkdir(parents=True, exist_ok=True)
fig.savefig(out / f"{FIG_ID}.pdf")              # vector PDF; no bbox_inches="tight" (it changes the width)
fig.savefig(out / f"{FIG_ID}.png", dpi=200)     # preview for the critique loop
print(f"wrote research/figures/{FIG_ID}.pdf and .png, research/figures_src/{FIG_ID}.values.json")
```

Adapting it:
- A results table in the log (`| 2 | 71.9 ± 0.5 | ... |`): one `from_log(heading, r"^\| 2 \| (\d+\.\d+) ± (\d+\.\d+) \|", ["rank 2 mean", "rank 2 SD"])` call per row. Read the x positions (ranks, sizes) from the same row too, so they are checked.
- A training curve stored in a CSV or JSON artifact: the log must name the file. Read that file, record each point with `"kind": "artifact"` and `"source": "<artifact path>"`, and also read the final score from the log itself as a `logged` value the curve must end on.
- Several panels: one script, one `fig, axes = plt.subplots(1, n, sharey=True, ...)`, one values file.

## The values check

Write this once to `research/figures_src/check_values.py` and run it after every render: `python3 research/figures_src/check_values.py`. Exit code 1 means a plotted value failed; fix the log-reading code (never the number) and render again. No caption is written while it fails.

<!-- adapted from wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/shared-references/evidence-precheck.md (MIT): numeric-token equality semantics -->
```python
"""Cross-check every value in research/figures_src/*.values.json against the log (or idea.md for labels).

Run from the project root:  python research/figures_src/check_values.py   (exit 1 = a value failed)
"""
import json
import math
import re
import statistics
import sys
from pathlib import Path

NUM = re.compile(r"(?<![\w.])-?\d+(?:\.\d+)?")


def numbers(text):
    text = re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)        # 2,000 -> 2000
    return {float(x) for x in NUM.findall(text)}


log = Path("research/experimental_log.md").read_text(encoding="utf-8").splitlines()
idea_path = Path("research/idea.md")
idea = idea_path.read_text(encoding="utf-8").splitlines() if idea_path.exists() else []
DERIVE = {"mean": statistics.mean, "sd": statistics.stdev,
          "se": lambda xs: statistics.stdev(xs) / math.sqrt(len(xs))}
failed = 0
for path in sorted(Path("research/figures_src").glob("*.values.json")):
    data = json.loads(path.read_text(encoding="utf-8"))
    by_label = {v["label"]: v for v in data["values"]}
    for v in data["values"]:
        kind, ok, why = v.get("kind"), False, ""
        if kind in ("logged", "label"):
            file_lines = log if kind == "logged" else idea
            m = re.fullmatch(r".+:L(\d+)", v.get("source", ""))
            line = file_lines[int(m.group(1)) - 1] if m and 0 < int(m.group(1)) <= len(file_lines) else ""
            ok = (float(v["value"]) in numbers(line)) if kind == "logged" else (str(v["value"]) in line)
            why = f"not on {v.get('source')}"
        elif kind == "artifact":   # e.g. a training curve in a file that the log names
            src = v.get("source", "")
            named = any(src in line for line in log)
            ok = named and Path(src).is_file() and float(v["value"]) in numbers(Path(src).read_text(encoding="utf-8", errors="replace"))
            why = f"{src} is not named in the log, is missing, or lacks the value"
        elif kind == "derived":
            inputs = [float(by_label[k]["value"]) for k in v["inputs"] if k in by_label]
            if v.get("formula") in DERIVE and len(inputs) == len(v["inputs"]) >= 2:
                ok = math.isclose(DERIVE[v["formula"]](inputs), float(v["value"]), rel_tol=1e-6, abs_tol=1e-9)
            why = f"recomputing {v.get('formula')} of {v.get('inputs')} does not give {v['value']}"
            raw = str(by_label.get(v.get("logged_as"), {}).get("value", ""))
            if ok and raw:   # the log's own rounded value for the same quantity must agree
                tol = 0.5 * 10 ** -(len(raw.split(".")[1]) if "." in raw else 0) + 1e-9
                ok, why = abs(float(v["value"]) - float(raw)) <= tol, f"disagrees with the logged {raw}"
        else:
            why = f"unknown kind {kind!r}"
        if not ok:
            failed += 1
            print(f"FAIL {path.name}: {v['label']} = {v['value']}: {why}")
    print(f"{path.name}: {len(data['values'])} values checked")
print("all plotted values trace to the log" if not failed else f"{failed} value(s) failed: fix before captions")
sys.exit(1 if failed else 0)
```

How it decides:
- `logged`: the value must appear as a number on the cited log line. Numbers compare as numbers: `73.2` matches `73.20`, but `73` does not match `73.5`.
- `artifact`: the file must be named somewhere in the log, exist, and contain the value.
- `derived`: it recomputes the formula from the input values and, if `logged_as` is set, checks the result against the log's rounded value.
- `label` (diagrams): the text must appear on the cited line of `research/idea.md`.

Passing only means each number exists where the file says. It does not mean the figure supports the claim: that is the critique loop's job ([critique.md](critique.md)).
