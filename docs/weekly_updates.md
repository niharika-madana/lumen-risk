# Weekly updates

Team: Niharika Madana and Maxwell Greenspoon
Submission and presentation: Tue 8 Dec 2026 · Design: Proposal v3

Status key: [ ] to do · [~] in progress (add your initials) · [x] done · [-] dropped (say why)

---

## Week 0 · Sat 7 – Sun 8 Nov · Setup

**Goal:** project in the repo, scope agreed with the advisor, population counted, pilot banks chosen.

### Tasks

| # | Task | Status | Notes |
| --- | --- | --- | --- |
| 1 | Commit project scaffold to the repo and push | [x] | Pushed 7 Nov (38abeff); LICENSE merged from GitHub |
| 2 | Add collaborator access; clone and set up on the second laptop | [ ] | Set SEC_USER_AGENT in the shell, never in config.py |
| 3 | Date amendment 01 and send it with the scope email to the advisor | [ ] | Must go before any Revelio data is viewed |
| 4 | Review amendment 02 (forward-looking activity replaces RQ4) and send with 01 | [ ] | Advisor's request; must go before any coding |
| 5 | Agree the coding split and blinding rule (see Decisions) | [ ] | |
| 6 | Download 2016 Q4 holding company data into `data/raw/ffiec/` | [x] | Large HC list starts 2021; used FR Y-9C bulk file BHCF20161231 instead |
| 7 | `population.py filter`, review flags, fill include / exclusion_reason | [~] | Proposals written from Y-9C codes; confirm and set decision_status |
| 8 | `edgar_pull.py match`, confirm CIKs by hand | [~] | 56 of 59 CIKs filled with a confidence level; 9 low-confidence to verify |
| 9 | `population.py check` and record the population count below | [ ] | |
| 10 | Log the savings and loan holding company decision | [ ] | Recommendation: exclude |
| 11 | Pick 3 pilot banks (~$15bn, ~$40bn, ~$80bn; one merged after 2016) | [ ] | |
| 12 | Read codebook v0.1 end to end and note unclear rules | [ ] | Before coding starts, not during |

### Numbers

| Measure | Value |
| --- | --- |
| Holding companies filing FR Y-9C (2016 Q4) | 646 |
| In the $10-100bn band | 76 |
| Excluded after review (proposed) | 17: 4 foreign-owned, 8 not banking-led, 5 savings and loan HCs |
| SEC-listed population | |
| Pilot banks | |

### Decisions this week

- Cross-coding: we split the core banks between us by size band, and each blind-codes 20% of the other's banks. Neither of us sees the other's codes for those bank-years until both are done. Disagreements are discussed only after `reliability.py` runs.
- RQ4 replaced by forward-looking risk activity, at the advisor's request (amendment 02).
- Savings and loan holding companies: ____

### Blockers

-

### Next week (9-15 Nov) preview

Pilot on 3 banks (timed), `extract_sections.py`, `auto_code.py`, Revelio pull, full filing download. Gate Fri 13 Nov: core size, automation and Revelio go/no-go, pilot results to the advisor.

---

---

## Week 2 · 23 – 29 Nov · Data complete and frozen

**Goal:** every variable collected and verified; dataset frozen by Sunday.

**Status at start of week (22 Nov):** 264 filings downloaded and extracted; automated coding for 134 bank-years (`data/coded/auto_coding.csv`); 804 machine-suggested hand-coding values with evidence (`data/coded/hand_coding_prefill.xlsx`). Finding: compliance-to-CRO reporting line disclosed in only 3 of 134 bank-years.

| # | Task | Status | Notes |
| --- | --- | --- | --- |
| 1 | Commit and push 22 Nov work | [ ] | |
| 2 | Amendments 01 and 02 signed off; discuss amendment 03 with advisor | [~] | 01, 02 done; 03 on Fri 27 |
| 3 | Check WRDS access and Revelio subscription | [ ] | Mon 23 |
| 4 | Verify hand-coding suggestions with evidence (373 rows) and all 134 COMP_OVERSIGHT rows | [ ] | Tue 24 - Wed 25 |
| 5 | Absence check: 20 sampled rows without evidence | [ ] | Wed 25 |
| 6 | Enforcement actions, 53 banks (`data/raw/enforcement/actions.csv`) | [ ] | Mon 23 - Thu 26 |
| 7 | Revelio check | [x] | Sample = Ford, PepsiCo, Apple only; H5 not testable (amendment 03 sec. 5) |
| 8 | Validate automated coding: check evidence for 27 random bank-years | [ ] | Fri 27 |
| 9 | Second coder codes the same 27 bank-years blind | [ ] | Ask Maxwell first; by Wed 25 or ask advisor/classmate |
| 10 | Collect CHARTER (lead bank primary regulator) for 53 banks | [ ] | Needed for regulatory baseline (amendment 02a) |
| 11 | Reliability, build panel, freeze dataset | [ ] | Sun 29 |

## Week 3 · 30 Nov – 6 Dec · Results, tool, paper, presentation

| # | Task | Status | Notes |
| --- | --- | --- | --- |
| 1 | Run the registered tests; review results | [ ] | Mon 30 - Tue 1 |
| 2 | Scoring tool: indicator rules, 0-3 scores, scoring sheet | [ ] | Wed 2 |
| 3 | Full paper draft to advisor | [ ] | Fri 4 |
| 4 | Presentation deck | [ ] | Sat 5 - Sun 6 |

## Week 4 · 7 – 8 Dec · Finish

Revisions from advisor feedback; rehearse; submit and present Tue 8 Dec.

---

## Week 3 (revised) · 30 Nov - 8 Dec · Verify, freeze, results, paper, presentation

**Status 30 Nov:** amendments 02a and 03 signed off; Maxwell is second coder. Verification and enforcement not started; freeze moved from 29 Nov to 2 Dec.

| # | Task | Who | Due | Status |
| --- | --- | --- | --- | --- |
| 1 | Send second-coder sheet | Niharika | Mon 30 | [ ] |
| 2 | Automation check (blind, 135 rows) | Niharika | Mon 30 | [ ] |
| 3 | Download FFIEC 2015/2020 Y-9C, NIC attributes and relationships | Niharika | Mon 30 | [ ] |
| 4 | Verify COMP_OVERSIGHT (134 rows) | Niharika | Mon 30 | [ ] |
| 5 | Verify 373 evidence rows + 20-row absence sample | Niharika | Tue 1 | [ ] |
| 6 | Enforcement actions, 53 banks | Niharika | Wed 2 | [ ] |
| 7 | Second coding (270 rows) | Maxwell | Wed 2 noon | [ ] |
| 8 | Reliability, build panel, freeze | Niharika + Claude | Wed 2 | [ ] |
| 9 | Run tests; results tables and charts; scoring tool | Claude, reviewed by Niharika | Thu 3 | [ ] |
| 10 | Full draft to advisor | Niharika | Fri 4 | [ ] |
| 11 | Presentation deck, appendices | Niharika + Claude | Sat 5 | [ ] |
| 12 | Revisions, rehearsal | Niharika (+ Maxwell) | Sun 6 - Mon 7 | [ ] |
| 13 | Submit and present | Niharika (+ Maxwell) | Tue 8 | [ ] |

<!-- Copy the block above for each new week: Goal, Tasks, Numbers, Decisions, Blockers, Next week. -->
