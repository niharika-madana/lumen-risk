"""
tool_core.py - the scoring engine behind the evaluation web app (app/app.py).

Same rubric, excerpt rule and quote check as scripts/llm_judge.py (the validated study tool), but it works on
documents a user uploads (PDF, HTML, TXT) instead of the study's extracted sections, and takes the API key as an
argument (typed in the app, never stored).
"""
import io
import re
import time

import pandas as pd
import requests

from llm_judge import ITEMS, KEYS, RUBRIC, clean, parse, quote_ok

API = "https://openrouter.ai/api/v1/chat/completions"
DEFAULT_MODEL = "nvidia/nemotron-3.5-super-vl:free"

# Agreement of the LLM judge with human coding on the 27 validation bank-years (outputs/tables/llm_judge_*.csv).
# Items at kappa >= 0.6 against the study coding are scored without review; everything else is flagged.
VALIDATION_KAPPA = {"RISK_COMMITTEE": 0.74, "RC_EXPERT": 0.79, "F2_EMERGING": 0.57, "COMP_OVERSIGHT": 0.38,
                    "F7_EX_ANTE": 0.46, "F5_APPETITE_FWD": 0.29, "CRO_TO_BOARD": 0.22, "F4_SCEN_STRATEGY": 0.09,
                    "F3_EARLY_WARNING": 0.13, "OWN_STRESS": 0.28, "F6_REVERSE_STRESS": None}
LABELS = {"RISK_COMMITTEE": "Board risk committee", "CRO_TO_BOARD": "CRO reporting line to the board",
          "COMP_OVERSIGHT": "Committee overseeing compliance", "RC_EXPERT": "Risk expert on the risk committee",
          "OWN_STRESS": "Own stress testing (0-3)", "F2_EMERGING": "Emerging-risk process",
          "F3_EARLY_WARNING": "Early-warning indicators / triggers", "F4_SCEN_STRATEGY": "Scenarios used in capital or strategy",
          "F5_APPETITE_FWD": "Risk appetite set against the plan", "F6_REVERSE_STRESS": "Reverse stress testing",
          "F7_EX_ANTE": "Risk review before new products / deals"}


def extract_text(name, data):
    """Plain text from an uploaded PDF, HTML or text file."""
    n = name.lower()
    if n.endswith(".pdf"):
        from pypdf import PdfReader
        return "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(data)).pages)
    if n.endswith((".htm", ".html")):
        from bs4 import BeautifulSoup
        return BeautifulSoup(data, "lxml").get_text(" ")
    return data.decode("utf-8", errors="replace")


# Topic patterns, one per rubric area; a sentence's relevance = how many areas it touches.
TOPICS = [r"risk committee|risk oversight committee|board risk", r"chief risk officer|\bCRO\b",
          r"complian", r"stress test|stress scenario|scenario analys|reverse stress", r"emerging risk",
          r"early[- ]warning|key risk indicator|\bKRIs?\b|trigger|threshold|limit", r"risk appetite",
          r"capital plan|ICAAP|ILAAP|capital adequacy", r"new product|new business|acquisition", r"expert|expertise"]


def excerpts(docs, cap=60000):
    """Keyword-selected sentences from [(tag, text), ...], de-duplicated, capped.
    Long documents (an annual report of hundreds of pages) hold far more matching sentences than the cap, so the
    most relevant ones are kept (most rubric areas touched), then put back in document order."""
    seen, cands, pos = set(), [], 0
    for tag, text in docs:
        t = re.sub(r"\s+", " ", text)
        for s in re.split(r"(?<=[.;])\s+(?=[A-Z•])", t):
            pos += 1
            if not (30 < len(s) < 1200 and re.search(KEYS, s, re.I)):
                continue
            k = s[:120].lower()
            if k in seen:
                continue
            seen.add(k)
            score = sum(1 for p in TOPICS if re.search(p, s, re.I))
            cands.append((score, pos, f"[{tag}] {s}"))
    total = sum(len(c[2]) for c in cands)
    if total > cap:
        keep, n = [], 0
        for c in sorted(cands, key=lambda c: (-c[0], c[1])):
            if n + len(c[2]) > cap:
                continue
            keep.append(c)
            n += len(c[2])
        cands = keep
    return "\n".join(c[2] for c in sorted(cands, key=lambda c: c[1]))


def call_model(api_key, model, text, timeout=180):
    body = {"model": model, "temperature": 0,
            "messages": [{"role": "system", "content": RUBRIC}, {"role": "user", "content": "EXCERPTS:\n" + text}]}
    for attempt in range(4):
        r = requests.post(API, headers={"Authorization": f"Bearer {api_key}"}, json=body, timeout=timeout)
        if r.status_code == 429:
            time.sleep(15 * (attempt + 1))
            continue
        if r.status_code >= 400:
            raise RuntimeError(f"OpenRouter returned HTTP {r.status_code}: {r.text[:300]}")
        j = r.json()
        return j["choices"][0]["message"]["content"], j.get("model", model)
    raise RuntimeError("The model is rate-limited right now (HTTP 429). Try again in a few minutes or pick another model.")


def scorecard(raw, text):
    """One row per item: value, quote, whether the quote was found in the excerpts, and the review flag."""
    out = parse(raw)
    rows = []
    for item in ITEMS:
        d = out.get(item) if isinstance(out.get(item), dict) else {}
        val, q = clean(item, d.get("value", "")), d.get("quote", "")
        needs_quote = val not in ("0", "NA")
        ok = quote_ok(q, text) if needs_quote else True
        k = VALIDATION_KAPPA.get(item)
        rows.append(dict(item=item, label=LABELS[item], value=val if ok else "not scored",
                         quote=q if needs_quote else "", quote_verified="yes" if (ok and needs_quote) else ("n/a" if not needs_quote else "NO"),
                         review="validated" if (k is not None and k >= 0.6) else "human review needed",
                         validation_kappa=k))
    return pd.DataFrame(rows), bool(out)


def flai(df):
    """Forward-looking activity index 0-7 (F1 = own stress testing >= 2). Unscored items count as 0."""
    v = dict(zip(df["item"], df["value"]))
    f1 = 1 if v.get("OWN_STRESS", "0") in ("2", "3") else 0
    return f1 + sum(1 for i in ["F2_EMERGING", "F3_EARLY_WARNING", "F4_SCEN_STRATEGY", "F5_APPETITE_FWD",
                                "F6_REVERSE_STRESS", "F7_EX_ANTE"] if v.get(i) == "1")


def benchmark(bench, score, year):
    """Share of the study's bank-years in that year with a lower / equal FLAI (US $10-100bn BHCs)."""
    b = bench[(bench.kind == "flai_count") & (bench.year.astype(str) == str(year))]
    counts = {int(k): int(v) for k, v in zip(b.key, b.value)}
    n = sum(counts.values())
    below = sum(c for k, c in counts.items() if k < score)
    equal = counts.get(score, 0)
    return n, below / n if n else None, equal / n if n else None
