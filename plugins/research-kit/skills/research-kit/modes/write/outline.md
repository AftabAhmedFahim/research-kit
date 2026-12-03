# write: the outline (`research/paper/outline.json`)

<!-- adapted from google-research/paper-orchestra@d9bae99:methods/prompts/outline_agent.py (Apache-2.0), via the research-kit seed. Modified by research-kit: paths moved to the research/ workspace; figure generation handed to the figures mode; diagrams limited to TikZ/matplotlib. -->

Read `idea.md`, `experimental_log.md`, the template and `guidelines.md` together before writing anything. Output one JSON object with exactly three keys.

## `plotting_plan`

The figures that visually prove the hypothesis. A list of objects:

- `figure_id`: a semantic id such as `fig_ablation_lr_sensitivity`, never containing the word "Figure".
- `title`
- `plot_type`: exactly `"plot"` or `"diagram"`.
- `data_source`: `"idea.md"`, `"experimental_log.md"` or `"both"`.
- `objective`: what the figure must show and which claim in `claims.md` it supports. For a plot, name the chart type here.
- `aspect_ratio`: one of 1:1, 1:4, 2:3, 3:2, 3:4, 4:1, 4:3, 4:5, 5:4, 9:16, 16:9, 21:9.

If the user supplied every figure, list their figures instead and skip generating any.

## `intro_related_work_plan`

Search instructions only, no paper text yet. The Introduction and the Related Work search different tiers of literature.

- `introduction_strategy` (macro context, 10-20 papers):
  - `hook_hypothesis`
  - `problem_gap_hypothesis`, scoped strictly to what the log evaluates
  - `search_directions`: 3-5 queries for real-world impact and surveys, and 3-5 for foundational papers
- `related_work_strategy` (micro-level technical baselines, 30-50 papers):
  - `overview`
  - `subsections`: 2-4 methodology clusters, each with:
    - `subsection_title`
    - `methodology_cluster`
    - `sota_investigation_mission`: no searches past the cutoff, and no new competitors that aren't in the log
    - `limitation_hypothesis`
    - `limitation_search_queries`: narrow queries
    - `bridge_to_our_method`

For a short or workshop paper, scale the paper counts down roughly in proportion to the page limit (a 4-page paper: about 5-8 intro papers and 10-20 related-work papers).

## `section_plan`

The remaining sections (Abstract, Method, Experiments, Conclusion, end matter and any appendix) as a list of `{section_title, subsections: [{subsection_title, content_bullets, citation_hints}]}`.

- Bullets point at specific source material: "Formalize the gated fusion loss from Eq. 2 of idea.md", not "Describe the model".
- No orphan subsections: if there's an X.1, there must be an X.2.
- Propose rigorous math only where the idea or log supports it.
- `citation_hints` cover every dataset, baseline, metric, optimizer, architecture, foundation model and framework mentioned, however obvious (AdamW, ResNet, ImageNet, CLIP, LLaMA...).
  - Write a hint as `Author (Exact Title)` only when you're certain of both.
  - Otherwise write `research paper or technical report introducing '<exact name>'`.
- Each Experiments subsection names the claim (from `claims.md`) it tests.

After the literature step, each subsection also gets a `citation_candidates` list of verified keys.
