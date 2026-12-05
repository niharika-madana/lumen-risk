"""
reliability.py - coding reliability (registered design: Cohen's kappa >= 0.70; automation agreement >= 90%).

    python scripts/reliability.py

Two checks on the 27 sampled bank-years (data/coded/reliability_sample_keys.csv):
  1. human vs human   Maxwell (second_coder_sheet.xlsx / second_coder.xlsx, column your_value)
                      vs Niharika: verified values (hand_coding_verified.xlsx) for judgement variables,
                      blind automation-check values (automation_check_sheet.xlsx) for rule-coded variables.
                      Cohen's kappa per variable; OWN_STRESS (0-3, ordinal) also linear-weighted kappa.
  2. automation       Niharika's blind values vs the rules (auto_coding.csv): raw agreement per variable.
Values: blank with a note saying the item is not mentioned = NA (codebook: not disclosed = NA).
Other blanks are left out and counted in n_blank.
Writes outputs/tables/reliability.csv and reliability_disagreements.csv.
"""
import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score

from config import CODED, DOCS, KAPPA_TARGET, OUTPUTS

KEYS = ["bank_name", "year", "variable"]


def norm(s):
    s = s.fillna("").astype(str).str.strip().str.upper().str.replace(r"\.0$", "", regex=True)
    return s.replace({"N/A": "NA", "NONE": "NA"})


def sheet(path, col, sheet_name):
    d = pd.read_excel(path, sheet_name=sheet_name, dtype=str, keep_default_na=False)
    d["year"] = d["year"].astype(str)
    v = norm(d[col])
    nomention = d.get("note", pd.Series("", index=d.index)).fillna("").str.contains(
        r"no mention|not mention|not disclosed|not found", case=False)
    d["value"] = v.where(v != "", np.where(nomention, "NA", ""))
    return d[KEYS + ["value"]]


def main():
    sec = CODED / "second_coder.xlsx"
    sec = sec if sec.exists() else CODED / "second_coder_sheet.xlsx"
    max_ = sheet(sec, "your_value", "Code")
    rows, dis = [], []

    auto_chk = CODED / "automation_check_NM.xlsx"  # merged sheet with search hits
    auto_chk = auto_chk if auto_chk.exists() else CODED / "automation_check_sheet.xlsx"
    nm_rule = sheet(auto_chk, "your_value", "Code")
    # Blind values: once a variable is finished, its values are frozen to
    # docs/blind_values/automation_check_NM_blind_<VAR>.csv (tracked in git) before any comparison. Later edits (reconciliation) do not
    # change the reported agreement.
    for snap in (DOCS / "blind_values").glob("automation_check_NM_blind_*.csv"):
        b = pd.read_csv(snap, dtype=str, keep_default_na=False).fillna("")
        b["year"] = b["year"].astype(str)
        b["value"] = norm(b["your_value"])
        nm_rule = pd.concat([nm_rule[nm_rule.variable != b.variable.iloc[0]], b[KEYS + ["value"]]])
    nm_rule = nm_rule[nm_rule.value != ""]
    ver = CODED / "hand_coding_verified.xlsx"
    ver = ver if ver.exists() else CODED / "hand_coding_prefill.xlsx"
    if ver.exists():
        v = pd.read_excel(ver, sheet_name="Verify", dtype=str, keep_default_na=False)
        v["year"] = v["year"].astype(str)
        v["value"] = norm(v["verified_value"])
        nm_judge = v[v.value != ""][KEYS + ["value"]]
    else:
        nm_judge = pd.DataFrame(columns=KEYS + ["value"])
        print("note: hand_coding_verified.xlsx not found - judgement variables skipped")
    nm = pd.concat([nm_rule, nm_judge]).drop_duplicates(KEYS)

    m = max_.merge(nm, on=KEYS, how="left", suffixes=("_max", "_nm"))
    for var, g in m.groupby("variable"):
        blank = (g.value_max == "") | g.value_nm.isna() | (g.value_nm == "")
        x, y = g.loc[~blank, "value_nm"], g.loc[~blank, "value_max"]
        k = cohen_kappa_score(x, y) if len(x) and len(set(x) | set(y)) > 1 else np.nan
        wk = np.nan
        if var == "OWN_STRESS" and len(x) and x.str.isdigit().all() and y.str.isdigit().all():
            wk = cohen_kappa_score(x.astype(int), y.astype(int), weights="linear")
        rows.append(dict(check="human vs human", variable=var, n=int((~blank).sum()), n_blank=int(blank.sum()),
                         agreement=round((x == y).mean(), 3) if len(x) else np.nan, kappa=round(k, 3),
                         weighted_kappa=round(wk, 3), target=f"kappa >= {KAPPA_TARGET}",
                         meets_target=bool(k >= KAPPA_TARGET) if k == k else "n/a"))
        for _, r in g[~blank & (g.value_nm != g.value_max)].iterrows():
            dis.append(dict(check="human vs human", variable=var, bank_name=r.bank_name, year=r.year,
                            niharika=r.value_nm, maxwell=r.value_max))

    auto = pd.read_csv(CODED / "auto_coding.csv", dtype=str)
    auto["year"] = auto["year"].astype(str)
    for var, g in nm_rule.groupby("variable"):
        a = auto[["bank_name", "year", var]].rename(columns={var: "rule"})
        a["rule"] = norm(a["rule"]).replace({"": "NA"})
        mm = g.merge(a, on=["bank_name", "year"], how="left")
        agree = (mm.value == mm.rule).mean()
        rows.append(dict(check="automation", variable=var, n=len(mm), n_blank=0, agreement=round(agree, 3),
                         kappa=np.nan, weighted_kappa=np.nan, target="agreement >= 0.90", meets_target=bool(agree >= 0.90)))
        for _, r in mm[mm.value != mm.rule].iterrows():
            dis.append(dict(check="automation", variable=var, bank_name=r.bank_name, year=r.year,
                            niharika=r.value, maxwell="", rule=r.rule))

    out = OUTPUTS / "tables"
    out.mkdir(parents=True, exist_ok=True)
    res = pd.DataFrame(rows)
    res.to_csv(out / "reliability.csv", index=False)
    pd.DataFrame(dis).to_csv(out / "reliability_disagreements.csv", index=False)
    print(res.to_string(index=False))
    print(f"\n{len(dis)} disagreements -> outputs/tables/reliability_disagreements.csv")


if __name__ == "__main__":
    main()
