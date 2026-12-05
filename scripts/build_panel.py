"""
build_panel.py - merge all coded data into one bank-year panel and (optionally) freeze it.

    python scripts/build_panel.py            # draft: data/coded/panel_draft.csv
    python scripts/build_panel.py --freeze   # frozen: data/coded/panel_frozen_YYYYMMDD.csv

Inputs
  data/interim/population.csv            banks in the study (include = 1, listed_2016 = 1)
  data/coded/auto_coding.csv             rule-coded variables
  data/coded/hand_coding_verified.xlsx   verified judgement variables (column verified_value)
                                         - draft mode falls back to suggested values and says so
  data/raw/enforcement/actions.csv       enforcement actions (risk_related = 1/0)
  data/raw/ffiec/BHCF<YYYY>1231.ZIP      total assets for the year before each observation year
  data/interim/charter.csv               rssd_id, year, charter (OCC / FED / FDIC); optional

Derived variables (codebook v0.2)
  F1_OWN_SCENARIOS = 1 if OWN_STRESS >= 2
  FLAI             = F1 + F2 + F3 + F4 + F5 + F6 + F7         (0-7)
  COMP_UNDER_RISK  = 1 if COMP_OVERSIGHT == RISK, 0 if AUDIT/COMPLIANCE/OTHER, NA otherwise
  ADV_METHODS      = sum of the five ADV_* items              (0-5)
  FLAI_BEYOND      = FLAI items = 1 that were VOLUNTARY for that bank-year (0-6)
  ENF_RISK_ANY     = any risk-related action in the five-year window starting with the
                     observation year (2016 -> 2016-2020, 2021 -> 2021-2025; none for 2026)
  DISCLOSED_GOV    = number of governance items disclosed (not NA)
"""

import io
import sys
import zipfile
from datetime import date

import numpy as np
import pandas as pd

from config import CODED, INTERIM, POPULATION_CSV, RAW_ENFORCEMENT, RAW_FFIEC

FREEZE = "--freeze" in sys.argv
HAND_VARS = ["OWN_STRESS", "F4_SCEN_STRATEGY", "F5_APPETITE_FWD", "F7_EX_ANTE", "RC_EXPERT",
             "COMP_OVERSIGHT", "ADV_MONTE_CARLO", "ADV_ML_AI", "ADV_ECON_CAPITAL",
             "ADV_EXPECTED_SHORTFALL", "ADV_NLP"]
ADV = ["ADV_MONTE_CARLO", "ADV_ML_AI", "ADV_ECON_CAPITAL", "ADV_EXPECTED_SHORTFALL", "ADV_NLP"]
FLAI_ITEMS = ["F1_OWN_SCENARIOS", "F2_EMERGING", "F3_EARLY_WARNING", "F4_SCEN_STRATEGY",
              "F5_APPETITE_FWD", "F6_REVERSE_STRESS", "F7_EX_ANTE"]


def num(s):
    return pd.to_numeric(s.replace({"NA": np.nan, "": np.nan}), errors="coerce")


def load_hand():
    verified = CODED / "hand_coding_verified.xlsx"
    verified = verified if verified.exists() else CODED / "hand_coding_prefill.xlsx"  # coder works in the prefill workbook; untouched suggestions stay in hand_coding_prefill.csv
    if verified.exists():
        h = pd.read_excel(verified, sheet_name="Verify", dtype=str, keep_default_na=False).fillna("")
        missing = (h["verified_value"].str.strip() == "").sum()
        if missing and FREEZE:
            sys.exit(f"Cannot freeze: {missing} rows in hand_coding_verified.xlsx have no verified_value.")
        h["value"] = h["verified_value"].where(h["verified_value"].str.strip() != "", h["suggested"])
        source = f"verified ({missing} rows still on suggestions)" if missing else "verified"
    else:
        if FREEZE:
            sys.exit("Cannot freeze: data/coded/hand_coding_verified.xlsx not found.")
        h = pd.read_csv(CODED / "hand_coding_prefill.csv", dtype=str, keep_default_na=False).fillna("")
        h["value"] = h["suggested"]
        source = "UNVERIFIED SUGGESTIONS - draft only, not for tests"
    wide = h.pivot_table(index=["cik", "year"], columns="variable", values="value", aggfunc="first").reset_index()
    return wide, source


def load_assets(years):
    """Total assets ($bn) from FR Y-9C for 31 Dec of the year before each observation year."""
    out = []
    for y in years:
        z = RAW_FFIEC / f"BHCF{y - 1}1231.ZIP"
        if not z.exists():
            print(f"  note: {z.name} missing - ASSETS for {y} left blank")
            continue
        with zipfile.ZipFile(z) as zf:
            name = [n for n in zf.namelist() if n.lower().endswith(".txt")][0]
            df = pd.read_csv(io.BytesIO(zf.read(name)), sep="^", dtype=str, encoding="latin-1",
                             usecols=lambda c: c in ("RSSD9001", "BHCK2170"), low_memory=False)
        df["ASSETS_BN"] = pd.to_numeric(df["BHCK2170"], errors="coerce") / 1e6
        df = df.dropna(subset=["ASSETS_BN"]).rename(columns={"RSSD9001": "rssd_id"})
        df["year"] = str(y)
        out.append(df[["rssd_id", "year", "ASSETS_BN"]])
    return pd.concat(out) if out else pd.DataFrame(columns=["rssd_id", "year", "ASSETS_BN"])


def status(item, year, assets, charter):
    """Regulatory baseline (docs/regulatory_baseline.md). True = voluntary for this bank-year."""
    if pd.isna(assets):
        return np.nan
    y = int(year)
    if item == "F1_OWN_SCENARIOS":
        return assets < 50 if y == 2016 else assets < 100
    if item == "F4_SCEN_STRATEGY":
        # 2016: expected below $50bn (DFAST guidance), required at $50bn+ -> never voluntary
        return False if y == 2016 else assets < 100
    if item == "F2_EMERGING":
        return assets < 50
    if item == "F3_EARLY_WARNING":
        return False
    if item == "F5_APPETITE_FWD":
        if charter in ("", None) or pd.isna(charter):
            return np.nan
        return not (charter == "OCC" and assets >= 50)
    if item == "F6_REVERSE_STRESS":
        return True
    if item == "F7_EX_ANTE":
        if charter in ("", None) or pd.isna(charter):
            return np.nan
        return charter != "OCC"
    raise ValueError(item)


def main():
    pop = pd.read_csv(POPULATION_CSV, dtype=str).fillna("")
    pop = pop[(pop.include == "1") & (pop.listed_2016 == "1")][["rssd_id", "cik", "bank_name"]]
    auto = pd.read_csv(CODED / "auto_coding.csv", dtype=str).fillna("")
    auto = auto[[c for c in auto.columns if not c.startswith("evidence_")]]
    hand, source = load_hand()
    panel = auto.merge(hand, on=["cik", "year"], how="left").drop(columns=["bank_name"], errors="ignore")
    panel = panel.merge(pop, on=["rssd_id", "cik"], how="inner")

    # numeric conversions
    for c in ["FWD_DENSITY", "RC_MEETINGS", "RISK_COMMITTEE", "CRO_TO_BOARD", "CRO_EXEC", "CRO_TITLE_COMP",
              "F2_EMERGING", "F3_EARLY_WARNING", "F6_REVERSE_STRESS", "OWN_STRESS", "F4_SCEN_STRATEGY",
              "F5_APPETITE_FWD", "F7_EX_ANTE", "RC_EXPERT", *ADV]:
        if c in panel:
            panel[c] = num(panel[c].astype(str))

    # derived
    panel["F1_OWN_SCENARIOS"] = np.where(panel["OWN_STRESS"].isna(), np.nan, (panel["OWN_STRESS"] >= 2).astype(float))
    items = panel[FLAI_ITEMS]
    panel["FLAI"] = items.sum(axis=1, min_count=5).where(items.isna().sum(axis=1) <= 2)
    panel["ADV_METHODS"] = panel[ADV].sum(axis=1, min_count=3)
    co = panel["COMP_OVERSIGHT"].fillna("NA").str.upper().str.strip()
    panel["COMP_UNDER_RISK"] = np.select([co == "RISK", co.isin(["AUDIT", "COMPLIANCE", "OTHER"])], [1.0, 0.0], np.nan)
    gov = ["RISK_COMMITTEE", "CRO_TO_BOARD", "CRO_EXEC", "CRO_TITLE_COMP"]
    panel["DISCLOSED_GOV"] = panel[gov].notna().sum(axis=1) + (co != "NA").astype(int)

    # assets and size band
    assets = load_assets(sorted({int(y) for y in panel["year"]}))
    panel = panel.merge(assets, on=["rssd_id", "year"], how="left")
    ov_path = INTERIM / "assets_override.csv"  # 10-K figures where no FR Y-9C exists
    if ov_path.exists():
        ov = pd.read_csv(ov_path, dtype={"rssd_id": str, "year": str}).set_index(["rssd_id", "year"])["ASSETS_BN"]
        key = list(zip(panel["rssd_id"], panel["year"]))
        panel["ASSETS_BN"] = panel["ASSETS_BN"].fillna(pd.Series([ov.get(k) for k in key], index=panel.index, dtype=float))
    panel["LOG_ASSETS"] = np.log(panel["ASSETS_BN"])
    panel["SIZE_BAND"] = pd.cut(panel["ASSETS_BN"], [0, 50, 100, np.inf], right=False,
                                labels=["<50bn", "50-100bn", ">=100bn"]).astype(str)

    # charter (optional until collected)
    ch_path = INTERIM / "charter.csv"
    if ch_path.exists():
        ch = pd.read_csv(ch_path, dtype=str)
        panel = panel.merge(ch[["rssd_id", "year", "charter"]], on=["rssd_id", "year"], how="left")
    else:
        panel["charter"] = np.nan
        print("  note: data/interim/charter.csv missing - F5 and F7 baseline left blank")

    # beyond regulation
    beyond, unknown = [], []
    for it in [i for i in FLAI_ITEMS if i != "F3_EARLY_WARNING"]:
        vol = panel.apply(lambda r: status(it, r["year"], r["ASSETS_BN"], r["charter"]), axis=1)
        panel[f"VOL_{it}"] = vol
        beyond.append((panel[it] == 1) & (vol == True))  # noqa: E712
        unknown.append((panel[it] == 1) & vol.isna())    # practice present but baseline unknown
    any_unknown = pd.concat(unknown, axis=1).any(axis=1)
    panel["FLAI_BEYOND"] = pd.concat(beyond, axis=1).sum(axis=1).where(panel["FLAI"].notna() & ~any_unknown)

    # enforcement outcome windows
    enf_path = RAW_ENFORCEMENT / "actions.csv"
    enf = pd.read_csv(enf_path, dtype=str).fillna("") if enf_path.exists() else pd.DataFrame()
    if len(enf):
        enf["yr"] = pd.to_datetime(enf["action_date"], errors="coerce").dt.year
        risk = enf[enf["risk_related"].str.strip() == "1"]
        def window_count(r):
            y = int(r["year"])
            if y == 2026:
                return np.nan
            m = (risk["rssd_id"] == r["rssd_id"]) & risk["yr"].between(y, y + 4)
            return float(m.sum())
        panel["ENF_RISK"] = panel.apply(window_count, axis=1)
        panel["ENF_RISK_ANY"] = (panel["ENF_RISK"] > 0).astype(float).where(panel["ENF_RISK"].notna())
    else:
        panel["ENF_RISK"] = panel["ENF_RISK_ANY"] = np.nan
        print("  note: no enforcement actions recorded yet - ENF_RISK left blank")

    panel = panel.sort_values(["bank_name", "year"])
    panel.attrs["source"] = source
    if FREEZE:
        out = CODED / f"panel_frozen_{date.today():%Y%m%d}.csv"
        if out.exists():
            sys.exit(f"{out.name} already exists - frozen files are never overwritten.")
    else:
        out = CODED / "panel_draft.csv"
    panel.to_csv(out, index=False)
    print(f"Wrote {out.name}: {len(panel)} bank-years, {panel['rssd_id'].nunique()} banks. Judgement variables: {source}.")
    print("Coverage:", {c: int(panel[c].notna().sum()) for c in
                        ["FWD_DENSITY", "COMP_UNDER_RISK", "FLAI", "FLAI_BEYOND", "ADV_METHODS", "ASSETS_BN", "ENF_RISK"]})


if __name__ == "__main__":
    main()
