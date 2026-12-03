# NOTICE

research-kit is licensed under the MIT License (see [LICENSE](LICENSE)). Copyright (c) 2026 Aftab Ahmed Fahim.

The skill's modes adapt rules and procedures from the permissively licensed projects below. Ideas were restated in research-kit's own words; where a passage stays close to its source (a rubric, a checklist, a scoring form), the mode file marks it with an `<!-- adapted from <owner>/<repo>@<sha>:<path> (<license>) -->` comment. Each project's license text is in [third_party/licenses/](third_party/licenses/) and ships inside the release ZIP under `research-kit/licenses/`. Exact files and pinned commits are in [third_party/UPSTREAM.lock.json](third_party/UPSTREAM.lock.json); per-mode notes are in [docs/dev/sources.md](docs/dev/sources.md).

## Sources

| Project | Commit | License | Used in modes |
|---|---|---|---|
| [Ar9av/PaperOrchestra](https://github.com/Ar9av/PaperOrchestra) | `bd37acd` | MIT | read, write, review, cite |
| [blader/humanizer](https://github.com/blader/humanizer) | `a32f244` | MIT | polish |
| [Galaxy-Dawn/claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar) | `a37613c` | MIT | idea, survey, dataset, experiment, kaggle, write, figures, review, revise, cite, polish |
| [google-deepmind/science-skills](https://github.com/google-deepmind/science-skills) | `370f8f3` | Apache-2.0 | survey, read |
| [google-research/paper-orchestra](https://github.com/google-research/paper-orchestra) | `d9bae99` | Apache-2.0 | write, figures |
| [huggingface/skills](https://github.com/huggingface/skills) | `6d0f085` | Apache-2.0 | dataset, experiment |
| [JeanDiable/academic-research-plugin](https://github.com/JeanDiable/academic-research-plugin) | `035709c` | MIT | idea, survey, review, revise, cite, polish |
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) | `4c84072` | MIT | idea, write, figures, review, polish |
| [NVIDIA/nvidia-kaggle](https://github.com/NVIDIA/nvidia-kaggle) | `2b78cf2` | MIT | dataset, kaggle |
| [Orchestra-Research/AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-Research-SKILLs) | `773a529` | MIT | idea, dataset, experiment, write, figures, polish |
| [ultimatile/arxiv-skills](https://github.com/ultimatile/arxiv-skills) | `ade1336` | MIT | read |
| [wanshuiyin/Auto-claude-code-research-in-sleep](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) | `ae2e4ae` | MIT | idea, survey, read, experiment, figures, review, revise, cite |

## Apache-2.0 sources: statement of changes

The following Apache-2.0 projects ship no NOTICE file at the pinned commits, so there is no upstream NOTICE text to reproduce. research-kit **modified** their material as follows:

- **google-research/paper-orchestra**: the multi-agent paper-writing pipeline (outline, literature review, section writing, refinement prompts and the review rubric) was distilled into the `write` mode (`modes/write.md`, `modes/write/*.md`) and the `po_tools.py` helper. Changes: one agent performs every step instead of Gemini API calls; web search and scholarly APIs replace Google Search grounding; Crossref and arXiv verify citations; diagrams are TikZ or matplotlib instead of an image model; the refinement rule "never explicitly state a limitation" was dropped; numeric, citation, anonymity, review-mode and page-limit gates were added; the workspace was reorganised. Venue templates (CVPR/ICLR) are not redistributed: the `write` mode fetches them at run time.
- **huggingface/skills**: rules about the `hf` CLI, dataset cards and TRL training were restated in the `dataset` and `experiment` modes. No code or text was copied.
- **google-deepmind/science-skills**: arXiv and OpenAlex API usage rules informed `scripts/search.py` and the `survey` mode. No code or text was copied. The data sources themselves (arXiv, OpenAlex) have their own terms of use.

## Not included

research-kit contains no text from Anthropic's skills (including the Claude Science and document skills), from Imbad0202/academic-research-skills (CC BY-NC 4.0), or from repositories without a confirmed license. It may *name* some of them as optional hand-offs when they are installed (see `shared/interop.md`). No third-party LaTeX `.sty`, `.cls` or `.bst` files are committed or bundled.
