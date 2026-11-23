# Amendment 03 to the hypothesis registration

**Date:** ____ (send to the advisor before any hypothesis test is run)
**Registered by:** Niharika Madana

## 1. Problem found during coding

COMP_TO_CRO (head of compliance reports to the CRO) is stated in only **3 of 134** bank-year filings. Only 32 bank-years mention a chief compliance officer at all. Public filings do not disclose the management reporting line of compliance, so the variable cannot carry Hypotheses 1, 3 and 4.

## 2. Change

Replace COMP_TO_CRO with **COMP_OVERSIGHT**: the board committee that oversees compliance, read from the proxy statement's committee descriptions.

| Value | Meaning |
| --- | --- |
| RISK | The board risk committee oversees compliance |
| AUDIT | The audit committee oversees compliance |
| COMPLIANCE | A separate board compliance committee |
| OTHER | Another committee |
| NA | Not disclosed |

Suggested-then-verified coding finds a value in about 98 of 134 bank-years (to be confirmed by verification).

**Binary form used in the tests:** COMP_UNDER_RISK = 1 if RISK, 0 if AUDIT, COMPLIANCE or OTHER, missing if NA.

## 3. Effect on the hypotheses

- **H1:** the share of banks whose board risk committee oversees compliance increased from 2016 to 2026 (Cochran's Q / McNemar, unchanged).
- **H3, H4:** COMP_UNDER_RISK replaces COMP_TO_CRO as the structure variable. Tests unchanged.
- The question stays the same; the measure moves from management reporting line to board-level oversight. The paper reports this as a limitation and as evidence that the tool needs its inside-out layer, since the reporting line is only visible in client documents.

## 4. Timing

Decided before any hypothesis test was run and before the dataset was frozen. Descriptive coverage counts were viewed to establish that COMP_TO_CRO is not disclosed.

## 5. Hypothesis 5 not testable (data unavailable)

Hypothesis 5 (share of risk-function headcount in control and compliance roles, from Revelio Labs) cannot be run. Fordham's WRDS subscription includes only the Revelio sample, which covers three companies (Ford, PepsiCo, Apple) and no banks; Workforce Dynamics and the individual-level tables are not subscribed. No Revelio headcount data was viewed.

**Change:**
- Hypothesis 5 is reported as not testable with available data. It is not replaced, so no new test is introduced after registration.
- The Holm-Bonferroni family covers the remaining primary tests (Hypotheses 1-4).
- Dimension 4 (resource allocation) of the tool becomes inside-out only: it is scored from the client's own headcount by function, requested in the client data request.
