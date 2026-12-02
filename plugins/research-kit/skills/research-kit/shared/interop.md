# Interop: hand off to installed skills

research-kit doesn't re-implement what a better specialised skill already does. If one of these is installed in the current session, offer it as a hand-off at the point named, and pass it the workspace paths. If it isn't installed, carry on with the kit's own steps. Never copy their content into the kit's outputs or files.

Check what is installed by looking at the session's available skills or slash commands. Names change between releases; match on the name, and if unsure, ask the user.

| If installed | Offer it in | For |
|---|---|---|
| Claude Science `citation-check` | `cite`, end of `write` | An extra verification pass over `research/refs.bib` |
| Claude Science `sci-core-lit-review` | `survey` | A deeper literature review on the same query plan |
| Claude Science `sci-core-pdf-explore` | `read` | Exploring a long PDF (tables, figures) |
| Claude Science `sci-core-figure-style` | `figures` | House style for publication figures |
| ARS `/ars-reviewer` | `review` | A second, independent simulated review panel |
| ARS `/ars-revision-coach` | `revise` | A revision roadmap and response-letter skeleton |
| `deep-research` | `idea`, `survey` | Broad web research on a question before the scholarly search |

How to hand off:

1. Say which skill you'd use and why, in one line, and ask before invoking it.
2. Give it the inputs it needs (e.g. the path to `refs.bib` or the compiled PDF), not the kit's internal instructions.
3. Read its output, and bring anything that changes the workspace back through the kit's own rules: verified citations only, numbers from the log only.
4. Record the hand-off in the mode's output (e.g. a line in `research/reviews/worklog.json`).

These skills have their own licenses (some are source-available or non-commercial). The kit only names them as optional hand-offs; it contains none of their text.
