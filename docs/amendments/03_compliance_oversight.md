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
