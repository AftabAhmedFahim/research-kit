# figures: critique loop, captions and info.json

Back to the mode: [../figures.md](../figures.md).

## The critique loop (at most 3 rounds per figure)

Each round:

1. **Render**: run `python3 research/figures_src/<figure_id>.py`, then `python3 research/figures_src/check_values.py`. A failing value is fixed before anything else.
2. **Look**: open `research/figures/<figure_id>.png` and view it (Claude Code: the Read tool shows images; Claude app: view the file in the sandbox). Judge the image you see, not the code you wrote.
3. **Check** it against the plan entry (objective, claim, evidence contract) and against the log, item by item:
   - **Values**: spot-check 2-3 plotted points against the numbers printed by the script and the log lines they cite; the ordering of series matches the log (e.g. if the log has A > B, the plot shows A above B).
   - **Objective**: the comparison the claim needs is the one the eye makes first (adjacent, same axis, same scale). If the figure doesn't show what the plan says it should, change the chart, not the claim.
   - **Labels**: every axis has a label with units (`%`, `GPU-hours`, `tokens`); tick labels readable; no jargon that the paper doesn't define; method names identical to the paper's (`\method` name, baseline names from the log).
   - **Legend**: present when there are 2+ series, covers no data, names match the caption; or direct labels instead.
   - **Overlaps**: no clipped or overlapping text, markers hidden behind error bars, or labels outside the figure.
   - **Legibility**: every text element ≥ 8 pt at final width (it is, if the PDF width equals the slot and the rcParams are unchanged); line widths ≥ 0.5 pt.
   - **Grayscale**: series remain distinguishable without colour (markers, line styles, hatching). Render a check with `python3 -c "from PIL import Image; Image.open('research/figures/<figure_id>.png').convert('L').save('research/figures_src/<figure_id>_gray.png')"` if Pillow is installed, or judge from the second cues.
   - **Honesty**: bars start at zero; compared panels share limits; error bars present when the plan says seeds exist, and absent otherwise; no significance marks the log doesn't report; missing cells shown as gaps.
   - **Consistency**: same fonts, line widths, colours and series order as the other figures in the paper.
   - **Diagrams**: every box and arrow matches `idea.md` ([diagrams.md](diagrams.md)).
4. **Fix** the script (never the exported file), and append one line per change to the figure's **Critique log** in `research/figures/plan.md`: `round <n>: <issue> -> <change>`.

**Stop rule**: stop when a round finds nothing to fix, or after round 3. Anything still open after round 3 goes into the plan entry as `open: <issue>` and into the report to the user; don't keep iterating silently.

## Captions (after the final render only)

- Write captions only from what is visible in the final PNG and what the plan says the figure encodes. Never describe a trend that isn't visible or a value that isn't plotted.
- **First sentence**: what is plotted ("Test macro-F1 of full fine-tuning and LoRA with and without the normalisation front-end."). Never "Figure N shows", "This figure" or a number for the figure: LaTeX numbers it.
- **Then** the takeaway, **then** the encodings and the details: what the markers, colours or line styles mean; n (seeds, folds, examples); what the error bars or bands are (SD, SE or 95% CI, and over what); units if not on the axes; "single run" when there are no error bars.
- **Takeaway honesty**: the takeaway must hold for every plotted series and setting, or be qualified ("on 3 of 4 datasets", "except at rank 16"). Use "higher" or "lower" for differences the log hasn't tested; "significantly" only if the log reports the test and it passes (see [../../shared/grounding.md](../../shared/grounding.md) §4).
- Numbers in a caption follow the same rule as numbers in the paper: copied from the log at the log's precision. `write` runs `po_tools.py gates` on the paper, which flags any caption decimal that isn't in the log.
- Captions stand alone: define any abbreviation used in the figure.

## `research/figures/info.json`

The hand-off to `write`. One entry per figure file, keyed by the file name `write` will include:

```json
{
  "fig_main_results.pdf": {
    "figure_id": "fig_main_results",
    "caption": "Test macro-F1 of full fine-tuning and LoRA (r = 8), with and without the normalisation front-end. ...",
    "source": "generated"
  },
  "pipeline_sketch.pdf": {
    "figure_id": "fig_user_pipeline",
    "caption": "...",
    "source": "user"
  }
}
```

- `source` is `"generated"` for figures this mode made and `"user"` for figures the user supplied (view each one and caption only what is visible; their values are not checked by `check_values.py`, so say so in the report).
- If `info.json` already exists, read it and update only the entries for figures you (re)generated; keep the user's entries as they are.
- Optional extra keys are fine (`"width": "column"`, `"claim": "C2"`); `write` ignores keys it doesn't use.
