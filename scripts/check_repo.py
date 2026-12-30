#!/usr/bin/env python3
"""Repository checks: fail loudly when the data or the documentation drifts."""
import csv, hashlib, json, os, re, sys

FAILS = []
def check(name, condition, detail=""):
    if condition:
        print(f"ok   {name}")
    else:
        FAILS.append(f"{name}: {detail}")
        print(f"FAIL {name}: {detail}")

def rows(path):
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        return list(csv.DictReader(f))

def header(path):
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        return next(csv.reader(f))


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def p(*a): return os.path.join(ROOT, *a)

manifest = rows(p("Data", "_manifest.csv"))
check("manifest lists 14 tables", len(manifest) == 14, str(len(manifest)))
total = 0
for m in manifest:
    path = p("Data", m["file"])
    if not os.path.exists(path):
        check(f"file {m['file']}", False, "missing"); continue
    data = open(path, "rb").read()
    digest = hashlib.sha256(data).hexdigest()
    check(f"hash {m['file']}", digest == m["sha256"], "file changed since export")
    with open(path, newline="", encoding="utf-8") as f:
        n = sum(1 for _ in f) - 1
    check(f"rows {m['file']}", n == int(m["rows"]), f"manifest {m['rows']}, file {n}")
    total += n
check("total rows 131,742", total == 131742, str(total))
check("RLS script", os.path.exists(p("SQL", "07_rls.sql")))
check("RLS expressions", os.path.exists(p("PowerBI", "DAX", "RLS_Roles.dax")))
for doc in ("Docs/DATA_SOURCE.md", "Docs/DATA_QUALITY_CHECKS.md", "Docs/RUNBOOK.md", "Docs/ARCHITECTURE.svg",
            "Docs/CODE_REVIEW.md"):
    check(f"doc {doc}", os.path.exists(p(doc)))
sys.exit(1 if FAILS else 0)
