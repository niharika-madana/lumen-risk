"""
auto_code.py - code the automatable variables from extracted sections.

    python scripts/auto_code.py

Reads data/interim/sections/ (from extract_sections.py) and writes
data/coded/auto_coding.csv: one row per bank-year, a value per variable, and an
evidence_<VAR> column holding the sentence the rule matched. Coders verify a
value by reading its evidence sentence, not the whole filing.

Rules follow codebook v0.1. Every rule is a first pass: values are checked
against hand coding on a sample before any test uses them.
"""

import csv
import re
from pathlib import Path

from config import CODED, SECTIONS

OUT = CODED / "auto_coding.csv"

# FWD_DENSITY dictionary, fixed here before any results are viewed (logged in decision_log.md).
# "forward-looking statement(s)" is legal boilerplate and is removed before counting.
FWD_TERMS = [r"scenario", r"stress[- ]test", r"emerging", r"forward[- ]looking", r"anticipat",
             r"early[- ]warning", r"horizon", r"reverse stress"]
FWD_RE = re.compile(r"\b(" + "|".join(FWD_TERMS) + r")", re.I)
BOILERPLATE_RE = re.compile(r"forward[- ]looking statements?", re.I)

WORDNUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
           "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
           "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20}

CRO = r"chief risk officer|\bCRO\b"
COMPLIANCE = r"chief compliance officer|head of compliance|compliance function|director of compliance|compliance officer"
REPORTS = r"report(s|ing)? (directly |functionally |primarily )?to|direct(ly)? report|dual reporting|reporting line"
OTHER_BOSS = r"general counsel|chief legal officer|chief executive officer|\bCEO\b|chief operating officer|chief administrative officer|chief financial officer"


def read(path):
    p = Path(path)
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""


def sentences(text):
    flat = re.sub(r"\s+", " ", text)
    return [s.strip() for s in re.split(r"(?<=[.;])\s+(?=[A-Z])", flat) if len(s.strip()) > 20]


def first(sents, *patterns):
    """First sentence matching every pattern (case-insensitive)."""
    regs = [re.compile(p, re.I) for p in patterns]
    for s in sents:
        if all(r.search(s) for r in regs):
            return s[:400]
    return ""


def code_bank_year(cik, year):
    k10 = f"{cik}_{year}_10-K"
    px = f"{cik}_{year}_DEF14A"
    risk = read(SECTIONS / f"{k10}_risk.txt")
    execs = read(SECTIONS / f"{k10}_execs.txt")
    proxy = read(SECTIONS / f"{px}_proxy.txt")
    proxy_risk = read(SECTIONS / f"{px}_proxy_risk.txt")
    s_all = sentences(proxy_risk + "\n" + risk + "\n" + proxy)
    out, ev = {}, {}

    # FWD_DENSITY: forward-looking terms per 1,000 words of the whole MD&A (decision log, 22 Nov:
    # 71 of 134 10-Ks had no clear risk-management heading, so the MD&A is the consistent unit).
    # MD&A in an undownloaded exhibit (extract flag MDA_SHORT) -> missing, not the whole 10-K.
    mda = read(SECTIONS / f"{k10}_mda.txt")
    if mda and len(mda.split()) >= 3000:
        clean = BOILERPLATE_RE.sub(" ", mda)
        n_words = len(clean.split())
        out["FWD_DENSITY"] = round(1000 * len(FWD_RE.findall(clean)) / n_words, 3) if n_words else ""
        out["MDA_WORDS"] = n_words
    else:
        out["FWD_DENSITY"], out["MDA_WORDS"] = "", ""

    # RISK_COMMITTEE: standalone board risk committee (combined audit-and-risk = 0)
    if proxy:
        comb = first(sentences(proxy), r"audit (and|&) risk committee")
        alone = first(sentences(proxy), r"(?<!audit and )(?<!audit & )\b(enterprise |board )?risk( oversight| management| policy)? committee\b")
        if alone and not re.search(r"audit (and|&) risk committee", alone, re.I):
            out["RISK_COMMITTEE"], ev["RISK_COMMITTEE"] = 1, alone
        else:
            out["RISK_COMMITTEE"], ev["RISK_COMMITTEE"] = 0, comb
    else:
        out["RISK_COMMITTEE"] = ""

    cro_mentioned = bool(re.search(CRO, proxy + risk + execs, re.I))

    # CRO_TO_BOARD (codebook v0.3, decision log 2026-12-04): sources = proxy, 10-K risk section, MD&A.
    #   1  = stated reporting line / direct access / executive session with the board or its risk committee
    #   0  = CRO reports only to management, or presents/provides reports to the board with no stated line
    #   NA = no statement about the CRO's line (e.g. CRO only in a biography or title)
    s_cro = s_all + sentences(mda)
    BOARD = r"risk (oversight |management )?committee|board"
    LINE = REPORTS + r"|direct access|unrestricted access|independent access|executive session|dotted[- ]line"
    s1 = first(s_cro, CRO, LINE, BOARD)
    s0a = first(s_cro, CRO, r"report(s|ing)? (directly |primarily |solely )?to (the |our )?(chief executive|ceo|president)")
    s0b = first(s_cro, CRO, r"(present|provide|deliver|submit)s?\b[^.]{0,80}\breports?\b|reports? (regularly|quarterly|periodically) to|regular(ly)? reports?", BOARD)
    if s1 and not re.search(r"(present|provide|deliver|submit)s?\b[^.]{0,80}\breports?\b|receives? [^.]{0,40}reports?", s1, re.I):
        out["CRO_TO_BOARD"], ev["CRO_TO_BOARD"] = 1, s1
    elif s0a or s0b or s1:
        out["CRO_TO_BOARD"], ev["CRO_TO_BOARD"] = 0, (s0a or s0b or s1)
    else:
        out["CRO_TO_BOARD"] = "NA"

    # COMP_TO_CRO: compliance reports to the CRO; 0 if it reports to someone else; NA if not disclosed
    s1 = first(s_all, COMPLIANCE, REPORTS, CRO)
    s0 = first(s_all, COMPLIANCE, REPORTS, OTHER_BOSS)
    if s1:
        out["COMP_TO_CRO"], ev["COMP_TO_CRO"] = 1, s1
    elif s0:
        out["COMP_TO_CRO"], ev["COMP_TO_CRO"] = 0, s0
    else:
        out["COMP_TO_CRO"] = "NA"

    # CRO_TITLE_COMP: combined risk-and-compliance title
    s = first(s_all + sentences(execs), r"chief risk (and|&) compliance officer|chief compliance (and|&) risk officer")
    out["CRO_TITLE_COMP"] = 1 if s else (0 if cro_mentioned else "NA")
    if s:
        ev["CRO_TITLE_COMP"] = s

    # CRO_EXEC: CRO listed among executive officers in the 10-K
    s = first(sentences(execs), CRO)
    out["CRO_EXEC"] = 1 if s else (0 if execs else "NA")
    if s:
        ev["CRO_EXEC"] = s

    # RC_MEETINGS: meetings of the risk committee in the year
    m = re.search(r"risk[^.]{0,60}committee[^.]{0,250}?\b(met|held)\s+(\d+|" + "|".join(WORDNUM) + r")\b", proxy, re.I)
    if m:
        v = m.group(2).lower()
        out["RC_MEETINGS"], ev["RC_MEETINGS"] = (int(v) if v.isdigit() else WORDNUM[v]), m.group(0)[:300]
    else:
        out["RC_MEETINGS"] = ""

    # FLAI items that keyword rules can find; F1, F4, F5, F7 are hand-coded
    for var, pats in {"F2_EMERGING": [r"emerging risk|top risks?\b|horizon risk"],
                      "F3_EARLY_WARNING": [r"early[- ]warning|(contingency funding|recovery plan)[^.]{0,120}trigger|trigger[^.]{0,120}(contingency funding|recovery plan)"],
                      "F6_REVERSE_STRESS": [r"reverse stress"]}.items():
        s = first(s_all, *pats)
        out[var] = 1 if s else 0
        if s:
            ev[var] = s

    return out, ev


def main():
    idx = list(csv.DictReader(open(SECTIONS / "_index.csv", encoding="utf-8")))
    bank_years = {}
    for r in idx:
        if not r["flags"].startswith("ERROR"):
            bank_years.setdefault((r["cik"], r["year"]), r)
    vars_ = ["FWD_DENSITY", "MDA_WORDS", "RISK_COMMITTEE", "CRO_TO_BOARD", "COMP_TO_CRO",
             "CRO_TITLE_COMP", "CRO_EXEC", "RC_MEETINGS", "F2_EMERGING", "F3_EARLY_WARNING", "F6_REVERSE_STRESS"]
    ev_cols = [f"evidence_{v}" for v in vars_ if v not in ("FWD_DENSITY", "MDA_WORDS")]
    flags = {}
    for r in idx:
        flags.setdefault((r["cik"], r["year"]), []).append(r["flags"])
    CODED.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["rssd_id", "bank_name", "cik", "year", *vars_, "extract_flags", *ev_cols])
        w.writeheader()
        for (cik, year), r in sorted(bank_years.items(), key=lambda kv: (kv[1]["bank_name"], kv[0][1])):
            vals, ev = code_bank_year(cik, year)
            row = {"rssd_id": r["rssd_id"], "bank_name": r["bank_name"], "cik": cik, "year": year,
                   "extract_flags": ";".join(x for x in flags[(cik, year)] if x)}
            row.update(vals)
            row.update({f"evidence_{k}": v for k, v in ev.items()})
            w.writerow(row)
    print(f"Wrote {OUT} ({len(bank_years)} bank-years).")


if __name__ == "__main__":
    main()
