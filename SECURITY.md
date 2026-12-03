# Security policy

## What runs where

research-kit is a set of Markdown instructions plus two standard-library Python scripts (`scripts/po_tools.py`, `scripts/search.py`) and two installers (`install.sh`, `install.ps1`).

- The scripts call public scholarly APIs (Crossref, arXiv, OpenAlex, Semantic Scholar, DBLP) over HTTPS and run local tools (`latexmk`, `pdftotext`). They never send paper drafts, results or credentials anywhere; queries contain titles or short search terms only.
- They read optional API keys from the environment (`S2_API_KEY`, `OPENALEX_API_KEY`) and never print or log them.
- The installers download a release ZIP from this repository's GitHub Releases, verify it against `SHA256SUMS`, and write only under `~/.claude/skills/` (or `./.claude/skills/` with `--project`). They never use `sudo`.
- Modes that publish or submit (`dataset` to the Hugging Face Hub, `kaggle` submissions) only *propose* commands; the user runs them with their own credentials after confirming.

## Supported versions

Only the latest release gets fixes.

## Reporting a vulnerability

Please report privately through **GitHub Security Advisories**: on the repository page, open **Security → Report a vulnerability**. Don't open a public issue for security problems.

Include what you found, how to reproduce it, and the version (`python3 scripts/po_tools.py version`). You'll get an acknowledgement within 7 days.

Examples of what we want to hear about: an installer path-traversal or checksum bypass, a script that leaks a key or file contents to a remote service, a mode instruction that leads an agent to run untrusted code or push or submit without confirmation.
