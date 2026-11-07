"""
edgar_pull.py - pull 10-K and DEF 14A filings for a list of banks from SEC EDGAR.

Two steps:
  1. python scripts/edgar_pull.py match  banks.csv     -> banks_cik_candidates.csv
     Suggests SEC CIK matches for each bank name (includes delisted / merged
     companies, so survivorship is handled). CHECK EVERY MATCH BY HAND, then
     put the confirmed CIK in a `cik` column of banks.csv.

  2. python scripts/edgar_pull.py pull   banks.csv     -> data/raw/edgar/ + data/interim/manifest.csv
     For each bank with a CIK, downloads the first original 10-K and the first
     DEF 14A filed in each observation year, saves the raw file unchanged, and
     records a SHA-256 checksum in manifest.csv.

banks.csv needs at least: bank_name, rssd_id   (and cik, for step 2)

SEC rules: max 10 requests/second and a User-Agent with your name and email.
Set the SEC_USER_AGENT environment variable before running (see config.py).
"""

import csv
import difflib
import hashlib
import sys
import time
from pathlib import Path

import requests

from config import USER_AGENT, YEARS, FORMS, RAW_EDGAR as OUT_DIR, MANIFEST_CSV
PAUSE = 0.15                                       # ~7 requests/second, under the SEC cap

session = requests.Session()
session.headers.update({"User-Agent": USER_AGENT, "Accept-Encoding": "gzip, deflate"})


def get(url):
    """GET with rate limiting and a simple retry."""
    for attempt in range(3):
        time.sleep(PAUSE)
        r = session.get(url, timeout=30)
        if r.status_code == 200:
            return r
        if r.status_code in (429, 503):
            time.sleep(5 * (attempt + 1))
            continue
        r.raise_for_status()
    raise RuntimeError(f"Failed after retries: {url}")


# ---------- step 1: CIK matching ----------

def load_cik_lookup():
    """All EDGAR entity names with CIKs, including companies no longer listed."""
    text = get("https://www.sec.gov/Archives/edgar/cik-lookup-data.txt").text
    names = {}
    for line in text.splitlines():
        # format: NAME:CIK:
        parts = line.rstrip(":").rsplit(":", 1)
        if len(parts) == 2 and parts[1].strip().isdigit():
            names[parts[0].strip().upper()] = int(parts[1])
    return names


def match(banks_csv):
    lookup = load_cik_lookup()
    all_names = list(lookup)
    rows = list(csv.DictReader(open(banks_csv, newline="", encoding="utf-8")))
    out = Path(banks_csv).with_name("banks_cik_candidates.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["bank_name", "rssd_id", "candidate_name", "candidate_cik", "similarity"])
        for row in rows:
            name = row["bank_name"].upper()
            for cand in difflib.get_close_matches(name, all_names, n=5, cutoff=0.6):
                score = difflib.SequenceMatcher(None, name, cand).ratio()
                w.writerow([row["bank_name"], row.get("rssd_id", ""), cand,
                            lookup[cand], f"{score:.2f}"])
    print(f"Wrote {out}. Confirm each CIK by hand before running 'pull'.")


# ---------- step 2: filing download ----------

def all_filings(cik):
    """Every filing for a CIK: recent block plus older paged files."""
    base = get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json").json()
    blocks = [base["filings"]["recent"]]
    for extra in base["filings"].get("files", []):
        blocks.append(get(f"https://data.sec.gov/submissions/{extra['name']}").json())
    filings = []
    for b in blocks:
        for i in range(len(b["accessionNumber"])):
            filings.append({
                "form": b["form"][i],
                "filing_date": b["filingDate"][i],
                "accession": b["accessionNumber"][i],
                "primary_doc": b["primaryDocument"][i],
            })
    return filings


def pick(filings, form, year):
    """First original filing of this form type in the calendar year, or None."""
    hits = [f for f in filings if f["form"] == form and f["filing_date"].startswith(str(year))]
    return min(hits, key=lambda f: f["filing_date"]) if hits else None


def pull(banks_csv):
    OUT_DIR.mkdir(exist_ok=True)
    rows = list(csv.DictReader(open(banks_csv, newline="", encoding="utf-8")))
    manifest_path = MANIFEST_CSV
    new = not manifest_path.exists()
    with open(manifest_path, "a", newline="", encoding="utf-8") as mf:
        w = csv.writer(mf)
        if new:
            w.writerow(["bank_name", "rssd_id", "cik", "year", "form", "filing_date",
                        "accession", "url", "local_path", "sha256", "status"])
        for row in rows:
            if not row.get("cik", "").strip():
                print(f"Skipping {row['bank_name']}: no CIK")
                continue
            cik = int(row["cik"])
            filings = all_filings(cik)
            for year in YEARS:
                for form in FORMS:
                    f = pick(filings, form, year)
                    base = [row["bank_name"], row.get("rssd_id", ""), cik, year, form]
                    if f is None:
                        # Not filed that year: merged, delisted, not yet listed, or late.
                        w.writerow(base + ["", "", "", "", "", "NOT_FOUND"])
                        continue
                    acc = f["accession"].replace("-", "")
                    url = f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc}/{f['primary_doc']}"
                    dest = OUT_DIR / f"{cik}_{year}_{form.replace(' ', '')}_{f['primary_doc']}"
                    if not dest.exists():
                        dest.write_bytes(get(url).content)
                    sha = hashlib.sha256(dest.read_bytes()).hexdigest()
                    w.writerow(base + [f["filing_date"], f["accession"], url,
                                       str(dest), sha, "OK"])
            print(f"Done: {row['bank_name']}")
    print("Finished. Check NOT_FOUND rows in manifest.csv by hand.")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("match", "pull"):
        sys.exit(__doc__)
    if "your.email" in USER_AGENT:
        sys.exit("Set the SEC_USER_AGENT environment variable first (SEC requirement). See scripts/config.py.")
    {"match": match, "pull": pull}[sys.argv[1]](sys.argv[2])
