#!/usr/bin/env python3
"""Validate a transcribed terminal-plan page (see qet/KLEMMEN.md)."""
import json, sys

KEYS = {"terminal", "from", "xref", "to", "bridge", "signal", "cable_from", "core_from", "cable_to", "core_to"}


def check(d):
    errs, warns = [], []
    for k in ("pdf_page", "strip", "sheet", "rows"):
        if k not in d:
            errs.append(f"missing {k}")
    if errs:
        return errs, warns
    if not d["strip"]:
        errs.append("strip designation empty")
    for k in ("plant", "blatt"):
        if not d["sheet"].get(k):
            warns.append(f"sheet.{k} empty")
    if not d["rows"]:
        warns.append("no rows")
    for i, r in enumerate(d["rows"]):
        bad = set(r) - KEYS
        if bad:
            errs.append(f"row {i}: unknown keys {sorted(bad)}")
        if "bridge" in r and not isinstance(r["bridge"], bool):
            errs.append(f"row {i}: bridge must be true/false")
        if not any(str(r.get(k, "")).strip() for k in KEYS - {"bridge"}):
            errs.append(f"row {i}: empty row")
        if i == 0 and not r.get("terminal"):
            warns.append("first row has no terminal number")
        if r.get("bridge") and i == len(d["rows"]) - 1:
            warns.append(f"row {i}: bridge on last row (continues on next page?)")
    return errs, warns


if __name__ == "__main__":
    bad = 0
    for p in sys.argv[1:]:
        d = json.load(open(p))
        e, w = check(d)
        print(f"{p}: strip {d.get('strip')}, {len(d.get('rows', []))} rows — {len(e)} errors, {len(w)} warnings")
        for x in e: print("  ERROR", x)
        for x in w: print("  warn ", x)
        bad |= bool(e)
    sys.exit(1 if bad else 0)
