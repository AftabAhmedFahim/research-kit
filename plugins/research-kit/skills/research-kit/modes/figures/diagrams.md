# figures: method diagrams (TikZ or matplotlib, from idea.md only)

A diagram shows the method as `research/idea.md` describes it: no component, arrow or label that the file doesn't state. No raster image generation, no AI image models, no stock icons. Back to the mode: [../figures.md](../figures.md).

## Rules

- **Labels** are copied exactly from the terms in `idea.md`: same spelling, same capitalisation. If a box needs a name the file doesn't give, ask the user or leave a visible `TODO` box; never invent one.
- **Arrows**: solid means data flow; dashed means feedback, an optional path or inference-only. Each arrow is a relation `idea.md` states.
- **Layout**: more than 8 top-level boxes get grouped into stages; no nested groups; no long diagonals that cross 3 or more rows; left-to-right or top-to-bottom, one direction per figure.
- **Text**: one font size per node role (box labels, group titles), all ≥ 8 pt at final size; math as in the paper (`$W' = W + \frac{\alpha}{r}BA$` only if `idea.md` has it).
- **Colour**: at most one accent (Okabe-Ito blue `#0072B2`) for the user's new components, always with a second cue (thicker border or bold label). Everything else black on white.
- **Edit the source**, never the exported PDF.
- Record every label with its `idea.md` line in `research/figures_src/<figure_id>.values.json` (`"kind": "label"`), so `check_values.py` covers diagrams too.

## Option A: matplotlib boxes and arrows

Good for linear pipelines with up to about 8 boxes. Axes in inches make sizes exact. The example draws the synthetic toy project's pipeline from `examples/toy-project/research/idea.md`.

```python
"""fig_method_overview: NormLoRA pipeline (diagram). Every label is copied from research/idea.md."""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

FIG_ID, WIDTH_IN, HEIGHT_IN = "fig_method_overview", 6.30, 1.1
ROOT = Path(__file__).resolve().parents[2]
IDEA = (ROOT / "research" / "idea.md").read_text(encoding="utf-8").splitlines()
LABELS = []


def label(text):
    """Return `text` only if it appears verbatim in idea.md; record the line it came from."""
    line = next((i for i, l in enumerate(IDEA, 1) if text in l), None)
    if line is None:
        raise SystemExit(f"{FIG_ID}: label {text!r} is not in research/idea.md")
    LABELS.append({"label": text, "value": text, "kind": "label", "source": f"research/idea.md:L{line}"})
    return text


plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
                     "font.size": 8, "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.facecolor": "white"})
fig = plt.figure(figsize=(WIDTH_IN, HEIGHT_IN))
ax = fig.add_axes((0, 0, 1, 1))
ax.set_xlim(0, WIDTH_IN)
ax.set_ylim(0, HEIGHT_IN)
ax.axis("off")
W, H, Y = 1.25, 0.5, HEIGHT_IN / 2   # box size and centre line, in inches


def box(x, text, accent=False):
    ax.add_patch(FancyBboxPatch((x - W / 2, Y - H / 2), W, H, boxstyle="round,pad=0.02",
                                lw=1.6 if accent else 0.8, ec="#0072B2" if accent else "black", fc="white"))
    ax.text(x, Y, text, ha="center", va="center")


def arrow(x0, x1, dashed=False):   # solid = data flow, dashed = feedback or optional path
    ax.annotate("", xy=(x1 - W / 2 - 0.04, Y), xytext=(x0 + W / 2 + 0.04, Y),
                arrowprops={"arrowstyle": "-|>", "lw": 0.8, "linestyle": "--" if dashed else "-"})


xs = [0.75, 2.33, 3.92, 5.5]
names = [label("Normalisation front-end"), label("XLM-R base"), label("LoRA adapters"), label("linear classification head")]
for x, name in zip(xs, names):
    box(x, name.replace(" ", "\n", 1), accent=name in ("Normalisation front-end", "LoRA adapters"))
for x0, x1 in zip(xs, xs[1:]):     # every arrow is a relation stated in idea.md
    arrow(x0, x1)
(ROOT / "research" / "figures_src" / f"{FIG_ID}.values.json").write_text(
    json.dumps({"figure_id": FIG_ID, "values": LABELS}, indent=2), encoding="utf-8")
(ROOT / "research" / "figures").mkdir(parents=True, exist_ok=True)
fig.savefig(ROOT / "research" / "figures" / f"{FIG_ID}.pdf")
fig.savefig(ROOT / "research" / "figures" / f"{FIG_ID}.png", dpi=200)
```

For two rows, add a second `Y`; for a feedback loop, `arrow(..., dashed=True)` with `connectionstyle="arc3,rad=0.3"` in `arrowprops`.

## Option B: TikZ (standalone)

Better for branching graphs, equations inside nodes, or when the paper's own fonts must match exactly. Write `research/figures_src/<figure_id>.tex`:

```latex
\documentclass[tikz,border=2pt]{standalone}
\usepackage{times}            % match the paper's body font (check the template)
\usetikzlibrary{arrows.meta,positioning}
\definecolor{accent}{HTML}{0072B2}
\begin{document}
\begin{tikzpicture}[
    font=\footnotesize, node distance=6mm,
    box/.style={draw, rounded corners=2pt, align=center, minimum height=8mm, text width=22mm},
    new/.style={box, draw=accent, line width=1.2pt},
    flow/.style={-{Stealth[length=2mm]}, line width=0.6pt},
    opt/.style={flow, dashed}]
  \node[new] (norm) {Normalisation\front-end};
  \node[box, right=of norm] (enc) {XLM-R base};
  \node[new, right=of enc] (lora) {LoRA adapters};
  \node[box, right=of lora] (head) {linear\classification head};
  \draw[flow] (norm) -- (enc);
  \draw[flow] (enc) -- (lora);
  \draw[flow] (lora) -- (head);
\end{tikzpicture}
\end{document}
```

`\footnotesize` is 8 pt in a 10 pt document class; a standalone file defaults to 10 pt, so it stays 8 pt if the PDF is included at its natural size (`\includegraphics{...}` without a width, or check that `text width` values make the PDF no wider than the column). Compile and preview:

```
pdflatex -interaction=nonstopmode -output-directory=research/figures_src research/figures_src/<figure_id>.tex
cp research/figures_src/<figure_id>.pdf research/figures/<figure_id>.pdf
pdftoppm -png -r 200 -singlefile research/figures/<figure_id>.pdf research/figures/<figure_id>
```

Then write `research/figures_src/<figure_id>.values.json` by hand with one `{"label", "value", "kind": "label", "source": "research/idea.md:L<n>"}` entry per node label (the same shape the matplotlib example writes), and run `check_values.py`. If LaTeX is missing (common in the Claude app), use Option A.
