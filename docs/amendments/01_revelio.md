# Amendment 01 to the hypothesis registration

**Date:** ____ (send to the advisor BEFORE any Revelio data is viewed)
**Registered by:** Niharika Madana

## 1. Change

The resource-allocation measure changes from job postings (Lightcast) to Revelio Labs workforce data via WRDS. Fordham has no Lightcast licence, and hand-collected postings cannot cover 2016-2021.

## 2. New variable

**CONTROL_SHARE** = control and compliance headcount ÷ total second-line headcount, per bank, at year-end 2016, 2021 and 2025.

Second-line headcount = employees in roles classified below as A (analytic risk) or B (control and compliance).

## 3. Role classification (fixed before any headcount is seen)

Classification uses Revelio's role names at the finest level available in WRDS. Procedure:

1. Export the list of role names that appear at any population bank. Names only, no counts.
2. Classify every role into A, B or Excluded using the keyword rules below, applied to the role name.
3. Hand-review every role that matches no rule or more than one category; record the decision in `docs/role_mapping.csv`.
4. Freeze the mapping with a date. Only then pull headcounts.

| Category | Role keywords (case-insensitive) |
| --- | --- |
| A. Analytic risk | credit risk, market risk, liquidity risk, interest rate risk, model risk, model validation, quantitative, risk analytics, risk modeling, stress test, capital planning, enterprise risk, risk strategy |
| B. Control and compliance | compliance, regulatory compliance, AML, BSA, anti-money laundering, KYC, sanctions, fraud, operational risk, control testing, RCSA, SOX, policy, regulatory reporting, quality assurance, risk control |
| Excluded | internal audit (third line); loan officer, underwriter, credit analyst in lending, collections (first line); legal counsel |

Ambiguous cases default to Excluded, not to A or B.

## 4. Test (Hypothesis 5)

- **H0:** CONTROL_SHARE is unchanged from 2016 to 2026 (year-end 2025 headcount).
- **H1:** CONTROL_SHARE has increased.
- **Test:** one-sided Wilcoxon signed-rank on banks observed in both years. Robustness: panel regression with year effects and log assets.
- **Alpha:** 0.05, within the Holm-Bonferroni family of primary tests.

## 5. Known limits

- Revelio estimates headcount from online profiles, corrected with sampling weights; it is an estimate, not a bank-reported figure.
- Revelio cannot show reporting lines. CONTROL_SHARE measures the mix of second-line work, not whether compliance sits under the CRO. That question stays with COMP_TO_CRO (Hypothesis 1).
- Company matching: each population bank is matched to its Revelio company ID by hand, subsidiaries rolled up to the holding company.
