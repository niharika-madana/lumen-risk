"""
prefill.py - suggest values for the hand-coded variables, with evidence, for a human to verify.

    python scripts/prefill.py

Writes data/coded/hand_coding_prefill.csv in long format: one row per
bank-year x variable, with a suggested value, up to three evidence sentences,
and empty columns for the coder:
    verified_value   the coder's final value (copy the suggestion if correct)
    note             why the coder changed it, if they did

Variables (codebook v0.1 + amendment 03 draft):
    OWN_STRESS        0-3   depth of own stress testing
    F4_SCEN_STRATEGY  0/1   scenarios used in strategic or capital decisions
    F5_APPETITE_FWD   0/1   risk appetite set on projections or with the strategic plan
    F7_EX_ANTE        0/1   risk review or approval before new products / acquisitions
    RC_EXPERT         0/1   risk committee has a named risk-management expert
    COMP_OVERSIGHT    RISK / AUDIT / COMPLIANCE / OTHER / NA
                      board committee that oversees compliance (amendment 03 draft)
    ADV_*             0/1   advanced risk methods named in the 10-K or proxy (amendment 02a):
                      ADV_MONTE_CARLO, ADV_ML_AI, ADV_ECON_CAPITAL, ADV_EXPECTED_SHORTFALL, ADV_NLP
                      Reverse stress testing is FLAI item F6, so it is not repeated here.

Suggested values are machine-made and must be verified. The paper discloses
that hand-coded variables were machine-suggested and human-verified.
"""

import csv
import re
from pathlib import Path

from config import CODED, SECTIONS

OUT = CODED / "hand_coding_prefill.csv"


def read(path):
    p = Path(path)
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""


def sentences(text):
    flat = re.sub(r"\s+", " ", text)
    return [s.strip() for s in re.split(r"(?<=[.;])\s+(?=[A-Z])", flat) if 25 < len(s.strip()) < 1500]


def find(sents, *patterns, k=3):
    regs = [re.compile(p, re.I) for p in patterns]
    return [s[:450] for s in sents if all(r.search(s) for r in regs)][:k]


STRESS = r"stress[- ]test|stress scenario|scenario analys"
REG_STRESS = r"DFAST|CCAR|Dodd-Frank Act stress|company-run stress|supervisory stress|regulatory stress"
OWN = r"idiosyncratic|internally[- ]developed|bank-specific|company-specific|own scenario|enterprise[- ]wide stress|in-house"
DECISION = r"strategic plan|capital plan|business plan|budget|acquisition|capital action|dividend"


def code(cik, year):
    k10, px = f"{cik}_{year}_10-K", f"{cik}_{year}_DEF14A"
    s10 = sentences(read(SECTIONS / f"{k10}_mda.txt") + "\n" + read(SECTIONS / f"{k10}_risk.txt"))
    spx = sentences(read(SECTIONS / f"{px}_proxy_risk.txt") + "\n" + read(SECTIONS / f"{px}_proxy.txt"))
    have10, havepx = bool(s10), bool(spx)
    rows = []

    # OWN_STRESS
    if have10:
        own = find(s10, STRESS, OWN)
        tied = find(s10, STRESS, OWN, DECISION) or find(s10, STRESS, r"risk appetite|strategic plan|capital plan")
        reg = find(s10, REG_STRESS)
        anyst = find(s10, STRESS)
        if own and tied:
            v, ev = 3, tied
        elif own:
            v, ev = 2, own
        elif reg or anyst:
            v, ev = 1, (reg or anyst)
        else:
            v, ev = 0, []
        rows.append(("OWN_STRESS", v, ev))
    else:
        rows.append(("OWN_STRESS", "NA", []))

    # FLAI items needing judgement
    for var, pats in {
        "F4_SCEN_STRATEGY": [r"scenario|stress", DECISION],
        "F5_APPETITE_FWD": [r"risk appetite", r"strategic plan|forecast|projected|forward-looking|business plan"],
        "F7_EX_ANTE": [r"new product|new business|new initiative|acquisition", r"risk (review|assessment|approval)|approv|reviewed by .{0,40}risk"],
    }.items():
        if have10 or havepx:
            ev = find(s10 + spx, *pats)
            rows.append((var, 1 if ev else 0, ev))
        else:
            rows.append((var, "NA", []))

    # RC_EXPERT: Reg YY language on risk-management expertise
    if havepx:
        ev = find(spx, r"risk management expert|risk[- ]management expertise|experience in identifying, assessing,? and managing risk|risk expert")
        rows.append(("RC_EXPERT", 1 if ev else 0, ev))
    else:
        rows.append(("RC_EXPERT", "NA", []))

    # COMP_OVERSIGHT: which board committee oversees compliance
    if havepx:
        ev = find(spx, r"committee", r"oversee|oversight|monitor|responsib", r"\bcompliance\b(?! with)")
        text = " ".join(ev).lower()
        if re.search(r"\bcompliance committee", text):
            v = "COMPLIANCE"
        elif re.search(r"risk (oversight |management |policy )?committee", text) and "audit and risk" not in text:
            v = "RISK"
        elif "audit" in text:
            v = "AUDIT"
        elif ev:
            v = "OTHER"
        else:
            v = "NA"
        rows.append(("COMP_OVERSIGHT", v, ev))
    else:
        rows.append(("COMP_OVERSIGHT", "NA", []))

    # Advanced risk methods (amendment 02a). Each needs a risk-modelling context, not a
    # mention of AI as a business or cyber risk.
    RISKCTX = r"risk|credit|loss|capital|model|fraud|stress|portfolio|default"
    adv = {
        "ADV_MONTE_CARLO": [r"monte carlo|stochastic simulation|stochastic model"],
        "ADV_ML_AI": [r"machine[- ]learning|artificial intelligence|\bAI[- ](based|driven|enabled)|neural network|gradient boost|random forest",
                      r"model|credit|fraud|risk (assessment|management|identification|monitoring)"],
        "ADV_ECON_CAPITAL": [r"economic capital"],
        "ADV_EXPECTED_SHORTFALL": [r"expected shortfall|conditional value[- ]at[- ]risk|\bCVaR\b"],
        "ADV_NLP": [r"natural language processing|\bNLP\b|text analytics"],
    }
    for var, pats in adv.items():
        if have10 or havepx:
            ev = find(s10 + spx, *pats, RISKCTX)
            rows.append((var, 1 if ev else 0, ev))
        else:
            rows.append((var, "NA", []))
    return rows


def main():
    idx = list(csv.DictReader(open(SECTIONS / "_index.csv", encoding="utf-8")))
    bank_years = {}
    for r in idx:
        if not r["flags"].startswith("ERROR"):
            bank_years.setdefault((r["cik"], r["year"]), r)
    CODED.mkdir(parents=True, exist_ok=True)
    n = 0
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["rssd_id", "bank_name", "cik", "year", "variable", "suggested",
                    "evidence_1", "evidence_2", "evidence_3", "verified_value", "note"])
        for (cik, year), r in sorted(bank_years.items(), key=lambda kv: (kv[1]["bank_name"], kv[0][1])):
            for var, v, ev in code(cik, year):
                ev = (ev + ["", "", ""])[:3]
                w.writerow([r["rssd_id"], r["bank_name"], cik, year, var, v, *ev, "", ""])
                n += 1
    print(f"Wrote {OUT}: {n} rows ({len(bank_years)} bank-years x {n // max(len(bank_years), 1)} variables).")


if __name__ == "__main__":
    main()
