# Decision log

One line per decision that changes the design, data or coding rules. Date it, say why.

| Date | Decision | Reason | Affects |
| --- | --- | --- | --- |
| 2026-10-26 | Study first, tool built from results | Advisor sign-off | Whole design |
| 2026-11-02 | Revelio replaces job postings | No Lightcast access; Revelio gives headcount by role 2016-2026 | CONTROL_SHARE, amendment 01 |
| 2026-11-07 | Scope cut to three weeks (Proposal v3) | Submission 27 Nov | Core size, H3/H4 status, appendices |
| 2026-11-07 | Cross-coding: Niharika and Maxwell split the core and each blind-codes 20% of the other's banks | Joint project; independence needed for kappa | Reliability design |
| 2026-11-07 | Savings and loan holding companies: ____ | | Population |
| 2026-11-07 | RQ4 replaced: forward-looking risk activity (FLAI) instead of the 2018 threshold test | Advisor request | Hypothesis 4, codebook (F1-F7, FLAI), amendment 02 |
| 2026-11-07 | Population source: FR Y-9C bulk file (2016 Q4), not the Large Holding Companies list | That list only starts in 2021 | Population, population.py |
| 2026-11-22 | FWD_DENSITY measured over the whole MD&A, not the risk-management section; dictionary fixed in auto_code.py; "forward-looking statements" boilerplate removed | 71 of 134 10-Ks had no clear risk-management heading. Decided before viewing any values | Hypothesis 2 |
| 2026-11-22 | MD&A held in an undownloaded annual-report exhibit (16 bank-years) coded missing for FWD_DENSITY | Whole-10-K fallback would not be comparable | Hypothesis 2 |
| 2026-11-22 | Deadline confirmed as 8 Dec (submission and presentation); Niharika carries coding, analysis and writing from here | Workload and timeline | Timeline |
| 2026-11-22 | Hand-coded variables are machine-suggested with evidence, then human-verified; disclosed in the paper | Solo time budget; all 134 bank-years can be verified instead of a 15-20 bank core | Coding method, Hypotheses 3-4 power |
| 2026-11-22 | Proposed amendment 03: COMP_OVERSIGHT (board committee that oversees compliance) as observable stand-in for COMP_TO_CRO | Reporting line disclosed in only 3 of 134 bank-years | Hypotheses 1, 3, 4 - needs advisor OK |
| 2026-11-22 | Reliability check: a second human coder independently codes 27 bank-years; fallback test-retest | Independence needed for kappa | Reliability |
| 2026-11-22 | Amendments 01 (Revelio) and 02 (FLAI) signed off by the advisor; amendment 03 to be discussed Fri 27 Nov | Advisor review | Hypotheses 4 and 5; Revelio pull unblocked |
| 2026-11-22 | No expert blind ratings: advisor unavailable. Tool validation rests on enforcement outcomes (H3) and coder agreement; market-based check optional and exploratory | Advisor capacity | Tool validation |
| 2026-11-22 | Advisor list of 12 large European banks: not added to the sample (outside population rule; no 10-K/proxy filings). Raised with advisor as an open question; possible separate case-study approach later | Population and disclosure regime differ | Open - discuss Fri 27 Nov |
