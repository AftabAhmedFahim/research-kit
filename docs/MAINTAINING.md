# Maintaining research-kit

## Release checklist

1. Make sure `main` is green in CI.
2. Bump the version in **both** places (they must match; the validator checks it):
   - `plugins/research-kit/.claude-plugin/plugin.json` → `"version"`
   - `plugins/research-kit/skills/research-kit/SKILL.md` → `metadata.version`
   Don't put a `version` in `.claude-plugin/marketplace.json`: plugin.json wins and validate warns. Claude Code users only receive an update when this version string changes.
3. Move the `[Unreleased]` notes in `CHANGELOG.md` to a new `## [X.Y.Z] - YYYY-MM-DD` section and update the compare links at the bottom.
4. Run locally: `python tools/validate_skill.py`, `python -m pytest -q`, `claude plugin validate .`, `claude plugin validate ./plugins/research-kit`.
5. Commit (`chore: release vX.Y.Z`), then tag and push:
   ```bash
   git tag -a vX.Y.Z -m "research-kit vX.Y.Z"
   git push origin main vX.Y.Z
   ```
6. The `Release` workflow checks the tag matches plugin.json, runs the tests, builds `research-kit.zip` (top-level folder `research-kit/`) and `SHA256SUMS`, and publishes a GitHub Release with the CHANGELOG section as notes. Confirm both assets are attached.
7. Smoke-test from a clean environment: the `curl | bash` one-liner into a temporary `HOME`, and `claude plugin marketplace add AftabAhmedFahim/research-kit && claude plugin install research-kit@research-kit` with a temporary `CLAUDE_CONFIG_DIR`. Record the result in `docs/TESTING.md` §4.

## Handling the "Upstream changes to review" issue

`.github/workflows/upstream-watch.yml` runs every Monday (and on demand from the Actions tab). For each entry in `third_party/UPSTREAM.lock.json` it compares the pinned SHA with the upstream's current `HEAD` and opens or updates **one** issue titled "Upstream changes to review", with a compare link per changed repository. It uses only `GITHUB_TOKEN`.

To handle it, use the maintenance prompt below, or by hand:
1. Open each compare link and look only at the paths listed for that repo in the lock file (plus any new skill that might fit a mode).
2. Re-check the license **at the new commit**, including per-skill overrides. If it is no longer permissive, stop using that source: remove its rules from the mode, move it to the exclusions in `docs/dev/sources.md`, and note it in CHANGELOG.
3. Adapt anything that improves a mode, in the kit's own words, with an `<!-- adapted from ... -->` marker where it stays close.
4. Update `sha` and `last_reviewed` in the lock file (and `paths` / `used_in` if they changed), and `NOTICE.md` if the source list changed.
5. Close the issue with a short summary of what was adopted or skipped and why.

## Maintenance prompt for Claude Code

Paste this into Claude Code in the repository (monthly, or when the upstream issue appears):

```
Maintain research-kit. Read docs/MAINTAINING.md and docs/dev/PROGRESS.md first.
1) Open issues: triage; fix bugs with tests; answer questions in the docs if they recur.
2) If the "Upstream changes to review" issue is open: read each compare link, decide whether
   any change improves a mode (license still permissive?), adapt it, update UPSTREAM.lock.json
   (sha, last_reviewed), and close the issue with a summary.
3) Re-verify the [VERIFY] facts in docs/ARCHITECTURE.md against the current official docs.
4) If anything changed: bump the version (plugin.json + CHANGELOG), run CI locally, tag, and confirm the Release.
Report what you changed and what needs my decision.
```

## Triage labels

| Label | Use for |
|---|---|
| `bug` | Something doesn't work as documented (from the bug template) |
| `mode-request` | A new mode or a change to a mode (from the mode-request template) |
| `upstream` | The weekly upstream-change issue (created by the workflow) |
| `dependencies` | Dependabot updates to GitHub Actions |
| `docs` | Documentation only |
| `integrity` | Anything where the kit invented, skipped a check, or acted without asking: highest priority |
| `needs-info` | Waiting for the reporter |

## Optional: the `@claude` GitHub Action (off by default)

The Claude Code GitHub Action can answer `@claude` mentions in issues and pull requests. It is **not enabled** in this repository because every run costs money on the maintainer's API account. To enable it, add an `ANTHROPIC_API_KEY` repository secret (or use `claude_code_oauth_token` with a subscription; see the [GitHub Actions docs](https://code.claude.com/docs/en/github-actions)), then save this as `.github/workflows/claude.yml`:

```yaml
name: Claude Code
on:
  issue_comment:
    types: [created]
  pull_request_review_comment:
    types: [created]
jobs:
  claude:
    if: contains(github.event.comment.body, '@claude')
    runs-on: ubuntu-latest
    permissions:
      contents: write
      pull-requests: write
      issues: write
      id-token: write
      actions: read
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 1
      - uses: anthropics/claude-code-action@v1
        with:
          anthropic_api_key: ${{ secrets.ANTHROPIC_API_KEY }}
```

Only users with write access can trigger it. Remove the file to turn it off again.

## Where decisions are recorded

- `docs/dev/PROGRESS.md`: every build task, decision, deviation from the plan, and session handoff.
- `docs/dev/sources.md`: what each mode took from which upstream, and what was excluded and why.
- `docs/TESTING.md`: test procedures and recorded manual results.
