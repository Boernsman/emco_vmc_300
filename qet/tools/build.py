#!/usr/bin/env python3
"""Build the QElectroTech project from transcribed sheets (qet/pages/pNN.json).

Usage: python3 qet/tools/build.py [--only 46,47] [--out qet/VMC300.qet] [--no-scans]

Runs QElectroTech's own scripting through the qet_mcp.py that ships with the app, so the
project file is written by QElectroTech itself.
"""
import argparse, glob, json, os, re, subprocess, sys, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
QETDIR = os.path.dirname(HERE)
ROOT = os.path.dirname(QETDIR)
sys.path.insert(0, HERE)
import elements as E
from check_page import check
import klemm as KL
import parts as PT
from check_klemm import check as check_klemm

MCP = "/Applications/qelectrotech.app/Contents/Resources/mcp/qet_mcp.py"
ELEMDIR = os.path.join(QETDIR, "elements")
BOXDIR = os.path.join(ELEMDIR, "emco", "boxes")
BUILD = os.path.join(QETDIR, "build")

# QElectroTech folio frame: 8 columns x 190 px, 6 rows x 170 px, headers 20 px
COLW, NCOL, ROWH, NROW, HDR = 190, 8, 160, 6, 20
PARTS = {}
KIDX = {}
SCH_TERMS = {}     # (strip, number) -> {folio, uuid} of the terminal drawn in a circuit diagram          # terminal-plan index: strip -> {terminal number: row}
MASTER_TYPES = {"coil", "coil_timer", "cb3", "mpcb3", "ol3"}
SLAVE_TYPES = {"no", "nc", "co", "no_power3"}
# symbol centre relative to element origin
CENTRE = {"motor3": (0, 10), "motor_dc": (0, 10), "motor1": (0, 10), "fan": (0, 10), "tacho": (0, 10),
          "pe": (0, -5), "gnd": (0, -5)}


def env():
    e = dict(os.environ)
    e["QET_ENABLE_SCRIPTING"] = "1"
    e["QET_MCP_WORKSPACE"] = ROOT
    e["QET_SCRIPT_TIMEOUT_MS"] = "600000"
    return e


def mcp(tool, args, timeout=900):
    p = subprocess.run(["python3", MCP, "--call", tool, "-"], input=json.dumps(args), capture_output=True,
                       text=True, env=env(), timeout=timeout)
    try:
        return json.loads(p.stdout)
    except Exception:
        raise RuntimeError(f"{tool} failed: {p.stdout[-2000:]} {p.stderr[-2000:]}")


def snap(v, g=10):
    return int(round(v / g) * g)


class Mapper:
    def __init__(self, fr):
        self.sx = (NCOL - 1) * COLW / float(fr["x8"] - fr["x1"])
        self.sy = NROW * ROWH / float(fr["ybottom"] - fr["ytop"])
        self.fr = fr

    def x(self, x):
        return HDR + (x - self.fr["x1"]) * self.sx

    def y(self, y):
        return HDR + (y - self.fr["ytop"]) * self.sy


def full_tag(label, plant):
    if not label:
        return ""
    lab = label.strip()
    if lab.startswith("="):
        return lab
    if lab.startswith("-"):
        return plant + lab
    return plant + "-" + lab


def master_key(label, plant):
    t = full_tag(label, plant)
    return t.split(":")[0].replace(" ", "").upper()


def term_uuid(seed, name, x, y):
    return E.uid(seed + name + str(x) + str(y))


def make_box(page, el, m):
    """Write a box .elmt for this element; return (path, origin(x,y), {pin: uuid})."""
    x0, y0 = snap(m.x(el["x"])), snap(m.y(el["y"]))
    w = max(20, snap(el["w"] * m.sx))
    h = max(20, snap(el["h"] * m.sy))
    pins, used = [], set()
    for p in el.get("pins", []):
        s = p["side"]
        if s in "ns":
            off = snap(m.x(p["x"]) - x0)
            off = min(max(off, 0), w)
        else:
            off = snap(m.y(p["y"]) - y0)
            off = min(max(off, 0), h)
        while (s, off) in used:
            off += 10
            if s in "ns" and off > w:
                w += 10
            if s in "we" and off > h:
                h += 10
        used.add((s, off))
        pins.append({"name": p["name"], "side": s, "offset": off})
    key = f"p{page:02d}_{el['id']}"
    xml = E.box_element(key, w, h, pins, el.get("text", ""), el.get("dashed", False), el.get("symbol"))
    os.makedirs(BOXDIR, exist_ok=True)
    with open(os.path.join(BOXDIR, key + ".elmt"), "w") as f:
        f.write(xml)
    seed = "emco-box-" + key
    tu = {}
    for p in pins:
        o, s = p["offset"], p["side"]
        tx, ty = {"n": (o, -10), "s": (o, h + 10), "w": (-10, o), "e": (w + 10, o)}[s]
        tu[p["name"]] = term_uuid(seed, p["name"], tx, ty)
    return f"common://emco/boxes/{key}.elmt", (x0, y0), tu


def sym_uuids(key):
    seed = "emco-" + key
    return {n: term_uuid(seed, n, x, y) for x, y, o, n in E.SYMBOLS[key]["terms"]}


def page_ops(d, masters):
    """Return (ops, meta) for one sheet. Folio is referenced as $f."""
    page = d["pdf_page"]
    sh = d["sheet"]
    plant = sh.get("plant", "")
    m = Mapper(d["frame"])
    F = "$f"
    title = sh.get("title_de", "")
    if sh.get("title_en"):
        title += " / " + sh["title_en"]
    ops = [{"op": "add_folio", "id": "f"},
           {"op": "set_folio_border", "folio": F, "property": "preset", "value": "a3-landscape"},
           {"op": "set_folio_border", "folio": F, "property": "columns", "value": str(NCOL)},
           {"op": "set_folio_border", "folio": F, "property": "column-width", "value": str(COLW)},
           {"op": "set_folio_border", "folio": F, "property": "rows", "value": str(NROW)},
           {"op": "set_folio_border", "folio": F, "property": "row-height", "value": str(ROWH)},
           {"op": "set_folio", "folio": F, "property": "title", "value": title},
           {"op": "set_folio", "folio": F, "property": "plant", "value": plant},
           {"op": "set_folio", "folio": F, "property": "locmach", "value": sh.get("location", "")},
           {"op": "set_folio", "folio": F, "property": "indexrev", "value": f"Bl. {sh.get('blatt','')}"
                                                                          + (f" v. {sh['of']}" if sh.get("of") else "")},
           {"op": "set_folio", "folio": F, "property": "author", "value": f"{sh.get('drawn_by','')} {sh.get('date','')}".strip()},
           {"op": "set_folio", "folio": F, "property": "filename", "value": f"{sh.get('drawing_no','')} (scan p.{page})"},
           ]
    meta = {"page": page, "elements": {}, "plant": plant}
    tmap = {}
    for el in d["elements"]:
        t = el["type"]
        eid = el["id"]
        label = el.get("label", "") or ""
        rot = el.get("rot", 0) or 0
        kl = None
        if t in ("pin", "terminal") and KIDX:
            kl = KL.resolve(label, plant, sh.get("location", ""), KIDX)
            if kl:
                t = "terminal"          # a terminal of a strip in the terminal plans -> real terminal element
        if t == "box":
            path, (x0, y0), tu = make_box(page, el, m)
        else:
            key = t
            if t in SLAVE_TYPES:
                key = t if master_key(label, plant) in masters else t + "_s"
            cx, cy = CENTRE.get(t, (0, 0))
            if rot == 90:
                cx, cy = -cy, cx
            elif rot == 180:
                cx, cy = -cx, -cy
            elif rot == 270:
                cx, cy = cy, -cx
            x0, y0 = snap(m.x(el["x"]) - cx), snap(m.y(el["y"]) - cy)
            path = f"common://emco/{key}.elmt"
            tu = sym_uuids(key)
        tmap[eid] = tu
        ops.append({"op": "add_element", "folio": F, "path": path, "x": x0, "y": y0, "id": "e_" + eid})
        if rot:
            ops.append({"op": "rotate_element", "folio": F, "element": "$e_" + eid, "angle": rot})
        if label:
            ops.append({"op": "set_label", "folio": F, "element": "$e_" + eid, "label": label})
        if el.get("comment"):
            ops.append({"op": "set_info", "folio": F, "element": "$e_" + eid, "key": "comment", "value": el["comment"]})
        if t == "box" and el.get("text"):
            ops.append({"op": "set_info", "folio": F, "element": "$e_" + eid, "key": "description",
                        "value": el["text"].replace("\n", " ")})
        tag = full_tag(label, plant)
        if tag and PARTS and t not in SLAVE_TYPES and t not in ("ref", "pin", "terminal"):
            ent = PARTS.get(tag.split(":")[0].replace(" ", "").upper())
            if ent:
                for k_, v_ in PT.element_info(ent).items():
                    ops.append({"op": "set_info", "folio": F, "element": "$e_" + eid, "key": k_, "value": v_})
                meta.setdefault("matched", set()).add(tag.split(":")[0].replace(" ", "").upper())
        if tag:
            pl = tag.split("-")[0] if tag.startswith("=") else plant
            ops.append({"op": "set_info", "folio": F, "element": "$e_" + eid, "key": "plant", "value": pl})
        if sh.get("location"):
            ops.append({"op": "set_info", "folio": F, "element": "$e_" + eid, "key": "location", "value": sh["location"]})
        meta["elements"][eid] = {"type": t, "label": label, "key": master_key(label, plant) if label else "", "kl": kl}
        if kl:
            row = KIDX[kl[0]][kl[1]]
            if row.get("signal"):
                ops.append({"op": "set_info", "folio": F, "element": "$e_" + eid, "key": "function", "value": row["signal"]})
            ft = " / ".join(x for x in (row.get("from", ""), row.get("to", "")) if x)
            if ft:
                ops.append({"op": "set_info", "folio": F, "element": "$e_" + eid, "key": "description", "value": ft})
    # crowded rows of pins/terminals/refs: print their labels vertically, as the originals do
    small = [el for el in d["elements"] if el.get("label") and (el["type"] in ("pin", "terminal")
             or (el["type"] == "ref" and (el.get("rot", 0) or 0) in (90, 270)))]
    for el in small:
        crowded = False
        for o in small:
            if o is el:
                continue
            dx = abs(m.x(o["x"]) - m.x(el["x"])); dy = abs(m.y(o["y"]) - m.y(el["y"]))
            if dy < 25 and dx < 6 * len(el["label"]) + 12:
                crowded = True; break
        if crowded:
            eid = "$e_" + el["id"]
            # text rotation is relative to the element's: all read bottom-to-top on the sheet.
            # A rotated arrow gets its label past its tip (local x along the arrow).
            rot = (el.get("rot", 0) or 0) % 360
            if el["type"] == "ref" and rot == 90:          # pointing down: label below, anchored at its foot
                tr, tx, ty = 180, 26 + int(LABEL_CH_W * len(el["label"])), 10
            elif el["type"] == "ref" and rot == 270:       # pointing up: label above
                tr, tx, ty = 0, 10, -10
            else:
                tr, tx, ty = 270, 3, -12
            ops += [{"op": "set_element_text", "folio": F, "element": eid, "index": 0, "property": "rotation", "value": str(tr)},
                    {"op": "set_element_text", "folio": F, "element": eid, "index": 0, "property": "x", "value": str(tx)},
                    {"op": "set_element_text", "folio": F, "element": eid, "index": 0, "property": "y", "value": str(ty)}]
    done = set()
    for n in d["nets"]:
        nodes = n["nodes"]
        for a, b in zip(nodes, nodes[1:]):
            ea, pa = a.split(":", 1)
            eb, pb = b.split(":", 1)
            if ea == eb and pa == pb:
                continue
            k = tuple(sorted([a, b]))
            if k in done:
                continue
            done.add(k)
            ops.append({"op": "add_conductor", "folio": F, "from": "$e_" + ea, "from_terminal": tmap[ea][pa],
                        "to": "$e_" + eb, "to_terminal": tmap[eb][pb]})
    for i, o in enumerate(d.get("outlines", [])):
        x1, y1 = snap(m.x(o["x"])), snap(m.y(o["y"]))
        x2, y2 = snap(m.x(o["x"] + o["w"])), snap(m.y(o["y"] + o["h"]))
        ops.append({"op": "add_shape", "folio": F, "shape": "rectangle", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "id": f"sh{i}"})
        if o.get("dashed", True):
            ops.append({"op": "set_shape", "folio": F, "index": f"$sh{i}", "property": "line-style", "value": "dashed"})
        if o.get("label"):
            ops.append({"op": "add_text", "folio": F, "text": o["label"], "x": x1 - 30, "y": y1 - 2})
    for t in d.get("texts", []):
        tx, ty, txt = snap(m.x(t["x"]), 1), snap(m.y(t["y"]), 1), t["text"]
        if tx > HDR + (NCOL - 1) * COLW - 30:
            tx = min(tx, HDR + (NCOL - 1) * COLW + 6)
            if len(txt) > 27:
                txt = wrap(txt.replace(" / ", "\n"), 28)
        # notes from the scan's title block area (e.g. "OP. F5Z 150") stay above QElectroTech's title block
        ty = min(ty, HDR + NROW * ROWH - 4 - 14 * (txt.count("\n") + 1))
        ops.append({"op": "add_text", "folio": F, "text": txt, "x": tx, "y": ty})
    # a ref whose label repeats a free text of the sheet ("siehe Blatt ...") needs no label of its own
    free = {t["text"] for t in d.get("texts", [])}
    ops = [o for o in ops if not (o["op"] == "set_label" and o["label"] in free
                                  and meta["elements"].get(o["element"][3:], {}).get("type") == "ref")]
    declutter(ops)
    return ops, meta


CH_W, LINE_H = 5.6, 14          # scene px per character / per text line (QET default text font)
LABEL_CH_W = 4.9                # scene px per character of a 7 pt element label


def declutter(ops):
    """Move free texts down until no two of them overlap (wrapped legends, stacked notes)."""
    texts = sorted((o for o in ops if o["op"] == "add_text"), key=lambda o: (o["y"], o["x"]))
    placed = []
    for o in texts:
        lines = o["text"].split("\n")
        w = CH_W * max(len(l) for l in lines)
        h = LINE_H * len(lines)
        moved = True
        while moved:
            moved = False
            for (x, y, pw, ph) in placed:
                if o["x"] < x + pw and x < o["x"] + w and o["y"] < y + ph - 2 and y < o["y"] + h - 2:
                    o["y"] = y + ph
                    moved = True
        placed.append((o["x"], o["y"], w, h))


def run_edit(project, output, ops, label):
    """Run qet_edit; on a failing op drop it and retry. Returns (result, dropped)."""
    dropped = []
    ops = list(ops)
    for attempt in range(60):
        r = mcp("qet_edit", {"project": project, "output": output, "overwrite": True,
                             "elements_dir": ELEMDIR, "operations": ops, "timeout": 900})
        if not r.get("ok", False) and not r.get("operations"):
            raise RuntimeError(f"{label}: {json.dumps(r)[:3000]}")
        bad = [o for o in r.get("operations", []) if not o.get("succeeded", False)]
        if not bad and not r.get("stopped_early"):
            return r, dropped
        i = bad[0]["index"] if bad else len(r["operations"])
        op = ops[i]
        if op["op"] in ("add_folio",):
            raise RuntimeError(f"{label}: essential op failed: {bad[0]}")
        dropped.append({"op": op, "why": bad[0] if bad else "stopped"})
        # drop dependants of a failed creator
        rid = op.get("id")
        ops = [o for j, o in enumerate(ops) if j != i and not (rid and json.dumps(o).find('"$' + rid + '"') >= 0)]
    raise RuntimeError(f"{label}: too many failures")


def wrap(txt, width):
    out = []
    for line in txt.split("\n"):
        cur = ""
        for w in line.split(" "):
            if cur and len(cur) + 1 + len(w) > width:
                out.append(cur); cur = "  " + w
            else:
                cur = (cur + " " + w) if cur else w
        out.append(cur)
    return "\n".join(out)


SCAN_GROUPS = [
    # (title prefix, image files, folio title per page)
    ("Anordnungsplan / layout", [("doc", n) for n in range(25, 31)]),
]
APPENDIX_GROUPS = [
    ("Anhang A – Deckblatt, Änderungen, Blattverzeichnis, Geräteliste (Scan)", [("doc", n) for n in range(1, 25)]),
    ("Anhang B – Klemmenpläne / terminal diagrams (Scan)", [("klemm", n) for n in range(1, 79)]),
]


def is_blank(kn):
    path = os.path.join(QETDIR, "scans", "img", f"{kn[0]}-{kn[1]:02d}.png")
    out = subprocess.run(["magick", path, "-format", "%[fx:mean]", "info:"], capture_output=True, text=True).stdout
    return float(out or 0) > 0.995


def image_size(path):
    out = subprocess.run(["magick", "identify", "-format", "%w %h", path], capture_output=True, text=True).stdout
    w, h = out.split()
    return int(w), int(h)


def scan_folio_ops(kind, n, title, k):
    path = os.path.join(QETDIR, "scans", "img", f"{kind}-{n:02d}.png")
    W, H = image_size(path)
    aw, ah = NCOL * COLW - 10, NROW * ROWH - 10
    s = min(aw / W, ah / H)
    X = HDR + (NCOL * COLW - W * s) / 2
    Y = HDR + (NROW * ROWH - H * s) / 2
    px, py = X - W / 2 * (1 - s), Y - H / 2 * (1 - s)
    src = "BRN3C2AF484E5BC_000596.pdf" if kind == "doc" else "BRN3C2AF484E5BC_000518.pdf"
    F = f"$f{k}"
    return [{"op": "add_folio", "id": f"f{k}"}] + border_ops(F) + [
            {"op": "set_folio", "folio": F, "property": "title", "value": title},
            {"op": "set_folio", "folio": F, "property": "filename", "value": f"Scan {src} p.{n}"},
            {"op": "add_image", "folio": F, "file": path, "x": round(px, 2), "y": round(py, 2), "id": f"im{k}"},
            {"op": "scale_image", "folio": F, "index": f"$im{k}", "factor": round(s, 5)}]


def border_ops(F):
    return [{"op": "set_folio_border", "folio": F, "property": "columns", "value": str(NCOL)},
            {"op": "set_folio_border", "folio": F, "property": "column-width", "value": str(COLW)},
            {"op": "set_folio_border", "folio": F, "property": "rows", "value": str(NROW)},
            {"op": "set_folio_border", "folio": F, "property": "row-height", "value": str(ROWH)}]


def add_scan_group(cur, title, pages, tag, batch=26):
    for i in range(0, len(pages), batch):
        ops = []
        for j, (kind, n) in enumerate(pages[i:i + batch]):
            ops += scan_folio_ops(kind, n, f"{title} – S. {n}", j)
        nxt = os.path.join(BUILD, f"stage_{tag}_{i:03d}.qet")
        run_edit(cur, nxt, ops, f"scans {tag} {i}")
        cleanup(cur)
        cur = nxt
    return cur


def cleanup(path):
    if os.path.basename(path).startswith("stage_") and os.path.exists(path):
        os.remove(path)


def cover_ops(pages, n_layout):
    F = "$f"
    first = 2 + n_layout
    lines = [
        "EMCO VMC 300  –  Elektrische Dokumentation / Electrical documentation",
        "Steuerung / control: SINUMERIK 810 M  ·  Zeichnungs-Nr. VMC300/810M/ST/D  ·  Stand 90/09 V6",
        "",
        "Unabhängig neu gezeichnet in QElectroTech nach der EMCO-Dokumentation (nicht von EMCO).",
        "Redrawn in QElectroTech from the paper scans. Bei Abweichungen gilt das Original / the original prevails.",
        "",
        "Inhalt / contents:",
        f"  Folio 1          Deckblatt / cover",
        f"  Folio 2–{1 + n_layout}        Anordnungspläne (Scan) / arrangement drawings (scan)" if n_layout else "",
        f"  Folio {first}–{first + len(pages) - 1}      Übersichts- und Stromlaufpläne, neu gezeichnet / circuit diagrams, redrawn",
        f"  danach / then   Retrofit-Entwurf (=1FA0.F1…F4, =1FA0.G1): Sicherheitskreis, Versorgung, Mesa-I/O / retrofit draft",
        f"                  Gerätestückliste (neu) / components list, redrawn",
        f"                  Klemmenpläne, neu gezeichnet (mit QElectroTech-Klemmleisten) / terminal plans, redrawn",
        (f"                  Anhang A: Blattverzeichnis, Geräteliste (Scan)  ·  Anhang B: Klemmenpläne (Original-Scan)"
         if n_layout else "                  Die Original-Scans sind nicht enthalten / the original scans are not included."),
        "",
        "Kennzeichnung wie Original: =Anlage (plant)  +Ort (location)  -Betriebsmittel (device).",
        "Spalten 1–7 = Strompfade des Originals, Spalte 8 = Legende. Querverweise Spule↔Kontakt automatisch (QElectroTech).",
    ]
    ops = [{"op": "add_folio", "id": "f"}] + border_ops(F) + [
        {"op": "set_folio", "folio": F, "property": "title", "value": "Deckblatt / cover"}]
    y = 120
    for ln in lines:
        if ln:
            ops.append({"op": "add_text", "folio": F, "text": ln, "x": 120, "y": y})
        y += 26
    return ops


TB_NAME = "EMCO VMC300"


def titleblock_xml():
    def field(name, row, col, label, value, rowspan=None, align="left", show=True):
        rs = f' rowspan="{rowspan}"' if rowspan else ""
        return (f'<field valign="center" row="{row}" col="{col}"{rs} hadjust="true" name="{name}" '
                f'displaylabel="{"true" if show else "false"}" align="{align}">'
                f'<value><translation lang="en">{value}</translation></value>'
                f'<label><translation lang="en">{label}</translation></label></field>')
    g = ('<grid cols="t13%;r100%;t11%;t11%;t17%;t9%;" rows="22;22;">'
         + field("author", 0, 0, "Bearb.", "%author")
         + field("proj", 1, 0, "Projekt", "EMCO VMC 300 / 810M")
         + field("title", 0, 1, "Titel", "%title", 2, "center", False)
         + field("plant", 0, 2, "Anlage =", "%plant")
         + field("locmach", 1, 2, "Ort +", "%locmach")
         + field("indexrev", 0, 3, "Original", "%indexrev")
         + field("date", 1, 3, "Datum", "%date")
         + field("filename", 0, 4, "Zeichn.-Nr.", "%filename", 2)
         + field("folio", 0, 5, "Folio", "%{folio-id} / %{folio-total}", 2, "center")
         + '</grid>')
    return f'<titleblocktemplate name="{TB_NAME}"><information>EMCO VMC300 redraw</information><logos/>{g}</titleblocktemplate>'


def apply_titleblock(path):
    s = open(path, encoding="utf-8").read()
    tb = titleblock_xml()
    if "<titleblocktemplates>" in s:
        s = s.replace("<titleblocktemplates>", "<titleblocktemplates>" + tb, 1)
    else:
        s = s.replace("<properties/>", "<properties/>\n    <titleblocktemplates>" + tb + "</titleblocktemplates>", 1)
    s = re.sub(r'<diagram (?![^>]*titleblocktemplate=)', f'<diagram titleblocktemplate="{TB_NAME}" titleblocktemplateCollection="embedded" ', s)
    open(path, "w", encoding="utf-8").write(s)


def write_review(report, path):
    L = ["# VMC300 redraw – review list", "",
         "Items the transcription flagged as uncertain, per folio. Check them against the scan",
         "(the scan page is named in each folio's title block, field Zeichn.-Nr.).", ""]
    for p in report["pages"]:
        sh = p["sheet"]
        L.append(f"## Folio {p['folio']} – {sh.get('plant','')} {sh.get('location','')} Bl. {sh.get('blatt','')} – "
                 f"{sh.get('title_de','')} (scan p.{p['page']})")
        for u in p.get("uncertain", []) or ["(nothing flagged)"]:
            L.append(f"- {u}")
        for d in p.get("dropped", []):
            L.append(f"- BUILD: op dropped: `{json.dumps(d['op'])[:160]}`")
        L.append("")
    if report.get("parts", {}).get("unmatched"):
        L += ["# Gerätestückliste: Einträge ohne Symbol in den Stromlaufplänen", "",
              "Tags from the components list that no redrawn symbol carries (often devices drawn only as text,",
              "or a misread tag on one side):", ""]
        L += [f"- {t}" for t in report["parts"]["unmatched"]] + [""]
    if report.get("klemm"):
        L += ["# Klemmenpläne / terminal plans", ""]
        for k in report["klemm"]:
            if not k["uncertain"] and not k["dropped"]:
                continue
            L.append(f"## {k['strip']} (Klemmenplan scan p.{k['page']})")
            for u in k["uncertain"]:
                L.append(f"- {u}")
            for d in k["dropped"]:
                L.append(f"- BUILD: op dropped: `{json.dumps(d['op'])[:160]}`")
            L.append("")
    open(path, "w").write("\n".join(L))


def load_klemm():
    pages = []
    for f in sorted(glob.glob(os.path.join(QETDIR, "klemm", "k*.json"))):
        d = json.load(open(f))
        e, _ = check_klemm(d)
        if e:
            print(f"SKIP {f}: {e[0]}")
            continue
        pages.append(d)
    return pages


def add_terminal_plans(cur, report, pages):
    if not pages:
        return cur
    KL.write_csv(pages, os.path.join(QETDIR, "VMC300_Klemmenplan.csv"))
    # 1) create every strip once
    strips = []
    for d in pages:
        if d["strip"] not in strips:
            strips.append(d["strip"])
    ops = []
    for i, st in enumerate(strips):
        inst, loc, name = KL.split_strip(st)
        ops.append({"op": "add_terminal_strip", "installation": inst, "location": loc, "name": name, "id": f"s{i}"})
    nxt = os.path.join(BUILD, "stage_strips.qet")
    r, _ = run_edit(cur, nxt, ops, "strips")
    ids = results_by_id(r)
    sidx = {st: ids.get(f"s{i}") for i, st in enumerate(strips)}
    cleanup(cur); cur = nxt
    count = {st: 0 for st in strips}       # terminals added per strip (listing index)
    bridges = {st: [] for st in strips}
    pending = {}                           # strip -> index of terminal waiting for its bridge partner
    report["klemm"] = []
    for d in pages:
        st = d["strip"]
        chunks = KL.page_chunks(d)
        for part, rows in enumerate(chunks):
            ops = [{"op": "add_folio", "id": "f"}] + border_ops("$f")
            fops, tids = KL.folio_ops(d, rows, part, len(chunks), sidx[st], linked=SCH_TERMS)
            ops += fops
            for tid, br, key in tids:
                if sidx[st] is not None:
                    if tid is None:
                        sch = SCH_TERMS[key]
                        if sch.get("in_strip"):
                            continue    # terminal number printed twice in the plan: already in the strip
                        sch["in_strip"] = True
                        ops.append({"op": "add_to_strip", "strip": sidx[st], "folio": sch["folio"], "element": sch["uuid"]})
                        report.setdefault("linked_terminals", 0); report["linked_terminals"] += 1
                    else:
                        ops.append({"op": "add_to_strip", "strip": sidx[st], "folio": "$f", "element": "$" + tid})
                k = count[st]; count[st] += 1
                if st in pending:
                    bridges[st].append([pending.pop(st), k])
                if br:
                    pending[st] = k
            nxt = os.path.join(BUILD, f"stage_k{d['pdf_page']:02d}_{part}.qet")
            r, dropped = run_edit(cur, nxt, ops, f"klemm p{d['pdf_page']}")
            report["klemm"].append({"page": d["pdf_page"], "strip": st, "rows": len(rows), "dropped": dropped,
                                    "uncertain": d.get("uncertain", []) if part == 0 else []})
            print(f"klemm p{d['pdf_page']} {st}: {len(rows)} rows, {len(dropped)} dropped", flush=True)
            cleanup(cur); cur = nxt
    bops = []
    for st, pairs in bridges.items():
        for a_, b_ in pairs:
            if sidx[st] is not None:
                bops.append({"op": "bridge_terminals", "strip": sidx[st], "indices": [a_, b_]})
    if bops:
        nxt = os.path.join(BUILD, "stage_bridges.qet")
        r, dropped = run_edit(cur, nxt, bops, "bridges")
        report["bridges"] = {"requested": len(bops), "dropped": len(dropped)}
        print(f"bridges: {len(bops)} requested, {len(dropped)} dropped")
        cleanup(cur); cur = nxt
    return cur


def add_parts_folios(cur, rows):
    fol = PT.layout(rows)
    for i, entries in enumerate(fol):
        ops = [{"op": "add_folio", "id": "f"}] + border_ops("$f") + PT.folio_ops(entries, i, len(fol))
        nxt = os.path.join(BUILD, f"stage_parts{i:02d}.qet")
        r, dropped = run_edit(cur, nxt, ops, f"parts {i}")
        print(f"parts folio {i+1}/{len(fol)}: {len(entries)} entries, {len(dropped)} dropped", flush=True)
        cleanup(cur); cur = nxt
    return cur


def results_by_id(r):
    return {o["id"]: o.get("result") for o in r.get("operations", []) if o.get("id")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--out", default=os.path.join(QETDIR, "VMC300.qet"))
    ap.add_argument("--no-scans", action="store_true")
    ap.add_argument("--no-klemm", action="store_true")
    ap.add_argument("--no-retrofit", action="store_true")
    ap.add_argument("--no-textlayout", action="store_true")
    a = ap.parse_args()
    os.makedirs(BUILD, exist_ok=True)
    E.write_library(ELEMDIR)
    if os.path.isdir(BOXDIR):
        shutil.rmtree(BOXDIR)
    os.makedirs(BOXDIR)
    with open(os.path.join(BOXDIR, "qet_directory"), "w") as f:
        f.write(E.DIR_XML.format("Device boxes"))
    files = sorted(glob.glob(os.path.join(QETDIR, "pages", "p*.json")))
    if not a.no_retrofit:
        files += sorted(glob.glob(os.path.join(QETDIR, "retrofit", "r*.json")))
    if a.only:
        want = {int(x) for x in a.only.split(",")}
        files = [f for f in files if int(re.findall(r"[pr](\d+)", os.path.basename(f))[0]) in want]
    pages = []
    for f in files:
        d = json.load(open(f))
        errs, _ = check(d)
        if errs:
            print(f"SKIP {f}: {len(errs)} errors, first: {errs[0]}")
            continue
        pages.append(d)
    global PARTS, KIDX
    KPAGES = load_klemm() if not a.no_klemm else []
    KIDX = KL.build_index(KPAGES)
    prow = PT.load(QETDIR)
    PARTS = PT.lookup(prow)
    if prow:
        PT.write_csv(prow, os.path.join(QETDIR, "VMC300_Geraeteliste.csv"))
    # masters across the whole project
    masters = set()
    for d in pages:
        for el in d["elements"]:
            if el["type"] in MASTER_TYPES and el.get("label"):
                masters.add(master_key(el["label"], d["sheet"].get("plant", "")))
    cur = os.path.join(BUILD, "stage_000.qet")
    r = mcp("qet_project_new", {"output": cur, "title": "EMCO VMC 300 – Elektrische Dokumentation (810M)",
                                "folios": 0, "overwrite": True, "author": "EMCO Maier & Co. (redrawn)"})
    if not r.get("ok"):
        raise SystemExit(json.dumps(r)[:2000])
    r, _ = run_edit(cur, os.path.join(BUILD, "stage_000b.qet"), [
        {"op": "set_conductor_default", "folio": -1, "property": "num", "value": ""},
        {"op": "set_conductor_default", "folio": -1, "property": "displaytext", "value": "false"}], "defaults")
    cur = os.path.join(BUILD, "stage_000b.qet")
    report = {"pages": []}
    placed = []  # (folio, uuid, type, key)
    n_layout = 0 if a.no_scans else 6
    folio = 1 + n_layout  # cover + layout scans come first
    # 1) cover
    nxt = os.path.join(BUILD, "stage_cover.qet")
    run_edit(cur, nxt, cover_ops(pages, n_layout), "cover")
    cleanup(cur); cur = nxt
    # 2) layout drawings (scans)
    if not a.no_scans:
        cur = add_scan_group(cur, "Anordnungsplan / arrangement drawing (Scan)", [("doc", n) for n in range(25, 31)], "layout")
    # 3) redrawn circuit diagrams
    for i, d in enumerate(pages):
        ops, meta = page_ops(d, masters)
        report.setdefault("matched", set()).update(meta.get("matched", set()))
        nxt = os.path.join(BUILD, f"stage_{i+1:03d}.qet")
        r, dropped = run_edit(cur, nxt, ops, f"p{d['pdf_page']}")
        ids = results_by_id(r)
        for eid, em in meta["elements"].items():
            u = ids.get("e_" + eid)
            if u:
                placed.append((folio, u, em["type"], em["key"]))
                if em.get("kl") and tuple(em["kl"]) not in SCH_TERMS:
                    SCH_TERMS[tuple(em["kl"])] = {"folio": folio, "uuid": u}
        report["pages"].append({"page": d["pdf_page"], "folio": folio + 1, "ops": len(ops),
                                "dropped": dropped, "uncertain": d.get("uncertain", []),
                                "sheet": d["sheet"]})
        print(f"p{d['pdf_page']}: folio {folio+1}, {len(ops)} ops, {len(dropped)} dropped", flush=True)
        folio += 1
        cleanup(cur); cur = nxt
    # 4) master/slave cross references
    mm = {}
    for f, u, t, k in placed:
        if t in MASTER_TYPES and k and k not in mm:
            mm[k] = (f, u)
    links = []
    for f, u, t, k in placed:
        if t in SLAVE_TYPES and k in mm:
            mf, mu = mm[k]
            links.append({"op": "link_elements", "folio": f, "element": u, "to_folio": mf, "to": mu})
    if links:
        nxt = os.path.join(BUILD, "stage_links.qet")
        r, dropped = run_edit(cur, nxt, links, "links")
        report["links"] = {"requested": len(links), "dropped": dropped}
        print(f"links: {len(links)} requested, {len(dropped)} dropped")
        cleanup(cur); cur = nxt
    # 4c) components list (Gerätestückliste)
    if prow:
        cur = add_parts_folios(cur, prow)
    # 4b) terminal plans (redrawn from qet/klemm/kNN.json)
    if not a.no_klemm:
        cur = add_terminal_plans(cur, report, KPAGES)
    # 5) appendices (scans)
    if not a.no_scans:
        cur = add_scan_group(cur, "Anhang A – Dokumentationsdeckblatt, Änderungen, Blattverzeichnis, Geräteliste (Scan)",
                             [("doc", n) for n in range(1, 25) if not is_blank(("doc", n))], "appA")
        cur = add_scan_group(cur, "Anhang B – Klemmenpläne / terminal diagrams (Scan)",
                             [("klemm", n) for n in range(1, 79) if not is_blank(("klemm", n))], "appB")
    apply_titleblock(cur)
    # 6) move texts apart that overlap (labels, notes, cross references)
    if not a.no_textlayout:
        import textlayout as TL
        nxt = os.path.join(BUILD, "stage_texts.qet")
        tl = TL.run(cur, nxt, log=lambda m: print(m, flush=True))
        report["textlayout"] = tl
        cleanup(cur); cur = nxt
    shutil.copy(cur, a.out)
    cleanup(cur)
    if PARTS:
        un = [k for k in PARTS if k not in report.get("matched", set())]
        report["parts"] = {"tags": len(PARTS), "matched": len(PARTS) - len(un), "unmatched": un}
        print(f"parts list: {len(PARTS)} tags, {len(PARTS) - len(un)} found on drawings")
    report["matched"] = sorted(report.get("matched", []))
    json.dump(report, open(os.path.join(BUILD, "report.json"), "w"), indent=1, default=str)
    write_review(report, os.path.join(QETDIR, "REVIEW.md"))
    print("written", a.out)


if __name__ == "__main__":
    main()
