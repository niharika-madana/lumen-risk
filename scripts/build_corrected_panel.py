"""
build_corrected_panel.py - the corrected, model-assisted dataset (decision log 2026-12-04).

    python scripts/build_corrected_panel.py

Start: the frozen panel (rule-based + verified coding). Corrections, in order:
 1. The 27 reliability bank-years: every model-study disagreement takes the value the author confirmed
    (outputs/tables/llm_vs_study_disagreements.xlsx, column final_call).
 2. The other bank-years: the LLM judge's value (quote verified) replaces the study value ONLY for items where the
    reviewed sample showed the model right more often than the study coding:
       COMP_OVERSIGHT 9:1, CRO_TO_BOARD 11:3, F7 5:0, F5 5:1, OWN_STRESS 8:6, F3 7:5, RC_EXPERT 2:1.
    Items where the study coding won (F4 3:6, F2 2:3) and RISK_COMMITTEE keep the study value.
    Missing or unverified model values keep the study value.
Derived variables (F1, FLAI, COMP_UNDER_RISK, FLAI_BEYOND) are recomputed with the same rules as build_panel.py.
Writes data/coded/panel_corrected_<date>.csv and outputs/corrected/changes.csv (every changed cell + its source).
"""
import glob
import re
from datetime import date

import numpy as np
import pandas as pd

from build_panel import FLAI_ITEMS, status
from config import CODED, OUTPUTS, ROOT

MODEL_WINS = ["COMP_OVERSIGHT", "CRO_TO_BOARD", "F7_EX_ANTE", "F5_APPETITE_FWD", "OWN_STRESS",
              "F3_EARLY_WARNING", "RC_EXPERT"]
MODEL_DIR = ROOT / "data" / "llm_judge" / "nvidia_nemotron-3.5-super-vl_free"


def norm(v):
    v = str(v).strip().upper()
    v = re.sub(r"\.0$", "", v)
    return "NA" if v in ("", "NAN", "NONE") else v


def main():
    frozen = sorted(glob.glob(str(CODED / "panel_frozen_*.csv")))[-1]
    p = pd.read_csv(frozen, dtype={"year": str, "rssd_id": str, "cik": str})
    j = pd.read_csv(MODEL_DIR / "scores.csv", dtype=str, keep_default_na=False)
    j = j[j.llm_value != "BADQUOTE"]
    adj = pd.read_excel(ROOT / "outputs" / "tables" / "llm_vs_study_disagreements.xlsx", dtype=str, keep_default_na=False)
    keys = pd.read_csv(CODED / "reliability_sample_keys.csv", dtype=str)
    sample = set(zip(keys.cik, keys.year))
    model = {(r.cik, r.year, r.variable): norm(r.llm_value) for r in j.itertuples()}
    fv = adj["final_value"] if "final_value" in adj.columns else pd.Series("", index=adj.index)
    final = {(r.bank_name, r.year, r.variable): (norm(v) if str(v).strip() else
             (norm(r.llm_value) if r.final_call == "model" else norm(r.study_value)))
             for r, v in zip(adj.itertuples(), fv)}  # final_value = an explicit author ruling (e.g. CRO "reports quarterly" = 0)

    changes = []
    for i, r in p.iterrows():
        insample = (r.cik, r.year) in sample
        for item in ["RISK_COMMITTEE", "CRO_TO_BOARD", "COMP_OVERSIGHT", "RC_EXPERT", "OWN_STRESS", "F2_EMERGING",
                     "F3_EARLY_WARNING", "F4_SCEN_STRATEGY", "F5_APPETITE_FWD", "F6_REVERSE_STRESS", "F7_EX_ANTE"]:
            old = norm(r[item])
            if insample:
                new, src = final.get((r.bank_name, r.year, item), old), "author-confirmed adjudication"
            elif item in MODEL_WINS and (r.cik, r.year, item) in model:
                new, src = model[(r.cik, r.year, item)], "LLM judge, quote verified"
            else:
                continue
            if new != old:
                changes.append(dict(bank_name=r.bank_name, year=r.year, variable=item, old=old, new=new, source=src))
                p.at[i, item] = new if item == "COMP_OVERSIGHT" else (np.nan if new == "NA" else float(new))

    # derived, same rules as build_panel.py
    p["F1_OWN_SCENARIOS"] = np.where(p["OWN_STRESS"].isna(), np.nan, (p["OWN_STRESS"] >= 2).astype(float))
    items = p[FLAI_ITEMS]
    p["FLAI"] = items.sum(axis=1, min_count=5).where(items.isna().sum(axis=1) <= 2)
    co = p["COMP_OVERSIGHT"].fillna("NA").astype(str).str.upper().str.strip()
    p["COMP_UNDER_RISK"] = np.select([co == "RISK", co.isin(["AUDIT", "COMPLIANCE", "OTHER"])], [1.0, 0.0], np.nan)
    beyond, unknown = [], []
    for it in [x for x in FLAI_ITEMS if x != "F3_EARLY_WARNING"]:
        vol = p.apply(lambda q: status(it, q["year"], q["ASSETS_BN"], q["charter"]), axis=1)
        beyond.append((p[it] == 1) & (vol == True))  # noqa: E712
        unknown.append((p[it] == 1) & vol.isna())
    p["FLAI_BEYOND"] = pd.concat(beyond, axis=1).sum(axis=1).where(p["FLAI"].notna() & ~pd.concat(unknown, axis=1).any(axis=1))

    out = CODED / f"panel_corrected_{date.today():%Y%m%d}.csv"
    p.to_csv(out, index=False)
    (OUTPUTS / "corrected").mkdir(parents=True, exist_ok=True)
    c = pd.DataFrame(changes)
    c.to_csv(OUTPUTS / "corrected" / "changes.csv", index=False)
    print(f"Wrote {out.name} from {frozen.split('/')[-1]}: {len(c)} cells changed")
    if len(c):
        print(c.groupby(["variable", "source"]).size().to_string())
    print("Model scores available for", j.drop_duplicates(["cik", "year"]).shape[0], "bank-years")


if __name__ == "__main__":
    main()
