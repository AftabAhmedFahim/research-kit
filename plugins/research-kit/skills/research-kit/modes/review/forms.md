# review: venue review forms and the generic fallback

The review uses the venue's **current** form, fetched at run time (see [../../shared/venues.md](../../shared/venues.md)). Nothing in this file is a venue form: the table below only says where to look and roughly what to expect, so you can recognise the right page. Every venue-specific field, scale and URL here must be **verified against the venue's current form**; forms change every cycle.

## Where to look (verify against the venue's current form)

<!-- adapted from JeanDiable/academic-research-plugin@035709c:skills/paper-reviewing/references/conference_formats.md (MIT) -->

| Venue | Start here (search "<venue> <year> reviewer guidelines" if the URL has moved) | Fields usually present (verify; scales change by year) |
|---|---|---|
| ACL Rolling Review (ACL, EMNLP, NAACL, EACL, AACL, Findings) | `https://aclrollingreview.org/reviewform` and the reviewer guidelines on `aclrollingreview.org` | ARR's own form. Seen on 2026-12-03 (verify): Paper Summary, Summary of Strengths, Summary of Weaknesses, Comments/Suggestions/Typos, Confidence, Soundness, Excitement, Overall Assessment (half-point steps with Findings/Conference labels), Best paper justification, Limitations and Societal Impact, Ethical Concerns, Needs Ethics Review, Reproducibility, Datasets, Software, and an author-identity guess (confidential) |
| ICLR | the venue's OpenReview group page and the `iclr.cc` reviewer guide for that year | Summary, strengths, weaknesses, questions; soundness, presentation, contribution; a rating on a scale that has changed between years; confidence (verify) |
| NeurIPS | `neurips.cc` reviewer guidelines for that year, plus the paper checklist | Summary, strengths and weaknesses along quality/clarity/significance/originality, questions, limitations, ethics flag; overall score and confidence (verify; the scales changed recently) |
| ICML | `icml.cc` reviewer instructions for that year | Summary, claims and evidence, relation to prior work, strengths and weaknesses, questions; overall recommendation and confidence (verify) |
| CVPR / ICCV / ECCV / WACV | the conference's reviewer guidelines page (`thecvf.com` for CVPR/ICCV) | Summary, strengths, weaknesses, justification of the rating, final/preliminary rating, confidence; the rebuttal stage matters to the AC (verify) |
| AAAI / IJCAI | the conference's reviewer instructions for that year | Summary, strengths, weaknesses, questions for the authors, ratings for technical quality and presentation, overall, confidence (verify) |
| Workshops, journals, courses | the call for papers or the course rubric the user gives you | Use the generic form unless the call says otherwise |

How to record a fetched form in `review_vN.json` (`venue.form`): `{name, year, track, form_source: "venue" | "previous cycle <year>" | "generic-fallback", form_urls: [...], fetched: "YYYY-MM-DD", fields: [{name, type: "text" | "score" | "flag", scale: "<as printed>", labels: {...}}]}`. Copy the scale labels exactly as the page prints them. A field you couldn't read is left out, not guessed.

Some venues show the form only to logged-in reviewers. Then use the public reviewer guidelines that describe it, record which page you used, and say the form was reconstructed from the guidelines.

## The generic form (fallback only)

Use it only when no venue form can be reached, or there is no venue (a course paper, a thesis chapter). Say so in the reply and set `form_source: "generic-fallback"`. Its fields are the base fields of `write`'s refinement review, so generic reviews and refinement reviews stay comparable, plus reproducibility.

| Field | Type | Scale |
|---|---|---|
| `Summary` | text | What the paper claims and how, in the reviewer's own words; no judgement |
| `Strengths`, `Weaknesses` | lists | Each item cites a location |
| `Originality`, `Quality`, `Clarity`, `Significance` | score | 1-4: low, medium, high, very high |
| `Questions` | list | Questions whose answers could change the assessment |
| `Limitations` | text | Are the limitations stated, and are they the real ones? |
| `Ethical Concerns` | flag | true/false, with the reason in the comments |
| `Soundness`, `Presentation`, `Contribution` | score | 1-4: poor, fair, good, excellent |
| `Reproducibility` | score | 1-4: not reproducible, hard, mostly, easily (from what the PDF reports) |
| `Overall` | score | 1-10, rubric below |
| `Confidence` | score | 1-5: 1 guess, 3 fairly confident, 5 certain and expert in the area |
| `Decision` | text | `Accept` or `Reject`, kept only for compatibility with `write`; it is the simulated reviewer's lean on this rubric, never a prediction |

Rubric for `Overall` (the same anchors as `write`'s refinement review):
- 10: top 2%; exceptionally thorough; changes thinking on the topic.
- 8: top 10%; every claim well supported; highly original and generalizable.
- 6: major claims supported with minor gaps; moderately original.
- 5: some main claims unsupported, or major methodological problems.
- 3: marginal contribution.
- 1: not thorough enough to publish.

## Scoring discipline (every form)

- A high score on any axis needs explicit evidence in the text for that axis. Where the evidence is missing, write "not evidenced in the text" in the comment and score from what is there; don't round up for good writing.
- Scores are ordinal summaries of the comments, not measurements. A composite never overrides a critical point in the comments.
- Missing information is recorded as missing, never as 0, and never as done.
- No "accept", "reject", "top-tier" or probability language in the free-text fields. The scores are a heuristic for ranking fixes.
- Never shift scores up or down to model a lenient or strict reviewer. Severity changes the wording of comments, not the numbers.
