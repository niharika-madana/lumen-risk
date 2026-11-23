# Regulatory baseline for forward-looking practices

Purpose: separate what each bank **had to do** from what it chose to do beyond regulation (amendment 02a). The machine-readable table is `data/reference/regulatory_baseline.csv`; this note explains it.

**Rule applied per bank-year:** a practice counts toward FLAI_BEYOND only if the bank carried it out and its status for that bank's size band, year and charter is VOLUNTARY. REQUIRED_RULE, REQUIRED_GUIDELINES and SUPERVISORY_EXPECTATION all count as the regulatory baseline.

**Size band** uses the bank's total consolidated assets in that observation year (FR Y-9C, Q4 of the prior year). **Charter** is the primary federal regulator of the lead bank (OCC, Fed or FDIC), still to be collected.

| Practice | 2016 | 2021 and 2026 |
| --- | --- | --- |
| F1 own stress scenarios | Voluntary below $50bn; required at $50bn+ (capital plan rule) | Voluntary below $100bn; required at $100bn+ |
| F2 emerging-risk process | Voluntary below $50bn; required at $50bn+ (Reg YY) | Same |
| F3 early-warning triggers | Supervisory expectation for all (2010 liquidity policy statement) | Same |
| F4 scenarios in decisions | Supervisory expectation below $50bn (DFAST guidance); required at $50bn+ | Voluntary below $100bn; required at $100bn+ |
| F5 forward-looking risk appetite | Required for OCC-chartered banks at $50bn+ (Heightened Standards); voluntary otherwise | Same |
| F6 reverse stress testing | Voluntary for all | Same |
| F7 risk review before decisions | Supervisory expectation for OCC-chartered banks; voluntary otherwise (to verify) | Same |
| Advanced methods | Voluntary for all | Same |

**Main consequence:** after the 2018-19 tailoring, stress testing and scenario use became voluntary for every bank under $100bn. A bank that kept doing them is going beyond regulation in 2021 and 2026, though the same practice was required in 2016.

**Confidence:** rows marked "likely" or "guessing" in the CSV should be checked against the rule text before submission; the source link is in each row.
