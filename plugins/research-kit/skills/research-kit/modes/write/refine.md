# write: the refinement loop (at most 3 rounds)

<!-- adapted from google-research/paper-orchestra@d9bae99:methods/prompts/content_refinement_agent.py, methods/agents/content_refinement_agent.py and autoraters/agent_review.py (Apache-2.0), via the research-kit seed. Modified by research-kit: the "never explicitly state a limitation" rule is dropped; reviews are written from the compiled PDF text by the same agent (or an isolated subagent); requests for new experiments are never promised; scores are labelled heuristics. -->

## Review

Write the review only from the compiled PDF text (`pdftotext research/paper/main.pdf -`), as a knowledgeable, responsible, constructive but critical reviewer for the target venue. Don't defend the writing choices; judge the paper as an outsider would. If the user has okayed subagents, a separate agent that sees only the PDF text and this rubric gives a more independent review.

Save `research/reviews/refine_v<N>.json` with these fields, in this order:

- `Summary`
- `Strengths`, `Weaknesses` (lists)
- `Originality`, `Quality`, `Clarity`, `Significance` (1-4: low, medium, high, very high)
- `Questions` (list), `Limitations` (text), `Ethical Concerns` (bool)
- `Soundness`, `Presentation`, `Contribution` (1-4: poor, fair, good, excellent)
- `Overall` (1-10)
- `Confidence` (1-5)
- `Decision`: Accept or Reject

Rubric for `Overall`:
- 10: Top 2%. Exceptionally thorough; changes thinking on the topic.
- 8: Top 10%. Every claim is well supported, and the method is highly original and generalizable.
- 6: Major claims are supported, with minor gaps. Moderately original, not especially exciting.
- 5: Some main claims are unsupported, or there are major methodological problems. Leaning reject.
- 3: Marginal contribution.
- 1: Not thorough enough to publish.

Score conservatively: an unsupported claim lowers Soundness even if the writing is good.

## Revise

1. Save `main.tex` as `main_v<N>.tex`.
2. Address each weakness by rewriting for clarity or contrast: sharpen the novelty contrast in the Intro and Related Work, restructure an unclear Method, add a missing definition.
3. Answer each question inside the paper, using only facts from the log. Ignore requests for new experiments, and never promise new experiments; list them for the user instead.
4. Keep the strengths intact, verify every number, and cite only keys from the map.
5. Append `{round, date, mode: "write", addressed_weaknesses, integrated_answers, actions_taken}` to `research/reviews/worklog.json`.

## Decide

After recompiling, rerunning the gates and reviewing again:

- **Overall goes up:** accept the new version and continue.
- **Overall goes down:** revert to `main_v<N>.tex` and stop.
- **Overall stays the same:** sum the gains and drops across every sub-score except Overall and Confidence. If gains ≥ drops, accept and continue; otherwise revert and stop.
- A version that fails the gates is never accepted, whatever its score.

Log the scores before and after and the decision (`scores_before`, `scores_after`, `decision`) in the worklog entry. Self-review scores are a heuristic: never present them as a prediction that the paper will be accepted.
