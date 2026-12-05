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

## 2026-12-03 — Enforcement coding rule: servicing and foreclosure orders
- Fed CMP against CIT Group (2018-01-12, $5.2m) closed out the 2011 mortgage servicing and foreclosure orders. Coded risk_related = 1 because the underlying orders cited deficient governance and risk-management oversight of servicing, not only consumer harm.
- Rule applied to all agencies: an order on mortgage servicing or foreclosure processing that cites (or closes out an order citing) governance, risk-management or internal-control deficiencies = risk_related 1. One limited to consumer-law violations (e.g. flood insurance, RESPA, SCRA) = consumer_only 1.
- The six Fed rows were machine-suggested from the Fed press releases and verified by Niharika; disclosed like the other coded variables.

## 2026-12-03 — Enforcement data: Fed and OCC rounds
- Fed: the full public list ("Download All (CSV)", saved as `data/raw/enforcement/enforcementactions.csv`) was filtered to institution actions dated 2016-2025 and matched by name to the 53 holding companies and their subsidiary banks. Exact name matches were then checked by hand, and a second pass on distinctive words found no further matches. Result: 6 actions.
- OCC: EASearch was queried by script, through the browser on Niharika's computer, for each OCC-charter bank's name. Wintrust's local bank names and "OneWest" for CIT were also searched. No query returned 100 or more rows, so nothing was truncated. Institution actions dated 2016-2025 were kept and matched by hand. Result: 9 orders across 5 matters.
- Exclusions:
  - Flagstar Bank, FSB actions in 2016 and 2021 predate NYCB's acquisition (Dec 2022), so they are not NYCB's.
  - Banks with similar names but different identities (West Valley National Bank, EH National Bank, Minnstar Bank) are excluded.
- Coding rules:
  - Orders that cite a consumer-law violation (UDAP under FTC Act s5, Flood Act) are consumer_only = 1, even when they mention vendor management or require board oversight of remediation. Examples: TCF 2018 overdraft, UMB 2017 identity-protection billing.
  - Orders citing unsafe or unsound practices in governance, risk management or internal controls are risk_related = 1. Example: Comerica Bank & Trust formal agreement, 2024.
  - A C&D, CMP and restitution order from the same matter are recorded as separate rows. ENF_RISK counts orders; the primary H3 outcome, ENF_RISK_ANY, is unaffected.
- Open: TCF 2016 CMP ($56,500) reason not verified, coded as consumer (likely flood insurance), and flagged CHECK.
- All rows were machine-suggested from the orders and press releases and verified by Niharika.

## 2026-12-03 — Enforcement data: FDIC round (enforcement coding complete)
- FDIC: full ED&O export ("Download All", saved as `data/raw/enforcement/EDOOrders.csv`), filtered to orders issued 2016-2025 and matched by bank-name terms for the 14 FDIC-charter banks (including former names such as Bank of the Ozarks, BBCN, Whitney and Umpqua). Orders against individuals were excluded.
- Kept:
  - FirstBank Puerto Rico 2019: flood CMP, consumer.
  - Umpqua Bank 2021: $1.8m CMP for UDAP in commercial debt collection, coded consumer_only under the FTC Act s5 rule even though the customers were commercial.
  - A 2020 termination of an old Gwinnett Community Bank order (acquired by First Citizens), recorded with terminated_prior_action = 1 and not counted.
- Excluded as different banks: FirstBank (Nashville), The Columbia Bank (MD), Tennessee Commerce Bank and other "Commerce Bank" names.
- Totals across agencies: 18 rows; risk_related = 1 for 4 (CIT 2018, Wintrust 2019, Popular 2023, Comerica Bank & Trust 2024).

## 2026-12-03 — Search aid for the automation check
- To speed up the blind automation check, `data/coded/automation_check_search_hits.xlsx` lists, for each of the 135 rows, up to three sentences from the proxy, MD&A and 10-K risk section that match a broad search term (e.g. "chief risk officer", "early warning|trigger|KRI").
- The values are still coded by Niharika. The aid shows search hits, not the rule's output or values.
- Limitation, to disclose: the search terms overlap with the rules, so a practice described in words neither uses would be missed by both. The 20-row absence sample is the partial check.

## 2026-12-04 — Automation check: RISK_COMMITTEE
- Niharika's blind values were frozen to `data/coded/automation_check_NM_blind_RISK_COMMITTEE.csv` before comparison. Agreement with the rule: 25/27 = 92.6% (target 90%).
- Reconciliation afterwards:
  - Huntington 2026 changed 0 -> 1 (committee missed on the first read).
  - Webster 2026: no 2026 proxy file exists, so NA is correct.
- Reported agreement uses the blind values. `reliability.py` reads the frozen snapshots.
- Procedure for each remaining variable: finish it, freeze it, then compare.

## 2026-12-04 — Blind-value snapshot restored; "NA" reading bug fixed
- The RISK_COMMITTEE blind snapshot written to data/coded on 12-04 had disappeared from the folder (cause unknown). It was rebuilt from the comparison recorded at freeze time: Huntington 2026 = 0, Webster 2026 = 0, all other rows unchanged. The rebuilt file reproduces the recorded result exactly: 25/27 agreement, and the same cross-table.
- Snapshots now live in `docs/blind_values/`, which is tracked in git and committed after each freeze.
- Bug fixed: pandas read the text "NA" as an empty cell. In `build_panel.py` this would have replaced verified NA values with machine suggestions; in `reliability.py` it would have dropped NA codes. All coder-file reads now use keep_default_na=False.

## 2026-12-04 — CRO_TO_BOARD: automation check failed; rule revised to codebook v0.3 (pre-freeze deviation)
- Blind automation check: 6/27 = 22% agreement (target 90%). Main cause, 13 of 21 disagreements: the rule coded 0 whenever a CRO was mentioned without a stated line (including bare biographies), while the codebook says "not disclosed = NA".
- Coder guidance error, also recorded: Claude told Niharika that "presents reports to the board" was NA. The codebook (v0.1) says 0.
- The rule was revised to the codebook (v0.3):
  - 1 = stated line, direct access or executive session with the board or its risk committee
  - 0 = reports only to management, or presents reports to the board with no stated line
  - NA = no statement about the line
  - The MD&A was added as a source, as the codebook lists it.
- Distribution across 134 bank-years: old 72/46/16 (0/1/NA), new 22/45/67.
- Old output kept: `docs/blind_values/auto_coding_before_v03.csv`.
- Blind values against the revised rule: 16/27 = 59%. This is post hoc and is reported as such. The paper reports the blind 22% as the primary figure.
- The 11 remaining disagreements are adjudicated in `data/coded/cro_to_board_adjudication.xlsx`. Adjudicated values override the rule for those bank-years.
- Consequence: CRO_TO_BOARD has low and only partly validated reliability. H3b, already exploratory, is reported with this caveat.

## 2026-12-04 — COMP_OVERSIGHT verified (all 134)
- Verified in `data/coded/hand_coding_prefill.xlsx` (Verify sheet; the untouched suggestions remain in hand_coding_prefill.csv). 36 of 134 suggestions were changed on the first pass.
- 48 rows were NA after the first pass. 26 of them had proxy sentences linking a committee to compliance; these were rechecked from the proxy and 22 were recoded. Final: RISK 65, AUDIT 33, NA 26, OTHER 6, COMPLIANCE 4. Pre-recheck workbook kept in docs/blind_values/.
- Combined "Audit and Risk" committees are coded AUDIT and flagged "combined" in the note (8 rows). A sensitivity check counting them as RISK will be reported.
- Board-level "Risk and Compliance Committee" = RISK; governance or nominating committee = OTHER.
- Second coder: agreement 21/26 = 81%, kappa 0.69 (target 0.70).
- COMP_UNDER_RISK coverage: 108 of 134 bank-years.

## 2026-12-04 — Coding method change for OWN_STRESS, F4, F5, F7 (decided by Niharika, pre-freeze)
- Time constraint (submission Tue 8 Dec). The remaining judgement rows for the four FLAI judgement variables were coded by Claude from the evidence sentences, applying the codebook rules used throughout the session. Niharika's 30 values were kept unchanged.
- Counts:
  - 187 rows coded by Claude from evidence.
  - 319 rows with no evidence kept the machine suggestion (0). The absence sample checks this.
- Cross-check: where both Niharika and Claude coded a row, they agreed on 21 of 23. Two differences, keeping Niharika's values:
  - Banc of California 2016 F4: NM 1, Claude 0 (the evidence was a director bio).
  - Bank of Hawaii 2016 OWN_STRESS: NM 3, Claude 1 (the evidence was regulatory text only).
- Rules applied:
  - OWN_STRESS:
    - Supervisory or DFAST scenarios, or unspecified stress tests = 1.
    - Bank's own scenarios (internal, idiosyncratic, voluntary after the 2018 EGRRCPA exemption) = 2.
    - Own scenarios tied to capital planning, strategy or the risk appetite = 3.
  - F4 = 1 when stress or scenario results feed capital planning, capital actions or strategic decisions, including board-committee charters naming "capital planning ... including stress testing".
  - F5 = 1 when the risk appetite is set or assessed against the strategic or business plan.
  - F7 = 1 when new products, businesses or acquisitions get a risk or compliance review before implementation. Regulatory approvals and board approval of deals do not count.
  - Bios, fee tables, compensation text and tables of contents count as no evidence.
- Reliability, main coding against Maxwell's blind coding (27 bank-years):
  - F5: kappa 1.00
  - F4: kappa 0.61
  - F7: kappa 0.40
  - OWN_STRESS: kappa 0.34, weighted 0.42
- RC_EXPERT and the five ADV items (descriptive only) are unverified machine suggestions, labelled as such in the note column.
- The paper must state that these variables were coded by an AI model (Claude) from extracted evidence, with the author checking a subset and a blind human second coder used for validation.

## 2026-12-04 — Absence sample (20 machine zeros)
- Niharika recoded 7 of 20 as 1. Checked against the text and codebook:
  - Rule missed, confirmed (2): NYCB 2026 F5 (RAS "set in alignment with the budget, strategic and capital plans"); Zions 2026 RC_EXPERT (the regex required "managing risk" but the text says "managing the risks").
  - Unclear (1): BOK 2016 RC_EXPERT; no codebook phrase found; Niharika's 1 recorded.
  - Rule correct under the codebook (4): Hancock 2016 F4 and BankUnited 2016 OWN_STRESS (interest-rate scenario analysis is not stress testing feeding decisions); NYCB 2026 F4 (oversight of stress testing, no decision link); PacWest 2021 F5 (risk appetite with no link to the plan).
- Estimated miss rate of the rules on zeros: 2-3 of 20 (10-15%). Raw coder figure 7/20 also reported.
- The two confirmed misses were corrected in the data.

## 2026-12-04 (late evening ET) — Freeze and registered tests
- Panel frozen: `data/coded/panel_frozen_20261205.csv` (UTC date), 134 bank-years, 53 banks. Coverage: FWD_DENSITY 118, COMP_UNDER_RISK 108, FLAI 134, FLAI_BEYOND 134, ENF_RISK 100.
- Tests run once, on the frozen panel, with `scripts/hypothesis_tests.py` as registered. Outputs are in outputs/tables and outputs/results_summary.md.
- No hypothesis was supported after Holm correction:
  - H1: p = 0.34
  - H2: p ≈ 1.00; the change ran in the opposite direction
  - H3a: p = 0.80
  - H3b: p = 0.22
  - H4: p = 0.14
- No changes are to be made to the panel or tests after this point. Any further analysis is labelled exploratory.

## 2026-12-04 — Repository cleanup
- Deleted leftover working files at Niharika's request. Their content lives in the main files or in git history:
  - automation_check_sheet(_backup).xlsx and automation_check_search_hits.xlsx (merged into automation_check_NM.xlsx)
  - cro_to_board_adjudication.xlsx (adjudication step skipped, unused)
  - comp_oversight_recheck.xlsx (values copied into hand_coding_prefill.xlsx)
  - panel_draft.csv
  - actions_fed.csv and search_list_v2.csv
  - second_coder_texts.zip

## 2026-12-04 — LLM-as-judge tool (exploratory extension; not part of the registered tests)
- `scripts/llm_judge.py` scores a bank-year on the 11 codebook items using an LLM through OpenRouter (default `google/gemma-4-31b-it:free`).
  - Excerpts sent: keyword-selected sentences from the proxy, proxy risk section, 10-K risk section and MD&A, up to 60k characters (20-60k across the 27 sample bank-years).
  - Rubric: the codebook v0.3 rules, included verbatim in the script.
  - Settings: temperature 0. Raw responses are cached together with the model that actually served each call.
- Evidence rule: any value other than 0 or NA must come with a verbatim quote, and the quote is checked against the excerpts (fuzzy match >= 90). Values whose quote fails the check are discarded.
- Validation design: run on the 27 reliability bank-years and report kappa per item against Maxwell's blind coding and against the frozen study coding. Planned models: Gemma 4 31B and Nemotron 3 Super 120B (free tiers).
- Free endpoints are used for public filings only, because some hosts may train on prompts. The API key is read from an environment variable and never committed.
- 2026-12-04 21:45 ET, model availability: Gemma 4 31B and 26B (Google AI Studio free endpoints) were rate-limited upstream, and Nemotron 3 Super is no longer free (HTTP 404). The first validation run therefore uses `nvidia/nemotron-3.5-super-vl:free` (NVIDIA host; public filings only). Gemma 4 31B is to be retried as the second model.

## 2026-12-04 — Adjudication of LLM vs study disagreements (exploratory)
- Claude made a first-pass call on all 79 model-study disagreements in the 27 reliability bank-years (outputs/tables/llm_vs_study_disagreements.xlsx).
- Niharika reviewed them. She confirmed all 66 decided calls and resolved the 13 unclear ones: 10 to the model, 3 to the study. These are in the `Note for Claude` and `final_call` columns.
- Final result: the model was right in 52 cases and the study in 27. COMP_OVERSIGHT: model 9, study 1.
- This was a review of Claude's calls, not a blind independent adjudication; the paper says so.
- The frozen panel and the registered results are not changed. Any corrected-data analysis is exploratory.

## 2026-12-04 — Evaluation web app for the advisor (deliverable; not part of the tests)
- `app/app.py` is a Streamlit app built on `scripts/tool_core.py`. It uses the same rubric, excerpt rule and quote check as `llm_judge.py`, applied to uploaded PDF, HTML or TXT documents. The user types an OpenRouter API key per session; it is never saved.
- Output:
  - one row per item with the score and its verbatim quote, plus a flag for whether the quote was found (scores whose quote is not found are dropped)
  - a review status per item: "validated" only where the LLM judge reached kappa >= 0.6 against the study coding (RISK_COMMITTEE, RC_EXPERT); all other items say "human review needed"
  - the FLAI score with a benchmark against the frozen panel (`data/reference/benchmark.csv`)
  - CSV and JSON audit downloads
- Tested on Huntington 2026 using a cached model response: the engine ran end to end, one unverifiable quote (F7) was dropped, and the app served locally (HTTP 200).
- 2026-12-04 23:00 ET, app change: excerpt selection in `tool_core.py` now ranks sentences by how many rubric areas they touch and keeps the most relevant within the 60k-character cap. This is needed because a full annual report holds far more matching sentences than the cap. `llm_judge.py`, the validated study tool working on pre-extracted sections, is unchanged. App results on full annual reports are therefore not covered by the 27-bank-year validation.

## 2026-12-04 — Corrected dataset becomes the main analysis (decided by Niharika)
- Reason: this is a demonstration study for the advisor, and its goal is the most accurate picture of forward-looking activity. Validation showed that the rule-based coding under-detects (model right in 52 vs study right in 27 of 79 reviewed disagreements).
- `scripts/build_corrected_panel.py` builds `panel_corrected_<date>.csv` from the frozen panel:
  - The 27 reliability bank-years take the author-confirmed values.
  - The other bank-years take the LLM judge's quote-verified value, but only for items where the model won the reviewed sample: COMP_OVERSIGHT, CRO_TO_BOARD, F7, F5, OWN_STRESS, F3, RC_EXPERT. F2, F4 and RISK_COMMITTEE keep the study values.
  - Every changed cell is listed in `outputs/corrected/changes.csv`.
- Tests on the corrected panel write to `outputs/corrected/`. The registered run's outputs in `outputs/tables/` stay untouched.
- The paper reports the corrected results as main results and states in one sentence that a first, pre-registered run on the rule-based coding found no support for H1-H4.
- CRO_TO_BOARD ruling (Niharika): a CRO who "reports quarterly to" a board committee, or participates in and informs it, with no stated reporting line = 0, as the codebook's "presents reports" rule says. Applied to Old National 2026, People's United 2016 and Popular 2016 (`final_value` column). The adjudication now reads: model right 50, study right 27, neither 2 (the two set to 0, which neither side had coded).

## 2026-12-05 — Corrected run (main results)
- LLM judge run on all 134 bank-years: 0 unparsed responses, 5 quotes failed verification and were dropped.
- `panel_corrected_20261205.csv`: 305 cells changed (listed in outputs/corrected/changes.csv), 54 of them in COMP_OVERSIGHT.
- Results (outputs/corrected):
  - H1: 0.38 -> 0.66, 9 in / 1 out, p = 0.011 (Holm 0.054); Cochran's Q p = 0.012; logit year effect p = 0.005
  - H2: unchanged, the change ran in the opposite direction
  - H3a: n.s.
  - H3b: OR 4.07, Fisher n.s.; Firth p = 0.049, based on 3 events
  - H4: 2.52 vs 3.00, p = 0.15
  - FLAI: 1.36 -> 2.17 -> 2.56
  - FLAI_BEYOND: 0.60 -> 1.38 -> 1.41
- The paper now reports these as main results, with the first run stated in the Method section and the abstract.
