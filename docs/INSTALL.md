# Installing research-kit

research-kit is one skill folder (`research-kit/`) plus, in Claude Code, a plugin with 12 shortcuts. Pick one install path per environment.

| Where you work | Recommended path |
|---|---|
| Claude Code | [Plugin](#claude-code-plugin-recommended) |
| Claude app (claude.ai, desktop, mobile) | [ZIP upload](#claude-app-zip-upload) |
| Codex, Cursor, Gemini CLI or other agents | [skills CLI](#other-agents-skills-cli) or the [one-line installers](#one-line-installers-macos-linux-windows) |

## Claude Code plugin (recommended)

```bash
claude plugin marketplace add AftabAhmedFahim/research-kit
claude plugin install research-kit@research-kit
```

Inside a session the same thing is `/plugin marketplace add AftabAhmedFahim/research-kit` then `/plugin install research-kit@research-kit`. Start a new session (or run `/reload-plugins`). You get the skill plus `/research-kit:idea`, `/research-kit:survey`, ... `/research-kit:polish`.

Check it: `claude plugin list` shows `research-kit@research-kit`; in a session, type `/research-kit:` to see the 12 shortcuts.

**Update:** `claude plugin marketplace update research-kit` then `claude plugin update research-kit@research-kit` (or turn on auto-update for the marketplace in `/plugin`). Users only receive a new version when its version number changes.

**Uninstall:** `claude plugin uninstall research-kit@research-kit`, and optionally `claude plugin marketplace remove research-kit`.

## One-line installers (macOS, Linux, Windows)

These copy the skill folder into `~/.claude/skills/research-kit`, where Claude Code and other agents that read `~/.claude/skills` find it. They download the latest release ZIP, check it against the release's `SHA256SUMS`, back up any existing copy to `research-kit.bak-<timestamp>`, and never need `sudo` or administrator rights.

macOS / Linux:

```bash
curl -fsSL https://raw.githubusercontent.com/AftabAhmedFahim/research-kit/main/install.sh | bash
```

Windows (PowerShell):

```powershell
irm https://raw.githubusercontent.com/AftabAhmedFahim/research-kit/main/install.ps1 | iex
```

Options:

| What | install.sh | install.ps1 |
|---|---|---|
| A specific release | `curl -fsSL .../install.sh \| bash -s -- --version v0.1.0` | `$env:RESEARCH_KIT_VERSION='v0.1.0'; irm .../install.ps1 \| iex` |
| This project only (`./.claude/skills`) | `... \| bash -s -- --project` | `$env:RESEARCH_KIT_PROJECT='1'; irm ... \| iex` |
| Uninstall | `... \| bash -s -- --uninstall` | `$env:RESEARCH_KIT_UNINSTALL='1'; irm ... \| iex` |
| From downloaded release files | `bash install.sh --from-dir <folder>` | `.\install.ps1 -FromDir <folder>` |

Running an installer again updates the install (the previous copy is backed up). Backups are never deleted automatically; remove old `research-kit.bak-*` folders yourself when you no longer need them. The `--uninstall` option only removes a folder whose `SKILL.md` says `name: research-kit`.

## Claude app: ZIP upload

There is no one-liner for the Claude app; upload the ZIP once.

1. Turn on code execution: **Settings > Capabilities > Code execution and file creation** (in the newer settings layout it is called **Create and edit files**). On Team and Enterprise plans an admin may need to allow skills.
2. Download `research-kit.zip` from the [latest release](https://github.com/AftabAhmedFahim/research-kit/releases/latest). Don't unzip it.
3. Go to **Customize > Skills**, click **+**, then **+ Create skill**, then **Upload a skill**, and choose `research-kit.zip`.
4. Make sure the skill is toggled on. Then ask, for example: "research-kit survey: parameter-efficient fine-tuning for low-resource languages".

The ZIP's single top-level folder is `research-kit/`, matching the skill's name, as the Claude app requires.

**Update:** upload the new ZIP the same way (replace the old skill, or delete it first). **Remove:** delete the skill in **Customize > Skills**.

## Other agents: skills CLI

```bash
npx skills add AftabAhmedFahim/research-kit
```

The `skills` CLI ([vercel-labs/skills](https://github.com/vercel-labs/skills)) finds the skill through `.claude-plugin/marketplace.json`; use `--skill research-kit` to pick it explicitly, `-g` to install for your user rather than the current project, and `-a <agent>` to choose the agent (`claude-code`, `codex`, ...). You can also copy the `research-kit/` folder from the release ZIP into your agent's skills directory by hand.

## Avoiding a duplicate skill

Skills you enable in the Claude app also load in Claude Code (v2.1.273 or later) when you sign in with the same account; they appear under "claude.ai sync" in `/skills`. If you installed research-kit both ways, Claude Code sees it twice. Keep one:

- Keep the **plugin** in Claude Code (recommended): turn the skill off in the Claude app, or set `"syncClaudeAiSkills": false` in Claude Code settings to stop syncing app skills.
- Or keep the **app upload** only: `claude plugin uninstall research-kit@research-kit` and remove any copy in `~/.claude/skills/research-kit`.

The one-line installers and the plugin also overlap: use one of them in Claude Code, not both.

## Requirements

- Python 3.9+ (standard library only). On Windows, `python3` may be a Store alias that does nothing; the modes fall back to `python` or `py -3`.
- Network access to scholarly APIs (Crossref, arXiv, OpenAlex; Semantic Scholar and DBLP optional).
- Optional: a LaTeX distribution with `latexmk` (TeX Live, MacTeX or MiKTeX) and poppler (`pdftotext`, `pdftoppm`, `pdffonts`) for the `write` and `review` modes.
- Optional environment variables: `S2_API_KEY` (Semantic Scholar), `OPENALEX_API_KEY`, `RESEARCH_KIT_MAILTO` (an email for Crossref's polite pool).

## Troubleshooting

| Problem | What to do |
|---|---|
| `latexmk: command not found` / the paper isn't compiled | Install TeX Live (Linux: `sudo apt-get install latexmk texlive-latex-extra texlive-publishers texlive-fonts-recommended`; macOS: MacTeX; Windows: MiKTeX). In the Claude app the sandbox may refuse; `write` then delivers LaTeX sources to compile in Overleaf. |
| `search.py: cannot reach arxiv ... 403` or `dblp ... bot-check page` | That source is blocked on your network. The modes carry on with OpenAlex and Crossref and fall back to the web search tool; nothing to fix. |
| `search.py: error from s2: ... rate limit` | Semantic Scholar limits keyless use. Wait, or set `S2_API_KEY`. It is optional. |
| Lookups fail in the Claude app | The sandbox blocks some hosts. The modes switch to the web search tool and log those searches; check results on the publisher or arXiv page. |
| Upload to the Claude app fails | Make sure you uploaded the release ZIP itself (top-level folder `research-kit/`), not a re-zipped folder, and that code execution is on. |
| The skill appears twice in Claude Code | See [Avoiding a duplicate skill](#avoiding-a-duplicate-skill). |
| `checksum mismatch` from an installer | The download was corrupted or tampered with; nothing was installed. Run it again, or download the release files and use `--from-dir`. |
| `/research-kit:` shortcuts missing | They come only with the plugin install, not with the ZIP or the installers. Run `/reload-plugins` or start a new session after installing. |
