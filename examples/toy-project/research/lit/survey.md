SYNTHETIC EXAMPLE: not real results. (Survey from the research-kit dry run. The project is synthetic; the papers are real, verified, and described only from their abstracts.)

# Survey: low-resource Bengali sentiment classification and parameter-efficient adaptation

- **Date:** 2026-12-03 · **Size:** quick · **Window:** 2019-2025 (seminal pass 2018-2023) · **Research cutoff:** 2026-11
- **Question:** what methods exist for Bengali (and romanised Bengali) sentiment classification with few labels, and how have parameter-efficient methods been used for low-resource text classification?
- **Queries:** Q1 "Bengali sentiment analysis"; Q2 "Bangla text classification transformer"; Q3 "parameter-efficient fine-tuning low-resource text classification"; Q4 "romanized Bengali transliteration sentiment"; S1 "low-rank adaptation of large language models"; S2 "unsupervised cross-lingual representation learning at scale" (plan: `query_plan.md`).
- **Sources:** OpenAlex `ok` (6 queries); arXiv `ok` (6 queries; S1 and S2 first returned 0 because of a stopword bug, fixed and re-run); DBLP `failed: bot-check page` (skipped after Q1); Semantic Scholar `failed: 429 rate limit, no key` (skipped after Q1).
- **Counts:** found 125 raw hits → unique 101 → kept 28 → verified 28; dropped 73 (screening 73: off-topic or out of scope 41, quick-survey budget 25, no abstract 7; unverified 0; after cutoff 0).
- **Verification:** `po_tools.py lookup` with `--doi` where a Crossref DOI was known; 15 papers confirmed by their DOI record, 19 by Crossref title search and 20 by arXiv; 20 of the 28 by more than one source (counts from `candidates.json`). One near-miss was caught: Crossref's title search returned a 2019 tutorial, "Unsupervised Cross-Lingual Representation Learning", for the XLM-R paper; the DOI record and arXiv confirmed the real paper [@Conneau2020UnsupervisedCross].

## 1. Introduction and scope

Bengali is described in several of the retrieved papers as widely spoken yet low-resource for NLP, with few standard labelled datasets [@Islam2020SentimentAnalysis; @Alam2021ReviewBangla; @Sengupta2024MilestonesBengali]. This survey covers Bengali sentiment and text classification, romanised Bengali, parameter-efficient fine-tuning (PEFT) for low-resource classification, and the multilingual encoders these systems start from. Speech, images and generative LLM adaptation are out of scope.

## 2. Background (seminal work)

- **XLM-R** [@Conneau2020UnsupervisedCross] pretrains a Transformer masked language model on one hundred languages and more than two terabytes of filtered CommonCrawl data; its abstract reports large gains over mBERT on cross-lingual benchmarks and particularly strong results on low-resource languages.
- **LoRA** [@Hu2021LoraLow] freezes the pretrained weights and injects trainable rank-decomposition matrices into each Transformer layer, greatly reducing the number of trainable parameters for downstream adaptation.

## 3. Bengali sentiment and text classification (A)

**Datasets and benchmarks (A1).** Manually tagged 2-class and 3-class Bengali sentiment datasets, with multilingual BERT trained on them by transfer learning [@Islam2020SentimentAnalysis]; an aspect-based sentiment dataset for Bengali with baselines [@Masum2021BanAbsa]; BnSentMix, 20,000 code-mixed Bengali samples with 4 sentiment labels from Facebook, YouTube and e-commerce sites [@Alam2024BnsentmixDiverse] (preprint); and classification benchmarks for Bengali as an under-resourced language [@Karim2020ClassificationBenchmarks].

**Fine-tuning transformer classifiers (A2).** Transformer models for Bangla text classification, a setting the authors describe as not yet fully explored [@Alam2020BanglaText] (preprint); BiLSTM vs BERT-based models across three sentiment datasets including SentiNob [@Hossain2023CriticalAnalysis]; BanglaBERT and mBERT fine-tuned on a custom dataset with attention to class imbalance [@Yousuf2025AddressingClass]; and a shared-task system for sentiment in Bangla social-media posts at the BLP workshop [@Seth2023RsmNlp] (workshop).

**Reviews, LLM evaluations and audits (A3).** Two reviews of Bangla NLP and of transformer models for Bengali sentiment [@Alam2021ReviewBangla; @Sengupta2024MilestonesBengali] (both preprints); BenLLM-Eval, an evaluation of LLMs on diverse Bengali NLP tasks [@Kabir2024BenllmevalComprehensive]; and an audit of bias in Bengali sentiment analysis tools in the context of colonial impacts on Bengali communities [@Das2024ColonialImpulse].

## 4. Romanised and transliterated text (B)

**Resources and back-transliteration (B1).** BanglaTLit provides a 42.7k-sample Bangla transliteration dataset, a 245.7k-sample romanised pretraining corpus, further-pretrained encoders reported as state of the art on several romanised Bangla classification tasks, and back-transliteration baselines [@Fahim2024BanglatlitBenchmark]. A second dataset targets romanised Hindi and Bengali with multilingual LLMs [@Gharami2025ModelingRomanized].

**Classifying romanised text (B2).** Multi-label hate-speech detection in transliterated Bangla [@Haider2025BanthMulti]; e-learning feedback sentiment in Bangla, romanised Bangla and both combined, with annotation reliability checked by Krippendorff's alpha and Cohen's kappa, where XLM-RoBERTa reached the highest accuracy on the Bangla and combined sets [@Rahman2024AnalyzingSentiments]; and lexicon-enriched transformers for transliterated Hindi and Marathi, which generate spelling variants to handle transliteration variability [@Sutar2025SentimentAnalysis].

## 5. Parameter-efficient adaptation (C)

**Methods and surveys (C1).** LoRA [@Hu2021LoraLow]; DyLoRA, which addresses LoRA's fixed rank and exhaustive rank search [@Valipour2023DyloraParameter]; and two broad surveys of parameter-efficient adaptation [@Ding2023ParameterEfficient; @Han2024ParameterEfficient].

**PEFT for low-resource classification (C2).** In low-resource text classification, PEFT is reported to beat full fine-tuning and to keep that advantage under active learning, with more stable early- and middle-layer representations [@Jukic2023ParameterEfficient]. For Marathi, LoRA and adapters are reported competitive with full fine-tuning on MahaSent, MahaHate and MahaNews while training faster [@Deshmukh2024LeveragingParameter]. On low-resource versions of AG News and Amazon Reviews with DistilBERT, LoRA gave the highest F1 among LoRA, IA3 and ReFT, and ReFT nearly matched it with fewer parameters [@Nwaiwu2025ParameterEfficient].

## 6. Multilingual and language-specific encoders (D)

XLM-R [@Conneau2020UnsupervisedCross] and Bangla-BERT, a Bangla-specific BERT motivated by mBERT's limitations for Bangla [@Kowsher2022BanglaBert]. For other low-resource languages, multilingual adaptive fine-tuning adapts one multilingual model to many African languages at once [@Alabi2022AdaptingPre] (preprint), and in AfriSenti-SemEval, Afro-centric models helped and adapters gave promising zero-shot results with limited resources [@Azime2023MasakhaneAfrisenti] (workshop).

## 7. Comparison

No comparison table: the retrieved abstracts share no benchmark and metric (they report on different Bengali datasets, on Marathi, on English benchmarks, or give no numbers in the abstract). Per the survey rules, numbers from different benchmarks are not put in one table.

## 8. Gaps and open problems

See [taxonomy.md](taxonomy.md) for the bounded gap statements:
1. We did not find LoRA or adapters applied to Bengali sentiment classification in these searches (method not yet transferred).
2. We did not find back-transliteration used as a sentiment front-end with its effect measured on romanised input (unexplored combination).
3. The Bengali fine-tuning studies are not comparable from their abstracts (open question on evaluation).
Not searched yet: Unicode normalisation effects.

## 9. Check before use

- `Hu2021LoraLow`: verified by arXiv; the venue (ICLR) and year (2021) come from OpenAlex and the arXiv date. Confirm the proceedings year before citing it as a conference paper.
- `Han2024ParameterEfficient`: verified by arXiv; the venue (TMLR) comes from OpenAlex.
- 5 entries are preprints and 2 are workshop papers; they are labelled in `registry.json`.
- Several abstracts contain encoding damage from the source (e.g. a replacement character in "Krippendorff's"); fix it in any quotation.

## 10. Paper list (28)

A1: [@Alam2024BnsentmixDiverse; @Islam2020SentimentAnalysis; @Masum2021BanAbsa; @Karim2020ClassificationBenchmarks] · A2: [@Alam2020BanglaText; @Hossain2023CriticalAnalysis; @Yousuf2025AddressingClass; @Seth2023RsmNlp] · A3: [@Sengupta2024MilestonesBengali; @Alam2021ReviewBangla; @Kabir2024BenllmevalComprehensive; @Das2024ColonialImpulse] · B1: [@Fahim2024BanglatlitBenchmark; @Gharami2025ModelingRomanized] · B2: [@Haider2025BanthMulti; @Rahman2024AnalyzingSentiments; @Sutar2025SentimentAnalysis] · C1: [@Hu2021LoraLow; @Valipour2023DyloraParameter; @Ding2023ParameterEfficient; @Han2024ParameterEfficient] · C2: [@Jukic2023ParameterEfficient; @Deshmukh2024LeveragingParameter; @Nwaiwu2025ParameterEfficient] · D1: [@Conneau2020UnsupervisedCross; @Kowsher2022BanglaBert] · D2: [@Alabi2022AdaptingPre; @Azime2023MasakhaneAfrisenti]

Full entries: `../refs.bib`. Search log: `search_log.jsonl`. Decisions for all 101 candidates: `candidates.json`.

> Check before you use this: verify every claim, number and reference yourself, and disclose AI assistance as your venue, course or competition requires.
