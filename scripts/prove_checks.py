#!/usr/bin/env python3
"""Prove each validator check: break one thing in a temporary copy, require exit 1."""
import csv, copy, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROWS = list(csv.DictReader(open(ROOT / "data/uae-schedule.csv", encoding="utf-8")))


def cat(rs, c):
    return next(r for r in rs if r["category"] == c)


CASES = [
    ("unchanged", lambda rs: None, 0),
    ("line dropped", lambda rs: rs.pop(500), 1),
    ("duplicate line", lambda rs: rs.insert(600, rs[600]), 1),
    ("two lines swapped", lambda rs: rs.insert(10, rs.pop(11)), 1),
    ("7-digit HS code", lambda rs: rs[300].update(hs8="0101210"), 1),
    ("empty description", lambda rs: rs[700].update(description=""), 1),
    ("undefined category", lambda rs: rs[100].update(category="E(5)"), 1),
    ("base rate not printed for the category", lambda rs: cat(rs, "E(0)").update(base_rate="7%"), 1),
    ("E(3) given the wrong date", lambda rs: cat(rs, "E(3)").update(end_date="2028-01-01"), 1),
    ("special goods shown as duty free", lambda rs: cat(rs, "SG").update(end_treatment="duty free"), 1),
    ("page out of range", lambda rs: rs[800].update(page="221"), 1),
    ("missing source_doc", lambda rs: rs[900].update(source_doc=""), 1),
    ("whole chapter removed", lambda rs: rs.__setitem__(slice(None), [r for r in rs if r["hs8"][:2] != "45"]), 1),
    ("source PDF altered", None, 1),
]


def run(case):
    name, fn, want = case
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        shutil.copytree(ROOT / "data", t / "data")
        (t / "source").mkdir()
        for p in (ROOT / "source").glob("*.pdf"):
            shutil.copy(p, t / "source") if fn is None else os.symlink(p, t / "source" / p.name)
        if fn is None:
            with open(next((t / "source").glob("*.pdf")), "ab") as fh:
                fh.write(b"x")
        else:
            rs = copy.deepcopy(ROWS)
            fn(rs)
            with open(t / "data/uae-schedule.csv", "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=list(ROWS[0])); w.writeheader(); w.writerows(rs)
        p = subprocess.run([sys.executable, "-I", str(ROOT / "scripts/validate.py"), str(t)], capture_output=True, text=True)
    first = next((l for l in p.stdout.splitlines() if l.startswith("FAIL")), p.stdout.strip() or p.stderr[-200:])
    return p.returncode == want and "Traceback" not in p.stderr, f"{name}: exit {p.returncode} | {first}"


with ThreadPoolExecutor(6) as ex:
    res = list(ex.map(run, CASES))
print("\n".join(m for _, m in res))
sys.exit(0 if all(ok for ok, _ in res) else 1)
