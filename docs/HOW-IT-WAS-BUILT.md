# How research-kit was built

research-kit was built by **Claude Code** (Claude Opus) from a written plan, [docs/dev/plan.md](dev/plan.md), with the human maintainer setting goals and reviewing the result. This page explains the process so you can judge the kit, reproduce it, or extend it the same way. The full task log, every decision and every deviation from the plan are in [docs/dev/PROGRESS.md](dev/PROGRESS.md).

## The inputs

- **The plan**: goals and non-goals, licensing rules, the architecture, the mode template, requirements for all 12 modes, CI and release design, and acceptance criteria. It splits the work into three sessions (Foundation, Modes, Ship) with explicit hard stops.
- **Two seed files**: a tested single-agent adaptation of Google Research's PaperOrchestra pipeline (which became the `write` mode) and its helper script (which became `scripts/po_tools.py`). Both are kept in [docs/dev/seed/](dev/seed/).
- **Twelve upstream repositories**, all MIT or Apache-2.0, listed in [NOTICE.md](../NOTICE.md).

In the end the build ran as one continuous run on the maintainer's request, with the three sessions kept as checkpoints in PROGRESS.md.

## Phase by phase

**Phase 0: preflight.** Checked tools (git, gh, Python, Claude Code; LaTeX, shellcheck and pwsh were missing locally and are covered by CI instead), confirmed GitHub auth and that the repository name was free, and read the official Claude Code docs on plugins, marketplaces and skills plus the Claude app's skill-upload docs. Facts that differed from or added to the plan were logged as deviations: for example, the Claude app's six allowed frontmatter keys, and the rule that a version must not be set in both plugin.json and the marketplace entry.

**Phase 1: scaffold.** Repository layout, MIT license, marketplace and plugin manifests, a stub router, the validator and a CI skeleton; a private GitHub repository. The first CI run failed because Python 3.9 is no longer built for the current Ubuntu runner; the test matrix moved into `python:<ver>-slim` containers.

**Phase 2: upstream intake.** All twelve upstreams were shallow-cloned into a gitignored `.upstream/` folder and treated strictly as data: read, never executed, and any text addressed to an AI agent ignored. Four read-only subagents each read the upstreams for three modes and wrote notes, now merged into [docs/dev/sources.md](dev/sources.md). They checked per-skill license overrides, not just the repository license, which excluded several paths:
- skills that credit a non-commercial project,
- a block adapted from Anthropic's own skills,
- prompt wording copied from a paper's appendix,
- a polishing skill built on a commercial phrasebook.

Several upstreams also told the agent to cite their library in the user's paper or to act without asking. None of that was carried over.

**Phase 3: core and pilot modes.** The six shared rule files, the router, both scripts with offline tests, the full validator, and the two pilot modes `survey` and `write`. Then a **dry run**: Claude Code followed `modes/survey.md` literally on the synthetic toy project's topic. It searched six queries, deduped 125 hits to 101 candidates, screened them with a reason each, verified the 28 kept papers, and wrote a taxonomy, a survey and a related-work draft. The dry run found four real bugs, all fixed with tests ([TESTING.md](TESTING.md) §2):
- arXiv returned nothing for queries containing stopwords;
- Crossref's title search missed a Nature Machine Intelligence paper (`lookup --doi` was added);
- a 2019 tutorial whose title is a prefix of the XLM-R paper's passed the ≥ 92 match (prefix hits now become `check`);
- accented author names produced broken keys.

**Phase 4: the other ten modes.** Five background subagents drafted two modes each from `sources.md`, the shared rules and the pilot modes as a style reference. Every draft was reviewed before commit:
- the template and links, by the validator;
- the plan's per-mode requirements, by reading each mode;
- attribution markers;
- runnable snippets, by executing them (for example, the polish invariant checker on a real LaTeX before/after pair, and the Unicode NFC claim about Bengali nukta letters).

Three drafting agents were interrupted by a usage limit and resumed later.

**Phase 5: installers and release automation.**
- `install.sh` and `install.ps1`: download the release ZIP, verify SHA-256, back up any existing install, `--project` and `--uninstall`, and no sudo.
- `tools/build_zip.py`: deterministic ZIP with `research-kit/` at the top level.
- Release workflow; weekly upstream watcher; Dependabot.
- Installer tests on Linux, macOS and Windows in CI.

**Phase 6: documentation.** Everything under `docs/`, plus the README, CONTRIBUTING, NOTICE and the security, conduct and citation files.

**Phase 7: verify and ship.** The definition-of-done checklist, manual trigger tests with `claude -p`, the v0.1.0 tag and release, making the repository public, and fresh-environment installs from the live repository. Results are in [TESTING.md](TESTING.md) §3-4.

## What each mode took from upstream, and what was written fresh

Summarised from each mode's `## Sources` section; full notes in [docs/dev/sources.md](dev/sources.md).

| Mode | Adapted from | Written fresh |
|---|---|---|
| idea | ARIS idea discovery and novelty check; JeanDiable idea-to-proposal; K-Dense brainstorming; Orchestra ideation | search-log-backed absence claims, compute-fit filter for one GPU, fixed scoring anchors |
| survey | JeanDiable literature-survey and survey-writing (taxonomy rubric); ARIS research-lit (dedupe, retention, coverage); DeepMind arXiv/OpenAlex rules | counts pipeline and gate, per-candidate screening reasons, cutoff gate, `search.py` |
| read | ultimatile arxiv-doc-builder; ARIS arxiv | safe source extraction, verbatim-equation notes, `not stated in the paper` reproduction checklist |
| dataset | huggingface hf-cli and datasets; NVIDIA kaggle data handling | datasheet and card templates, κ/α plan, leakage checks, Bengali/low-resource section |
| experiment | ARIS experiment plan/bridge/queue, ablation planner, result-to-claim; Orchestra training recipes and evaluation; claude-scholar results analysis; HF TRL training | log-by-script rule, significance-test selection, single-16 GB-GPU defaults |
| kaggle | NVIDIA nvidia-kaggle; claude-scholar kaggle-learner | rules-first context file, per-submission confirmation with quota count |
| write | Google PaperOrchestra (via the seed); Orchestra ml-paper-writing; K-Dense scientific-writing and venue templates; claude-scholar claim ledger | review-mode switch and gate, IEEE path, workspace mapping |
| figures | Orchestra academic-plotting; claude-scholar publication charts; K-Dense scientific visualisation; ARIS figure-spec | values-from-log cross-check, critique loop limits |
| review | K-Dense peer-review and critical thinking; ARIS kill-argument and review loops; claude-scholar self-review; JeanDiable paper-reviewing | PDF-text-only rule, current venue form fetched with provenance, AC reconciliation |
| revise | claude-scholar review-response; JeanDiable and ARIS rebuttal | commitment step (never promise experiments), length checks, verbatim comment anchors |
| cite | ARIS citation-audit, citation-crosscheck, paper-claim-audit; Ar9av claim-evidence-audit; claude-scholar citation-verification | registry-first fix-and-rebuild, published-version procedure, diff-and-yes for paper edits |
| polish | blader/humanizer (pattern names only); JeanDiable paper-polishing; claude-scholar writing-anti-ai (without its "sound human" framing) | the invariant checker, hunk-level accept/reject |

## Design trade-offs

- **One skill, twelve modes** instead of twelve skills: one description in every session instead of twelve, one place for shared rules. The cost is a router step (reading `SKILL.md`, then one mode file).
- **Markdown plus standard-library Python** instead of an MCP server or packages: the same folder works in the Claude app, Claude Code and other agents with no installs. The cost is that some checks are procedures the agent follows rather than code.
- **Verification over coverage**: a citation is kept only when a bibliographic source confirms it, even if that means a shorter bibliography; blocked sources are reported, not worked around.
- **Thin commands**: Claude Code shortcuts only point at mode files, so behaviour is identical everywhere.
- **No bundled templates**: venue kits are fetched at run time, which keeps the repository license-clean and current, at the cost of needing network access.
- **Fixtures over live tests**: CI never touches the network; parsers are tested against recorded responses (marked live or constructed in `tests/fixtures/README.md`).

## Reproducing or extending it the same way

1. Write a plan like [docs/dev/plan.md](dev/plan.md): goals, non-goals, licensing rules, a fixed mode template, per-mode requirements, acceptance criteria and hard stops.
2. Give Claude Code the session prompts in [docs/dev/PROMPTS.md](dev/PROMPTS.md), or one prompt for a continuous run. Require a PROGRESS.md checklist with decisions and deviations, a commit after every task, and "official docs over the plan" for product facts.
3. Keep upstream repositories as read-only data; check licenses per path; record every source in a lock file.
4. Pilot one or two modes, dry-run them on a synthetic example, and fix what the dry run finds before drafting the rest.
5. To add a mode now, follow [CONTRIBUTING.md](../CONTRIBUTING.md): template, sources and license rules, tests, router row and shortcut.
