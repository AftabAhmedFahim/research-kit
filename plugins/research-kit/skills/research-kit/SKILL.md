---
name: research-kit
description: Research workflow kit for ML/NLP/CV projects. Find and novelty-check ideas, run verified literature surveys, deep-read papers, design and document datasets, plan and log experiments, work Kaggle competitions, write LaTeX conference papers from an idea and an experiment log, make publication figures, simulate peer review, write rebuttals, audit citations and claims, and polish academic prose. Use when the user wants help with any step of a research project or paper - research ideas, related work, a literature review, reading an arXiv paper, building or publishing a dataset, experiment plans and ablations, results analysis, a Kaggle competition, drafting or compiling a paper, figures, reviewing a draft, answering reviewers, checking a bibliography, or tightening academic writing. Modes - idea, survey, read, dataset, experiment, kaggle, write, figures, review, revise, cite, polish.
license: MIT
compatibility: Needs Python 3.9+ and network access to scholarly APIs (arXiv, Crossref, OpenAlex, DBLP). LaTeX (latexmk) is optional, for compiling papers.
metadata:
  version: "0.1.0"
  homepage: https://github.com/AftabAhmedFahim/research-kit
---

# research-kit

One skill, twelve modes, covering a student team's research workflow from idea to camera-ready.
Every mode reads and writes the same `research/` folder in the user's project, so the modes chain together.
Every mode refuses to invent results, numbers or citations: missing facts become questions or visible TODOs.

## Pick a mode

| mode | use it when | file |
|---|---|---|
| idea | find a research gap, novelty-check candidate ideas, write a proposal (coming in v0.1.0) | `modes/idea.md` |
| survey | run a verified literature survey or draft related work (coming in v0.1.0) | `modes/survey.md` |
| read | deep-read one paper into structured notes and a reproduction checklist (coming in v0.1.0) | `modes/read.md` |
| dataset | design, annotate, document or publish a dataset (coming in v0.1.0) | `modes/dataset.md` |
| experiment | plan, run, log or analyse experiments and ablations (coming in v0.1.0) | `modes/experiment.md` |
| kaggle | work a Kaggle competition: CV, baseline, submissions, writeup (coming in v0.1.0) | `modes/kaggle.md` |
| write | turn an idea and an experiment log into a compiled LaTeX paper (coming in v0.1.0) | `modes/write.md` |
| figures | make publication figures from the experiment log (coming in v0.1.0) | `modes/figures.md` |
| review | simulate peer review of a compiled paper (coming in v0.1.0) | `modes/review.md` |
| revise | turn reviews into revisions and a point-by-point rebuttal (coming in v0.1.0) | `modes/revise.md` |
| cite | audit a bibliography and the paper's claims against evidence (coming in v0.1.0) | `modes/cite.md` |
| polish | edit for academic tone without changing meaning (coming in v0.1.0) | `modes/polish.md` |

Read only the chosen `modes/<mode>.md`, then follow it. Don't load other mode files unless that mode hands off to them.

If the request is ambiguous, ask which mode, offering at most 4 options. Common confusions:
- "check my paper": `review` (quality and soundness), `cite` (references and claim support) or `polish` (wording).
- "related work": `survey` builds it from verified searches; `write` places it inside a paper.
- "help with my results": `experiment` analyses runs; `figures` plots them; `write` writes them up.

A mode marked "coming in v0.1.0" has no file yet: say so, and offer the closest built mode.

## How users call a mode

- Plain language: "find related work on Bengali sentiment analysis", "review my paper".
- By name: "research-kit survey: low-resource NER", "use research-kit polish on section 3".
- In Claude Code: `/research-kit:survey low-resource NER` (one shortcut per mode).

## Always-on rules

Read [shared/grounding.md](shared/grounding.md) before the first step of any mode. In short:
- Never invent results, numbers, datasets, quotes or citations.
- Every citation is verified against a bibliographic source before use.
- Every number traces to the experiment log or to a computed value.
- Claims are scoped to the evidence: no "state of the art" against baselines that weren't run.
- Scores from self-review or idea ranking are heuristics, never predictions.
- Ask before anything with outside effects (uploads, submissions, pushes).
- Once per deliverable, remind the user to verify the output and disclose AI assistance as their venue or course requires.

## Workspace

All modes share `research/` in the user's project root: `brief.md`, `idea.md`, `experimental_log.md`, `lit/`, `refs.bib`, `paper/`, `reviews/` and more. Each mode states exactly which files it reads and writes. Never overwrite a file the user wrote without saying so first; never delete anything. Full contract and file formats: [shared/workspace.md](shared/workspace.md).

## Environment

`SKILL_DIR` in the mode files means this skill's folder: `${CLAUDE_SKILL_DIR}`. If that placeholder was not replaced with a path, use the folder that contains this SKILL.md.

Scripts (standard-library Python 3.9+):
- `SKILL_DIR/scripts/po_tools.py`: citation lookup, BibTeX building, LaTeX compile, pre-submission gates.
- `SKILL_DIR/scripts/search.py`: arXiv, OpenAlex, Semantic Scholar and DBLP search with logging.

Claude app vs Claude Code vs other agents (network limits, no GPU in the app, LaTeX, `python3` on Windows): [shared/environments.md](shared/environments.md).

Other shared references, loaded only when a mode points to them:
- [shared/citations.md](shared/citations.md): how to verify papers and build `refs.bib`.
- [shared/venues.md](shared/venues.md): where to fetch official LaTeX kits, review forms and limits.
- [shared/interop.md](shared/interop.md): when to hand off to other installed skills.

## Credits

Built from adapted, permissively licensed upstream skills; see NOTICE.md in the research-kit repository (https://github.com/AftabAhmedFahim/research-kit) for every source and license.
