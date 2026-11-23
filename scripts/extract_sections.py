"""
extract_sections.py - turn downloaded filings into plain-text sections for coding.

    python scripts/extract_sections.py [max_seconds]

For every OK row in data/interim/manifest.csv:
  10-K     -> <key>_mda.txt   (Item 7, management's discussion and analysis)
              <key>_risk.txt  (from the first "risk management" heading in the MD&A to its end)
              <key>_execs.txt (window around "Executive Officers", for CRO_EXEC)
  DEF 14A  -> <key>_proxy.txt (full text)
              <key>_proxy_risk.txt (window after the board's risk-oversight heading)
Writes data/interim/sections/_index.csv with word counts and flags.
Resumable: files already extracted are skipped, so it can run in chunks.

Flags in _index.csv:
  MDA_SHORT   MD&A under 3,000 words: usually incorporated by reference from an
              exhibit (annual report) that was not downloaded. Risk section falls
              back to the whole 10-K text.
  NO_RISK_HEADING  no "risk management" heading found; risk section = MD&A.
  NO_OVERSIGHT_HEADING  no risk-oversight heading in the proxy; window = empty.
"""

import csv
import re
import sys
import time
from pathlib import Path

import warnings

from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

import ntpath

from config import MANIFEST_CSV, RAW_EDGAR, SECTIONS

INDEX = SECTIONS / "_index.csv"
FIELDS = ["key", "bank_name", "rssd_id", "cik", "year", "form", "words_total",
          "words_mda", "words_risk", "words_proxy_risk", "flags"]


def to_lines(path):
    raw = Path(path).read_bytes()
    if raw[:200].lower().find(b"<html") == -1 and raw[:200].lower().find(b"<!doctype") == -1 \
            and b"<div" not in raw[:5000].lower():
        text = raw.decode("latin-1", errors="replace")
    else:
        soup = BeautifulSoup(raw, "lxml")
        for t in soup(["script", "style"]):
            t.decompose()
        text = soup.get_text("\n")
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in text.split("\n")]
    return [ln for ln in lines if ln]


def words(lines):
    return sum(len(ln.split()) for ln in lines)


ITEM7 = re.compile(r"^item\s*7\s*[\.:\-—–]?\s*(management|$)", re.I)
ITEM_END = re.compile(r"^item\s*(7a|8)\b", re.I)
RISK_HEAD = re.compile(r"risk management", re.I)
EXEC_HEAD = re.compile(r"executive officers", re.I)
# Strongest first: an explicit heading about the board's role; then looser fallbacks.
OVERSIGHT_HEADS = [
    re.compile(r"^(the )?board.{0,25}role in (the )?(risk oversight|oversight of risk|risk management)", re.I),
    re.compile(r"^(the )?(board|director).{0,40}(oversight of risk|risk oversight)$", re.I),
    re.compile(r"^(risk oversight|oversight of risk|risk management oversight)$", re.I),
    re.compile(r"(role in risk|oversight of risk|risk oversight)(?! committee)", re.I),
]


def mda_block(lines):
    """Pick the Item 7 start whose block (to the next Item 7A/8) is longest: skips the table of contents."""
    starts = [i for i, ln in enumerate(lines) if len(ln) < 160 and ITEM7.match(ln)]
    ends = [i for i, ln in enumerate(lines) if len(ln) < 160 and ITEM_END.match(ln)]
    best = (0, 0)
    for s in starts:
        e = next((x for x in ends if x > s), len(lines))
        if e - s > best[1] - best[0]:
            best = (s, e)
    return lines[best[0]:best[1]]


def follow_words(lines, i, n=15):
    """Words in the n lines after line i: high for a real section, low for a table of contents."""
    return sum(len(ln.split()) for ln in lines[i + 1:i + 1 + n])


def best_heading(lines, pattern, max_heading_len=120, skip_frac=0.0, min_follow=300):
    """Heading line matching pattern that is followed by real paragraphs.
    Skips a contents list (short lines, page numbers) and the opening overview (skip_frac)."""
    floor = int(len(lines) * skip_frac)
    cands = [i for i, ln in enumerate(lines)
             if i >= floor and len(ln) <= max_heading_len and pattern.search(ln)]
    good = [i for i in cands if follow_words(lines, i) >= min_follow]
    if good:
        return good[0]
    return max(cands, key=lambda i: follow_words(lines, i)) if cands else None


def window(lines, pattern, n_words, max_heading_len=120):
    i = best_heading(lines, pattern, max_heading_len)
    if i is None:
        return []
    out, count = [], 0
    for l2 in lines[i:]:
        out.append(l2)
        count += len(l2.split())
        if count >= n_words:
            break
    return out


def process(row):
    key = f"{row['cik']}_{row['year']}_{row['form'].replace(' ', '')}"
    # Manifest paths may be Windows paths; find the file by name in data/raw/edgar on any OS.
    lines = to_lines(RAW_EDGAR / ntpath.basename(row["local_path"]))
    flags = []
    rec = {"key": key, "bank_name": row["bank_name"], "rssd_id": row["rssd_id"], "cik": row["cik"],
           "year": row["year"], "form": row["form"], "words_total": words(lines),
           "words_mda": "", "words_risk": "", "words_proxy_risk": ""}
    if row["form"] == "10-K":
        mda = mda_block(lines)
        if words(mda) < 3000:
            flags.append("MDA_SHORT")
            base = lines
        else:
            base = mda
        start = best_heading(base, RISK_HEAD, skip_frac=0.05)
        if start is None:
            flags.append("NO_RISK_HEADING")
            risk = base
        else:
            risk = base[start:]
        execs = window(lines, EXEC_HEAD, 1500)
        (SECTIONS / f"{key}_mda.txt").write_text("\n".join(mda), encoding="utf-8")
        (SECTIONS / f"{key}_risk.txt").write_text("\n".join(risk), encoding="utf-8")
        (SECTIONS / f"{key}_execs.txt").write_text("\n".join(execs), encoding="utf-8")
        rec.update(words_mda=words(mda), words_risk=words(risk))
    else:
        oversight = []
        for pat in OVERSIGHT_HEADS:
            oversight = window(lines, pat, 1500)
            if oversight:
                break
        if not oversight:
            flags.append("NO_OVERSIGHT_HEADING")
        (SECTIONS / f"{key}_proxy.txt").write_text("\n".join(lines), encoding="utf-8")
        (SECTIONS / f"{key}_proxy_risk.txt").write_text("\n".join(oversight), encoding="utf-8")
        rec.update(words_proxy_risk=words(oversight))
    rec["flags"] = ";".join(flags)
    return rec


def main(max_seconds):
    SECTIONS.mkdir(parents=True, exist_ok=True)
    done = {}
    if INDEX.exists() and "redo" not in sys.argv:
        done = {r["key"]: r for r in csv.DictReader(open(INDEX, encoding="utf-8"))
                if not r["flags"].startswith("ERROR")}  # retry earlier failures
    rows = [r for r in csv.DictReader(open(MANIFEST_CSV, encoding="utf-8")) if r["status"] == "OK"]
    t0 = time.time()
    todo = [r for r in rows if f"{r['cik']}_{r['year']}_{r['form'].replace(' ', '')}" not in done]
    for i, r in enumerate(todo, 1):
        if time.time() - t0 > max_seconds:
            break
        try:
            rec = process(r)
        except Exception as exc:  # keep going; record the failure
            rec = {"key": f"{r['cik']}_{r['year']}_{r['form'].replace(' ', '')}", "bank_name": r["bank_name"],
                   "rssd_id": r["rssd_id"], "cik": r["cik"], "year": r["year"], "form": r["form"],
                   "flags": f"ERROR:{type(exc).__name__}"}
        done[rec["key"]] = rec
        with open(INDEX, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS)
            w.writeheader()
            w.writerows(done.values())
    remaining = len(rows) - len(done)
    print(f"Extracted {len(done)} of {len(rows)} filings; {remaining} remaining.")


if __name__ == "__main__":
    secs = [a for a in sys.argv[1:] if a.replace(".", "").isdigit()]
    main(float(secs[0]) if secs else 1e9)
