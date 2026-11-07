"""
extract_sections.py - cut the risk-management section of each 10-K and the
risk-oversight section of each proxy statement out of the raw filings in
data/raw/edgar/, and save them as plain text in data/interim/sections/.

Method: strip HTML, locate headings (e.g. 'Risk Management', 'Board's Role in
Risk Oversight') and take a keyword window. Failed extractions are listed in
data/interim/sections/_failed.csv for manual handling.

STATUS: to be written in week of 9 Nov (pilot). Not runnable yet.
"""

raise NotImplementedError("Planned for week of 9 Nov (pilot) - see README.md")
