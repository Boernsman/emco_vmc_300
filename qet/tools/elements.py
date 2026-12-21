#!/usr/bin/env python3
"""Generate the project-local EMCO symbol library (QElectroTech .elmt files).

All symbols are drawn on a 10 px grid with terminals at known positions, so the
folio builder can wire them by terminal *name* without guessing.

Usage: python3 elements.py <collection_root>
Writes <collection_root>/emco/*.elmt plus qet_directory files.
Also importable: SYMBOLS (name -> spec) and box_element(...) for device boxes.
"""
import os, sys, uuid, hashlib
from xml.sax.saxutils import escape

ST = "line-style:normal;line-weight:normal;filling:none;color:black"
ST_FILL = "line-style:normal;line-weight:normal;filling:black;color:black"
ST_DASH = "line-style:dashed;line-weight:normal;filling:none;color:black"
ST_THIN_DASH = "line-style:dotted;line-weight:thin;filling:none;color:black"


def uid(seed):
    return "{%s}" % uuid.UUID(hashlib.md5(seed.encode()).hexdigest())


def L(x1, y1, x2, y2, st=ST):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" end1="none" end2="none" length1="1.5" length2="1.5" style="{st}" antialias="true"/>'


def R(x, y, w, h, st=ST):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="0" ry="0" style="{st}" antialias="false"/>'


def C(cx, cy, d, st=ST):
    return f'<ellipse x="{cx-d/2}" y="{cy-d/2}" width="{d}" height="{d}" style="{st}" antialias="true"/>'


def A(x, y, w, h, start, angle, st=ST):
    return f'<arc x="{x}" y="{y}" width="{w}" height="{h}" start="{start}" angle="{angle}" style="{st}" antialias="true"/>'


def P(pts, closed=True, st=ST):
    a = " ".join(f'x{i+1}="{x}" y{i+1}="{y}"' for i, (x, y) in enumerate(pts))
    return f'<polygon {a} closed="{"true" if closed else "false"}" style="{st}" antialias="true"/>'


def T(x, y, text, size=6, rot=0):
    return f'<text x="{x}" y="{y}" text="{escape(text, {chr(34): "&quot;"})}" font="Liberation Sans,{size},-1,5,50,0,0,0,0,0,Regular" color="#000000" rotation="{rot}"/>'


def DT(x, y, info, size=7, seed="", align="AlignLeft", rot=0):
    return (f'<dynamic_text x="{x}" y="{y}" z="10" text_width="-1" Halignment="{align}" Valignment="AlignTop" frame="false" '
            f'rotation="{rot}" keep_visual_rotation="true" text_from="ElementInfo" uuid="{uid(seed + info + str(x) + str(y))}" '
            f'font="Liberation Sans,{size},-1,5,50,0,0,0,0,0,Regular"><text></text><info_name>{info}</info_name></dynamic_text>')


def TERM(x, y, o, name, seed):
    return f'<terminal uuid="{uid(seed + name + str(x) + str(y))}" name="{escape(name)}" x="{x}" y="{y}" orientation="{o}" type="Generic"/>'


def definition(name_en, name_de, parts, terms, box, link="simple", kind=None, seed=None, labels=True,
               label_pos=(8, -18), comment_pos=None):
    """terms: list of (x, y, orientation, name). box: (xmin, ymin, xmax, ymax)."""
    seed = seed or name_en
    xmin, ymin, xmax, ymax = box
    # snap box out to grid of 10 for width/height
    w = int(xmax - xmin)
    h = int(ymax - ymin)
    hx, hy = int(-xmin), int(-ymin)
    k = ""
    if kind:
        k = "<kindInformations>" + "".join(f'<kindInformation name="{a}">{b}</kindInformation>' for a, b in kind) + "</kindInformations>"
    dts = ""
    if labels:
        lx, ly = label_pos
        dts += DT(lx, ly, "label", 7, seed)
        cx, cy = comment_pos if comment_pos else (lx, ly + 11)
        dts += DT(cx, cy, "comment", 5, seed)
    body = "\n".join(parts) + "\n" + dts + "\n" + "\n".join(TERM(x, y, o, n, seed) for x, y, o, n in terms)
    return (f'<definition version="0.100.0" type="element" link_type="{link}" width="{w}" height="{h}" hotspot_x="{hx}" hotspot_y="{hy}">\n'
            f'<uuid uuid="{uid("elmt-" + seed)}"/>\n<names><name lang="en">{escape(name_en)}</name><name lang="de">{escape(name_de)}</name></names>\n'
            f'{k}\n<informations>EMCO VMC300 redraw library (generated)</informations>\n<description>\n{body}\n</description>\n</definition>\n')


V2 = [(0, -20, "n", "1"), (0, 20, "s", "2")]
STUBS = [L(0, -20, 0, -10), L(0, 10, 0, 20)]


def contact_no(x=0):
    return [L(x, -20, x, -10), L(x, 10, x, 20), L(x, 10, x - 8, -9)]


def contact_nc(x=0):
    return [L(x, -20, x, -10), L(x, -10, x - 9, -10), L(x, 10, x, 20), L(x, 10, x - 11, -12)]


def actuator(kind):
    """parts drawn left of a contact blade (blade midpoint ~(-4,0))."""
    p = [L(-4, 0, -16, 0, ST_DASH)]
    if kind == "push":
        p += [L(-16, -5, -16, 5), L(-16, -5, -14, -5), L(-16, 5, -14, 5)]
    elif kind == "mushroom":
        p += [A(-24, -7, 14, 14, 90, 180), L(-17, -7, -17, 7)]
    elif kind == "manual":
        p += [L(-16, -5, -16, 5)]
    elif kind == "key":
        p += [C(-19, 0, 6), L(-16, 0, -16, 0)]
    elif kind == "limit":
        p += [P([(-16, 0), (-22, -5), (-22, 5)])]
    elif kind == "pressure":
        p += [R(-26, -5, 10, 10), T(-24, 3, "p", 7)]
    elif kind == "float":
        p += [C(-21, 0, 10), L(-16, 0, -26, 0)]
    elif kind == "temp":
        p += [R(-26, -5, 10, 10), T(-25, 3, "ϑ", 7)]
    elif kind == "mech":
        p += [L(-16, -4, -20, 0), L(-20, 0, -16, 4)]
    return p


SYMBOLS = {}


def sym(key, en, de, parts, terms, box, link="simple", kind=None, **kw):
    SYMBOLS[key] = dict(en=en, de=de, parts=parts, terms=terms, box=box, link=link, kind=kind, kw=kw)


BOX2 = (-30, -20, 50, 20)
# --- relays / contacts -------------------------------------------------
sym("coil", "Coil (relay/contactor)", "Spule (Relais/Schütz)", STUBS + [R(-10, -10, 20, 20)],
    [(0, -20, "n", "A1"), (0, 20, "s", "A2")], BOX2, "master", [("type", "coil")], label_pos=(13, -12))
sym("coil_valve", "Solenoid valve coil", "Magnetventil", STUBS + [R(-10, -10, 20, 20), L(-10, 10, 10, -10)],
    [(0, -20, "n", "1"), (0, 20, "s", "2")], BOX2, "simple", label_pos=(13, -12))
sym("coil_brake", "Brake coil", "Bremse", STUBS + [R(-10, -10, 20, 20), L(-6, -10, -6, 10), L(6, -10, 6, 10)],
    [(0, -20, "n", "1"), (0, 20, "s", "2")], BOX2, "simple", label_pos=(13, -12))
sym("coil_timer", "Timer relay coil", "Zeitrelais Spule", STUBS + [R(-10, -10, 20, 20), R(-10, -10, 6, 20, ST_FILL)],
    [(0, -20, "n", "A1"), (0, 20, "s", "A2")], BOX2, "master", [("type", "coil")], label_pos=(13, -12))
sym("no", "NO contact", "Schließer", contact_no(), V2, (-20, -20, 40, 20), "slave",
    [("type", "simple"), ("state", "NO"), ("number", "1")], label_pos=(4, -14))
sym("nc", "NC contact", "Öffner", contact_nc(), V2, (-20, -20, 40, 20), "slave",
    [("type", "simple"), ("state", "NC"), ("number", "1")], label_pos=(4, -14))
sym("co", "Changeover contact", "Wechsler",
    [L(0, 10, 0, 20), L(0, 10, 9, -10), L(-10, -20, -10, -10), L(10, -20, 10, -12), L(-10, -10, -4, -10)],
    [(-10, -20, "n", "NC"), (10, -20, "n", "NO"), (0, 20, "s", "C")], (-20, -20, 50, 20), "slave",
    [("type", "simple"), ("state", "SW"), ("number", "1")], label_pos=(14, -4))
sym("no_power3", "Main contacts 3-pole", "Hauptkontakte 3-polig",
    contact_no(-20) + contact_no(0) + contact_no(20) + [L(-24, 0, 16, 0, ST_DASH)],
    [(-20, -20, "n", "1"), (0, -20, "n", "3"), (20, -20, "n", "5"), (-20, 20, "s", "2"), (0, 20, "s", "4"), (20, 20, "s", "6")],
    (-40, -20, 70, 20), "slave", [("type", "power"), ("state", "NO"), ("number", "3")], label_pos=(24, -14))
# --- operator devices ----------------------------------------------------
for key, act, en, de, nc in [("pb_no", "push", "Pushbutton NO", "Taster Schließer", False),
                             ("pb_nc", "push", "Pushbutton NC", "Taster Öffner", True),
                             ("estop", "mushroom", "Emergency stop NC", "Not-Aus Öffner", True),
                             ("sw_no", "manual", "Switch NO", "Schalter Schließer", False),
                             ("sw_nc", "manual", "Switch NC", "Schalter Öffner", True),
                             ("key_no", "key", "Key switch NO", "Schlüsselschalter Schließer", False),
                             ("ls_no", "limit", "Limit switch NO", "Endschalter Schließer", False),
                             ("ls_nc", "limit", "Limit switch NC", "Endschalter Öffner", True),
                             ("ps_no", "pressure", "Pressure switch NO", "Druckschalter Schließer", False),
                             ("ps_nc", "pressure", "Pressure switch NC", "Druckschalter Öffner", True),
                             ("fs_no", "float", "Float switch NO", "Schwimmerschalter Schließer", False),
                             ("fs_nc", "float", "Float switch NC", "Schwimmerschalter Öffner", True),
                             ("ts_nc", "temp", "Thermal contact NC", "Thermokontakt Öffner", True),
                             ("mech_no", "mech", "Mech. operated NO", "Mech. betätigt Schließer", False),
                             ("mech_nc", "mech", "Mech. operated NC", "Mech. betätigt Öffner", True)]:
    sym(key, en, de, (contact_nc() if nc else contact_no()) + actuator(act), V2, (-30, -20, 50, 20), "simple", label_pos=(4, -14))
sym("prox", "Proximity sensor", "Näherungsschalter",
    [R(-10, -10, 20, 20), P([(0, -7), (7, 0), (0, 7), (-7, 0)]), L(0, -20, 0, -10), L(0, 10, 0, 20), L(10, 0, 20, 0)],
    [(0, -20, "n", "+"), (0, 20, "s", "-"), (20, 0, "e", "OUT")], (-20, -20, 70, 20), "simple", label_pos=(14, -18), comment_pos=(14, 4))
# --- protection ----------------------------------------------------------
sym("fuse", "Fuse", "Sicherung", [L(0, -20, 0, 20), R(-4, -10, 8, 20)], V2, (-20, -20, 40, 20), label_pos=(8, -14))
sym("cb", "Circuit breaker 1-pole", "Leitungsschutzschalter 1-polig",
    contact_no() + [L(-3, -13, 3, -7), L(-3, -7, 3, -13), R(-14, -2, 6, 4)], V2, (-20, -20, 40, 20), label_pos=(4, -14))
sym("fuse3", "Fuses 3-pole", "Sicherungen 3-polig",
    sum([[L(x, -20, x, 20), R(x - 4, -10, 8, 20)] for x in (-20, 0, 20)], []),
    [(-20, -20, "n", "1"), (0, -20, "n", "3"), (20, -20, "n", "5"), (-20, 20, "s", "2"), (0, 20, "s", "4"), (20, 20, "s", "6")],
    (-30, -20, 80, 20), label_pos=(28, -14))
sym("cb3", "Circuit breaker / main switch 3-pole", "Leistungsschalter/Hauptschalter 3-polig",
    sum([contact_no(x) + [L(x - 3, -13, x + 3, -7), L(x - 3, -7, x + 3, -13)] for x in (-20, 0, 20)], []) + [L(-24, 0, 16, 0, ST_DASH), L(-24, 0, -34, 0, ST_DASH), L(-34, -5, -34, 5)],
    [(-20, -20, "n", "1"), (0, -20, "n", "3"), (20, -20, "n", "5"), (-20, 20, "s", "2"), (0, 20, "s", "4"), (20, 20, "s", "6")],
    (-40, -20, 70, 20), "master", [("type", "protection")], label_pos=(26, -14))
sym("mpcb3", "Motor protection breaker 3-pole", "Motorschutzschalter 3-polig",
    sum([contact_no(x) + [R(x - 3, 11, 6, 4)] for x in (-20, 0, 20)], []) + [L(-24, 0, 16, 0, ST_DASH), L(-24, 0, -34, 0, ST_DASH), L(-34, -5, -34, 5)],
    [(-20, -20, "n", "1"), (0, -20, "n", "3"), (20, -20, "n", "5"), (-20, 20, "s", "2"), (0, 20, "s", "4"), (20, 20, "s", "6")],
    (-40, -20, 70, 20), "master", [("type", "protection")], label_pos=(26, -14))
sym("ol3", "Thermal overload relay 3-pole", "Thermisches Überstromrelais 3-polig",
    sum([[L(x, -20, x, -8), L(x, 8, x, 20), P([(x, -8), (x - 4, -8), (x - 4, 8), (x, 8)], False)] for x in (-20, 0, 20)], []) + [R(-28, -12, 52, 24, ST_DASH)],
    [(-20, -20, "n", "1"), (0, -20, "n", "3"), (20, -20, "n", "5"), (-20, 20, "s", "2"), (0, 20, "s", "4"), (20, 20, "s", "6")],
    (-30, -20, 80, 20), "master", [("type", "protection")], label_pos=(28, -14))
# --- passive / indication -----------------------------------------------
sym("lamp", "Indicator lamp", "Meldeleuchte", [L(0, -20, 0, -8), L(0, 8, 0, 20), C(0, 0, 16), L(-6, -6, 6, 6), L(-6, 6, 6, -6)], V2, (-20, -20, 40, 20), label_pos=(12, -12))
sym("led", "LED", "Leuchtdiode", [L(0, -20, 0, 20), P([(-6, -5), (6, -5), (0, 5)]), L(-6, 5, 6, 5), L(7, -2, 12, -7), L(9, 1, 14, -4)], V2, (-20, -20, 40, 20), label_pos=(14, -12))
sym("res", "Resistor", "Widerstand", [L(0, -20, 0, -10), L(0, 10, 0, 20), R(-4, -10, 8, 20)], V2, (-20, -20, 40, 20), label_pos=(8, -14))
sym("cap", "Capacitor", "Kondensator", [L(0, -20, 0, -3), L(0, 3, 0, 20), L(-8, -3, 8, -3), L(-8, 3, 8, 3)], V2, (-20, -20, 40, 20), label_pos=(12, -14))
sym("diode", "Diode", "Diode", [L(0, -20, 0, 20), P([(-6, -5), (6, -5), (0, 5)]), L(-6, 5, 6, 5)], V2, (-20, -20, 40, 20), label_pos=(10, -14))
sym("choke", "Choke", "Drossel", [L(0, -20, 0, -10), L(0, 10, 0, 20), R(-4, -10, 8, 20, ST_FILL)], V2, (-20, -20, 40, 20), label_pos=(8, -14))
sym("varistor", "Varistor / RC suppressor", "Varistor / Löschglied", [L(0, -20, 0, -10), L(0, 10, 0, 20), R(-4, -10, 8, 20), L(-6, 10, -6, 6), L(-6, 6, 6, -6)], V2, (-20, -20, 40, 20), label_pos=(8, -14))
# --- rotating machines / feedback ---------------------------------------
sym("motor3", "Motor 3~", "Drehstrommotor",
    [C(0, 10, 30), T(-5, 8, "M", 8), T(-5, 18, "3~", 6), L(-10, -10, -10, -2), L(0, -10, 0, -5), L(10, -10, 10, -2)],
    [(-10, -10, "n", "U"), (0, -10, "n", "V"), (10, -10, "n", "W")], (-20, -10, 70, 30), label_pos=(18, -6))
sym("motor_dc", "DC motor", "Gleichstrommotor",
    [C(0, 10, 30), T(-5, 8, "M", 8), L(-5, 17, 5, 17), L(-10, -10, -10, -2), L(10, -10, 10, -2)],
    [(-10, -10, "n", "A1"), (10, -10, "n", "A2")], (-20, -10, 70, 30), label_pos=(18, -6))
sym("motor1", "Motor 1~", "Wechselstrommotor",
    [C(0, 10, 30), T(-5, 8, "M", 8), T(-5, 18, "1~", 6), L(-10, -10, -10, -2), L(10, -10, 10, -2)],
    [(-10, -10, "n", "1"), (10, -10, "n", "2")], (-20, -10, 70, 30), label_pos=(18, -6))
sym("fan", "Fan", "Lüfter",
    [C(0, 10, 30), A(-8, 2, 16, 16, 0, 180), L(-10, -10, -10, -2), L(10, -10, 10, -2)],
    [(-10, -10, "n", "1"), (10, -10, "n", "2")], (-20, -10, 70, 30), label_pos=(18, -6))
sym("tacho", "Tacho generator", "Tachogenerator",
    [C(0, 10, 24), T(-6, 13, "TG", 7), L(-10, -10, -10, 1), L(10, -10, 10, 1)],
    [(-10, -10, "n", "1"), (10, -10, "n", "2")], (-20, -10, 70, 30), label_pos=(16, -6))
# --- transformers / supplies --------------------------------------------
sym("trafo1", "Transformer 1-phase", "Transformator 1-phasig",
    [C(0, -8, 22), C(0, 8, 22), L(-10, -30, -10, -20), L(10, -30, 10, -20), L(-10, -20, -4, -16), L(10, -20, 4, -16),
     L(-10, 30, -10, 20), L(10, 30, 10, 20), L(-10, 20, -4, 16), L(10, 20, 4, 16)],
    [(-10, -30, "n", "1"), (10, -30, "n", "2"), (-10, 30, "s", "3"), (10, 30, "s", "4")], (-20, -30, 80, 30), label_pos=(18, -24))
sym("trafo3", "Transformer 3-phase", "Transformator 3-phasig",
    [C(0, -8, 22), C(0, 8, 22), T(-4, -5, "3", 5)] + sum([[L(x, -30, x, -20), L(x, -20, x / 3, -17)] for x in (-20, 0, 20)], [])
    + sum([[L(x, 30, x, 20), L(x, 20, x / 3, 17)] for x in (-20, 0, 20)], []) + [L(-20, -20, -20, -20)],
    [(-20, -30, "n", "U1"), (0, -30, "n", "V1"), (20, -30, "n", "W1"), (-20, 30, "s", "U2"), (0, 30, "s", "V2"), (20, 30, "s", "W2")],
    (-30, -30, 90, 30), label_pos=(26, -24))
# --- terminals / connectors / earth --------------------------------------
sym("terminal", "Terminal", "Klemme", [L(0, -10, 0, -3), L(0, 3, 0, 10), C(0, 0, 6)],
    [(0, -10, "n", "1"), (0, 10, "s", "2")], (-10, -10, 40, 10), "terminal", label_pos=(5, -10), comment_pos=(5, 1))
sym("tb_term", "Terminal (terminal plan)", "Klemme (Klemmenplan)", [L(-10, 0, -3, 0), L(3, 0, 10, 0), C(0, 0, 6)],
    [(-10, 0, "w", "1"), (10, 0, "e", "2")], (-10, -8, 60, 8), "terminal", label_pos=(13, -7), comment_pos=(13, 20))
sym("pin", "Plug connector pin", "Steckverbinder-Kontakt",
    [L(0, -10, 0, -2), A(-5, -6, 10, 8, 180, 180), L(0, 2, 0, 10), L(-1, 2, 1, 2)],
    [(0, -10, "n", "1"), (0, 10, "s", "2")], (-10, -10, 50, 10), "simple", label_pos=(6, -10), comment_pos=(6, 1))
sym("pe", "Protective earth", "Schutzleiter/Erde", [L(0, -10, 0, 0), L(-8, 0, 8, 0), L(-5, 3, 5, 3), L(-2, 6, 2, 6)],
    [(0, -10, "n", "PE")], (-10, -10, 30, 10), "simple", label_pos=(10, -4))
sym("gnd", "Chassis / signal ground", "Masse", [L(0, -10, 0, 0), L(-8, 0, 8, 0), L(-8, 0, -11, 5), L(0, 0, -3, 5), L(8, 0, 5, 5)],
    [(0, -10, "n", "GND")], (-12, -10, 30, 10), "simple", label_pos=(10, -4))
sym("junction", "Junction", "Verbindungspunkt", [C(0, 0, 3, ST_FILL)], [(0, 0, "n", "1")], (-2, -2, 2, 2), "simple", labels=False)
# --- off-sheet references (plain arrows carrying the original reference text)
sym("ref", "Sheet reference arrow", "Blattverweis", [L(-10, 0, 0, 0), P([(0, -4), (0, 4), (8, 0)])],
    [(-10, 0, "w", "1")], (-10, -10, 60, 10), "simple", label_pos=(10, -6), comment_pos=(10, 5))
# --- unlinked variants of slave contacts (used when no master exists in the project)
for _k in ["no", "nc", "co", "no_power3"]:
    _s = dict(SYMBOLS[_k]); _s["link"] = "simple"; _s["kind"] = None; _s["en"] += " (standalone)"; _s["de"] += " (einzeln)"
    SYMBOLS[_k + "_s"] = _s


def symbol_xml(key):
    s = SYMBOLS[key]
    kw = dict(s["kw"])
    return definition(s["en"], s["de"], s["parts"], s["terms"], s["box"], s["link"], s["kind"], seed="emco-" + key, **kw)


def terminal_names(key):
    return [t[3] for t in SYMBOLS[key]["terms"]]


PIN_CH_W = 2.9      # scene px per character of a 4 pt pin name


def box_element(key, w, h, pins, inner_text="", dashed=False, symbol=None):
    """Generic device box. Origin = top-left corner. pins: list of dict(name, side n|s|e|w, offset).
    offset is along the side from the top/left corner, snapped to 10. Stubs are 10 px long."""
    parts = [R(0, 0, w, h, ST_DASH if dashed else ST)]
    terms = []
    # pin names on a top/bottom side whose pins stand closer than a name is wide are set vertically
    vertical = set()
    for side in "ns":
        offs = sorted((int(round(p["offset"] / 10.0) * 10), p["name"]) for p in pins if p["side"] == side)
        for (o1, n1), (o2, n2) in zip(offs, offs[1:]):
            if PIN_CH_W * len(n1) + 3 > o2 - o1:
                vertical.add(side)
    for p in pins:
        o = int(round(p["offset"] / 10.0) * 10)
        s = p["side"]
        if s == "n":
            parts.append(L(o, -10, o, 0)); terms.append((o, -10, "n", p["name"]))
            parts.append(T(o + 3, 2 + PIN_CH_W * len(p["name"]), p["name"], 4, 270) if s in vertical
                         else T(o + 1, 7, p["name"], 4))
        elif s == "s":
            parts.append(L(o, h, o, h + 10)); terms.append((o, h + 10, "s", p["name"]))
            parts.append(T(o + 3, h - 2, p["name"], 4, 270) if s in vertical else T(o + 1, h - 2, p["name"], 4))
        elif s == "w":
            parts.append(L(-10, o, 0, o)); terms.append((-10, o, "w", p["name"])); parts.append(T(2, o + 2, p["name"], 4))
        else:
            parts.append(L(w, o, w + 10, o)); terms.append((w + 10, o, "e", p["name"])); parts.append(T(w - 2 - 3 * len(p["name"]), o + 2, p["name"], 4))
    if symbol == "drive":
        cx, cy = w / 2, h / 2
        parts += [R(cx - 12, cy - 10, 24, 20), L(cx - 12, cy + 10, cx + 12, cy - 10), T(cx - 10, cy - 1, "~", 7), T(cx + 3, cy + 8, "=", 7)]
    if inner_text:
        y = 12 + (16 if p_has_n(pins) else 0)
        if "n" in vertical:
            y = max(y, 12 + int(PIN_CH_W * max(len(p["name"]) for p in pins if p["side"] == "n")))
        # start right of the names of the pins on the left side
        wn = [p["name"] for p in pins if p["side"] == "w"]
        x = 4 + (int(PIN_CH_W * max(len(n) for n in wn)) + 4 if wn else 0)
        for line in inner_text.split("\n")[:6]:
            parts.append(T(x, y, line, 5))
            y += 7
    box = (-10, -10, w + 10, h + 10)
    return definition("Device " + key, "Gerät " + key, parts, terms, box, "simple", None, seed="emco-box-" + key,
                      label_pos=(0, -24), comment_pos=(0, h + 12))


def p_has_n(pins):
    return any(p["side"] == "n" for p in pins)


DIR_XML = '<qet-directory><names><name lang="en">{0}</name><name lang="de">{0}</name><name lang="fr">{0}</name></names></qet-directory>\n'


def write_library(root):
    d = os.path.join(root, "emco")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(root, "qet_directory"), "w") as f:
        f.write(DIR_XML.format("VMC300 collection"))
    with open(os.path.join(d, "qet_directory"), "w") as f:
        f.write(DIR_XML.format("EMCO VMC300 symbols"))
    for k in SYMBOLS:
        with open(os.path.join(d, k + ".elmt"), "w") as f:
            f.write(symbol_xml(k))
    return d


if __name__ == "__main__":
    print(write_library(sys.argv[1]))
