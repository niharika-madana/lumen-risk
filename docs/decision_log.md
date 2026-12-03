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
| 2026-11-22 | Revelio Workforce Dynamics not in Fordham WRDS subscription (only revelio_samp); Hypothesis 5 cannot run unless the sample covers the banks or access is added. Raise with advisor Fri 27 Nov | WRDS subscription list | Hypothesis 5 |
| 2026-11-22 | Available on WRDS: CRSP stock (market-stress validation, exploratory), ExecuComp (cross-check CRO_EXEC), ISS Directors/Governance (possible committee cross-check) | WRDS subscription list | Tool validation |
| 2026-11-22 | Hypothesis 5 not testable: Revelio sample covers Ford, PepsiCo, Apple only. Reported as a data limitation (amendment 03, section 5); resource allocation becomes inside-out only in the tool | Data unavailable | Hypothesis 5, Holm family, tool dimension 4 |
| 2026-11-22 | Amendment 02a drafted: regulatory baseline per bank-year, FLAI_BEYOND and ADV_METHODS (descriptive and tool only, no new test) | Professor: separate regulatory minimum from going beyond it | Dimension 3, descriptive results; CHARTER now needed |
| 2026-11-22 | Reliability sample fixed: 27 bank-years (9 per year, seed 7) in data/coded/reliability_sample_keys.csv; second coder codes 10 variables blind; Niharika codes the 5 rule-coded ones blind as the automation check | Fix the sample before anyone codes | Reliability, automation accuracy |
| 2026-11-30 | Amendments 02a and 03 (incl. Hypothesis 5 not testable) signed off by the advisor; Maxwell agreed to be second coder (due Wed 2 Dec noon). Freeze moved to Wed 2 Dec | Advisor meeting 24 Nov; schedule slip | Hypotheses 1-4, tool, timeline |

## 2026-11-30 — Analysis code ready (before freeze)
- `scripts/build_panel.py`: FLAI_BEYOND is now left blank when a practice is present but its regulatory baseline is unknown (missing assets or charter). Before this fix, unknown baselines were counted as 0.
- `scripts/hypothesis_tests.py`: runs H1–H4 as registered, with Holm correction, effect sizes, 95% CIs, clustered regression robustness checks and descriptives for the beyond-regulation measures. It refuses to run on anything except a `panel_frozen_*.csv` file. It was checked only on synthetic data; no real results were viewed.

## 2026-12-01 — Asset sizes
- Added FR Y-9C files for 31 Dec 2015 and 31 Dec 2020. Assets are now available for 131 of 134 bank-years from Y-9C.
- Three bank-years have no Y-9C: Zions 2021 and 2026 (holding company merged into its bank in 2018) and NYCB/Flagstar 2026. Their total assets come from the 10-K balance sheet; see `data/interim/assets_override.csv` (sources listed per row). This is a data-source substitution, not a design change.

## 2026-12-01 — Bank charter (needed for the F5 and F7 baseline)
- `scripts/charter.py` reads the primary federal regulator of each holding company's subsidiary bank from the NIC Attributes and Relationships files, as of 31 Dec of the year before each observation year.
- NIC data gaps:
  - The NIC Active file keeps only each entity's current record. For 53 bank-years no record covered the reference date, so the nearest later record was used (flagged in `note`).
  - Some subsidiary banks are missing from both NIC files (for example Synovus Bank).
- 22 panel bank-years (missing or MIXED in NIC) were resolved by hand from each bank's 10-K; see `data/interim/charter_override.csv`, which gives a source and confidence for each row.
- Only OCC versus non-OCC affects the baseline, so the cases where FED versus FDIC is unconfirmed (state-chartered banks) do not change any result.
- Limitation: a charter conversion between the reference date and the date of the later NIC record would be missed. Disclosed in the paper.
- Result: charter and FLAI_BEYOND now cover all 134 bank-years.

## 2026-12-03 — Timeline, reliability, Firth, enforcement rules
- Verification and enforcement were not finished by 2 Dec, so the freeze moves to Fri 4 Dec and the draft to the advisor to Sat 5 Dec. Submission stays Tue 8 Dec.
- Maxwell's second-coder sheet is in: 237 of 270 rows coded, 28 blanks noted "No mention" (treated as NA under the codebook rule), 5 blanks without a note (asked).
- `scripts/reliability.py` now reads the Excel sheets:
  - Human vs human: Maxwell against Niharika, using verified values for judgement variables and the blind automation-check values for rule-coded variables. Cohen's kappa, plus a linear-weighted kappa for OWN_STRESS, which is ordinal.
  - Automation: Niharika's blind values against the rules, as raw agreement.
- Known limitation, disclosed in the paper: the second-coder sheet shows evidence only where the rules found some, so presence or absence of evidence hints at the machine value. Agreement on rule-coded items is likely inflated. The absence sample is the partial check.
- Firth logistic regression (registered robustness for H3) is implemented directly in `hypothesis_tests.py`. It uses penalised likelihood-ratio p-values, and its SEs are not clustered. The firthlogist package failed to install. It was checked against statsmodels logit on a large sample and against the textbook estimate under perfect separation.
- Enforcement coding rules: orders against individual officers are excluded (they are not actions against the institution); mixed BSA-plus-consumer orders count as risk_related = 1. Search list: `data/raw/enforcement/search_list.csv`, with "none" recorded where nothing is found.
