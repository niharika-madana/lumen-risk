"""Risk-function scorecard - upload a bank's annual report / proxy, get an evidence-backed score.

Run locally:   streamlit run app/app.py
The OpenRouter API key is typed into the sidebar for this session only; it is never written to disk.
"""
import json
import sys
import time
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from tool_core import (DEFAULT_MODEL, LABELS, benchmark, call_model, excerpts, extract_text,  # noqa: E402
                       flai, scorecard)

st.set_page_config(page_title="Risk-function scorecard", layout="wide")
st.title("Risk-function scorecard")
st.caption("Scores a bank's risk function against the study's rubric. Every score must quote the bank's own "
           "document; scores whose quote cannot be found are dropped. Items not yet validated against human "
           "coding are flagged for review.")

with st.sidebar:
    st.header("Settings")
    api_key = st.text_input("OpenRouter API key", type="password", help="Used for this session only, never saved.")
    model = st.text_input("Model", value=DEFAULT_MODEL,
                          help="Any OpenRouter model ID. Free models (':free') may train on prompts: public documents only.")
    year = st.selectbox("Benchmark year", ["2026", "2021", "2016"])
    st.info("Free models: public documents only. Confidential client documents need a paid or self-hosted "
            "model under your firm's data agreement.")

bank = st.text_input("Bank name", placeholder="e.g. Example Bancorp")
files = st.file_uploader("Annual report, proxy statement, Pillar 3 report (PDF, HTML or TXT)",
                         type=["pdf", "htm", "html", "txt"], accept_multiple_files=True)

if st.button("Score", type="primary", disabled=not (api_key and files)):
    with st.spinner("Reading documents..."):
        docs = [(f.name, extract_text(f.name, f.getvalue())) for f in files]
        text = excerpts(docs)
    if len(text) < 2000:
        st.error("Too little relevant text was found. Is the document a scanned PDF? Upload a text-based PDF or HTML.")
        st.stop()
    st.write(f"Sending {len(text):,} characters of relevant excerpts to `{model}`...")
    t0 = time.time()
    try:
        raw, served = call_model(api_key, model, text)
    except Exception as e:  # show the provider's message plainly
        st.error(str(e))
        st.stop()
    df, parsed = scorecard(raw, text)
    if not parsed:
        st.error("The model's answer could not be read as a scorecard. Try again or choose another model.")
        st.code(raw[:2000])
        st.stop()
    st.session_state["result"] = dict(df=df, raw=raw, served=served, text_chars=len(text), bank=bank,
                                      seconds=round(time.time() - t0), year=year,
                                      when=time.strftime("%Y-%m-%d %H:%M"), files=[f.name for f in files])

res = st.session_state.get("result")
if res:
    df = res["df"]
    score = flai(df)
    bench = pd.read_csv(ROOT / "data" / "reference" / "benchmark.csv", dtype={"year": str})
    n, below, equal = benchmark(bench, score, res["year"])
    c1, c2, c3 = st.columns(3)
    c1.metric("Forward-looking activity index (0-7)", score)
    if n:
        c2.metric(f"Above this share of US peers, {res['year']}", f"{below:.0%}",
                  help=f"{n} bank-years: US bank holding companies, $10-100bn assets")
    c3.metric("Items needing human review", int((df.review != "validated").sum()))
    st.caption(f"Model `{res['served']}` · {res['text_chars']:,} characters · {res['seconds']} s · {res['when']}")

    show = df[["label", "value", "quote", "quote_verified", "review"]].rename(columns={
        "label": "Item", "value": "Score", "quote": "Evidence (verbatim)", "quote_verified": "Quote found",
        "review": "Status"})
    st.dataframe(show, hide_index=True, use_container_width=True)
    st.caption("Scores: 1 = present, 0 = not found, NA = not disclosed; 'not scored' = the model's quote was not "
               "in the document, so the score was dropped. Validated = agreement with human coders kappa >= 0.6.")

    name = (res["bank"] or "bank").replace(" ", "_")
    audit = dict(bank=res["bank"], files=res["files"], model=res["served"], when=res["when"],
                 flai=score, benchmark_year=res["year"], items=df.to_dict("records"), raw_response=res["raw"])
    d1, d2 = st.columns(2)
    d1.download_button("Download scorecard (CSV)", df.to_csv(index=False), f"{name}_scorecard.csv", "text/csv")
    d2.download_button("Download audit record (JSON)", json.dumps(audit, indent=1), f"{name}_audit.json",
                       "application/json")
