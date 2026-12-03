SYNTHETIC EXAMPLE: not real results. (Taxonomy from the survey dry run; the project is synthetic, the 28 papers are real and verified.)

# Taxonomy: low-resource Bengali sentiment classification and parameter-efficient adaptation

Organizing criterion: **what each paper contributes to building a sentiment classifier for Bengali with few labels**: Bengali task resources and models, handling romanised text, cheap adaptation methods, or multilingual encoders and their adaptation to new languages.

```
Low-resource Bengali sentiment classification (28)
├── A. Bengali sentiment and text classification (12)
│   ├── A1. Datasets and benchmarks (4)
│   │       Alam2024BnsentmixDiverse, Islam2020SentimentAnalysis, Masum2021BanAbsa, Karim2020ClassificationBenchmarks
│   ├── A2. Fine-tuning transformer classifiers (4)
│   │       Alam2020BanglaText, Hossain2023CriticalAnalysis, Yousuf2025AddressingClass, Seth2023RsmNlp
│   └── A3. Reviews, LLM evaluations and audits (4)
│           Sengupta2024MilestonesBengali, Alam2021ReviewBangla, Kabir2024BenllmevalComprehensive, Das2024ColonialImpulse
├── B. Romanised and transliterated text (5)
│   ├── B1. Romanised Bangla resources and back-transliteration (2)
│   │       Fahim2024BanglatlitBenchmark, Gharami2025ModelingRomanized
│   └── B2. Classification of romanised or transliterated text (3)
│           Haider2025BanthMulti, Rahman2024AnalyzingSentiments, Sutar2025SentimentAnalysis
├── C. Parameter-efficient adaptation (7)
│   ├── C1. Methods and surveys (4)
│   │       Hu2021LoraLow, Valipour2023DyloraParameter, Ding2023ParameterEfficient, Han2024ParameterEfficient
│   └── C2. PEFT for low-resource text classification (3)
│           Jukic2023ParameterEfficient, Deshmukh2024LeveragingParameter, Nwaiwu2025ParameterEfficient
└── D. Multilingual and language-specific encoders (4)
    ├── D1. Pretrained encoders used for Bangla (2)
    │       Conneau2020UnsupervisedCross, Kowsher2022BanglaBert
    └── D2. Adapting encoders to other low-resource languages (2)
            Alabi2022AdaptingPre, Azime2023MasakhaneAfrisenti
```

Rubric check: 4 top-level categories, each with 2-3 children; every leaf holds at least 2 papers; counts sum to 28.

## Gaps

Each gap is bounded by the searches in `search_log.jsonl` (Q1-Q4, S1-S2, 2026-12-03) and the abstracts we retrieved. "We did not find" means exactly that; it is not a claim that no such work exists.

1. **Method not yet transferred: PEFT for Bengali sentiment.** None of the 17 Bengali/Bangla abstracts we retrieved mention LoRA, adapters or other parameter-efficient methods; their classifiers are fully fine-tuned transformers [@Alam2020BanglaText; @Hossain2023CriticalAnalysis; @Yousuf2025AddressingClass]. Parameter-efficient methods have been evaluated for low-resource classification in Marathi [@Deshmukh2024LeveragingParameter], on reduced English benchmarks [@Nwaiwu2025ParameterEfficient] and with active learning [@Jukic2023ParameterEfficient]. We did not find a study of LoRA for Bengali sentiment classification in these searches.
2. **Unexplored combination: back-transliteration as a front-end for sentiment.** Romanised Bangla now has transliteration data and further-pretrained encoders [@Fahim2024BanglatlitBenchmark; @Gharami2025ModelingRomanized] and sentiment datasets that mix Bangla and romanised Bangla [@Rahman2024AnalyzingSentiments; @Alam2024BnsentmixDiverse]. We did not find work that back-transliterates romanised input before a sentiment classifier and measures the effect on the romanised subset.
3. **Open question: comparable evaluation.** The fine-tuning studies report on different datasets, including custom ones [@Yousuf2025AddressingClass; @Hossain2023CriticalAnalysis; @Islam2020SentimentAnalysis], and an audit shows that Bengali sentiment tools carry identity-based biases [@Das2024ColonialImpulse]. The abstracts share no benchmark and metric, so we could not compare methods across papers.

**Not searched (don't report as a gap yet):** Unicode normalisation of Bengali text (composed vs decomposed characters). No abstract mentions it, but no query targeted it. Run a targeted search before claiming anything.
