"""
charter.py - primary federal regulator of each study bank's subsidiary bank(s), per bank-year.

    python scripts/charter.py

Reference date = 31 Dec of the year before the observation year (same as asset size).
For each holding company, walks controlled subsidiaries (up to 3 levels) in NIC Relationships,
keeps those that are banks on the reference date (NIC Attributes history), and reads PRIM_FED_REG.
  charter = OCC / FED / FDIC when all subsidiary banks share one regulator
          = MIXED when they differ (resolved by hand; see note column)
NIC Attributes Active keeps only the current record per entity; where no record covers the reference\ndate, the earliest later record is used and flagged in note (charter conversions are rare).\nIf the holding company is itself a bank on that date (e.g. Zions after 2018), its own regulator is used.
Inputs: data/raw/ffiec/CSV_ATTRIBUTES_ACTIVE.zip, CSV_ATTRIBUTES_CLOSED.zip, CSV_RELATIONSHIPS.zip
Output: data/interim/charter.csv (rssd_id, year, charter, n_banks, banks, note)
"""
import zipfile

import pandas as pd

from config import INTERIM, POPULATION_CSV, RAW_FFIEC, YEARS

BANK_TYPES = {"NAT", "SMB", "NMB", "SAL", "SSB", "FSB", "NMS", "ISB", "CPB"}
REG = {"OCC": "OCC", "FRS": "FED", "FED": "FED", "FDIC": "FDIC"}


def read(name, cols):
    with zipfile.ZipFile(RAW_FFIEC / name) as z:
        df = pd.read_csv(z.open(z.namelist()[0]), dtype=str, encoding="latin-1", low_memory=False)
    df.columns = [c.lstrip("#") for c in df.columns]
    return df[cols]


def main():
    acols = ["ID_RSSD", "DT_START", "DT_END", "ENTITY_TYPE", "PRIM_FED_REG", "NM_LGL"]
    attr = pd.concat([read("CSV_ATTRIBUTES_ACTIVE.zip", acols), read("CSV_ATTRIBUTES_CLOSED.zip", acols)])
    attr["NM_LGL"] = attr["NM_LGL"].str.strip()
    attr["ENTITY_TYPE"] = attr["ENTITY_TYPE"].str.strip()
    attr["PRIM_FED_REG"] = attr["PRIM_FED_REG"].str.strip()
    for c in ["DT_START", "DT_END"]:
        attr[c] = pd.to_numeric(attr[c], errors="coerce")
    rel = read("CSV_RELATIONSHIPS.zip", ["ID_RSSD_PARENT", "ID_RSSD_OFFSPRING", "CTRL_IND", "DT_START", "DT_END"])
    rel = rel[rel.CTRL_IND.str.strip() == "1"]
    for c in ["DT_START", "DT_END"]:
        rel[c] = pd.to_numeric(rel[c], errors="coerce")

    pop = pd.read_csv(POPULATION_CSV, dtype=str).fillna("")
    pop = pop[(pop.include == "1") & (pop.listed_2016 == "1")]

    attr_by = {k: g.sort_values("DT_START") for k, g in attr.groupby("ID_RSSD")}
    later = set()  # (rssd, ref) where the nearest later record was used

    def attr_on(rssd, ref):
        g = attr_by.get(rssd)
        if g is None:
            return None
        a = g[(g.DT_START <= ref) & (g.DT_END >= ref)]
        if len(a):
            return a.iloc[0]
        # NIC active file keeps only the current record; if the entity existed on ref (relationship
        # says so) but its record starts later, use the earliest later record and flag it
        a = g[g.DT_START > ref]
        if len(a):
            later.add((rssd, ref))
            return a.iloc[0]
        return None

    rows = []
    for _, b in pop.iterrows():
        for y in YEARS:
            ref = (y - 1) * 10000 + 1231
            own = attr_on(b.rssd_id, ref)
            banks = []
            if own is not None and own.ENTITY_TYPE in BANK_TYPES:
                banks = [own]
            else:
                frontier, seen = [b.rssd_id], set()
                for _ in range(3):
                    kids = rel[rel.ID_RSSD_PARENT.isin(frontier) & (rel.DT_START <= ref) & (rel.DT_END >= ref)]
                    frontier = [k for k in kids.ID_RSSD_OFFSPRING if k not in seen]
                    seen.update(frontier)
                    for k in frontier:
                        a = attr_on(k, ref)
                        if a is not None and a.ENTITY_TYPE in BANK_TYPES:
                            banks.append(a)
            regs = {REG.get(a.PRIM_FED_REG, a.PRIM_FED_REG) for a in banks}
            charter = regs.pop() if len(regs) == 1 else ("MIXED" if regs else "")
            flag = any((a.ID_RSSD, ref) in later for a in banks)
            rows.append(dict(rssd_id=b.rssd_id, year=y, bank_name=b.bank_name, charter=charter, n_banks=len(banks),
                             banks="; ".join(f"{a.NM_LGL} [{a.ENTITY_TYPE}/{a.PRIM_FED_REG}]" for a in banks),
                             note=("resolve by hand; " if charter in ("MIXED", "") else "") + ("record dated after reference date" if flag else "")))
    out = pd.DataFrame(rows)
    ov_path = INTERIM / "charter_override.csv"  # hand-resolved from 10-Ks where NIC is missing or MIXED
    if ov_path.exists():
        ov = pd.read_csv(ov_path, dtype=str)
        out["year"] = out["year"].astype(str)
        out = out.merge(ov[["rssd_id", "year", "charter", "source"]].rename(columns={"charter": "ov", "source": "ov_src"}),
                        on=["rssd_id", "year"], how="left")
        hit = out["ov"].notna()
        out.loc[hit, "charter"] = out.loc[hit, "ov"]
        out.loc[hit, "note"] = "override: " + out.loc[hit, "ov_src"]
        out = out.drop(columns=["ov", "ov_src"])
    out.to_csv(INTERIM / "charter.csv", index=False)
    print(f"Wrote {INTERIM / 'charter.csv'}: {len(out)} rows")
    print(out.groupby("year").charter.value_counts().unstack(fill_value=0))
    print(out[out.charter.isin(["MIXED", ""])][["bank_name", "year", "n_banks", "banks"]].to_string())


if __name__ == "__main__":
    main()
