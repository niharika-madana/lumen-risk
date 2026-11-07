# Risk Function Study

Observational study of risk-function structure in listed US bank holding companies ($10-100bn assets, 2016 / 2021 / 2026), followed by an evaluation tool built from the results.

## Folder layout

```
risk-function-study/
├── README.md                  this file
├── requirements.txt           pip install -r requirements.txt
├── scripts/                   all code; run from the project root
│   ├── config.py              settings and paths (reads SEC_USER_AGENT)
│   ├── population.py          1  FFIEC list -> banks.csv -> population.csv      READY
│   ├── edgar_pull.py          2  CIK matching + filing download with checksums  READY
│   ├── extract_sections.py    3  cut risk sections out of filings               stub
│   ├── auto_code.py           4  pattern-coding of binary variables             stub
│   ├── revelio.py             5  CONTROL_SHARE from Revelio                     stub
│   ├── reliability.py         6  Cohen's kappa, main vs second coder            READY
│   ├── build_panel.py         7  merge everything, freeze the dataset           stub
│   └── hypothesis_tests.py    8  the registered tests                           stub
├── data/
│   ├── raw/                   NEVER edit anything in here
│   │   ├── ffiec/             FFIEC Large Holding Companies downloads
│   │   ├── edgar/             10-K and proxy filings as downloaded
│   │   ├── enforcement/       actions.csv: Fed, OCC, FDIC actions you record
│   │   └── revelio/           WRDS extracts
│   ├── interim/               banks.csv, population.csv, manifest.csv
│   │   └── sections/          extracted text sections
│   └── coded/                 hand_coding.csv, second_coder.csv, auto_coding.csv,
│                              panel_frozen_YYYYMMDD.csv
├── docs/
│   ├── proposals/             proposal versions (v1, v2 .docx; v3 lives in Claude Docs)
│   ├── reference/             advisor's Nijenrode presentation
│   ├── weekly_updates.md      what is planned and done each week
│   ├── codebook.xlsx          variable definitions + sample rules (v0.1)
│   ├── decision_log.md        every design change, dated
│   └── amendments/            changes to the registered hypotheses
├── analysis/                  notebooks for exploration
├── outputs/
│   ├── tables/
│   └── figures/
└── tool/                      scoring sheet, scoring manual, client data request
```

## Run order

```
pip install -r requirements.txt
# 0. set your SEC contact (not committed):
#    PowerShell:  $env:SEC_USER_AGENT = "Your Name your.email@fordham.edu"
python scripts/population.py filter data/raw/ffiec/ffiec_2016Q4.csv
#    review flags, fill include / exclusion_reason in data/interim/banks.csv
python scripts/edgar_pull.py match data/interim/banks.csv
#    confirm CIKs by hand, add them to banks.csv
python scripts/population.py check data/interim/banks.csv
python scripts/edgar_pull.py pull data/interim/banks.csv     # pilot banks first
python scripts/reliability.py data/coded/hand_coding.csv data/coded/second_coder.csv
```

## Rules

1. Raw data is never edited. Fixes happen in code or in coded files.
2. Every design change goes in `docs/decision_log.md` with a date.
3. Changes to the registered hypotheses go in `docs/amendments/` and to the advisor before the data is seen.
4. The dataset is frozen with a dated filename before any hypothesis test runs.
5. Use git: commit after each working session.
