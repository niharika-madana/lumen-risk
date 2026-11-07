"""Shared settings and paths. Every script imports from here, so change things once."""

import os
from pathlib import Path

# SEC requires a User-Agent naming you and giving a contact email.
# Set it as an environment variable so personal emails never enter the repo:
#   PowerShell:  $env:SEC_USER_AGENT = "Your Name your.email@fordham.edu"
#   macOS/Linux: export SEC_USER_AGENT="Your Name your.email@fordham.edu"
USER_AGENT = os.environ.get("SEC_USER_AGENT", "Your Name your.email@fordham.edu")

# Study design (fixed in the hypothesis registration; change only via a logged amendment)
YEARS = [2016, 2021, 2026]                 # filing years
FORMS = ["10-K", "DEF 14A"]                # original filings only
SIZE_LOW, SIZE_HIGH = 10_000_000, 100_000_000   # $10-100bn, FFIEC thousands of dollars
SIZE_DATE = "2016-12-31"
ALPHA = 0.05
KAPPA_TARGET = 0.70

# Folder layout
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW_FFIEC = RAW / "ffiec"
RAW_EDGAR = RAW / "edgar"
RAW_ENFORCEMENT = RAW / "enforcement"
RAW_REVELIO = RAW / "revelio"
INTERIM = ROOT / "data" / "interim"
SECTIONS = INTERIM / "sections"
CODED = ROOT / "data" / "coded"
DOCS = ROOT / "docs"
OUTPUTS = ROOT / "outputs"

BANKS_CSV = INTERIM / "banks.csv"
POPULATION_CSV = INTERIM / "population.csv"
MANIFEST_CSV = INTERIM / "manifest.csv"
