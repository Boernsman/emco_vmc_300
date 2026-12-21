#!/usr/bin/env python3
"""Move element texts so that no two texts of a folio overlap.

Usage: python3 qet/tools/textlayout.py [--project qet/VMC300.qet] [--out ...] [--folio N] [--dry-run]

Runs on the finished project (after build.py). QElectroTech measures every element text
(elementTextGeometry), the free texts are measured with the Liberation Sans metrics QElectroTech
draws them with, and every wire is read with conductorPath. Overlapping texts are then moved,
the lower-priority one first (comment/info before label), to the nearest spot that overlaps no
other text and, where possible, no symbol or wire. The moves are written by QElectroTech itself
through qet_edit (set_element_text x/y).

Free texts (legends, notes) stay where they are: build.py's declutter() already spaces them.
"""
import argparse, json, math, os, re, struct, sys

HERE = os.path.dirname(os.path.abspath(__file__))
QETDIR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
MCPDIR = "/Applications/qelectrotech.app/Contents/Resources/mcp"
sys.path.insert(0, MCPDIR)
BIN = "/Applications/qelectrotech.app/Contents/MacOS/qelectrotech"
FONT = "/Applications/qelectrotech.app/Contents/Resources/fonts/LiberationSans-Regular.ttf"
ELEMDIR = os.path.join(QETDIR, "elements")
MARK = "@@TL@@"

HDR, COLW, NCOL, ROWH, NROW = 20, 190, 8, 160, 6     # folio frame, as build.py sets it
STATIC_W = 1.08
TABLE_FOLIOS = ("Deckblatt", "Gerätestückliste", "Anschlußleiste")

# QGraphicsTextItem pads its text: the box elementTextGeometry returns is larger than the ink
PAD_X, PAD_Y = 3, 4

DUMP_JS = r"""
var M = @MARK@;
var only = @FOLIO@;
var TP = /^(\d+): source=(\S+)(?: info='([^']*)')? shows='([\s\S]*)' at \((-?[\d.]+), (-?[\d.]+)\) size=(\d+)/;
for (var f = 0; f < qet.folioCount(); f++) {
  if (only >= 0 && f !== only) continue;
  var els = qet.elementUuids(f), E = [];
  for (var i = 0; i < els.length; i++) {
    var u = els[i], ts = qet.elementTexts(f, u), T = [];
    for (var k = 0; k < ts.length; k++) {
      var g = qet.elementTextGeometry(f, u, k);
      T.push({i: k, raw: ts[k], g: g,
              rot: qet.elementTextProperty(f, u, k, 'rotation'),
              x: qet.elementTextProperty(f, u, k, 'x'), y: qet.elementTextProperty(f, u, k, 'y')});
    }
    E.push({uuid: u, name: qet.elementName(f, u), label: qet.elementLabel(f, u),
            g: qet.elementGeometry(f, u), texts: T});
  }
  var cu = qet.conductorUuids(f), C = [];
  for (var j = 0; j < cu.length; j++) C.push(qet.conductorPath(f, cu[j]));
  qet.log(M + JSON.stringify({folio: f, title: qet.folioTitle(f), elements: E, texts: qet.texts(f),
                              conductors: C}));
}
"""


# ---------------------------------------------------------------- font metrics (free texts)

class Metrics:
    """Advance widths of a TrueType font (cmap format 4 + hmtx), in em."""

    def __init__(self, path):
        data = open(path, "rb").read()
        n = struct.unpack(">H", data[4:6])[0]
        tab = {}
        for i in range(n):
            tag, _, off, ln = struct.unpack(">4sIII", data[12 + 16 * i: 28 + 16 * i])
            tab[tag.decode()] = (off, ln)
        upem = struct.unpack(">H", data[tab["head"][0] + 18: tab["head"][0] + 20])[0]
        o = tab["hhea"][0]
        self.asc, self.desc, self.gap = struct.unpack(">hhh", data[o + 4: o + 10])
        nhm = struct.unpack(">H", data[o + 34: o + 36])[0]
        o = tab["hmtx"][0]
        adv = [struct.unpack(">H", data[o + 4 * i: o + 4 * i + 2])[0] for i in range(nhm)]
        self.upem = upem
        self.cmap = {}
        o = tab["cmap"][0]
        nsub = struct.unpack(">H", data[o + 2: o + 4])[0]
        for i in range(nsub):
            pid, eid, off = struct.unpack(">HHI", data[o + 4 + 8 * i: o + 12 + 8 * i])
            so = o + off
            if struct.unpack(">H", data[so: so + 2])[0] != 4 or pid not in (0, 3):
                continue
            segx2 = struct.unpack(">H", data[so + 6: so + 8])[0]
            seg = segx2 // 2
            ends = struct.unpack(f">{seg}H", data[so + 14: so + 14 + segx2])
            starts = struct.unpack(f">{seg}H", data[so + 16 + segx2: so + 16 + 2 * segx2])
            deltas = struct.unpack(f">{seg}h", data[so + 16 + 2 * segx2: so + 16 + 3 * segx2])
            ro_pos = so + 16 + 3 * segx2
            ros = struct.unpack(f">{seg}H", data[ro_pos: ro_pos + segx2])
            for s in range(seg):
                for c in range(starts[s], min(ends[s], 0x2FFF) + 1):
                    if ros[s] == 0:
                        gid = (c + deltas[s]) & 0xFFFF
                    else:
                        p = ro_pos + 2 * s + ros[s] + 2 * (c - starts[s])
                        gid = struct.unpack(">H", data[p: p + 2])[0]
                        if gid:
                            gid = (gid + deltas[s]) & 0xFFFF
                    self.cmap.setdefault(c, gid)
            break
        self.adv = adv

    def width(self, s):
        w = 0
        for ch in s:
            g = self.cmap.get(ord(ch), 0)
            w += self.adv[min(g, len(self.adv) - 1)]
        return w / self.upem

    def line(self):
        return (self.asc - self.desc + self.gap) / self.upem


# ---------------------------------------------------------------- reading the project

TEXT_RE = re.compile(r"^(\d+): '([\s\S]*)' at \((-?[\d.]+), (-?[\d.]+)\) (\{[^}]+\})$")
ETEXT_RE = re.compile(r"^(\d+): source=(\S+)(?: info='([^']*)')? shows='([\s\S]*)' at \((-?[\d.]+), (-?[\d.]+)\) size=(\d+)")
SEG_RE = re.compile(r"\((-?[\d.]+),\s*(-?[\d.]+)\)")


def qet_env():
    os.environ["QET_ENABLE_SCRIPTING"] = "1"
    os.environ.setdefault("QET_MCP_WORKSPACE", os.path.dirname(QETDIR))


def dump(project, folio=None):
    qet_env()
    import qet_mcp as Q
    js = DUMP_JS.replace("@MARK@", json.dumps(MARK)).replace("@FOLIO@", str(-1 if folio is None else folio - 1))
    r = Q._run_qet(BIN, [project], timeout=1800, elements_dir=ELEMDIR, script=js, tail=200_000_000)
    out = []
    for line in (r.get("stdout", "") + "\n" + r.get("stderr", "")).splitlines():
        i = line.find(MARK)
        if i >= 0:
            out.append(json.loads(line[i + len(MARK):]))
    if not out:
        raise RuntimeError("no geometry from QElectroTech: " + (r.get("stderr", "") or "")[-2000:])
    return out


class Box:
    __slots__ = ("x0", "y0", "x1", "y1")

    def __init__(self, x0, y0, x1, y1):
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1

    def shift(self, dx, dy):
        return Box(self.x0 + dx, self.y0 + dy, self.x1 + dx, self.y1 + dy)

    def inter(self, o):
        w = min(self.x1, o.x1) - max(self.x0, o.x0)
        h = min(self.y1, o.y1) - max(self.y0, o.y0)
        return w * h if w > 0 and h > 0 else 0.0

    def seg_len(self, a, b):
        """Length of the axis-parallel segment a-b inside the box."""
        (ax, ay), (bx, by) = a, b
        if abs(ay - by) < 0.5:
            if not (self.y0 < ay < self.y1):
                return 0.0
            return max(0.0, min(self.x1, max(ax, bx)) - max(self.x0, min(ax, bx)))
        if abs(ax - bx) < 0.5:
            if not (self.x0 < ax < self.x1):
                return 0.0
            return max(0.0, min(self.y1, max(ay, by)) - max(self.y0, min(ay, by)))
        return 0.0


class Text:
    def __init__(self, box, kind, prio, el=None, idx=None, show="", rot=0.0, lx=0.0, ly=0.0, erot=0.0):
        self.box, self.kind, self.prio = box, kind, prio
        self.el, self.idx, self.show = el, idx, show
        self.rot, self.lx, self.ly, self.erot = rot, lx, ly, erot
        self.dx = self.dy = 0.0
        self.movable = el is not None
        self.out = False

    def cur(self):
        return self.box.shift(self.dx, self.dy)


_DEFS = None


def definitions():
    """Element name -> {"texts": [(x, y, size, rotation, text)], "ink": (x0, y0, x1, y1) | None,
    "segs": [((x, y), (x, y))]} from its definition, in element coordinates: the <text> parts,
    the box around the drawn parts and the straight lines (rect edges included)."""
    global _DEFS
    if _DEFS is None:
        import glob
        import xml.etree.ElementTree as ET
        _DEFS = {}
        for f in glob.glob(os.path.join(ELEMDIR, "**", "*.elmt"), recursive=True):
            try:
                root = ET.parse(f).getroot()
            except ET.ParseError:
                continue
            texts, pts, segs = [], [], []
            for t in root.iter("text"):
                if t.get("text") is None or not t.get("text").strip():
                    continue
                size = float((t.get("font") or "x,9").split(",")[1])
                texts.append((float(t.get("x", 0)), float(t.get("y", 0)), size,
                              float(t.get("rotation", 0) or 0), t.get("text")))
            for el in root.iter():
                g = lambda k: float(el.get(k, 0))
                if el.tag == "line":
                    a, b = (g("x1"), g("y1")), (g("x2"), g("y2"))
                    pts += [a, b]; segs.append((a, b))
                elif el.tag == "rect":
                    x, y, w, h = g("x"), g("y"), g("width"), g("height")
                    c = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
                    pts += c; segs += list(zip(c, c[1:] + c[:1]))
                elif el.tag in ("ellipse", "arc"):
                    x, y, w, h = g("x"), g("y"), g("width"), g("height")
                    pts += [(x, y), (x + w, y + h)]
                elif el.tag == "circle":
                    x, y, d = g("x"), g("y"), g("diameter")
                    pts += [(x, y), (x + d, y + d)]
                elif el.tag == "polygon":
                    i = 1
                    while el.get(f"x{i}") is not None:
                        pts.append((g(f"x{i}"), g(f"y{i}"))); i += 1
            ink = (min(p[0] for p in pts), min(p[1] for p in pts),
                   max(p[0] for p in pts), max(p[1] for p in pts)) if pts else None
            for n in root.iter("name"):
                _DEFS[n.text] = {"texts": texts, "ink": ink, "segs": segs}
    return _DEFS


def rot_pt(cx, cy, p, deg):
    a = math.radians(deg)
    return (cx + p[0] * math.cos(a) - p[1] * math.sin(a), cy + p[0] * math.sin(a) + p[1] * math.cos(a))


def rot_box(cx, cy, pts, deg):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    xs = [cx + x * ca - y * sa for x, y in pts]
    ys = [cy + x * sa + y * ca for x, y in pts]
    return Box(min(xs), min(ys), max(xs), max(ys))


def parse_folio(fd, met, scale):
    texts, symbols, wires = [], [], []
    defs = definitions()
    for e in fd["elements"]:
        g = e["g"]
        dfn = defs.get(e["name"], {"texts": [], "ink": None, "segs": []})
        if g and "x" in g:
            gx, gy, grot = float(g["x"]), float(g["y"]), float(g.get("rotation", 0) or 0)
            if e["name"].startswith("Device "):
                # a device box holds its own texts: only its outline and pin stubs are in the way
                for a, b in dfn["segs"]:
                    wires.append((rot_pt(gx, gy, a, grot), rot_pt(gx, gy, b, grot)))
            elif dfn["ink"]:
                x0, y0, x1, y1 = dfn["ink"]
                symbols.append((e["uuid"], rot_box(gx, gy, [(x0, y0), (x1, y0), (x0, y1), (x1, y1)], grot)))
            for (x, y, size, trot, s) in dfn["texts"]:
                px = size * scale
                w = met.width(s) * px * STATIC_W      # small static texts print a little wider
                asc, desc = met.asc / met.upem * px * 0.8, -met.desc / met.upem * px * 0.5
                b = rot_box(x, y, [(0, -asc), (w, -asc), (0, desc), (w, desc)], trot)
                b = rot_box(float(g["x"]), float(g["y"]), [(b.x0, b.y0), (b.x1, b.y0), (b.x0, b.y1), (b.x1, b.y1)],
                            float(g.get("rotation", 0) or 0))
                texts.append(Text(b, "static", 9, el=None, show=s))
        erot = float((g or {}).get("rotation", 0) or 0)
        for t in e["texts"]:
            m = ETEXT_RE.match(t["raw"])
            if not m or not m.group(4).strip():
                continue
            gg = t["g"]
            if not gg or gg.get("right", 0) <= gg.get("left", 0):
                continue
            info = m.group(3) or ""
            box = Box(gg["left"] + PAD_X, gg["top"] + PAD_Y, gg["right"] - PAD_X, gg["bottom"] - PAD_Y)
            prio = 3 if info == "label" else 1 if info == "comment" else 2
            texts.append(Text(box, "el", prio, el=e["uuid"], idx=t["i"], show=m.group(4),
                              rot=float(t["rot"] or 0), lx=float(t["x"]), ly=float(t["y"]), erot=erot))
    for raw in fd["texts"]:
        m = TEXT_RE.match(raw)
        if not m:
            continue
        s = m.group(2).replace("\\n", "\n")
        if not s.strip():
            continue
        lines = s.split("\n")
        px = 9 * scale                          # free texts: Liberation Sans 9
        w = max(met.width(l) for l in lines) * px
        h = len(lines) * met.line() * px
        x, y = float(m.group(3)), float(m.group(4))
        t = Text(Box(x + 4, y + 4, x + 4 + w, y + 4 + h), "free", 4, idx=int(m.group(1)), show=s, lx=x, ly=y)
        # moved by deleting and re-adding it (QElectroTech has no move for texts); only on circuit
        # diagrams: in the tables (parts list, terminal plans) a free text is a cell
        t.movable = bool(fd["elements"]) and not fd["title"].startswith(TABLE_FOLIOS)
        texts.append(t)
    for c in fd["conductors"]:
        pts = [(float(p["x"]), float(p["y"])) for p in (c or []) if isinstance(p, dict)]
        wires += list(zip(pts, pts[1:]))
    return texts, symbols, wires


def calibrate(folios, met):
    """px per point, from element texts QElectroTech measured (single line, unrotated)."""
    num = den = 0.0
    for fd in folios:
        for e in fd["elements"]:
            for t in e["texts"]:
                m = ETEXT_RE.match(t["raw"])
                g = t["g"]
                if (not m or "\n" in m.group(4) or not m.group(4) or not g or "left" not in g
                        or float(t["rot"] or 0) % 180 or float((e["g"] or {}).get("rotation", 0) or 0) % 180):
                    continue
                em = met.width(m.group(4)) * int(m.group(7))
                num += em * (g["right"] - g["left"] - 2 * 4)
                den += em * em
    return num / den if den else 96 / 72


# ---------------------------------------------------------------- placement

OFFS = sorted({(dx, dy) for dx in range(-60, 61, 2) for dy in range(-40, 41, 2)
               if (dx == 0 or dy == 0 or (dx % 6 == 0 and dy % 6 == 0))},
              key=lambda d: abs(d[0]) + abs(d[1]))


WIRE_MIN = 2.0         # px of a wire inside a text that count as crossing it
SYM_MIN = 6.0          # px² of a symbol under a text that count as covering it


def ink(b):
    """The part of a text box that must stay clear of wires and symbols (glyph body, no line gap)."""
    return Box(b.x0, b.y0 + 1, b.x1, b.y1 - 1)


def cost(t, b, texts, symbols, wires, area):
    c = 0.0
    for o in texts:
        if o is not t:
            a = b.inter(o.cur())
            if a:
                c += 1000 + 50 * a
    k = ink(b)
    for uid, s in symbols:
        a = k.inter(s)
        if a > SYM_MIN:
            c += 200 + 4 * a
    for a_, b_ in wires:
        n = k.seg_len(a_, b_)
        if n > WIRE_MIN:
            c += 200 + 15 * n
    if outside(b, area):
        c += 5000
    return c


def text_overlaps(t, texts):
    b = t.cur()
    return [o for o in texts if o is not t and b.inter(o.cur()) > 0]


def outside(b, area):
    return b.x0 < area.x0 or b.y0 < area.y0 or b.x1 > area.x1 or b.y1 > area.y1


def issues(t, texts, symbols, wires, area):
    """What is wrong where t stands now: [(kind, what)]."""
    out = [("text", o.show) for o in text_overlaps(t, texts)]
    k = ink(t.cur())
    out += [("symbol", "") for _, s in symbols if k.inter(s) > SYM_MIN]
    out += [("wire", "") for a, b in wires if k.seg_len(a, b) > WIRE_MIN]
    if t.out and outside(t.cur(), area):
        out.append(("frame", ""))
    return out


def conflicts(texts, symbols, wires, area):
    """[(text, kind, what)] for every movable text; text pairs are listed once."""
    res = []
    for t in texts:
        if not t.movable:
            continue
        for kind, what in issues(t, texts, symbols, wires, area):
            res.append((t, kind, what))
    # an overlap of two movable texts appears from both sides
    seen, uniq = set(), []
    for t, kind, what in res:
        key = (kind, frozenset((t.show, what)) if kind == "text" else (id(t), what))
        if kind != "text" or key not in seen:
            seen.add(key); uniq.append((t, kind, what))
    # fixed texts overlapping a movable one count too
    for t in texts:
        if not t.movable:
            for o in text_overlaps(t, texts):
                if o.movable and ("text", frozenset((t.show, o.show))) not in seen:
                    seen.add(("text", frozenset((t.show, o.show)))); uniq.append((o, "text", t.show))
    return uniq


def place(texts, symbols, wires, area, passes=6):
    for _ in range(passes):
        changed = False
        bad = [t for t in texts if t.movable and issues(t, texts, symbols, wires, area)]
        bad.sort(key=lambda t: (t.prio, -(t.box.x1 - t.box.x0)))
        for t in bad:
            others = text_overlaps(t, texts)
            iss = issues(t, texts, symbols, wires, area)
            if not iss:
                continue
            # an overlap of two texts: the lower-priority movable one moves
            if all(k == "text" for k, _ in iss) and any(o.movable and o.prio < t.prio for o in others):
                continue
            cb = t.cur()
            near = [o for o in texts if o is not t and abs(o.cur().x0 - cb.x0) < 400 and abs(o.cur().y0 - cb.y0) < 200]
            sym = [s for s in symbols if abs(s[1].x0 - cb.x0) < 400 and abs(s[1].y0 - cb.y0) < 200]
            wir = [w for w in wires if not (max(w[0][0], w[1][0]) < cb.x0 - 120 or min(w[0][0], w[1][0]) > cb.x1 + 120
                                            or max(w[0][1], w[1][1]) < cb.y0 - 100 or min(w[0][1], w[1][1]) > cb.y1 + 100)]
            here = cost(t, cb, near, sym, wir, area)
            best, bestc = None, here
            offs = OFFS
            if t.out and outside(cb, area):
                ix = max(area.x0 + 2 - cb.x0, 0) or min(area.x1 - 2 - cb.x1, 0)
                iy = max(area.y0 + 2 - cb.y0, 0) or min(area.y1 - 2 - cb.y1, 0)
                offs = [(dx + ix, dy + iy) for dx, dy in OFFS]
            for dx, dy in offs:
                b = cb.shift(dx, dy)
                c = cost(t, b, near, sym, wir, area) + 3 * (abs(t.dx + dx) + abs(t.dy + dy))
                if c < bestc - 1:
                    best, bestc = (dx, dy), c
                    if c < 3 * (abs(t.dx + dx) + abs(t.dy + dy)) + 1:
                        break
            if best:
                t.dx += best[0]; t.dy += best[1]
                changed = True
        if not changed:
            break


def local_delta(t):
    """Scene shift -> shift of the text's x/y in its element's (rotated) coordinates."""
    a = math.radians(-t.erot)
    ca, sa = math.cos(a), math.sin(a)
    return t.dx * ca - t.dy * sa, t.dx * sa + t.dy * ca


def plan(folios, met, scale, pdf_words=None, log=print):
    ops, report = [], []
    for fd in folios:
        texts, symbols, wires = parse_folio(fd, met, scale)
        if not texts:
            continue
        if pdf_words:
            texts += unknown_words(pdf_words.get(fd["folio"] + 1, []), texts)
        area = Box(HDR, HDR, HDR + NCOL * COLW, HDR + NROW * ROWH)     # drawing frame, title block below
        table = fd["title"].startswith(TABLE_FOLIOS)
        for t in texts:
            # texts past the frame: into the column/row headers or the title block (notes transcribed
            # from the scan's title block area). Tables (parts list, terminal plans) fill their folio.
            t.out = t.movable and not table and outside(t.cur(), area)
        before = conflicts(texts, symbols, wires, area)
        if not before:
            continue
        place(texts, symbols, wires, area)
        after = conflicts(texts, symbols, wires, area)
        n = 0
        frees = []
        for t in texts:
            if not (t.movable and (t.dx or t.dy)):
                continue
            n += 1
            if t.kind == "free":
                frees.append(t)
                continue
            lx, ly = local_delta(t)
            for prop, v in (("x", t.lx + lx), ("y", t.ly + ly)):
                ops.append({"op": "set_element_text", "folio": fd["folio"], "element": t.el,
                            "index": t.idx, "property": prop, "value": str(round(v, 1))})
        for t in sorted(frees, key=lambda t: -t.idx):
            ops.append({"op": "delete_text", "folio": fd["folio"], "index": t.idx})
        for t in frees:
            ops.append({"op": "add_text", "folio": fd["folio"], "text": t.show,
                        "x": round(t.lx + t.dx), "y": round(t.ly + t.dy)})
        def kinds(cs):
            import collections
            return dict(collections.Counter(k for _, k, _ in cs))
        left = [(t.show, k, w) for t, k, w in after]
        report.append({"folio": fd["folio"] + 1, "before": kinds(before), "after": kinds(after),
                       "moved": n, "left": left[:30]})
        log(f"folio {fd['folio'] + 1}: {kinds(before)} -> {kinds(after)}, {n} texts moved"
            + (f"  left: {left[:3]}" if left else ""))
    return ops, report


# ---------------------------------------------------------------- texts only the PDF shows

def pdf_words(pdf):
    """{page: [(x0, y0, x1, y1, word)]} in PDF points, from pdftotext -bbox."""
    import html, subprocess
    out = subprocess.run(["pdftotext", "-bbox", pdf, "-"], capture_output=True, text=True, check=True).stdout
    pages = {}
    for i, pg in enumerate(out.split("<page ")[1:], 1):
        pages[i] = [(float(a), float(b), float(c), float(d), html.unescape(w)) for a, b, c, d, w in
                    re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', pg)]
    return pages


def fit_pdf(folios, words, met, scale):
    """Linear map PDF points -> scene px, fitted on element labels that appear once on their page."""
    xs, ys = [], []
    for fd in folios:
        ws = words.get(fd["folio"] + 1, [])
        texts, _, _ = parse_folio(fd, met, scale)
        for t in texts:
            if t.kind != "el" or t.rot % 360 or t.erot % 360 or " " in t.show or "\n" in t.show or len(t.show) < 4:
                continue
            hit = [w for w in ws if w[4] == t.show]
            if len(hit) == 1:
                w = hit[0]
                xs.append(((t.box.x0 + t.box.x1) / 2, (w[0] + w[2]) / 2))
                ys.append(((t.box.y0 + t.box.y1) / 2, (w[1] + w[3]) / 2))

    def lsq(pts):
        for _ in range(3):
            n = len(pts)
            mx = sum(p[0] for p in pts) / n; my = sum(p[1] for p in pts) / n
            a = sum((p[0] - mx) * (p[1] - my) for p in pts) / sum((p[0] - mx) ** 2 for p in pts)
            b = my - a * mx
            res = sorted(abs(p[1] - (a * p[0] + b)) for p in pts)
            lim = max(1.0, 3 * res[len(res) // 2])
            pts = [p for p in pts if abs(p[1] - (a * p[0] + b)) <= lim]
        return a, b
    if len(xs) < 8:
        raise RuntimeError("too few labels to place the PDF on the folios")
    return lsq(xs), lsq(ys)


def unknown_words(ws, texts):
    """PDF words that are not part of a text this tool knows: wire numbers, cross-reference tables,
    title block fields. They become fixed obstacles."""
    out = []
    for (x0, y0, x1, y1, w) in ws:
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        known = False
        for t in texts:
            b = t.box
            slack = 6 + 0.08 * (b.x1 - b.x0)          # free texts are measured, not asked for
            if b.x0 - slack <= cx <= b.x1 + slack and b.y0 - 4 <= cy <= b.y1 + 4 and w in t.show:
                known = True
                break
        if not known:
            # shrink to the ink: pdftotext boxes span the full line height
            h = y1 - y0
            o = Text(Box(x0, y0 + 0.15 * h, x1, y1 - 0.15 * h), "pdf", 9, show=w)
            out.append(o)
    return out


def to_scene(words, fit):
    (ax, bx), (ay, by) = fit
    return {p: [((x0 - bx) / ax, (y0 - by) / ay, (x1 - bx) / ax, (y1 - by) / ay, w) for x0, y0, x1, y1, w in ws]
            for p, ws in words.items()}


def export_pdf(project, pdf):
    import build as B
    r = B.mcp("qet_export", {"binary": BIN, "project": os.path.abspath(project), "format": "pdf",
                             "output": os.path.abspath(pdf), "overwrite": True, "timeout": 900})
    if not r.get("output_exists"):
        raise RuntimeError(f"PDF export failed: {json.dumps(r)[:2000]}")


def refresh_boxes(project, out):
    """Regenerate the device-box symbols from the sheets (as build.py does) and swap the changed
    definitions embedded in the project, so a change to elements.box_element needs no rebuild.
    Terminal uuids are seeded from the box key, so the wires stay attached. Returns the count."""
    import glob
    import build as B
    defs = {}
    for f in sorted(glob.glob(os.path.join(QETDIR, "pages", "p*.json"))
                    + glob.glob(os.path.join(QETDIR, "retrofit", "r*.json"))):
        d = json.load(open(f))
        m = B.Mapper(d["frame"])
        for el in d["elements"]:
            if el["type"] == "box":
                B.make_box(d["pdf_page"], el, m)
                key = f"p{d['pdf_page']:02d}_{el['id']}"
                defs[key + ".elmt"] = open(os.path.join(B.BOXDIR, key + ".elmt")).read()
    src = open(project, encoding="utf-8").read()
    n = 0

    def swap(mo):
        nonlocal n
        new = defs.get(mo.group(1))
        if not new:
            return mo.group(0)
        body = new[new.index("<definition"):new.rindex("</definition>") + len("</definition>")]
        n += 1
        return mo.group(0)[:mo.start(2) - mo.start(0)] + body + mo.group(0)[mo.end(2) - mo.start(0):]

    src = re.sub(r'<element name="([^"]+)">\s*(<definition\b.*?</definition>)', swap, src, flags=re.S)
    with open(out, "w", encoding="utf-8") as f:
        f.write(src)
    return n


def apply(project, out, ops):
    """qet_edit never writes over its input: edit into a stage file, then move it to out."""
    import shutil
    import build as B
    stage = os.path.join(B.BUILD, "stage_textlayout.qet")
    r, dropped = B.run_edit(project, stage, ops, "textlayout")
    shutil.move(stage, out)
    return r, dropped


def run(project, out, rounds=3, folio=None, use_pdf=True, refresh=False, dry_run=False, log=print):
    """Lay out the texts of project into out. Returns the per-folio report of the last round."""
    import shutil
    import build as B
    met = Metrics(FONT)
    cur = project
    if refresh:
        log(f"{refresh_boxes(cur, out)} box definitions refreshed")
        cur = out
    report = []
    for rnd in range(rounds):
        folios = dump(cur, folio)
        scale = calibrate(folios, met)
        words = None
        if use_pdf:
            pdf = os.path.join(B.BUILD, "textlayout.pdf")
            export_pdf(cur, pdf)
            raw = pdf_words(pdf)
            words = to_scene(raw, fit_pdf(folios, raw, met, scale))
        log(f"text layout round {rnd + 1}: {len(folios)} folios")
        ops, report = plan(folios, met, scale, words, log=log)
        if dry_run or not ops:
            break
        _, dropped = apply(cur, out, ops)
        log(f"text layout round {rnd + 1}: {len(ops)} ops, {len(dropped)} dropped")
        cur = out
    if cur != out and not dry_run:
        shutil.copy2(cur, out)
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=os.path.join(QETDIR, "VMC300.qet"))
    ap.add_argument("--out")
    ap.add_argument("--folio", type=int)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--no-pdf", action="store_true",
                    help="do not export a PDF to see the texts QElectroTech draws itself (cross references)")
    ap.add_argument("--refresh-boxes", action="store_true",
                    help="first regenerate the device-box symbols and swap them into the project")
    a = ap.parse_args()
    run(a.project, a.out or a.project, a.rounds, a.folio, not a.no_pdf, a.refresh_boxes, a.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
