#!/usr/bin/env python3
"""Validate data/uae-schedule.csv. Exits 1 on any failure. Standard library only.

The contract is pinned here, not read from the data: 7,908 lines, the five
categories and dates Annex 2-A defines, and the base rates the schedule prints.
"""
import csv, hashlib, re, sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
LINES = 7908
OUTCOME = {
    "E(0)": ("duty free", "2025-08-28"), "E(3)": ("duty free", "2027-01-01"),
    "TR": ("reduced by 10% from the base rate", "2025-08-28"),
    "SG": ("special goods: duty not eliminated", ""), "PG": ("prohibited goods: duty not eliminated", ""),
}
BASE = {"E(0)": {"0%", "5%", "10%"}, "E(3)": {"5%"}, "TR": {"Special Goods"},
        "SG": {"Special Goods", "100%"}, "PG": {"PROHIBITED"}}
fails = []
rows = list(csv.DictReader(open(ROOT / "data/uae-schedule.csv", encoding="utf-8")))
if len(rows) != LINES:
    fails.append(f"{len(rows)} rows, expected {LINES}")
prev = ("", 0)
for r in rows:
    c = r["hs8"]
    if not re.fullmatch(r"\d{8}", c):
        fails.append(f"{c!r}: HS code is not 8 digits")
    if c <= prev[0]:
        fails.append(f"{c}: duplicate or out of order after {prev[0]}")
    if not r["description"]:
        fails.append(f"{c}: empty description")
    if r["category"] not in OUTCOME:
        fails.append(f"{c}: category {r['category']!r} is not defined in Annex 2-A")
    else:
        if r["base_rate"] not in BASE[r["category"]]:
            fails.append(f"{c}: base rate {r['base_rate']!r} not printed for category {r['category']}")
        if (r["end_treatment"], r["end_date"]) != OUTCOME[r["category"]]:
            fails.append(f"{c}: outcome does not match category {r['category']}")
    page = int(r["page"])
    if not 5 <= page <= 220 or page < prev[1]:
        fails.append(f"{c}: page {page} out of range or order")
    if not r["source_doc"]:
        fails.append(f"{c}: missing source_doc")
    prev = (c, page)
gone = {f"{i:02d}" for i in range(1, 99) if i != 77} - {r["hs8"][:2] for r in rows}
if gone:
    fails.append(f"chapters missing: {sorted(gone)}")
for line in open(ROOT / "data/source-files.sha256"):
    digest, name = line.split()
    p = ROOT / name
    if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != digest:
        fails.append(f"source file {name} missing or changed since build")
for f in fails[:40]:
    print("FAIL", f)
print(f"{len(fails)} failure(s); UAE rows {len(rows)}")
sys.exit(1 if fails else 0)
