"""Terminal-plan folios: redraw each transcribed Klemmenplan page (qet/klemm/kNN.json) as a table
with real QElectroTech terminal elements, and register them in native terminal strips."""
import csv, re

# column boundaries (scene px) inside the 8x190 frame (x 20..1540)
COLS = [("Kabel / Ader", 25, 150), ("von  =Anlage+Ort-BMK:Anschl", 150, 425), ("Querverweis", 425, 560),
        ("Klemme", 560, 660), ("nach  =Anlage+Ort-BMK:Anschl", 660, 935), ("Ader / Kabel", 935, 1060),
        ("Bemerkung / Signal", 1060, 1535)]
TOP, HEAD_Y, ROW0, ROWH_T, BOTTOM = 30, 62, 92, 16, 975


def split_strip(strip):
    """'+1FL1-X2' -> ('', '+1FL1', 'X2'); '=1FA0.M1-X121.1' -> ('=1FA0.M1', '', 'X121.1')"""
    m = re.match(r'^(=[^+\-]*)?(\+[^\-]*)?-?(.*)$', strip.strip())
    inst, loc, name = (m.group(1) or ""), (m.group(2) or ""), (m.group(3) or strip)
    return inst, loc, name


def cable(r, side):
    return " ".join(x for x in (r.get("cable_" + side, ""), r.get("core_" + side, "")) if x)


def page_chunks(d, maxrows=None):
    maxrows = maxrows or (BOTTOM - ROW0) // ROWH_T
    rows = d["rows"]
    return [rows[i:i + maxrows] for i in range(0, max(len(rows), 1), maxrows)] or [[]]


def folio_ops(d, rows, part, nparts, strip_ref, F="$f", linked=None):
    """ops for one folio; strip_ref is the strip index (int) or '$id'. Returns (ops, terminal_ids)."""
    sh = d["sheet"]
    title = f"{d.get('kind', 'Anschlußleiste')} {d['strip']} – {sh.get('title_de', '')}"
    if sh.get("title_en"):
        title += " / " + sh["title_en"]
    if nparts > 1:
        title += f" ({part + 1}/{nparts})"
    ops = [{"op": "set_folio", "folio": F, "property": "title", "value": title},
           {"op": "set_folio", "folio": F, "property": "plant", "value": sh.get("plant", "")},
           {"op": "set_folio", "folio": F, "property": "locmach", "value": sh.get("location", "")},
           {"op": "set_folio", "folio": F, "property": "indexrev",
            "value": f"Bl. {sh.get('blatt', '')}" + (f" v. {sh['of']}" if sh.get("of") else "")},
           {"op": "set_folio", "folio": F, "property": "author", "value": f"{sh.get('drawn_by', '')} {sh.get('date', '')}".strip()},
           {"op": "set_folio", "folio": F, "property": "filename", "value": f"{sh.get('drawing_no', '')} (Klemmenplan scan p.{d['pdf_page']})"}]
    n = len(rows)
    yb = ROW0 + max(n, 1) * ROWH_T
    # frame + header
    def line(x1, y1, x2, y2, dashed=False, k=[0]):
        k[0] += 1
        o = [{"op": "add_shape", "folio": F, "shape": "line", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "id": f"ln{k[0]}"}]
        if dashed:
            o.append({"op": "set_shape", "folio": F, "index": f"$ln{k[0]}", "property": "line-style", "value": "dotted"})
        return o
    ops.append({"op": "add_text", "folio": F, "text": f"{d.get('kind', 'Anschlußleiste')}   {d['strip']}", "x": 600, "y": TOP - 4})
    x0, x1 = COLS[0][1], COLS[-1][2]
    for y in (HEAD_Y - 6, ROW0, yb):
        ops += line(x0, y, x1, y)
    for _, a, b in COLS:
        ops += line(a, HEAD_Y - 6, a, yb)
    ops += line(x1, HEAD_Y - 6, x1, yb)
    for name, a, b in COLS:
        ops.append({"op": "add_text", "folio": F, "text": name, "x": a + 4, "y": HEAD_Y - 2})
    tids = []
    prev_tid = None
    for i, r in enumerate(rows):
        y = ROW0 + i * ROWH_T
        cy = y + ROWH_T // 2
        if i:
            ops += line(x0, y, x1, y, dashed=True)
        def txt(t, col):
            if t:
                ops.append({"op": "add_text", "folio": F, "text": t, "x": COLS[col][1] + 4, "y": y - 1})
        txt(cable(r, "from"), 0); txt(r.get("from", ""), 1); txt(r.get("xref", ""), 2)
        txt(r.get("to", ""), 4); txt(cable(r, "to"), 5); txt(r.get("signal", ""), 6)
        if r.get("terminal"):
            tid = f"t{part}_{i}"
            inst, loc, name = split_strip(d["strip"])
            key = (d["strip"], r["terminal"])
            if linked and key in linked:
                # the real terminal is drawn in a circuit diagram: it goes into the strip; here only a marker
                ops += [{"op": "add_shape", "folio": F, "shape": "ellipse", "x1": 582, "y1": cy - 3, "x2": 588, "y2": cy + 3},
                        {"op": "add_text", "folio": F, "text": f"{name}:{r['terminal']}  → Folio {linked[key]['folio'] + 1}",
                         "x": 596, "y": y - 1}]
                tids.append((None, bool(r.get("bridge")), key))
                if r.get("bridge"):
                    ops += line(570, cy, 570, cy + ROWH_T)
                continue
            ops += [{"op": "add_element", "folio": F, "path": "common://emco/tb_term.elmt", "x": 585, "y": cy, "id": tid},
                    {"op": "set_label", "folio": F, "element": "$" + tid, "label": f"{name}:{r['terminal']}"},
                    {"op": "set_info", "folio": F, "element": "$" + tid, "key": "plant", "value": inst or sh.get("plant", "")},
                    {"op": "set_info", "folio": F, "element": "$" + tid, "key": "location", "value": loc or sh.get("location", "")}]
            if r.get("signal"):
                ops.append({"op": "set_info", "folio": F, "element": "$" + tid, "key": "function", "value": r["signal"]})
            tids.append((tid, bool(r.get("bridge")), key))
        if r.get("bridge"):
            ops += line(570, cy, 570, cy + ROWH_T)
    if d.get("notes") and part == nparts - 1:
        y = yb + 10
        for note in d["notes"][:4]:
            ops.append({"op": "add_text", "folio": F, "text": note, "x": 30, "y": y}); y += 14
    return ops, tids


def write_csv(pages, path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["strip", "terminal", "from", "xref", "to", "bridge_to_next", "signal",
                    "cable_from", "core_from", "cable_to", "core_to", "plant", "location", "scan_page"])
        for d in pages:
            for r in d["rows"]:
                w.writerow([d["strip"], r.get("terminal", ""), r.get("from", ""), r.get("xref", ""), r.get("to", ""),
                            "x" if r.get("bridge") else "", r.get("signal", ""), r.get("cable_from", ""),
                            r.get("core_from", ""), r.get("cable_to", ""), r.get("core_to", ""),
                            d["sheet"].get("plant", ""), d["sheet"].get("location", ""), d["pdf_page"]])


def build_index(pages):
    """strip -> set of terminal numbers, for resolving schematic labels."""
    idx = {}
    for d in pages:
        for r in d["rows"]:
            if r.get("terminal"):
                idx.setdefault(d["strip"], {}).setdefault(r["terminal"], r)
    return idx


def resolve(label, plant, location, idx):
    """Schematic terminal label ('-X10:25', '+1FL1-X2:30', '=1FA1.C1-X11:3') -> (strip, number) or None."""
    if not label or ":" not in label:
        return None
    lab = label.strip().rstrip("?")
    m = re.match(r"^(=[^+\-]*)?(\+[^\-]*)?-([^:]+):(.+)$", lab)
    if not m:
        m = re.match(r"^()()([^:]+):(.+)$", lab)
        if not m:
            return None
    pl, loc, name, num = m.group(1) or "", m.group(2) or "", m.group(3), m.group(4).strip()
    cands = []
    if pl or loc:
        cands.append(f"{pl}{loc}-{name}")
        if loc: cands.append(f"{loc}-{name}")
        if pl: cands.append(f"{pl}-{name}")
    else:
        cands += [f"{location}-{name}", f"{plant}-{name}"]
    for c in cands:
        if c in idx and num in idx[c]:
            return (c, num)
    return None
