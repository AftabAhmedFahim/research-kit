# research-kit

[![CI](https://github.com/AftabAhmedFahim/research-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/AftabAhmedFahim/research-kit/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/AftabAhmedFahim/research-kit)](https://github.com/AftabAhmedFahim/research-kit/releases/latest)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Agent Skill](https://img.shields.io/badge/Agent%20Skill-Claude%20app%20%7C%20Claude%20Code%20%7C%20other%20agents-8A2BE2)](docs/INSTALL.md)

**One research skill with 12 modes for ML/NLP/CV student teams.** research-kit takes a project from idea to camera-ready:
- find and novelty-check ideas, survey the literature, deep-read papers;
- build datasets, plan and log experiments, work Kaggle competitions;
- write LaTeX papers from your experiment log, make figures, simulate peer review, answer reviewers, audit citations and polish prose.

Every mode shares one `research/` folder in your project, so outputs chain together. Every mode follows the same rule: **nothing is invented**. Citations are verified against Crossref/arXiv, numbers trace to your experiment log, and missing facts become questions or visible TODOs. It works in the Claude app, in Claude Code (with `/research-kit:<mode>` shortcuts), and in other agents that read `SKILL.md` skills.

## Modes

| Mode | Use it when | You get |
|---|---|---|
| `idea` | you need a novel, feasible project for your compute and deadline | scored candidates, novelty searches, a proposal |
| `survey` | you need related work or a literature review | verified papers, taxonomy and gaps, survey, related-work draft, `refs.bib` |
| `read` | you need to understand or reimplement one paper | structured notes with equations and a reproduction checklist |
| `dataset` | you're building or releasing a dataset | guidelines, agreement plan, leakage-safe splits, datasheet, HF card |
| `experiment` | you're planning, running or analysing experiments | ablation plan, seeded scripts, a complete log, mean ± std and significance tests |
| `kaggle` | you're in a Kaggle competition | rules summary, LB-mirroring CV, baseline, confirmed submissions, writeup |
| `write` | experiments are done and you need the paper | a compiled, anonymised LaTeX paper that passes number/citation/anonymity/page gates |
| `figures` | you need publication figures | one script per figure, vector PDFs, values checked against the log |
| `review` | you want a critique before submitting | a three-persona review on the venue's form and a prioritised fix list |
| `revise` | real reviews arrived | atomic review points, paper edits, a point-by-point rebuttal within the limit |
| `cite` | you want to trust your bibliography and claims | re-verified references, published versions, a claim-evidence audit |
| `polish` | the writing is padded or overclaims | an accept/reject diff that never changes numbers, citations or LaTeX |

Details for every mode: [docs/USAGE.md](docs/USAGE.md).

## Install

**Claude Code (recommended).** Adds the skill and the 12 `/research-kit:<mode>` shortcuts:

```bash
claude plugin marketplace add AftabAhmedFahim/research-kit && claude plugin install research-kit@research-kit
```

**macOS / Linux** (any agent that reads `~/.claude/skills`):

```bash
curl -fsSL https://raw.githubusercontent.com/AftabAhmedFahim/research-kit/main/install.sh | bash
```

**Windows (PowerShell):**

```powershell
irm https://raw.githubusercontent.com/AftabAhmedFahim/research-kit/main/install.ps1 | iex
```

**Other agents (skills CLI):**

```bash
npx skills add AftabAhmedFahim/research-kit
```

**Claude app** (no one-liner possible): download `research-kit.zip` from the [latest release](https://github.com/AftabAhmedFahim/research-kit/releases/latest), then go to **Customize > Skills**, click **+**, then **+ Create skill**, then **Upload a skill**. Code execution must be on in **Settings > Capabilities**.

The installers verify the release ZIP against `SHA256SUMS`, back up any existing copy, and never need sudo. Options (a specific version, per-project install, uninstall), updating, and avoiding a duplicate skill when you use both the app and Claude Code: [docs/INSTALL.md](docs/INSTALL.md).

## Quick start

Open your project in Claude Code (or a chat in the Claude app) and try:

1. `We have one 16 GB GPU and 3 months. Find a research idea in low-resource Bengali NLP and check it's novel.` (idea)
2. `/research-kit:survey parameter-efficient fine-tuning for multilingual encoders, 2021-2025, standard` (survey)
3. `/research-kit:read arXiv 2106.09685, with a reproduction checklist` (read)
4. `Turn research/idea.md and research/experimental_log.md into an ACL short paper and compile it.` (write)
5. `/research-kit:review as an ARR reviewer, then give me the fix list` (review)

To see the files chain together, start from the synthetic example in [examples/toy-project/](examples/toy-project/), which includes a real, verified survey of 28 papers. The walkthrough is in [docs/USAGE.md](docs/USAGE.md#end-to-end-walkthrough-the-toy-project).

## How it works

```mermaid
flowchart LR
  A["Your request<br/>plain language or /research-kit:mode"] --> B["SKILL.md router"]
  B -->|loads one| C["modes/&lt;mode&gt;.md"]
  C --> D["shared rules<br/>grounding · workspace · citations"]
  C --> E["scripts<br/>po_tools.py · search.py"]
  C <--> F[("research/ in your project<br/>brief · idea · experimental_log<br/>lit/ · refs.bib · paper/ · reviews/")]
  E --> G["Crossref · arXiv · OpenAlex<br/>Semantic Scholar · DBLP"]
```

One small router (`SKILL.md`) picks the mode and loads only that mode's file, so every session pays for a single short description. The modes share rules for integrity and a fixed workspace layout; two standard-library Python scripts do citation lookup, BibTeX building, LaTeX compiling, pre-submission gates and literature search. Design details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). How it was built: [docs/HOW-IT-WAS-BUILT.md](docs/HOW-IT-WAS-BUILT.md).

## Responsible use

research-kit drafts and checks; you are the author. Verify every claim, number and reference before you submit, and **disclose AI assistance as your venue, course or competition requires**. The `polish` mode improves clarity; it is not a tool for evading AI-detection or disclosure rules. Simulated review scores rank fixes; they don't predict acceptance. Uploads and submissions happen only after you confirm the exact command. More: [docs/RESPONSIBLE-USE.md](docs/RESPONSIBLE-USE.md).

## Credits

research-kit adapts rules from permissively licensed projects, among them Google Research's PaperOrchestra, Orchestra Research's AI-Research-SKILLs, ARIS, claude-scholar, K-Dense scientific skills, Hugging Face skills, NVIDIA's Kaggle skill and others. It is restated in its own words and recorded per mode. See [NOTICE.md](NOTICE.md) for every source, commit and license.

## Contributing

Bug reports, mode improvements and new venues are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for the mode template, the license rules for borrowing, and how to run the validator and tests. Maintainers: [docs/MAINTAINING.md](docs/MAINTAINING.md). Please follow the [Code of Conduct](CODE_OF_CONDUCT.md); report security issues privately ([SECURITY.md](SECURITY.md)).

## License

[MIT](LICENSE) © 2026 Aftab Ahmed Fahim. Third-party sources and their licenses: [NOTICE.md](NOTICE.md) and [third_party/](third_party/).
