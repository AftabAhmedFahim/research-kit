# Changelog

All notable changes to research-kit are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-08

### Added
- One portable skill, `research-kit`, with a router `SKILL.md` and 12 modes: `idea`, `survey`, `read`, `dataset`, `experiment`, `kaggle`, `write`, `figures`, `review`, `revise`, `cite`, `polish`.
- Shared rules for every mode: grounding and integrity, the `research/` workspace contract, citation verification, environments, venues, and optional hand-offs to other installed skills.
- `scripts/po_tools.py`: Crossref + arXiv citation lookup (with `--doi`), BibTeX building, LaTeX compile, pre-submission gates (numbers vs the experiment log, citation keys, anonymity, review mode, page limit) and a citation-key check.
- `scripts/search.py`: arXiv, OpenAlex, Semantic Scholar and DBLP search with JSON Lines output, search logging and one-line fallbacks when a source is blocked.
- Claude Code plugin and marketplace, with 12 `/research-kit:<mode>` shortcuts.
- One-line installers for macOS/Linux (`install.sh`) and Windows (`install.ps1`), verified against `SHA256SUMS`; a Claude-app ZIP in every release.
- A synthetic toy project with a real, verified literature-survey dry run.
- CI (tests on Python 3.9 and 3.12, installers on Linux/macOS/Windows, shellcheck, link check, plugin validation), automated releases, a weekly upstream-change watcher and Dependabot.
- Documentation: install, usage, architecture, how it was built, maintaining, testing, responsible use, FAQ.

[Unreleased]: https://github.com/AftabAhmedFahim/research-kit/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/AftabAhmedFahim/research-kit/releases/tag/v0.1.0
