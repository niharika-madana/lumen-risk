"""
reliability.py - agreement between the main coder and the second coder.

    python scripts/reliability.py data/coded/hand_coding.csv data/coded/second_coder.csv

Both files: one row per bank-year, columns rssd_id, year, then one column per
variable (same names as the codebook). The second coder's file only needs the
20% subset. NA values are compared as their own category.

Writes outputs/tables/reliability.csv with Cohen's kappa and raw agreement per
variable, and lists every disagreement so the codebook rule can be fixed.
"""

import sys

import pandas as pd
from sklearn.metrics import cohen_kappa_score

from config import KAPPA_TARGET, OUTPUTS

KEYS = ["rssd_id", "year"]


def main(main_path, second_path):
    a = pd.read_csv(main_path, dtype=str)
    b = pd.read_csv(second_path, dtype=str)
    merged = a.merge(b, on=KEYS, suffixes=("_main", "_second"))
    if merged.empty:
        sys.exit("No overlapping bank-years. Check rssd_id and year columns.")
    variables = [c for c in b.columns if c not in KEYS and c in a.columns]

    rows, disagreements = [], []
    for v in variables:
        x = merged[f"{v}_main"].fillna("NA")
        y = merged[f"{v}_second"].fillna("NA")
        agree = (x == y).mean()
        kappa = cohen_kappa_score(x, y) if len(set(x) | set(y)) > 1 else float("nan")
        rows.append({"variable": v, "n": len(x), "agreement": round(agree, 3),
                     "kappa": round(kappa, 3),
                     "meets_target": bool(kappa >= KAPPA_TARGET) if kappa == kappa else "n/a"})
        for _, r in merged[x != y].iterrows():
            disagreements.append({"variable": v, "rssd_id": r["rssd_id"], "year": r["year"],
                                  "main": r[f"{v}_main"], "second": r[f"{v}_second"]})

    out = OUTPUTS / "tables"
    out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out / "reliability.csv", index=False)
    pd.DataFrame(disagreements).to_csv(out / "reliability_disagreements.csv", index=False)
    print(pd.DataFrame(rows).to_string(index=False))
    print(f"\n{len(disagreements)} disagreements written to outputs/tables/reliability_disagreements.csv")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
