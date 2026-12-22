#!/usr/bin/env python3
"""Build the New Zealand and UAE CEPA tariff dataset from the official annex.

Source: New Zealand Ministry of Foreign Affairs and Trade, Annex 2-A of the
New Zealand and United Arab Emirates Comprehensive Economic Partnership
Agreement (Crown copyright, CC BY 4.0). Reads the ruled table cells with
pdfplumber, a few pages per worker, and writes data/*.csv.
"""
import csv, hashlib, re, sys
from multiprocessing import Pool
from pathlib import Path

import pdfplumber

ROOT = Path(__file__).resolve().parent.parent
PDF = ROOT / "source" / "Annex-2-A-General-Notes-and-Schedules-of-Tariff-Commitments.pdf"
OUT = ROOT / "data"
FIRST_PAGE, LAST_PAGE, WORKERS = 5, 220, 4  # Annex 2A-b, the UAE's schedule

# Annex 2-A, Additional Notes for the UAE's schedule, paragraph 2.
# Year 1 runs from entry into force (28 August 2025) to 31 December 2025, so year 3 starts 1 January 2027.
RULES = {
    "E(0)": ("duty free", "2025-08-28", "2(a)"),
    "E(3)": ("duty free", "2027-01-01", "2(b)"),
    "TR": ("reduced by 10% from the base rate", "2025-08-28", "2(c)"),
    "SG": ("special goods: duty not eliminated", "", "2(d)"),
    "PG": ("prohibited goods: duty not eliminated", "", "2(e)"),
}


# The one description whose subscripts the cell reader moves to the end of the text.
TEXT_FIXES = {"25280000": ("H BO calculated on the dry weight. 3 3", "H3BO3 calculated on the dry weight.")}


def cells(pages):
    out = []
    with pdfplumber.open(PDF) as pdf:
        for n in pages:
            page = pdf.pages[n - 1]
            for table in page.extract_tables():
                for row in table:
                    r = [re.sub(r"\s+", " ", c or "").strip() for c in row]
                    if r[0].isdigit() and not r[1]:
                        # a cell whose bottom rule is missing at the page end: take the printed line instead
                        m = re.search(rf"^{r[0]} (.+) {re.escape(r[2])} {re.escape(r[3])}$", page.extract_text(), re.M)
                        r[1] = m.group(1) if m else ""
                    out.append((n, r))
    return out


def parse():
    with Pool(WORKERS) as pool:
        parts = pool.map(cells, [range(FIRST_PAGE + i, LAST_PAGE + 1, WORKERS) for i in range(WORKERS)])
    rows = []
    for page, r in sorted((x for part in parts for x in part), key=lambda x: x[0]):
        if r[0].startswith("HS Code"):
            continue
        if re.fullmatch(r"\d{8}", r[0]):
            depth = re.match(r"^(?:-\s*)*", r[1]).group(0).count("-")
            rows.append({"hs8": r[0], "level": depth, "description": r[1], "base_rate": r[2].replace(" %", "%"),
                         "category": r[3], "page": page})
        elif not r[0] and r[1] and not r[2] and not r[3]:
            rows[-1]["description"] += " " + r[1]  # description carried over a page break
        else:
            raise SystemExit(f"unparsed row on page {page}: {r}")
    for r in rows:
        if r["hs8"] in TEXT_FIXES:
            old, new = TEXT_FIXES[r["hs8"]]
            if old not in r["description"]:
                raise SystemExit(f"{r['hs8']}: text fix no longer applies")
            r["description"] = r["description"].replace(old, new)
        r["description"] = re.sub(r"^(?:-\s*)+", "", r["description"]).strip()
        r["end_treatment"], r["end_date"], r["annex_2a_note"] = RULES[r["category"]]
        r["source_doc"] = PDF.name
    return rows


def main() -> int:
    OUT.mkdir(exist_ok=True)
    rows = parse()
    with open(OUT / "uae-schedule.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["hs8", "level", "description", "base_rate", "category", "end_treatment",
                                           "end_date", "annex_2a_note", "source_doc", "page"])
        w.writeheader()
        w.writerows(rows)
    (OUT / "source-files.sha256").write_text(f"{hashlib.sha256(PDF.read_bytes()).hexdigest()}  source/{PDF.name}\n")
    print(f"UAE rows {len(rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
