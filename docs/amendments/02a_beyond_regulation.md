# Amendment 02a: refinement of amendment 02 (forward-looking activity)

**Date:** ____ (to confirm with the advisor with amendment 03, before any test is run)
**Registered by:** Niharika Madana

## 1. Why

Professor's guidance: distinguish banks that only do what regulation requires from banks that go beyond it with more advanced, forward-looking risk methods. FLAI (amendment 02) counts practices but does not separate required from voluntary ones, and the regulatory minimum changed over 2016-2026 (stress testing was required for these banks in 2016 and voluntary after the 2018-19 tailoring).

## 2. Additions

1. **Regulatory baseline** (`data/reference/regulatory_baseline.csv`, explained in `docs/regulatory_baseline.md`): for each FLAI practice, whether it was required (rule, Heightened Standards guidelines, or explicit supervisory expectation) for a bank of that size, charter and year, with the source.
2. **FLAI_BEYOND (0-6):** number of FLAI practices the bank carried out that were voluntary for it that year. F3 (early-warning triggers) is a supervisory expectation for every bank, so it never counts.
3. **ADV_METHODS (0-5):** number of advanced risk methods named in the 10-K or proxy in a risk context: Monte Carlo or stochastic simulation; machine learning or AI risk models; economic capital; expected shortfall; natural language processing. Reverse stress testing stays in FLAI (F6) and is not counted twice.
4. **CHARTER** (lead bank's primary federal regulator) is now needed for the baseline, not only as a control.

## 3. How they are used

- **Descriptive results, no new hypothesis test:** share of banks going beyond the regulatory minimum and using advanced methods, by size band and year. No test is added after registration.
- **Tool, Dimension 3 (forward-looking capability):** scored against the baseline. 0 = regulatory minimum only; 1-3 = increasing voluntary practices and advanced methods, cut points set from the observed range.
- Hypothesis 4 is unchanged (FLAI by compliance oversight). FLAI_BEYOND is reported alongside it as a robustness check, labelled exploratory.

## 4. Coding

Machine-suggested with evidence, then human-verified, as for the other hand-coded variables. Suggested counts before verification: machine learning/AI 11, Monte Carlo 7, economic capital 6, expected shortfall 0, NLP 0 (of 134 bank-years).

## 5. Limits

- Filings show what a bank says it does; voluntary practices may go undisclosed.
- Two baseline rows rest on judgement and are marked for checking: F7 for non-OCC banks, and the 2016 capital plan rule applied at $50bn.
