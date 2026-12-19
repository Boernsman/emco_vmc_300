#!/usr/bin/env python3
"""Validate a transcribed sheet JSON (see qet/TRANSCRIBE.md). Exit 1 on errors."""
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import elements as E

BOX_SIDES = {"n", "s", "e", "w"}
USER_TYPES = sorted(k for k in E.SYMBOLS if not k.endswith("_s") and k != "junction") + ["box"]


def pins_of(el):
    if el.get("type") == "box":
        return [p.get("name") for p in el.get("pins", [])]
    return E.terminal_names(el["type"])


def check(d):
    errs, warns = [], []
    for k in ("pdf_page", "sheet", "frame", "elements", "nets"):
        if k not in d:
            errs.append(f"missing top-level key {k}")
    if errs:
        return errs, warns
    f = d["frame"]
    for k in ("x1", "x8", "ytop", "ybottom"):
        if not isinstance(f.get(k), (int, float)):
            errs.append(f"frame.{k} missing/not a number")
    if not errs and not (f["x8"] - f["x1"] > 600 and f["ybottom"] - f["ytop"] > 400):
        errs.append("frame looks wrong (x8-x1 should be ~1290 px, ybottom-ytop ~970 px)")
    ids = {}
    for i, el in enumerate(d["elements"]):
        eid = el.get("id")
        if not eid:
            errs.append(f"element #{i} has no id"); continue
        if eid in ids:
            errs.append(f"duplicate id {eid}")
        ids[eid] = el
        t = el.get("type")
        if t not in USER_TYPES:
            errs.append(f"{eid}: unknown type {t!r} (allowed: {', '.join(USER_TYPES)})"); continue
        for k in ("x", "y"):
            if not isinstance(el.get(k), (int, float)):
                errs.append(f"{eid}: {k} missing")
        if el.get("rot", 0) not in (0, 90, 180, 270):
            errs.append(f"{eid}: rot must be 0/90/180/270")
        if t == "box":
            for k in ("w", "h"):
                if not isinstance(el.get(k), (int, float)) or el[k] <= 0:
                    errs.append(f"{eid}: box needs positive {k}")
            names = [p.get("name") for p in el.get("pins", [])]
            if len(names) != len(set(names)):
                errs.append(f"{eid}: duplicate pin names {names}")
            for p in el.get("pins", []):
                if p.get("side") not in BOX_SIDES:
                    errs.append(f"{eid}: pin {p.get('name')} bad side {p.get('side')}")
                if not isinstance(p.get("x"), (int, float)) or not isinstance(p.get("y"), (int, float)):
                    errs.append(f"{eid}: pin {p.get('name')} needs x,y")
        if "label" not in el:
            warns.append(f"{eid}: no label")
    used = set()
    for j, n in enumerate(d["nets"]):
        nodes = n.get("nodes", [])
        if len(nodes) < 2:
            errs.append(f"net #{j} has fewer than 2 nodes: {nodes}")
        for node in nodes:
            if ":" not in node:
                errs.append(f"net #{j}: bad node {node!r} (want id:pin)"); continue
            eid, pin = node.split(":", 1)
            if eid not in ids:
                errs.append(f"net #{j}: unknown element {eid!r}"); continue
            if pin not in pins_of(ids[eid]):
                errs.append(f"net #{j}: {eid} ({ids[eid]['type']}) has no pin {pin!r}; pins: {pins_of(ids[eid])}")
            used.add(eid)
    for eid, el in ids.items():
        if eid not in used:
            warns.append(f"{eid} ({el.get('type')} {el.get('label','')}) is not in any net")
    for i, t in enumerate(d.get("texts", [])):
        if not t.get("text") or not isinstance(t.get("x"), (int, float)) or not isinstance(t.get("y"), (int, float)):
            errs.append(f"text #{i} needs x, y, text")
    return errs, warns


if __name__ == "__main__":
    bad = 0
    for p in sys.argv[1:]:
        d = json.load(open(p))
        errs, warns = check(d)
        print(f"{p}: {len(d.get('elements', []))} elements, {len(d.get('nets', []))} nets, "
              f"{len(d.get('texts', []))} texts — {len(errs)} errors, {len(warns)} warnings")
        for e in errs:
            print("  ERROR", e)
        for w in warns:
            print("  warn ", w)
        bad |= bool(errs)
    sys.exit(1 if bad else 0)
