#!/usr/bin/env python3
"""Check every row against a second, independent reading of the PDF.

build.py reads ruled table cells with pdfplumber. This reads the page text with
pdftotext and compares the full ordered columns of HS codes, base rates and
categories, page by page, and every word of every description across the whole
schedule. Exits 1 on any difference.
"""
import csv, re, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PDF = next((ROOT / "source").glob("*.pdf"))
pages = subprocess.run(["pdftotext", "-layout", str(PDF), "-"], capture_output=True, text=True, check=True).stdout.split("\f")
words = lambda t: Counter(re.findall(r"\w+", t))
built_words, read_words = Counter(), Counter()
got = defaultdict(lambda: ([], [], []))
for r in csv.DictReader(open(ROOT / "data/uae-schedule.csv", encoding="utf-8")):
    g = got[int(r["page"])]
    g[0].append(r["hs8"]); g[1].append(r["base_rate"]); g[2].append(r["category"])
    built_words += words(r["description"])
bad = n = 0
for p in range(5, 221):
    want = ([], [], [])
    for line in pages[p - 1].split("\n"):
        if re.match(r"^\s*(HS Code|\(HS 2022\)|Description\s+Base rate|2A-b-\d+|ANNEX 2A-b|SCHEDULE OF TARIFF)", line):
            continue
        m = re.match(r"^\s{0,3}(\d{8})\b", line)
        if m:
            want[0].append(m.group(1)); line = line[m.end():]
        m = re.search(r"(?:^|\s)(E\(\d\)|TR|SG|PG)\s*$", line)
        if m:
            want[2].append(m.group(1)); line = line[: m.start()]
        m = re.search(r"\s{2,}(\d+ ?%|Special Goods|PROHIBITED)\s*$", line)
        if m:
            want[1].append(m.group(1).replace(" %", "%")); line = line[: m.start()]
        read_words += words(line.replace("cm 3", "cm3"))  # superscript set apart in one line
    n += len(want[0])
    for name, a, b in zip(("HS codes", "base rates", "categories"), got[p], want):
        if a != b:
            bad += 1
            print(f"FAIL page {p}: {name} differ ({len(a)} built, {len(b)} read)")
for label, diff in (("built but not read", built_words - read_words), ("read but not built", read_words - built_words)):
    if diff:
        bad += 1
        print(f"FAIL description words {label}: {sum(diff.values())} {diff.most_common(15)}")
print(f"{bad} difference(s); {n} codes and {sum(read_words.values())} description words read independently")
sys.exit(1 if bad else 0)
