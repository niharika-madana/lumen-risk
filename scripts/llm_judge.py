"""
llm_judge.py - LLM-as-judge scoring of a bank-year's risk function against the codebook rubric.

    (put the key in lumen-risk/.env as OPENROUTER_API_KEY=sk-or-... ; .env is git-ignored)
    python scripts/llm_judge.py run   --model google/gemma-4-31b-it:free           # 27 reliability bank-years
    python scripts/llm_judge.py run   --model google/gemma-4-31b-it:free --all     # all 134 bank-years
    python scripts/llm_judge.py score --model google/gemma-4-31b-it:free           # kappa vs humans
    python scripts/llm_judge.py dry   --cik 49196 --year 2026                       # show the prompt, no API call

Design (decision log 2026-12-04):
  * Retrieval: only sentences matching broad item keywords are sent (proxy, proxy risk section,
    10-K risk section, MD&A), capped at ~60k characters, so any model with a 32k+ context fits.
  * Rubric: the codebook v0.3 rules used for the study, verbatim in RUBRIC below.
  * Evidence check: every non-NA / non-0 value must come with a verbatim quote; the script verifies
    the quote appears in the text sent (fuzzy match >= 90). Failed quotes -> value discarded ("BADQUOTE").
  * Reproducibility: temperature 0, fixed prompt, model ID recorded, raw responses cached in
    data/llm_judge/<model>/<cik>_<year>.json (re-runs reuse the cache).
Free OpenRouter models: 20 requests/minute, 50/day (1,000/day after a $10 credit purchase).
Use public filings only on free endpoints: some hosts may train on prompts.
"""
import json, os, re, sys, time
from pathlib import Path

import pandas as pd

from config import CODED, OUTPUTS, ROOT, SECTIONS

API = "https://openrouter.ai/api/v1/chat/completions"
ITEMS = ["RISK_COMMITTEE", "CRO_TO_BOARD", "COMP_OVERSIGHT", "RC_EXPERT", "OWN_STRESS",
         "F2_EMERGING", "F3_EARLY_WARNING", "F4_SCEN_STRATEGY", "F5_APPETITE_FWD",
         "F6_REVERSE_STRESS", "F7_EX_ANTE"]

RUBRIC = """You score a US bank holding company's risk function from excerpts of its annual report (10-K) and proxy statement.
Use ONLY the excerpts. For every item give a value and, unless the value is 0 or NA, one VERBATIM quote (copied exactly, 10-60 words) from the excerpts that supports it.
Ignore director biographies about other companies, compensation text, fee tables, tables of contents and legal boilerplate about what regulation requires in general.

RISK_COMMITTEE (1/0): the board has a committee responsible for risk (Risk Committee, Enterprise Risk Committee, Risk Oversight Committee, combined Audit and Risk Committee). 0 if the only committees are audit, compensation, nominating/governance, executive.
CRO_TO_BOARD (1/0/NA): 1 = the Chief Risk Officer has a stated reporting line, direct access, or executive sessions with the board or its risk committee (dual line CEO + risk committee = 1). 0 = CRO reports only to management, or merely presents/provides reports to the board without a stated line. NA = nothing said about the CRO's line (e.g. CRO only in a biography or title) or no CRO.
COMP_OVERSIGHT (RISK/AUDIT/COMPLIANCE/OTHER/NA): the board committee with primary oversight of the compliance programme. Risk Committee or Risk and Compliance Committee = RISK. Audit Committee, or combined Audit and Risk Committee = AUDIT (audit wording about "compliance with legal and regulatory requirements" for financial reporting counts only if no other committee is named for compliance). Standalone Compliance Committee = COMPLIANCE. Governance/nominating/other committee or full board = OTHER. Not stated = NA.
RC_EXPERT (1/0): the risk committee has a member identified as a risk management expert, or members are stated to have experience identifying, assessing and managing risk exposures of large complex firms.
OWN_STRESS (0/1/2/3): 0 = no stress testing described for this bank. 1 = only regulatory or supervisory stress tests (DFAST/CCAR, scenarios provided by regulators) or stress testing mentioned without detail. 2 = the bank's OWN scenarios (internal, idiosyncratic, bank-specific, internal liquidity stress tests, or voluntary stress testing after being exempted). 3 = own scenarios whose results are used in capital planning, capital actions, strategy or the risk appetite.
F2_EMERGING (1/0): a process for identifying or reviewing emerging risks (not just a risk-factor warning that emerging risks could hurt).
F3_EARLY_WARNING (1/0): defined risk indicators, limits or triggers that prompt action (key risk indicators, early-warning indicators, liquidity/capital triggers monitored by a committee). Accounting or contract "triggers" (impairment, change-in-control) = 0.
F4_SCEN_STRATEGY (1/0): stress or scenario results feed capital planning, capital actions (dividends, buybacks) or strategic decisions. Interest-rate sensitivity of net interest income alone = 0. Loan-level underwriting stress tests alone = 0.
F5_APPETITE_FWD (1/0): the risk appetite is set or assessed together with the strategic/business plan, budget or projections. Merely having a board-approved risk appetite = 0.
F6_REVERSE_STRESS (1/0): the bank states it performs reverse stress testing.
F7_EX_ANTE (1/0): new products, businesses or acquisitions require a risk or compliance review/approval BEFORE implementation (e.g. new product approval process, risk assessment before launch). Regulatory approval of acquisitions or board approval of deals = 0.

Answer with ONLY a JSON object, no other text:
{"RISK_COMMITTEE": {"value": "1", "quote": "..."}, "CRO_TO_BOARD": {"value": "NA", "quote": ""}, ...all 11 items...}"""

def load_env():
    """Read KEY=value lines from the repo's .env (git-ignored) into the environment, if present."""
    f = ROOT / ".env"
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


load_env()

KEYS = r"risk|complian|stress|scenario|emerging|early[- ]warning|key risk indicator|\bKRIs?\b|trigger|appetite|new product|new business|acquisition|capital plan|reverse stress|expert|chief risk officer|\bCRO\b"


def read(p):
    p = Path(p)
    return p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""


def excerpts(cik, year, cap=60000):
    parts = []
    for suffix, tag in [("DEF14A_proxy_risk", "PROXY-RISK"), ("DEF14A_proxy", "PROXY"),
                        ("10-K_risk", "10K-RISK"), ("10-K_mda", "10K-MDA")]:
        t = re.sub(r"\s+", " ", read(SECTIONS / f"{cik}_{year}_{suffix}.txt"))
        sents = [s for s in re.split(r"(?<=[.;])\s+(?=[A-Z•])", t) if 30 < len(s) < 1200 and re.search(KEYS, s, re.I)]
        parts += [(tag, s) for s in sents]
    seen, out, n = set(), [], 0
    for tag, s in parts:
        k = s[:120].lower()
        if k in seen:
            continue
        seen.add(k)
        line = f"[{tag}] {s}"
        if n + len(line) > cap:
            break
        out.append(line)
        n += len(line)
    return "\n".join(out)


def call(model, text):
    import requests
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        sys.exit("No API key: copy .env.example to .env in the repo root and paste your key after OPENROUTER_API_KEY=")
    body = {"model": model, "temperature": 0,
            "messages": [{"role": "system", "content": RUBRIC},
                         {"role": "user", "content": "EXCERPTS:\n" + text}]}
    for attempt in range(4):
        r = requests.post(API, headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                          json=body, timeout=180)
        if r.status_code == 429:
            time.sleep(20 * (attempt + 1))
            continue
        r.raise_for_status()
        j = r.json()
        return j["choices"][0]["message"]["content"], j.get("model", model)
    raise RuntimeError("rate limited 4 times; try later (free tier: 50 requests/day)")


def parse(raw):
    m = re.search(r"\{.*\}", raw, re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(0), strict=False)
    except json.JSONDecodeError:
        return {}


def norm(s):
    return re.sub(r"[^a-z0-9 ]", "", re.sub(r"\s+", " ", str(s).lower())).strip()


def quote_ok(quote, text):
    from rapidfuzz import fuzz
    q = norm(quote)
    return bool(q) and (q in norm(text) or fuzz.partial_ratio(q, norm(text)) >= 90)


def clean(item, val):
    v = str(val).strip().upper().replace(".0", "")
    return "NA" if v in ("", "N/A", "NONE", "NULL") else v


def bank_years(all_):
    p = pd.read_csv(CODED / "hand_coding_prefill.csv", dtype=str, keep_default_na=False)[["bank_name", "cik", "year"]].drop_duplicates()
    if all_:
        return p
    k = pd.read_csv(CODED / "reliability_sample_keys.csv", dtype=str, keep_default_na=False)
    return p.merge(k[["cik", "year"]], on=["cik", "year"])


def run(model, all_):
    cache = ROOT / "data" / "llm_judge" / re.sub(r"[^A-Za-z0-9._-]", "_", model)
    cache.mkdir(parents=True, exist_ok=True)
    rows = []
    for r in bank_years(all_).itertuples():
        f = cache / f"{r.cik}_{r.year}.json"
        text = excerpts(r.cik, r.year)
        if not f.exists():
            print(f"[{time.strftime('%H:%M:%S')}] sending {r.bank_name} {r.year} ({len(text):,} chars)... ", end="", flush=True)
            t0 = time.time()
            raw, served = call(model, text)
            f.write_text(json.dumps({"model_requested": model, "model_served": served, "raw": raw,
                                     "excerpt_chars": len(text), "time": time.strftime("%Y-%m-%d %H:%M:%S")}, indent=1), encoding="utf-8")
            print(f"done in {time.time() - t0:.0f}s", flush=True)
            time.sleep(3.5)  # 20 requests/minute
        rec = json.loads(f.read_text(encoding="utf-8"))
        out = parse(rec["raw"])
        for item in ITEMS:
            d = out.get(item, {}) if isinstance(out.get(item), dict) else {}
            val, q = clean(item, d.get("value", "")), d.get("quote", "")
            needs_quote = val not in ("0", "NA")
            ok = quote_ok(q, text) if needs_quote else True
            rows.append(dict(bank_name=r.bank_name, cik=r.cik, year=r.year, variable=item,
                             llm_value=val if ok else "BADQUOTE", quote=q, quote_verified=ok,
                             parsed=bool(out), model=rec.get("model_served", model)))
    o = pd.DataFrame(rows)
    out_f = cache / "scores.csv"
    o.to_csv(out_f, index=False)
    print(f"Wrote {out_f}: {o.bank_name.nunique()} bank-years; unparsed responses: {(~o.parsed).sum() // len(ITEMS)}; "
          f"quotes failing verification: {(o.llm_value == 'BADQUOTE').sum()}")


def score(model):
    from sklearn.metrics import cohen_kappa_score
    cache = ROOT / "data" / "llm_judge" / re.sub(r"[^A-Za-z0-9._-]", "_", model)
    j = pd.read_csv(cache / "scores.csv", dtype=str, keep_default_na=False)
    j["year"] = j["year"].astype(str)
    mx = pd.read_excel(CODED / "second_coder_sheet.xlsx", sheet_name="Code", dtype=str, keep_default_na=False)
    mx["year"] = mx["year"].astype(str)
    mx["max"] = mx["your_value"].str.strip().str.upper().str.replace(r"\.0$", "", regex=True)
    mx.loc[(mx["max"] == "") & mx["note"].str.contains("mention", case=False), "max"] = "NA"
    panel = sorted((CODED).glob("panel_frozen_*.csv"))[-1]
    pn = pd.read_csv(panel, dtype=str, keep_default_na=False)
    main = pn.melt(id_vars=["bank_name", "year"], value_vars=[c for c in ITEMS if c in pn.columns],
                   var_name="variable", value_name="main")
    main["main"] = main["main"].str.strip().str.upper().str.replace(r"\.0$", "", regex=True).replace({"": "NA"})
    m = j.merge(mx[["bank_name", "year", "variable", "max"]], on=["bank_name", "year", "variable"], how="left") \
         .merge(main, on=["bank_name", "year", "variable"], how="left")
    res = []
    for item, g in m.groupby("variable"):
        for ref in ["max", "main"]:
            d = g[(g[ref].fillna("") != "") & (g["llm_value"] != "BADQUOTE")]
            if len(d) == 0:
                continue
            k = cohen_kappa_score(d["llm_value"], d[ref]) if len(set(d["llm_value"]) | set(d[ref])) > 1 else float("nan")
            res.append(dict(variable=item, versus={"max": "Maxwell (blind human)", "main": "study coding (frozen panel)"}[ref],
                            n=len(d), agreement=round((d["llm_value"] == d[ref]).mean(), 3), kappa=round(k, 3),
                            badquote=int((g["llm_value"] == "BADQUOTE").sum())))
    r = pd.DataFrame(res)
    OUTPUTS.joinpath("tables").mkdir(parents=True, exist_ok=True)
    f = OUTPUTS / "tables" / f"llm_judge_{cache.name}.csv"
    r.to_csv(f, index=False)
    print(r.to_string(index=False))
    print(f"\nWrote {f}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    model = a[a.index("--model") + 1] if "--model" in a else "google/gemma-4-31b-it:free"
    if a[0] == "models":
        import requests
        ms = requests.get("https://openrouter.ai/api/v1/models", timeout=60).json()["data"]
        free = sorted([m for m in ms if m["id"].endswith(":free")], key=lambda m: -(m.get("context_length") or 0))
        for m in free:
            print(f'{m["id"]:<60} context {m.get("context_length") or 0:>9,}')
        print(f"{len(free)} free models")
        sys.exit()
    if a[0] == "ping":
        import requests
        key = os.environ.get("OPENROUTER_API_KEY") or sys.exit("No key in .env")
        t0 = time.time()
        r = requests.post(API, headers={"Authorization": f"Bearer {key}"}, timeout=60,
                          json={"model": model, "temperature": 0, "max_tokens": 5,
                                "messages": [{"role": "user", "content": "Reply with the word OK."}]})
        print(f"HTTP {r.status_code} in {time.time() - t0:.1f}s: {r.text[:300]}")
        sys.exit()
    if a[0] == "dry":
        cik, year = a[a.index("--cik") + 1], a[a.index("--year") + 1]
        t = excerpts(cik, year)
        print(RUBRIC[:400], "...\n\n", t[:2000], f"\n\n[{len(t)} characters of excerpts, ~{len(t)//4} tokens]")
    elif a[0] == "run":
        run(model, "--all" in a)
    elif a[0] == "score":
        score(model)
    else:
        sys.exit(__doc__)
