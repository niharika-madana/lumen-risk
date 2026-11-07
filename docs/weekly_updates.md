# Weekly updates

Team: Niharika Madana (N), [Teammate] (T)
Submission: Fri 27 Nov 2026 · Plan: project roadmap doc · Design: Proposal v3

Status key: [ ] to do · [~] in progress · [x] done · [-] dropped (say why)

---

## Week 0 · Sat 7 – Sun 8 Nov · Setup

**Goal:** project in the repo, scope agreed with the advisor, population counted, pilot banks chosen.

### Tasks

| # | Task | Owner | Status | Notes |
| --- | --- | --- | --- | --- |
| 1 | Commit project scaffold to the repo and push | N | [ ] | |
| 2 | T clones the repo, installs requirements, sets his own USER_AGENT locally | T | [ ] | Do not commit personal emails in config.py |
| 3 | Date amendment 01 and send it with the scope email to the advisor | N | [ ] | Must go before any Revelio data is viewed |
| 4 | Agree the coding split and blinding rule (see Decisions) | N + T | [ ] | |
| 5 | Download the FFIEC Large Holding Companies list for 31 Dec 2016 into `data/raw/ffiec/` | N | [ ] | |
| 6 | `population.py filter`, review flags, fill include / exclusion_reason | N | [ ] | |
| 7 | `edgar_pull.py match`, confirm CIKs by hand | T | [ ] | |
| 8 | `population.py check` and record the population count below | N | [ ] | |
| 9 | Log the savings and loan holding company decision | N | [ ] | Recommendation: exclude |
| 10 | Pick 3 pilot banks (~$15bn, ~$40bn, ~$80bn; one merged after 2016) | N + T | [ ] | |
| 11 | Both read codebook v0.1 end to end and note unclear rules | N + T | [ ] | Before coding starts, not during |

### Numbers

| Measure | Value |
| --- | --- |
| FFIEC holding companies above $10bn (2016 Q4) | |
| In the $10-100bn band | |
| Excluded after review (with reasons in banks.csv) | |
| SEC-listed population | |
| Pilot banks | |

### Decisions this week

- Second coding: N and T each code half of the core; each blind-codes 20% of the other's half. Neither sees the other's codes for those bank-years until both are done. Disagreements are discussed only after `reliability.py` runs.
- Savings and loan holding companies: ____

### Blockers

-

### Next week (9-15 Nov) preview

Pilot on 3 banks (timed), `extract_sections.py`, `auto_code.py`, Revelio pull, full filing download. Gate Fri 13 Nov: core size, automation and Revelio go/no-go, pilot results to the advisor.

---

<!-- Copy the block above for each new week: Goal, Tasks, Numbers, Decisions, Blockers, Next week. -->
