"""Components list (Gerätestückliste): CSV, table folios, and lookup for enriching drawing symbols."""
import csv, glob, json, os, textwrap

COLS = [("Anlage", "plant", 25, 125, 16), ("Ort", "location", 125, 185, 9), ("BMK", "bmk", 185, 250, 10),
        ("Pfad", "path", 250, 295, 6), ("Sach-Nr. EMCO", "part_no", 295, 395, 14),
        ("Technische Beschreibung", "description", 395, 900, 74), ("Bestell-Nr.", "order_no", 900, 1060, 22),
        ("Hersteller", "manufacturer", 1060, 1195, 22), ("Funktion", "function", 1195, 1535, 55)]
HEAD_Y, ROW0, ROWH, BOTTOM = 40, 70, 16, 985


def load(qetdir):
    rows = []
    for f in sorted(glob.glob(os.path.join(qetdir, "parts", "g*.json"))):
        d = json.load(open(f))
        for r in d.get("rows", []):
            r = dict(r); r["_page"] = d["pdf_page"]
            rows.append(r)
    return rows


def tag(r):
    b = r.get("bmk", "").strip()
    if b and not b.startswith("-"):
        b = "-" + b
    return (r.get("plant", "").strip() + b).replace(" ", "").upper()


def lookup(rows):
    m = {}
    for r in rows:
        m.setdefault(tag(r), []).append(r)
    return m


def element_info(entries):
    j = lambda k: " | ".join(dict.fromkeys(e.get(k, "").strip() for e in entries if e.get(k, "").strip()))
    out = {"machine_manufacturer_reference": j("part_no"), "designation": j("description"),
           "manufacturer": j("manufacturer"), "manufacturer_reference": j("order_no")}
    if j("function"):
        out["function"] = j("function")
    return {k: v for k, v in out.items() if v}


def write_csv(rows, path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["plant", "location", "bmk", "path", "part_no_emco", "description", "order_no", "manufacturer",
                    "function", "scan_page"])
        for r in rows:
            w.writerow([r.get(k, "") for k in ("plant", "location", "bmk", "path", "part_no", "description",
                                                "order_no", "manufacturer", "function")] + [r["_page"]])


def layout(rows):
    """Split into folios; each row may take several lines. Returns list of [(row, lines_by_key, nlines)]."""
    folios, cur, used = [], [], 0
    cap = (BOTTOM - ROW0) // ROWH
    for r in rows:
        lines = {k: (textwrap.wrap(str(r.get(k, "")), width) or [""]) for _, k, _, _, width in COLS}
        n = max(len(v) for v in lines.values())
        if used + n > cap and cur:
            folios.append(cur); cur, used = [], 0
        cur.append((r, lines, n)); used += n
    if cur:
        folios.append(cur)
    return folios


def folio_ops(entries, part, nparts, F="$f"):
    ops = [{"op": "set_folio", "folio": F, "property": "title",
            "value": f"Gerätestückliste / appliance list ({part + 1}/{nparts})"},
           {"op": "set_folio", "folio": F, "property": "filename", "value": "VMC301 Gerätestückliste 06.04.90 (scan p.10–24)"}]
    k = [0]
    def line(x1, y1, x2, y2, dotted=False):
        k[0] += 1
        o = [{"op": "add_shape", "folio": F, "shape": "line", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "id": f"l{k[0]}"}]
        if dotted:
            o.append({"op": "set_shape", "folio": F, "index": f"$l{k[0]}", "property": "line-style", "value": "dotted"})
        return o
    nl = sum(n for _, _, n in entries)
    yb = ROW0 + nl * ROWH
    x0, x1 = COLS[0][2], COLS[-1][3]
    for y in (HEAD_Y - 6, ROW0, yb):
        ops += line(x0, y, x1, y)
    for _, _, a, _, _ in COLS:
        ops += line(a, HEAD_Y - 6, a, yb)
    ops += line(x1, HEAD_Y - 6, x1, yb)
    for name, _, a, _, _ in COLS:
        ops.append({"op": "add_text", "folio": F, "text": name, "x": a + 3, "y": HEAD_Y - 2})
    y = ROW0
    for i, (r, lines, n) in enumerate(entries):
        if i:
            ops += line(x0, y, x1, y, True)
        for _, key, a, _, _ in COLS:
            t = "\n".join(lines[key]).strip()
            if t:
                ops.append({"op": "add_text", "folio": F, "text": t, "x": a + 3, "y": y - 1})
        y += n * ROWH
    return ops
