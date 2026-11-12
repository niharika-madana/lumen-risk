"""
population.py - build the study population from the FFIEC Large Holding Companies list.

Step A  python scripts/population.py filter  ffiec_2016Q4.csv   -> data/interim/banks.csv
        Keeps holding companies with $10-100bn total assets at 31 Dec 2016 and
        flags likely exclusions (foreign-owned US holding companies, non-bank-led
        firms) for you to review. Nothing is dropped automatically except on size.

        Then: review the flags, fill the `include` column (1 or 0) and
        `exclusion_reason`, and run:  python scripts/edgar_pull.py match banks.csv
        Confirm each CIK by hand and add it to banks.csv in a `cik` column.

Step B  python scripts/population.py check  banks.csv           -> data/interim/population.csv
        For every included bank with a CIK, checks whether it filed a 10-K in
        2016 or 2017 (i.e. it was an SEC registrant at end-2016). Banks that pass
        are the population. Prints the final count.

Input file: the "Download Results" file from
https://www.ffiec.gov/npw/Institution/TopHoldings with the 2016 Q4 list selected.
CSV or Excel both work. Total assets there are in THOUSANDS of dollars.
"""

import re
import sys
from pathlib import Path

import pandas as pd

from config import SIZE_LOW as LOW, SIZE_HIGH as HIGH, BANKS_CSV, POPULATION_CSV

# Name fragments that often mark a foreign-owned US holding company.
# These are flags for review only: confirm each one in the NIC record.
FOREIGN_HINTS = ["USA", "U.S.A", "AMERICAS", "NORTH AMERICA", "US HOLDINGS",
                 "U.S. HOLDINGS", "U S HOLDINGS", "AMERICA HOLDINGS"]

# Name fragments that often mark a firm whose main business is not banking.
NONBANK_HINTS = ["SECURITIES", "BROKER", "INVESTMENT", "EXPRESS", "CARD",
                 "SCHWAB", "RAYMOND JAMES", "STIFEL", "INSURANCE"]


def read_ffiec(path):
    """Read an FFIEC download and return name, rssd_id, location, total_assets.

    Accepts either:
      - the Large Holding Companies CSV (Rank, Name, RSSD ID, Location, Total Assets*), or
      - an FR Y-9C bulk file from NIC "Financial Data Download" (caret-delimited,
        mnemonic headers: RSSD9001 = ID, RSSD9017 = name, BHCK2170 = total assets).
    """
    p = Path(path)
    if p.suffix.lower() in (".xls", ".xlsx"):
        df = pd.read_excel(p)
    else:
        first = p.read_text(encoding="latin-1", errors="replace").split("\n", 1)[0]
        sep = "^" if "^" in first else ("\t" if "\t" in first else ",")
        df = pd.read_csv(p, sep=sep, dtype=str, encoding="latin-1", low_memory=False)

    cols_upper = {c.strip().upper(): c for c in df.columns}
    if "BHCK2170" in cols_upper:            # FR Y-9C bulk format
        city = df[cols_upper["RSSD9130"]].str.strip() if "RSSD9130" in cols_upper else ""
        state = df[cols_upper["RSSD9200"]].str.strip() if "RSSD9200" in cols_upper else ""
        df = pd.DataFrame({
            "name": df[cols_upper.get("RSSD9017", cols_upper.get("RSSD9010"))],
            "rssd_id": df[cols_upper["RSSD9001"]],
            "location": city + ", " + state if "RSSD9130" in cols_upper else "",
            "total_assets": df[cols_upper["BHCK2170"]],
        })
    else:
        # Normalise headers: "Total Assets*" -> "total_assets", "RSSD ID" -> "rssd_id"
        df.columns = [re.sub(r"[^a-z0-9]+", "_", c.lower()).strip("_") for c in df.columns]
    needed = {"name", "rssd_id", "total_assets"}
    missing = needed - set(df.columns)
    if missing:
        sys.exit(f"Missing columns {missing}. Columns found: {list(df.columns)}")
    df["total_assets"] = pd.to_numeric(
        df["total_assets"].astype(str).str.replace(r"[,$\s]", "", regex=True),
        errors="coerce")
    # Bulk files can carry a second header row of descriptions; drop non-numeric rows.
    df = df.dropna(subset=["total_assets"])
    df = df.drop_duplicates(subset=["rssd_id"])
    return df


def flag(name, hints):
    upper = str(name).upper()
    hits = [h for h in hints if h in upper]
    return "; ".join(hits)


def filter_step(path):
    df = read_ffiec(path)
    total = len(df)
    df = df[(df["total_assets"] >= LOW) & (df["total_assets"] < HIGH)].copy()
    df = df.sort_values("total_assets", ascending=False)

    out = pd.DataFrame({
        "bank_name": df["name"].str.strip(),
        "rssd_id": df["rssd_id"],
        "location": df.get("location", ""),
        "assets_2016_usd_bn": (df["total_assets"] / 1_000_000).round(2),
        "flag_foreign": df["name"].apply(lambda n: flag(n, FOREIGN_HINTS)),
        "flag_nonbank": df["name"].apply(lambda n: flag(n, NONBANK_HINTS)),
        "include": "",            # you fill: 1 or 0
        "exclusion_reason": "",   # you fill when include = 0
        "cik": "",                # you fill after edgar_pull.py match
    })
    out.to_csv(BANKS_CSV, index=False)

    flagged = (out["flag_foreign"] != "") | (out["flag_nonbank"] != "")
    print(f"Holding companies in the file: {total}")
    print(f"In the $10-100bn band: {len(out)}")
    print(f"Flagged for review: {flagged.sum()}")
    print("Wrote banks.csv. Review flags, fill include / exclusion_reason, then match CIKs.")


def check_step(path):
    from edgar_pull import all_filings   # reuses the SEC-compliant downloader

    df = pd.read_csv(path, dtype={"cik": str, "include": str})
    df["listed_2016"] = ""
    df["first_10k_2016_17"] = ""
    for i, row in df.iterrows():
        if str(row["include"]).strip() != "1":
            continue
        cik = str(row["cik"]).strip()
        if not cik or cik == "nan":
            df.at[i, "listed_2016"] = "NO_CIK"
            continue
        tenks = sorted(f["filing_date"] for f in all_filings(int(float(cik)))
                       if f["form"] == "10-K" and f["filing_date"][:4] in ("2016", "2017"))
        df.at[i, "listed_2016"] = 1 if tenks else 0
        df.at[i, "first_10k_2016_17"] = tenks[0] if tenks else ""
        print(f"{row['bank_name']}: {'listed' if tenks else 'no 10-K in 2016-17'}")

    df.to_csv(POPULATION_CSV, index=False)
    pop = df[df["listed_2016"] == 1]
    print(f"\nIncluded after review: {(df['include'].astype(str) == '1').sum()}")
    print(f"Missing CIK:           {(df['listed_2016'] == 'NO_CIK').sum()}")
    print(f"POPULATION (listed):   {len(pop)}")
    print("Wrote population.csv.")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("filter", "check"):
        sys.exit(__doc__)
    {"filter": filter_step, "check": check_step}[sys.argv[1]](sys.argv[2])
