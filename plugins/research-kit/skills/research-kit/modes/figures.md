# figures: publication figures drawn from the experiment log

Turn logged results into vector figures a venue will accept: a plan that ties each figure to a claim, one matplotlib script per figure that reads its numbers from `research/experimental_log.md` and records where each came from, a check that every plotted value is in the log, a critique loop on the rendered image, and captions that describe only what is visible.

## Use when

- "Make the figures for my paper from the experiment log."
- "Plot the rank ablation as a line plot with error bars, ACL column width."
- `write` step 4 hands over its `plotting_plan` from `research/paper/outline.json`.
- "My bar chart is unreadable in the PDF; fix the fonts and colours."
- "Draw a method overview diagram from idea.md."
- "Write captions for these figures" (user-supplied figures: captions only).

## Inputs

| Input | Required | Where | Notes |
|---|---|---|---|
| Experiment log | yes (plots) | `research/experimental_log.md` | The only source of plotted numbers, with artifact paths |
| Idea | yes (diagrams) | `research/idea.md` | The only source of diagram boxes, arrows and labels |
| Figure requests | no | `research/paper/outline.json` (`plotting_plan`), or the user | `figure_id`, `plot_type`, `data_source`, `objective`, `aspect_ratio` |
| Claims | no | `research/paper/claims.md`, or contributions in `idea.md` | What each figure must support |
| Venue | no | `research/brief.md` (`Venue:`) | Sets the widths and the font family |
| User figures | no | `research/figures/` + `info.json` (`"source": "user"`) | Captioned, never redrawn without asking |

Read [../shared/grounding.md](../shared/grounding.md) first; §3 (every number traces to the log) is this mode's main rule.

Ask once, only for what's missing:
1. **Venue and placement**: which template, and single-column or full-width for each figure (default: single column).
2. **Which claims** need a figure, if there is no `plotting_plan` or `claims.md`.
3. **Error bars**: if the log has several seeds but doesn't say what its ± means (SD, SE or CI), ask; don't guess.
4. **Missing data**: any value a planned figure needs that isn't in the log. The figure waits, or `experiment` logs the value first; nothing is filled in.

## Steps

1. **Figure plan → `research/figures/plan.md`.** One entry per figure; import the `plotting_plan` entries as they are, keeping their `figure_id`. Each entry has:
   - `figure_id` (semantic, never containing "Figure"), `plot_type` (`plot` or `diagram`) and the **claim** it supports (claim id from `claims.md` or the contribution in `idea.md`, quoted).
   - **Data source**: the exact log section heading and line numbers (`experimental_log.md` "## Run r13-r21", L39-L44), or the `idea.md` lines for a diagram.
   - **Evidence contract**: metric and direction (↑/↓); unit of analysis (seed, fold, example); n; what the error bars are (SD, SE or 95% CI, over what); any missing cells; whether the data allow a "best" claim.
   - **Chart type** (from the table in [figures/style.md](figures/style.md)) and why it beats a table or a sentence.
   - **Size**: width in inches (single or full, from the venue table or the width probe) and aspect ratio.
   - an empty **Critique log**.
   If any contract item is unresolved, ask instead of drawing. Show the plan to the user in a few lines and carry on unless they object.

2. **Width.** Take single- and full-width values from the venue table in [figures/style.md](figures/style.md); they are a starting point to verify against the template. If the template is available (e.g. `research/paper/`), probe `\columnwidth` and `\textwidth` as described there and record the probed values in the plan.

3. **One script per figure → `research/figures_src/<figure_id>.py`**, following the contract and template in [figures/script.md](figures/script.md):
   - numbers are read from the log by a regex scoped to one section, never typed; derived values (mean, SD, SE over seeds) are computed in the script and checked against the log's own rounded value when it has one;
   - the script writes `research/figures_src/<figure_id>.values.json` (every plotted value, its kind and its source line) and prints each value with its source;
   - style from [figures/style.md](figures/style.md): Okabe-Ito colours plus a second cue, 8 pt floor, serif to match the template, no in-image title, `pdf.fonttype: 42`, `layout="constrained"`, no `bbox_inches="tight"`;
   - saves `research/figures/<figure_id>.pdf` (vector) and `research/figures/<figure_id>.png` (preview, 200 dpi).
   Run it: `python3 research/figures_src/<figure_id>.py`.
   Diagrams follow [figures/diagrams.md](figures/diagrams.md) instead: matplotlib boxes and arrows or standalone TikZ, labels only from `idea.md`, no raster image generation.

4. **Verify every plotted value.** Write `research/figures_src/check_values.py` once (code in [figures/script.md](figures/script.md)) and run it after every render:
   ```
   python3 research/figures_src/check_values.py
   ```
   It checks each entry of every `*.values.json`: a logged value must appear on its cited log line; an artifact value must be in a file the log names; a derived value must recompute from its inputs and agree with the log's rounded figure; a diagram label must appear on its cited `idea.md` line. Exit code 1 blocks captions. Fix the reading code, never the number. Then read the printed provenance and compare 2-3 values per figure with the log yourself.

5. **Export checks** for each PDF:
   - **Width**: the exported width equals the planned width. `pdfinfo research/figures/<figure_id>.pdf` shows `Page size: <w> x <h> pts` (w ÷ 72 = inches); without poppler, `python3 -c "import re,sys; print(re.findall(rb'/MediaBox \[[^\]]*\]', open(sys.argv[1],'rb').read()))" research/figures/<figure_id>.pdf`. Effective font size = 8 pt × (slot width ÷ exported width) must stay ≥ 8 pt.
   - **Fonts embedded, no Type 3**: `pdffonts research/figures/<figure_id>.pdf` lists every font with `emb yes` and type TrueType. Without poppler, a rough check: `python3 -c "import sys; d=open(sys.argv[1],'rb').read(); print('Type3 font: fix pdf.fonttype' if b'/Type3' in d else 'no Type 3 fonts')" research/figures/<figure_id>.pdf`.
   - Opaque white background; vector text (only a dense scatter may be `rasterized=True`).

6. **Critique loop, at most 3 rounds per figure** ([figures/critique.md](figures/critique.md)): view the PNG; check it against the plan's objective and the log (values, labels and units, legend, overlaps, legibility at final size, grayscale, honest axes, consistency with the other figures); fix the script; re-run steps 3-5; log each change in the plan's Critique log. Stop when a round finds nothing or after round 3; anything still open is reported.

7. **Captions → `research/figures/info.json`**, written only after the final render and a passing `check_values.py`, following [figures/critique.md](figures/critique.md): first sentence says what is plotted (never "Figure N"), then the takeaway (true for every series, or qualified), then encodings, n, error-bar definition and units. Only what is visible. `info.json` is `{ "<file>": {"figure_id", "caption", "source": "generated|user"} }`, compatible with `write`. User-supplied figures: view each, caption only what is visible, `"source": "user"`.

8. **Report** to the user: each figure with its file, claim, width and error-bar definition; the `check_values.py` result; any figure not drawn and why (missing log values, unresolved contract); open critique items; and the reminder line from grounding.md §7. If `write` called this mode, return to `write` step 4, which copies the final files into `research/paper/figures/`.

## Outputs

- `research/figures/plan.md`: the figure plan with evidence contracts and critique logs
- `research/figures/<figure_id>.pdf` (vector) and `research/figures/<figure_id>.png` (preview)
- `research/figures/info.json`: captions and sources, keyed by file name
- `research/figures_src/<figure_id>.py` (or `.tex` for a TikZ diagram): one script per figure
- `research/figures_src/<figure_id>.values.json`: every plotted value or label with its source
- `research/figures_src/check_values.py`: the values check

The log and `idea.md` are read, never edited. User figures and their `info.json` entries are kept as they are. Nothing outside `research/figures/` and `research/figures_src/` is written.

## Quality gates

Before handing back, check each and fix what fails:

- [ ] **Every plotted value comes from the log**: `check_values.py` exits 0, every figure has a `values.json`, and you compared a sample of printed values with the log lines they cite (grounding §3).
- [ ] **No typed numbers**: no figure script contains a plotted number as a literal; widths, aspect ratios and style constants are the only literals.
- [ ] **Uncertainty defined**: every multi-seed value has error bars or a band, and the plan and caption say SD, SE or CI and n; single runs say "single run".
- [ ] **Colourblind-safe**: Okabe-Ito or Paul Tol colours, and every series has a second cue (marker, line style, hatching or direct label).
- [ ] **Legible**: exported width equals the planned width; all text ≥ 8 pt at that width; no in-image title; no clipped or overlapping text.
- [ ] **Fonts embedded** (TrueType, no Type 3); vector PDF; opaque white background.
- [ ] **Honest encodings**: bars start at zero; compared panels share axes; missing cells are gaps; no significance marks the log doesn't report.
- [ ] **Diagrams** use only boxes, arrows and labels from `idea.md`; no raster or AI-generated images.
- [ ] **Captions** describe only what is visible, contain no "Figure N", qualify any takeaway that doesn't hold for every series, and use "significantly" only for tests in the log (grounding §4).
- [ ] **Critique loop** ran on every figure (≤ 3 rounds), with the changes logged in `plan.md`; open items reported.
- [ ] Reminder line given once (grounding §7).

## Hand-offs

- **Before:** `experiment` writes and analyses the log (and logs any value a figure is missing); `idea` writes `idea.md` for diagrams.
- **After:** `write` places the figures (from `info.json`, copying files into `research/paper/figures/`) and runs `po_tools.py gates`, which also flags caption decimals that aren't in the log; `review` judges them in the compiled PDF.
- **Called by** `write` step 4 with its `plotting_plan`; return there when done.
- **Interop** ([../shared/interop.md](../shared/interop.md)): if Claude Science `sci-core-figure-style` is installed, offer it for house style. Its output still goes through `check_values.py`, the critique loop and the caption rules here.

## Environment notes

- **Claude Code / other agents:** runs the scripts locally. Needs Python 3.9+ with matplotlib ≥ 3.5 (`pip install matplotlib` if missing; ask first). `pdfinfo`, `pdffonts` and `pdftoppm` come with poppler; without it use the Python fallbacks in step 5. View PNGs with the Read tool.
- **Claude app:** matplotlib is usually present in the sandbox, so the whole mode runs. LaTeX usually isn't: use matplotlib diagrams instead of TikZ, and skip the width probe (use the venue table and say so). Offer `research/figures/` and `research/figures_src/` as downloads.
- If no Times font is installed, matplotlib falls back to DejaVu Serif; tell the user the figure font won't match the body text exactly.
- Agents that can't view images: the critique loop can't run. Say so, run every other check, and ask the user to look at each PNG.

## Sources

Rules adapted (restated in our own words unless marked) from:
- `Orchestra-Research/AI-Research-SKILLs@773a529:20-ml-paper-writing/academic-plotting/SKILL.md` and `references/style-guide.md` (MIT): chart-type selection, the venue width table (marked in [figures/style.md](figures/style.md); ACL and CVPR values corrected from the official kits), legend, panel-label and caption practice, the accent colour for "ours". Its image-generation workflow, "Ocean Dusk"/"deep" palettes and 7 pt minimum are not used.
- `Orchestra-Research/AI-Research-SKILLs@773a529:20-ml-paper-writing/academic-plotting/references/data-visualization.md` and `ml-paper-writing/references/writing-guide.md` (MIT): PDF + PNG export, no in-figure titles, vector output.
- `Orchestra-Research/AI-Research-SKILLs@773a529:20-ml-paper-writing/ml-paper-writing/templates/acl/formatting.md` (MIT, vendored ACL kit facts): ACL column and text widths, never colour alone.
- `google-research/paper-orchestra@d9bae99:templates/cvpr2025/guidelines.md` (Apache-2.0): a second cue besides colour, fonts matching the body, CVPR column width.
- `K-Dense-AI/scientific-agent-skills@4c84072:skills/scientific-visualization/SKILL.md`, `assets/publication.mplstyle`, `references/color_palettes.md`, `references/publication_guidelines.md`, `references/journal_requirements.md` (MIT): the rcParams block and the palette section (both marked in [figures/style.md](figures/style.md)), the `bbox_inches="tight"` warning, Type 42 fonts, honest axes, missing-is-not-zero, IEEE widths. Palette values from Wong (Nature Methods, 2011) and Paul Tol (SRON/EPS/TN/09-002).
- `K-Dense-AI/scientific-agent-skills@4c84072:skills/scientific-writing/references/figures_tables.md` (MIT): figure vs table vs prose, provenance per script, caption contents.
- `Galaxy-Dawn/claude-scholar@a37613c:skills/publication-chart-skill/SKILL.md`, `references/chart-selection.md`, `references/publication-qa-checklist.md` (MIT): the evidence contract before plotting and the critique questions. Its pubfig/pubtab auto-install route is not used.
- `wanshuiyin/Auto-claude-code-research-in-sleep@ae2e4ae:skills/figure-spec/SKILL.md` (MIT): diagram layout rules (grouping, arrow semantics, no long diagonals, edit the source). `skills/shared-references/evidence-precheck.md` (MIT): numeric-token matching in `check_values.py` (marked in [figures/script.md](figures/script.md)).
- Not used: ARIS `paper-figure` (mixed provenance), K-Dense `matplotlib` (ambiguous license), and any image-generation workflow.
- Written fresh: `research/figures/plan.md` (the notes proposed `figures_src/plan.json`; the workspace contract puts the plan in `figures/`), the figure-script contract and template with `values.json` provenance, `check_values.py`, the width probe and effective-font-size rule, the caption honesty rule, the 3-round critique loop with its change log and stop rule, the diagram label check, and `info.json` compatibility with `write`.

Full notes: `docs/dev/sources.md` in the repository.
