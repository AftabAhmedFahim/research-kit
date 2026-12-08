# figures: style, sizes, palettes and encodings

The house style for every generated figure. A figure is drawn at its final physical size, so 8 pt in the script is 8 pt on the page. Back to the mode: [../figures.md](../figures.md).

## Figure, table or prose?

- Exact values the reader will look up: a **table** (`write` builds it from the log).
- A pattern, trend or comparison: a **figure**.
- Two or three numbers: a sentence.
- Don't show the same numbers as a figure and a table unless each does a different job (e.g. the table gives exact values, the figure shows the trend across ranks).

## Chart type

| Data | Chart |
|---|---|
| Steps, epochs or a swept hyperparameter on the x-axis | line plot with markers (log-x for ranks, LRs, data sizes) |
| N methods × M datasets or settings | dot plot with error bars, or grouped bars |
| Ranking on one metric | horizontal bars, sorted |
| Distributions (per-seed, per-example, lengths) | box, violin or ECDF; show the points when n is small |
| Matrix (confusion, attention, layer × task) | heatmap with a colour bar and the values written in the cells when they fit |
| Parts of a whole | stacked bar |
| Method overview | diagram ([diagrams.md](diagrams.md)) |

Avoid pie charts, 3D, dual y-axes, and radar charts (unless there are only a few comparable axes).

## Base rcParams

<!-- adapted from K-Dense-AI/scientific-agent-skills@4c84072:skills/scientific-visualization/assets/publication.mplstyle (MIT) -->
```python
STYLE = {
    "font.family": "serif", "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "mathtext.fontset": "stix", "text.usetex": False,
    "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8,
    "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8,
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "xtick.major.size": 3, "ytick.major.size": 3,
    "lines.linewidth": 1.5, "lines.markersize": 4,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
    "savefig.dpi": 300, "savefig.facecolor": "white", "savefig.transparent": False,
    "pdf.fonttype": 42, "ps.fonttype": 42,      # TrueType embedding, never Type 3
    "image.cmap": "viridis",
}
```

- 8 pt is the floor for every text element at final size, including tick labels, legends and in-cell heatmap values.
- Serif matches Times-based templates (ACL, CVPR, ICML, NeurIPS, IEEE). For a sans-serif template, use `"font.family": "sans-serif"` with `["Helvetica", "Arial", "DejaVu Sans"]`.
- If matplotlib warns `findfont: Font family 'Times New Roman' not found`, it falls back to DejaVu Serif. That is acceptable, but tell the user.

## Widths (verify against the template)

<!-- adapted from Orchestra-Research/AI-Research-SKILLs@773a529:20-ml-paper-writing/academic-plotting/references/style-guide.md (MIT); ACL and CVPR values corrected from the official kits -->
| Venue | Single column (in) | Full width (in) |
|---|---|---|
| ACL / ARR / EMNLP / NAACL | 3.03 (7.7 cm) | 6.30 (16.0 cm) |
| CVPR / ICCV | 3.25 | 6.875 |
| ICML | 3.25 | 6.75 |
| AAAI | 3.3 | 7.0 |
| IEEE (conference and journal) | 3.5 | 7.16 |
| NeurIPS, ICLR (single-column layout) | about 2.65 for a half-width panel | 5.5 |

These change with template years. When the template is available, probe the real values: put `\typeout{COLW=\the\columnwidth}\typeout{TEXTW=\the\textwidth}` after `\begin{document}` in a scratch copy of `main.tex`, compile, and read `COLW=...pt` from the log (72.27 pt = 1 in). Use the probed width and record it in `research/figures/plan.md`.

- Set `figsize=(width_in, width_in / aspect)` and include the figure with `width=\linewidth` (single column) or in `figure*` at `width=\textwidth`. Never rescale in LaTeX.
- **Effective font size** = nominal pt × (included width ÷ exported PDF width). It must stay ≥ 8 pt. If the PDF is wider than its slot, the text shrinks.

## Palette

<!-- adapted from K-Dense-AI/scientific-agent-skills@4c84072:skills/scientific-visualization/references/color_palettes.md (MIT); colour values from Wong, Nature Methods 8:441 (2011) and Paul Tol, SRON/EPS/TN/09-002 -->
- **Default qualitative palette: Okabe-Ito**, on-white subset for lines and markers, in this order: `#0072B2` (blue), `#D55E00` (vermillion), `#009E73` (green), `#CC79A7` (purple), `#000000` (black). The other Okabe-Ito colours (`#E69F00`, `#56B4E9`, `#F0E442`) fall below 3:1 contrast on white: use them only for filled areas with a dark edge.
- **Alternatives (Paul Tol):** bright (up to 7 series), high-contrast (up to 3, survives grayscale best), vibrant (up to 7), muted (up to 9). More series than a palette supports means the figure has too many series: split it into panels.
- Never interpolate a qualitative palette, and never use matplotlib's default cycle or seaborn "deep".
- **Continuous data:** `viridis` or `cividis` (sequential). Use a diverging map (`RdBu_r`) only when there is a meaningful centre, with `TwoSlopeNorm` or `CenteredNorm`. Never `jet` or rainbow. Give NaN an explicit colour (`cmap.with_extremes(bad="lightgrey")`) and say so in the legend or caption.
- **"Ours"** may take the single accent colour (`#0072B2`) with baselines in muted tones, but it still gets its own marker or line style.

## Encodings

- **Never colour alone.** Every series also gets a distinct marker (`o s ^ D v`) or line style (`- -- : -.`), bars get hatching (`/ \\ x .`), or series are labelled directly. Check the grayscale render in the critique loop.
- **Honest axes:** bars start at zero; a line or dot plot may start elsewhere if the axis is visibly labelled; panels that are compared share limits (`sharey=True`); log axes are labelled as such, with zeros handled and stated; no axis padded far past the data to flatten differences.
- **Uncertainty:** whenever a plotted value comes from several seeds or folds, show error bars or a band, and say in the plan and the caption what they are (SD, SE or 95% CI) and over what (n seeds). A bootstrap CI uses a fixed seed. Single-run values get no error bars, and the caption says "single run".
- **Significance markers** (stars, brackets) only when the log reports the test, its p-value and its correction.
- **Missing is not zero.** Missing cells are NaN gaps, lines are not drawn across them, and the legend or caption marks them.
- **No title inside the image.** The caption carries the title. Panel labels `(a)`, `(b)` sit at the same place in every panel, outside the data.
- **Legend:** no frame; inside the axes only if it covers no data, otherwise below with `ncol`, or replaced by direct labels.
- Categories in a meaningful order (by size, by method family, baselines first then ours), the same order in every figure.

## Export

- Use `layout="constrained"` in `plt.subplots`/`plt.figure` (matplotlib ≥ 3.5) and never call `tight_layout()` after it.
- Don't use `bbox_inches="tight"`: it changes the page size, LaTeX rescales the figure, and the text shrinks. If tight cropping is used anyway, check that the exported width is still at most the target.
- Save the vector PDF and a PNG preview: `fig.savefig(".../<id>.pdf")` and `fig.savefig(".../<id>.png", dpi=200)`.
- A dense scatter may set `rasterized=True` on that one artist, so text and axes stay vector. Never save a plot as raster only.
- Opaque white background (`savefig.facecolor: white`), no transparency.
