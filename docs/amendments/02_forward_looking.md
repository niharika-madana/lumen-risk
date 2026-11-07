# Amendment 02 to the hypothesis registration

**Date:** ____ (send to the advisor with amendment 01, BEFORE any filing is coded)
**Registered by:** Niharika Madana and Maxwell Greenspoon

## 1. Change

At the advisor's request, research question 4 changes.

- **Removed:** RQ4 / Hypothesis 4, "Does structure follow regulation?" (difference-in-differences around the 2018 risk-committee threshold change).
- **Added:** RQ4, "How much forward-looking risk activity do banks carry out, and is it lower where the risk function has absorbed compliance?"

Hypothesis 2 is unchanged. It measures forward-looking *language* in 10-K text. The new RQ4 measures forward-looking *practices* a bank describes. The two are reported side by side, so a bank that talks about the future without doing anything about it shows up as a gap.

## 2. New measure: Forward-Looking Activity Index (FLAI)

Seven practices, each coded 1 if the filing describes it with specifics (who does it, how often, or what it feeds into), 0 if absent or mentioned only generically.

| Item | Practice | Coded 1 when the filing describes |
| --- | --- | --- |
| F1 OWN_SCENARIOS | Own stress scenarios | Scenarios the bank designs itself, beyond supervisory or regulatory ones (OWN_STRESS ≥ 2) |
| F2 EMERGING | Emerging-risk process | A named process, committee or regular report for identifying emerging or horizon risks |
| F3 EARLY_WARNING | Early-warning indicators | Forward indicators with thresholds or triggers that prompt action before limits are breached |
| F4 SCEN_STRATEGY | Scenarios in decisions | Scenario analysis used in strategic planning, capital planning, or acquisition and new-business decisions |
| F5 APPETITE_FWD | Forward-looking risk appetite | Risk appetite set against projected (not only current) metrics, or approved together with the strategic plan |
| F6 REVERSE_STRESS | Reverse stress testing | Identifying scenarios that would breach viability or appetite |
| F7 EX_ANTE_CHALLENGE | Risk input before decisions | The risk function formally reviews or approves new products, acquisitions or strategic initiatives before they proceed |

**FLAI = F1 + ... + F7 (0-7).** Equal weights, fixed now.

**Deliberately excluded:** climate scenario analysis. US agencies withdrew their climate risk principles for large banks in 2025, so its presence in filings tracks regulatory pressure rather than a bank's own forward-looking orientation. (Status of the withdrawal to be confirmed before submission.)

**Coding:** hand-coded on the core banks; each item is also attempted with keyword rules and checked against hand coding (90% agreement target), as for the other binary variables.

## 3. Hypothesis 4 (new)

- **H0:** FLAI is the same in banks where compliance reports to the CRO and banks where it does not.
- **H1:** FLAI is lower where compliance reports to the CRO.
- **Primary test:** one-sided Mann-Whitney U on FLAI by COMP_TO_CRO, 2026 cross-section.
- **Robustness:** regression of FLAI on COMP_TO_CRO, CONTROL_SHARE and log assets, with year effects and bank-clustered standard errors, all bank-years.
- **Alpha:** 0.05, within the Holm-Bonferroni family.
- **Status:** primary if FLAI is coded for the full population (automation passes the pilot gate); exploratory if only the core is coded, the same rule as Hypothesis 3.

**Descriptive, not tested:** FLAI distribution by size band and its change from 2016 to 2026. These figures set the 0-3 score descriptions for Dimension 3 (forward-looking capability) in the tool.

## 4. Why this is a better test of the project's question

The old Hypothesis 4 asked whether governance followed a regulatory threshold. The new one asks whether dilution has a cost: if compliance work inside the risk function crowds out anticipation, banks with that structure should show less forward-looking activity. That is the advisor's "control trap" stated as something the data can reject.

## 5. Known limits

- Filings describe practices; they do not show how well they are done. FLAI measures disclosed activity.
- Disclosure norms changed over 2016-2026, so trend figures may partly reflect fuller reporting.
- Cross-sectional association only: a lower FLAI under combined structures does not show that the structure causes it.
