"""
hypothesis_tests.py - run the registered tests on a FROZEN panel.

    python scripts/hypothesis_tests.py data/coded/panel_frozen_YYYYMMDD.csv

Registered design (Proposal v4; amendments 01, 02, 02a, 03). All tests one-sided, alpha = 0.05,
Holm-Bonferroni across the primary family. Hypothesis 5 is not testable (amendment 03, s.5).

  H1   COMP_UNDER_RISK rose 2016 -> 2026          exact McNemar on discordant pairs; Cochran's Q (3 years)
  H2   FWD_DENSITY fell 2016 -> 2026              Wilcoxon signed-rank, paired banks
  H3a  ENF_RISK_ANY higher if COMP_UNDER_RISK = 1  Fisher's exact, 2016 and 2021 windows pooled
  H3b  ENF_RISK_ANY higher if CRO_TO_BOARD = 0     Fisher's exact, same windows
  H4   FLAI lower if COMP_UNDER_RISK = 1, 2026    Mann-Whitney U

Robustness (reported, not in the family): clustered regressions with year effects and log assets;
FLAI_BEYOND in place of FLAI for H4 (exploratory, amendment 02a).
Descriptive (no test): FLAI_BEYOND and ADV_METHODS by size band and year.

Writes outputs/tables/hypothesis_results.csv, robustness.csv, descriptives_beyond_regulation.csv
and outputs/results_summary.md.
"""

import sys

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.contingency_tables import Table2x2, cochrans_q
from statsmodels.stats.multitest import multipletests
import statsmodels.formula.api as smf

from config import ALPHA, OUTPUTS

RNG = np.random.default_rng(20261201)


def boot_ci(fn, *arrays, n=4000):
    vals = []
    for _ in range(n):
        idx = [RNG.integers(0, len(a), len(a)) for a in arrays]
        vals.append(fn(*[a[i] for a, i in zip(arrays, idx)]))
    return np.nanpercentile(vals, [2.5, 97.5])


def h1(p):
    w = p.pivot_table(index="rssd_id", columns="year", values="COMP_UNDER_RISK")
    pair = w[["2016", "2026"]].dropna() if {"2016", "2026"} <= set(w.columns) else pd.DataFrame()
    n01 = int(((pair["2016"] == 0) & (pair["2026"] == 1)).sum()) if len(pair) else 0
    n10 = int(((pair["2016"] == 1) & (pair["2026"] == 0)).sum()) if len(pair) else 0
    pv = stats.binomtest(n01, n01 + n10, 0.5, alternative="greater").pvalue if n01 + n10 else np.nan
    share16 = pair["2016"].mean() if len(pair) else np.nan
    share26 = pair["2026"].mean() if len(pair) else np.nan
    q = np.nan
    full = w.dropna() if w.shape[1] == 3 else pd.DataFrame()
    if len(full) >= 5 and full.values.std() > 0:
        q = cochrans_q(full.values.astype(int)).pvalue
    return dict(test="H1", n=len(pair), statistic=f"0->1: {n01}, 1->0: {n10}", p_one_sided=pv,
                effect=f"share {share16:.2f} -> {share26:.2f}", ci95="", note=f"Cochran's Q p (3 years, n={len(full)}): {q:.3f}" if q == q else "Cochran's Q not computable")


def h2(p):
    w = p.pivot_table(index="rssd_id", columns="year", values="FWD_DENSITY")
    if not {"2016", "2026"} <= set(w.columns):
        return dict(test="H2", n=0, statistic="", p_one_sided=np.nan, effect="", ci95="", note="no paired banks")
    pair = w[["2016", "2026"]].dropna()
    d = (pair["2016"] - pair["2026"]).values  # positive = decline
    r = stats.wilcoxon(pair["2016"], pair["2026"], alternative="greater")
    med = np.median(d)
    lo, hi = boot_ci(np.median, d)
    return dict(test="H2", n=len(pair), statistic=f"W = {r.statistic:.1f}", p_one_sided=r.pvalue,
                effect=f"median decline {med:.3f} terms per 1,000 words", ci95=f"[{lo:.3f}, {hi:.3f}]", note="")


def fisher(p, x, flip, name):
    d = p[p["year"].isin(["2016", "2021"])][[x, "ENF_RISK_ANY"]].dropna()
    if len(d) < 4 or d[x].nunique() < 2 or d["ENF_RISK_ANY"].nunique() < 2:
        return dict(test=name, n=len(d), statistic="", p_one_sided=np.nan, effect="", ci95="",
                    note="not computable: no variation in structure or outcome")
    expo = (1 - d[x]) if flip else d[x]
    t = np.array([[((expo == 1) & (d.ENF_RISK_ANY == 1)).sum(), ((expo == 1) & (d.ENF_RISK_ANY == 0)).sum()],
                  [((expo == 0) & (d.ENF_RISK_ANY == 1)).sum(), ((expo == 0) & (d.ENF_RISK_ANY == 0)).sum()]])
    _, pv = stats.fisher_exact(t, alternative="greater")
    tb = Table2x2(t + 0.5)  # Haldane correction for the odds-ratio CI
    lo, hi = tb.oddsratio_confint()
    return dict(test=name, n=int(t.sum()), statistic=f"table {t.tolist()}", p_one_sided=pv,
                effect=f"odds ratio {tb.oddsratio:.2f}", ci95=f"[{lo:.2f}, {hi:.2f}]",
                note="bank-years pooled over two windows; banks can appear twice")


def h4(p, var="FLAI", name="H4"):
    d = p[p["year"] == "2026"][[var, "COMP_UNDER_RISK"]].dropna()
    a = d.loc[d.COMP_UNDER_RISK == 1, var].values
    b = d.loc[d.COMP_UNDER_RISK == 0, var].values
    if len(a) < 2 or len(b) < 2:
        return dict(test=name, n=len(d), statistic="", p_one_sided=np.nan, effect="", ci95="", note="groups too small")
    r = stats.mannwhitneyu(a, b, alternative="less")
    rb = lambda x, y: 1 - 2 * stats.mannwhitneyu(x, y).statistic / (len(x) * len(y))  # rank-biserial, + = combined lower
    lo, hi = boot_ci(rb, a, b)
    return dict(test=name, n=len(d), statistic=f"U = {r.statistic:.1f} (n1={len(a)}, n0={len(b)})", p_one_sided=r.pvalue,
                effect=f"rank-biserial {rb(a, b):.2f}; mean {a.mean():.2f} vs {b.mean():.2f}", ci95=f"[{lo:.2f}, {hi:.2f}]", note="")


def firth_logit(y, X, max_iter=100, tol=1e-8):
    """Firth (1993) penalised-likelihood logistic regression. Returns (beta, se, penalised loglik).
    Handles separation and rare events, which plain logit does not."""
    y, X = np.asarray(y, float), np.asarray(X, float)
    b = np.zeros(X.shape[1])

    def pll(beta):
        p = 1 / (1 + np.exp(-X @ beta))
        info = X.T @ (X * (p * (1 - p))[:, None])
        sign, logdet = np.linalg.slogdet(info)
        return np.sum(y * np.log(p + 1e-300) + (1 - y) * np.log(1 - p + 1e-300)) + 0.5 * logdet

    for _ in range(max_iter):
        p = 1 / (1 + np.exp(-X @ b))
        w = p * (1 - p)
        info = X.T @ (X * w[:, None])
        inv = np.linalg.inv(info)
        h = np.einsum("ij,jk,ik->i", X * np.sqrt(w)[:, None], inv, X * np.sqrt(w)[:, None])
        step = inv @ (X.T @ (y - p + h * (0.5 - p)))
        old, t = pll(b), 1.0
        while pll(b + t * step) < old - 1e-12 and t > 1e-4:
            t /= 2
        b = b + t * step
        if np.max(np.abs(t * step)) < tol:
            break
    p = 1 / (1 + np.exp(-X @ b))
    inv = np.linalg.inv(X.T @ (X * (p * (1 - p))[:, None]))
    return b, np.sqrt(np.diag(inv)), pll(b)


def firth_test(name, d, y, xs, term):
    """Firth logit with penalised likelihood-ratio p-value for `term` (two-sided). No clustering."""
    d = d[[y] + xs].dropna()
    if len(d) < 10 or d[y].nunique() < 2:
        return dict(model=name, term=term, coef=np.nan, se=np.nan, p_two_sided=np.nan, n=len(d), note="not computable")
    X = np.column_stack([np.ones(len(d))] + [d[c].values for c in xs])
    b, se, ll = firth_logit(d[y].values, X)
    keep = [i for i, c in enumerate(["const"] + xs) if c != term]
    _, _, ll0 = firth_logit(d[y].values, X[:, keep])
    pv = stats.chi2.sf(2 * (ll - ll0), 1)
    i = 1 + xs.index(term)
    return dict(model=name, term=term, coef=b[i], se=se[i], p_two_sided=pv, n=len(d),
                note="Firth penalised LR test; SEs not clustered")


def robust(p):
    rows = []
    def fit(name, formula, data, term, kind="ols"):
        data = data.dropna(subset=[c for c in data.columns if c in formula])
        try:
            m = (smf.logit if kind == "logit" else smf.ols)(formula, data).fit(
                cov_type="cluster", cov_kwds={"groups": data["rssd_id"]}, disp=0)
            rows.append(dict(model=name, term=term, coef=m.params[term], se=m.bse[term], p_two_sided=m.pvalues[term], n=int(m.nobs)))
        except Exception as e:  # small samples can fail to converge; report it
            rows.append(dict(model=name, term="", coef=np.nan, se=np.nan, p_two_sided=np.nan, n=len(data), note=str(e)[:120]))
    q = p.copy()
    fit("H1 logit: COMP_UNDER_RISK ~ year", "COMP_UNDER_RISK ~ C(year)", q[["COMP_UNDER_RISK", "year", "rssd_id"]], "C(year)[T.2026]", "logit")
    fit("H2 OLS: FWD_DENSITY ~ year + log assets", "FWD_DENSITY ~ C(year) + LOG_ASSETS", q[["FWD_DENSITY", "year", "LOG_ASSETS", "rssd_id"]], "C(year)[T.2026]")
    w = q[q.year.isin(["2016", "2021"])]
    fit("H3a logit: ENF_RISK_ANY ~ COMP_UNDER_RISK + log assets", "ENF_RISK_ANY ~ COMP_UNDER_RISK + LOG_ASSETS", w[["ENF_RISK_ANY", "COMP_UNDER_RISK", "LOG_ASSETS", "rssd_id"]], "COMP_UNDER_RISK", "logit")
    fit("H3b logit: ENF_RISK_ANY ~ CRO_TO_BOARD + log assets", "ENF_RISK_ANY ~ CRO_TO_BOARD + LOG_ASSETS", w[["ENF_RISK_ANY", "CRO_TO_BOARD", "LOG_ASSETS", "rssd_id"]], "CRO_TO_BOARD", "logit")
    rows.append(firth_test("H3a Firth logit: ENF_RISK_ANY ~ COMP_UNDER_RISK + log assets (registered robustness)", w, "ENF_RISK_ANY", ["COMP_UNDER_RISK", "LOG_ASSETS"], "COMP_UNDER_RISK"))
    rows.append(firth_test("H3b Firth logit: ENF_RISK_ANY ~ CRO_TO_BOARD + log assets (registered robustness)", w, "ENF_RISK_ANY", ["CRO_TO_BOARD", "LOG_ASSETS"], "CRO_TO_BOARD"))
    fit("H4 OLS: FLAI ~ COMP_UNDER_RISK + log assets + year", "FLAI ~ COMP_UNDER_RISK + LOG_ASSETS + C(year)", q[["FLAI", "COMP_UNDER_RISK", "LOG_ASSETS", "year", "rssd_id"]], "COMP_UNDER_RISK")
    fit("H4 exploratory OLS: FLAI_BEYOND ~ COMP_UNDER_RISK + log assets + year", "FLAI_BEYOND ~ COMP_UNDER_RISK + LOG_ASSETS + C(year)", q[["FLAI_BEYOND", "COMP_UNDER_RISK", "LOG_ASSETS", "year", "rssd_id"]], "COMP_UNDER_RISK")
    return pd.DataFrame(rows)


def descriptives(p):
    g = p.groupby(["year", "SIZE_BAND"], dropna=False)
    return g.agg(bank_years=("rssd_id", "size"),
                 flai_mean=("FLAI", "mean"),
                 flai_beyond_mean=("FLAI_BEYOND", "mean"),
                 share_any_beyond=("FLAI_BEYOND", lambda s: (s > 0).mean() if s.notna().any() else np.nan),
                 adv_methods_mean=("ADV_METHODS", "mean"),
                 share_any_adv=("ADV_METHODS", lambda s: (s > 0).mean() if s.notna().any() else np.nan)).reset_index()


def main(path):
    if "panel_frozen_" not in path and "panel_corrected_" not in path and "--allow-draft" not in sys.argv:
        sys.exit("Tests run only on a frozen or corrected panel. Use --allow-draft to test the code itself.")
    global OUTPUTS
    if "panel_corrected_" in path:
        OUTPUTS = OUTPUTS / "corrected"  # never overwrite the registered run's outputs
    p = pd.read_csv(path, dtype={"rssd_id": str, "year": str, "cik": str})
    res = pd.DataFrame([h1(p), h2(p), fisher(p, "COMP_UNDER_RISK", False, "H3a"),
                        fisher(p, "CRO_TO_BOARD", True, "H3b"), h4(p)])
    ok = res["p_one_sided"].notna()
    res["p_holm"] = np.nan
    if ok.any():
        res.loc[ok, "p_holm"] = multipletests(res.loc[ok, "p_one_sided"], method="holm")[1]
    res["reject_H0_at_0.05"] = res["p_holm"] < ALPHA
    out = OUTPUTS / "tables"
    out.mkdir(parents=True, exist_ok=True)
    res.to_csv(out / "hypothesis_results.csv", index=False)
    rb = robust(p)
    rb.to_csv(out / "robustness.csv", index=False)
    ds = descriptives(p)
    ds.to_csv(out / "descriptives_beyond_regulation.csv", index=False)
    expl = pd.DataFrame([h4(p, "FLAI_BEYOND", "H4 exploratory (FLAI_BEYOND)")])
    with open(OUTPUTS / "results_summary.md", "w", encoding="utf-8") as f:
        f.write(f"# Results summary\n\nPanel: `{path}`\n\n## Registered tests (one-sided, Holm-adjusted)\n\n")
        f.write(res.to_markdown(index=False))
        f.write("\n\n## Exploratory\n\n" + expl.to_markdown(index=False))
        f.write("\n\n## Robustness (two-sided, bank-clustered SEs)\n\n" + rb.to_markdown(index=False))
        f.write("\n\n## Beyond regulation (descriptive)\n\n" + ds.to_markdown(index=False) + "\n")
    print(res[["test", "n", "p_one_sided", "p_holm", "effect"]].to_string(index=False))
    print(f"\nWrote {out}/hypothesis_results.csv, robustness.csv, descriptives_beyond_regulation.csv and outputs/results_summary.md")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1])
