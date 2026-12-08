# Responsible use

research-kit helps with research work; it doesn't do the research for you, and it doesn't make the output trustworthy by itself. These are the rules it follows, in plain words, and what they ask of you.

## What the kit will never do

- **Invent things.** No made-up results, numbers, datasets, quotes or citations. When a fact is missing it asks you, or leaves a visible `TODO` in the text.
- **Cite a paper it hasn't checked.** Every reference is looked up in Crossref/arXiv (or another bibliographic source) before it goes into `refs.bib`. Near-miss titles are flagged for you to confirm.
- **Use a number it can't trace.** Every number in a paper must appear in your experiment log, or be computed from it. A gate flags any decimal it can't find.
- **Overclaim.** No "state of the art" against baselines you didn't run, no "significant" without a test, no "first" because a search came up empty. "We did not find" is not "there is none".
- **Pretend a score is a prediction.** Simulated review scores and idea rankings are a way to prioritise fixes. They say nothing reliable about whether a paper will be accepted.
- **Act on your behalf without asking.** It shows the exact command before any upload to the Hugging Face Hub, Kaggle submission, git push or post, and waits for your yes.

## What it asks of you

- **Verify before you submit.** Read every claim, number and reference. The kit's checks catch many errors, not all. Items it couldn't settle are listed under "Check before submitting".
- **Disclose AI assistance** as your venue, course, employer or competition requires. Most ML/NLP venues now ask authors to say how AI tools were used (e.g. writing assistance vs. research ideas). Check the current policy of your venue; the kit never writes that statement for you without your facts.
- **Own authorship decisions.** Authorship, acknowledgements, ethics statements and code-release promises are yours to write; the kit leaves them as TODOs unless you supply the facts.

## About `polish`

`polish` removes filler, inflated claims and stock phrasing, and keeps your technical meaning, numbers, citations and terminology unchanged. It is **not** a tool for evading AI-detection or disclosure rules, and it doesn't claim to make text undetectable. If your venue or course requires disclosure, disclose.

## Data ethics (`dataset` and `kaggle` modes)

- **Consent and licenses.** Only collect data you have the right to use: check each source's license and terms of service, and get consent where people are identifiable.
- **Personal information.** The `dataset` mode plans PII removal (emails, phone numbers, IDs, names and handles, addresses) and logs *what kind* of data was removed, never the data itself.
- **Sensitive attributes and harms.** Datasheets record who is represented, what the data must not be used for, and known biases. For under-resourced languages such as Bengali, document dialects, scripts (including romanised text) and whose voices are missing.
- **Publishing.** Datasets go to the Hub private by default, and only after you confirm.
- **Competitions.** Follow each Kaggle competition's rules on external data, team size and private sharing; the kit checks them before suggesting anything.

## Privacy of your work

Scholarly APIs and web searches receive only paper titles and short queries, never your draft, results or idea. The kit stores everything in your project's `research/` folder.

## Reporting problems

If the kit invents something, skips a check, or acts without asking, that's a bug: please [open an issue](https://github.com/AftabAhmedFahim/research-kit/issues) (without private data) or, for security issues, follow [SECURITY.md](../SECURITY.md).
