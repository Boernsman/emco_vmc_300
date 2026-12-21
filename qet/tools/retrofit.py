#!/usr/bin/env python3
"""Generate the RETROFIT sheets (new design, not a transcription) as sheet JSON for build.py.

    python3 qet/tools/retrofit.py      -> qet/retrofit/r1NN.json

Coordinates are QElectroTech units directly (frame x1=0, x8=1330, ytop=0, ybottom=960).
The I/O sheets are generated from docs/io-map.csv, so drawing and signal map stay identical.
Mesa terminal-block positions are named by function (IN0, AOUT0, ENC0 A+ …); the TB pin numbers
must be taken from the Mesa 7i92T / 7i77 / 7i84 manuals when wiring.
"""
import csv, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
QET = os.path.dirname(HERE)
ROOT = os.path.dirname(QET)
OUT = os.path.join(QET, "retrofit")
FRAME = {"x1": 0, "x8": 1330, "ytop": 0, "ybottom": 960}
IOMAP = list(csv.DictReader(open(os.path.join(ROOT, "docs", "io-map.csv")), delimiter=";"))


def sheet(page, plant, blatt, of, de, en, kind="Stromlaufplan Retrofit"):
    return {"pdf_page": page, "sheet": {"plant": plant, "location": "+1FL1", "blatt": str(blatt), "of": str(of),
            "title_de": de, "title_en": en, "kind": kind, "date": "2026-12-19", "drawn_by": "Retrofit",
            "drawing_no": "VMC300/LCNC/RETROFIT", "revisions": ["A Entwurf / draft – nicht geprüft / not verified"]},
            "frame": FRAME, "elements": [], "outlines": [], "nets": [], "texts": [], "uncertain": []}


def box(d, eid, x, y, w, h, label, pins, text="", comment="", dashed=False):
    """pins: list of (name, side, coord) – coord is y for w/e sides, x for n/s sides (absolute)."""
    P = []
    for name, side, c in pins:
        if side in "we":
            P.append({"name": name, "side": side, "x": x if side == "w" else x + w, "y": c})
        else:
            P.append({"name": name, "side": side, "x": c, "y": y if side == "n" else y + h})
    d["elements"].append({"id": eid, "type": "box", "x": x, "y": y, "w": w, "h": h, "label": label,
                          "comment": comment, "text": text, "dashed": dashed, "pins": P})


def el(d, eid, typ, x, y, label="", comment="", rot=0):
    e = {"id": eid, "type": typ, "x": x, "y": y, "label": label, "comment": comment}
    if rot:
        e["rot"] = rot
    d["elements"].append(e)


def net(d, *nodes, name=None):
    n = {"nodes": list(nodes)}
    if name:
        n["name"] = name
    d["nets"].append(n)


def text(d, x, y, t):
    d["texts"].append({"x": x, "y": y, "text": t})


def legend(d, items):
    y = 40
    for i, t in enumerate(items, 1):
        text(d, 1345, y, f"{i} {t}")
        y += 60


# ============================================================ 101 safety circuit
def safety():
    d = sheet(101, "=1FA0.F1", 1, 1, "SICHERHEITSKREIS NOT-AUS / TÜR (NEU)",
              "safety circuit e-stop / door (new)")
    # supply rails as refs
    el(d, "p24", "ref", 60, 60, "+24V/=1FA0.G1/1.6", rot=0)
    el(d, "p0", "ref", 60, 900, "0V/=1FA0.G1/1.6")
    # E-stop channel 1 / 2 (existing +1FP1-S1, 3 NC poles – two used)
    el(d, "s1a", "estop", 200, 230, "+1FP1-S1", "1-4  (vorh./existing)")
    el(d, "s1b", "estop", 330, 230, "+1FP1-S1", "2-5")
    # door switches (existing =1FP1.M1-S1/S2)
    el(d, "d1", "ls_nc", 200, 360, "=1FP1.M1-S1", "Tür rechts / door right")
    el(d, "d2", "ls_nc", 330, 360, "=1FP1.M1-S2", "Tür links / door left")
    # reset button + feedback loop (K1 aux NC)
    el(d, "rst", "pb_no", 470, 300, "-S10", "Quittieren / reset (neu)")
    el(d, "k1fb", "nc", 470, 400, "=1FA1.C1-K1", "21-22 Rückführung / feedback")
    # safety relay
    box(d, "k10", 620, 160, 260, 420, "-K10", [
        ("A1", "n", 660), ("S11", "n", 720), ("S33", "n", 780), ("13", "n", 840),
        ("S12", "w", 230), ("S21", "w", 290), ("S22", "w", 360), ("S34", "w", 450),
        ("A2", "s", 660), ("14", "s", 720), ("23", "e", 260), ("24", "e", 320), ("33", "e", 420), ("34", "e", 480)],
        text="Sicherheitsrelais\nsafety relay 2-kanalig\nz.B. Eaton ESR5 /\nOmron G9SE / Pilz PNOZ", comment="E-Stop + Tür, manueller Reset")
    # LinuxCNC enable in series with output 13-14 -> drive contactor
    el(d, "en", "no", 720, 680, "-K11", "LinuxCNC Freigabe (7i84 OUT0)")
    el(d, "km", "coil", 720, 800, "=1FA1.C1-K1", "Antriebsschütz / drive contactor")
    # RFG supply and feedback to the control
    el(d, "rfg", "ref", 1000, 260, "+24V RFG/=1FA0.F2/1.3")
    el(d, "rfg2", "ref", 1000, 320, "RFG-Freigabe")
    el(d, "fb", "ref", 1000, 480, "safety-ok -> 7i77 IN0/=1FA0.F3/1.1")
    el(d, "c11", "coil", 1180, 680, "-K11", "24V DC")
    el(d, "o84", "ref", 1180, 600, "7i84 OUT0 machine-on/=1FA0.F4/1.1", rot=90)
    net(d, "p24:1", "s1a:1", name="+24V")
    net(d, "s1a:2", "d1:1"); net(d, "d1:2", "k10:S12")
    net(d, "k10:S11", "s1b:1"); net(d, "s1b:2", "d2:1"); net(d, "d2:2", "k10:S22")
    net(d, "k10:S21", "p0:1", name="0V")
    net(d, "k10:S33", "rst:1"); net(d, "rst:2", "k1fb:1"); net(d, "k1fb:2", "k10:S34")
    net(d, "p24:1", "k10:A1"); net(d, "k10:A2", "p0:1")
    net(d, "p24:1", "k10:13"); net(d, "k10:14", "en:1"); net(d, "en:2", "km:A1"); net(d, "km:A2", "p0:1")
    net(d, "k10:23", "rfg:1"); net(d, "k10:24", "rfg2:1")
    net(d, "k10:33", "p24:1"); net(d, "k10:34", "fb:1")
    net(d, "o84:1", "c11:A1"); net(d, "c11:A2", "p0:1")
    legend(d, ["Not-Aus 2-kanalig / e-stop 2 channels", "Türüberwachung / door monitoring",
               "Quittierung + Rückführkreis / reset + feedback loop", "Sicherheitsrelais / safety relay",
               "Antriebsschütz nur mit LinuxCNC-Freigabe / drive contactor needs LinuxCNC enable",
               "RFG-Spannung der Antriebe / drive enable supply", "Rückmeldung an LinuxCNC / feedback to LinuxCNC"])
    text(d, 40, 940, "ENTWURF – vor Inbetriebnahme prüfen. Ersetzt das NC-EIN-Relais der 810M (=1FA0.M1 Bl. 5). "
                     "Draft – replaces the 810M NC-ON relay; verify before use.")
    d["uncertain"] = ["new design: K10 terminal names follow the common S11/S12/S21/S22/S33/S34 scheme – check the chosen module",
                      "two of the three E-stop poles used; third pole spare", "door switch contact type (NC) to verify"]
    return d


# ============================================================ 102 power + Mesa overview
def power():
    d = sheet(102, "=1FA0.G1", 1, 1, "STROMVERSORGUNG 24V / 5V, MESA-ÜBERSICHT (NEU)",
              "power supply 24V / 5V, Mesa overview (new)")
    el(d, "l", "ref", 60, 60, "2L1/=1FA0.C0/1.4"); el(d, "n", "ref", 60, 110, "N/=1FA0.C0/1.4")
    el(d, "f10", "cb", 200, 200, "-F10", "C2 / 1p")
    el(d, "f11", "cb", 330, 200, "-F11", "C2 / 1p")
    box(d, "g1", 150, 300, 120, 140, "-G1", [("L", "n", 170), ("N", "n", 230), ("+24V", "s", 170), ("0V", "s", 230)],
        "24V DC 5A\nSDR-120-24")
    box(d, "g2", 310, 300, 120, 140, "-G2", [("L", "n", 330), ("N", "n", 390), ("+5V", "s", 330), ("0V", "s", 390)],
        "5V DC 3A\nHDR-30-5")
    el(d, "p24", "ref", 60, 520, "+24V/=1FA0.F1/1.1")
    el(d, "p0", "ref", 60, 580, "0V/=1FA0.F1/1.1")
    box(d, "pc", 520, 120, 200, 120, "-A100", [("ETH", "s", 620)], "PC LinuxCNC 2.9\nIntel NIC, Touch 1280x800")
    box(d, "m92", 520, 330, 200, 150, "-A101", [("ETH", "n", 620), ("5V", "w", 380), ("GND", "w", 440), ("P2", "s", 620)],
        "Mesa 7i92T\n10.10.10.10")
    box(d, "m77", 520, 560, 260, 220, "-A102", [("P2", "n", 620), ("FIELD+", "w", 600), ("FIELD-", "w", 650),
        ("LOGIC+5V", "w", 720), ("EXP", "e", 700)],
        "Mesa 7i77\n6x analog + ENA, 6x encoder\n32 IN / 16 OUT")
    box(d, "m84", 900, 560, 220, 220, "-A103", [("EXP", "w", 700), ("FIELD+", "n", 960), ("FIELD-", "n", 1040)],
        "Mesa 7i84\n32 IN / 16 OUT")
    net(d, "l:1", "f10:1"); net(d, "f10:2", "g1:L"); net(d, "n:1", "g1:N", "g2:N", name="N")
    net(d, "l:1", "f11:1"); net(d, "f11:2", "g2:L")
    net(d, "g1:+24V", "p24:1", "m77:FIELD+", "m84:FIELD+", name="+24V")
    net(d, "g1:0V", "p0:1", "m77:FIELD-", "m84:FIELD-", "g2:0V", name="0V")
    net(d, "g2:+5V", "m92:5V", "m77:LOGIC+5V", name="+5V")
    net(d, "pc:ETH", "m92:ETH", name="Ethernet CAT6")
    net(d, "m92:P2", "m77:P2", name="DB25 / IDC (Mesa)")
    net(d, "m77:EXP", "m84:EXP", name="smart serial CAT5")
    legend(d, ["Absicherung Netzteile / PSU protection", "24V Feld-Versorgung / field supply", "5V Logik + Geber / logic + encoders",
               "Steuerungs-PC / control PC", "Mesa Karten / Mesa boards"])
    text(d, 40, 940, "Ersetzt den ungeregelten 24V-Gleichrichter =1FA0.M1-V1 und die Steuerung SINUMERIK 810M (-A2). "
                     "0V der 5V- und 24V-Versorgung nach Mesa-Handbuch verbinden/trennen.")
    d["uncertain"] = ["new design; Mesa connector/TB numbers per Mesa manuals", "0V bonding between 5V and 24V per Mesa recommendation"]
    return d


# ============================================================ I/O sheets from io-map.csv
def io_sheet(page, blatt, of, title_de, title_en, rows, board, side_label, conn_label, start_y=40, pitch=50):
    d = sheet(page, "=1FA0.F3" if board == "7i77" else "=1FA0.F4", blatt, of, title_de, title_en)
    n = len(rows)
    h = pitch * (n + 1)
    pins_m, pins_c = [], []
    for i, r in enumerate(rows):
        y = start_y + pitch * (i + 1)
        ch = r["mesa_channel"].replace("input-", "IN").replace("output-", "OUT")
        pins_m.append((ch, "e", y))
        pins_c.append((r["orig_address"], "w", y))
    box(d, "m", 60, start_y, 200, h, "-A102" if board == "7i77" else "-A103", pins_m,
        f"Mesa {board}\n{side_label}\n(TB-Nr. lt. Handbuch)")
    box(d, "c", 760, start_y, 200, h, conn_label, pins_c, "Übergabe an\nEMCO-Umsetzer\n(Breakout IDC34)", dashed=True)
    for i, r in enumerate(rows):
        y = start_y + pitch * (i + 1)
        func = (r["function"] or "Reserve / spare")[:46]
        text(d, 300, y - 26, f"{r['orig_address']}  {func}")
        text(d, 990, y - 8, r["orig_connector_pin"].replace("-A50 ", "").replace("-A51 ", "").replace("-A52 ", ""))
        ch = r["mesa_channel"].replace("input-", "IN").replace("output-", "OUT")
        net(d, f"m:{ch}", f"c:{r['orig_address']}")
    d["uncertain"] = ["generated from docs/io-map.csv – change the map, not this sheet",
                      "input polarity [POL] per hal/hw/mesa.hal still to verify"]
    return d


def analog():
    d = sheet(103, "=1FA0.F2", 1, 1, "SOLLWERTE / REGLERFREIGABE 7i77 (NEU)", "setpoints / drive enables 7i77 (new)")
    rows = [r for r in IOMAP if r["group"] in ("analog out", "drive enable") and r["status"] == "used"]
    axes = [("X", 0, "=1FA0.M1-X141.1"), ("Y", 1, "=1FA0.M1-X141.1"), ("Z", 2, "=1FA0.M1-X141.1"),
            ("A (TANI)", 3, "=1FA0.M1-X141.2"), ("Spindel", 5, "=1FA0.M1-X141.2")]
    pins_m, pins_c = [], []
    y = 100
    plan = []
    for name, ch, conn in axes:
        for kind, label in (("p", f"AOUT{ch}"), ("n", f"AGND{ch}"), ("a", f"ENA{ch}+"), ("b", f"ENA{ch}-")):
            rid = (f"AO{ch}{kind}" if kind in "pn" else f"ENA{ch}{kind}")
            r = next((x for x in rows if x["id"] == rid), None)
            if not r:
                continue
            pin = r["orig_connector_pin"]
            pins_m.append((label, "e", y)); pins_c.append((pin.split(":")[-1] + f" {name}", "w", y))
            plan.append((label, pin.split(":")[-1] + f" {name}", r, y))
            y += 34
        y += 12
    box(d, "m", 60, 60, 220, y - 40, "-A102", pins_m, "Mesa 7i77\nAnalog TB\n(ENA: Kontakt\noder Koppelrelais)")
    box(d, "c", 760, 60, 220, y - 40, "-X141 Breakout", pins_c, "Sub-D 25\nX141.1 / X141.2\n-> +1FL1-X11", dashed=True)
    for label, cp, r, yy in plan:
        net(d, f"m:{label}", f"c:{cp}")
        text(d, 320, yy - 22, f"{r['function']}  ->  {r['orig_field_pin']}")
    legend(d, ["±10V Sollwerte Achsen / axis setpoints", "Sollwert Spindel / spindle (analog 5, spinena)",
               "Reglerfreigabe RFG / drive enable"])
    d["uncertain"] = ["generated from docs/io-map.csv", "whether 7i77 ENA may switch RFG directly [TBD-M]; else interposing relays"]
    return d


def encoders():
    d = sheet(104, "=1FA0.F2", 2, 2, "GEBER 7i77 (NEU)", "encoders 7i77 (new)")
    rows = [r for r in IOMAP if r["group"] == "encoder" and r["status"] == "used" and r["id"].startswith("ENC")]
    groups = {}
    for r in rows:
        ch = r["mesa_channel"].split()[1]
        if ch != "5":                       # handwheel drawn separately
            groups.setdefault(ch, []).append(r)
    x = 40
    for ch in sorted(groups):
        rs = [r for r in groups[ch] if any(s in r["mesa_channel"] for s in ("A+", "A-", "B+", "B-", "Z+", "Z-", "+5V", "GND"))]
        seen, uniq = set(), []
        for r in rs:
            sig = r["mesa_channel"].split(" ", 2)[2]
            if sig in seen:
                continue
            seen.add(sig); uniq.append(r)
        # vertical layout per encoder: Mesa pins on top row, connector below
        w = 190
        pins_top = [(r["mesa_channel"].split(" ", 2)[2], "s", x + 15 + 22 * i) for i, r in enumerate(uniq)]
        pins_bot = [(r["orig_connector_pin"].split(":")[-1] + "_", "n", x + 15 + 22 * i) for i, r in enumerate(uniq)]
        box(d, f"m{ch}", x, 120, w, 120, f"ENC{ch}", pins_top, f"7i77 Encoder {ch}")
        conn = uniq[0]["orig_connector_pin"].split(":")[0] if uniq else ""
        box(d, f"c{ch}", x, 520, w, 120, conn or f"ENC{ch}", pins_bot, uniq[0]["function"].split(" – ")[0][:28] if uniq else "", dashed=True)
        for i, r in enumerate(uniq):
            net(d, f"m{ch}:{pins_top[i][0]}", f"c{ch}:{pins_bot[i][0]}")
        x += 220
    # handwheel
    box(d, "m5", x, 120, 120, 120, "ENC5", [("A+", "s", x + 20), ("B+", "s", x + 50), ("+5V", "s", x + 80), ("GND", "s", x + 110)],
        "7i77 Encoder 5\nHandrad / MPG")
    box(d, "c5", x, 520, 120, 120, "-A10 / -B1", [("A1", "n", x + 20), ("B1", "n", x + 50), ("+1", "n", x + 80), ("2", "n", x + 110)],
        "Handrad 6FC9320-5DA", dashed=True)
    for a, b in (("A+", "A1"), ("B+", "B1"), ("+5V", "+1"), ("GND", "2")):
        net(d, f"m5:{a}", f"c5:{b}")
    text(d, 40, 700, "Pinbelegung der Maschinenstecker aus den Klemmenplänen (=1FA0.M1-X131.1 X, -X111.1 Y, -X121.1 Z, "
                     "-X111.2 TANI, -X131.2 Spindel). Schirm einseitig auflegen. +5V vom 7i77.")
    d["uncertain"] = ["generated from docs/io-map.csv (duplicate +5V/0V pins collapsed)", "handwheel signal level [TBD-M]"]
    return d


def main():
    os.makedirs(OUT, exist_ok=True)
    di = [r for r in IOMAP if r["group"] == "digital in"]
    dp = [r for r in IOMAP if r["group"] == "digital in (panel)"]
    do = [r for r in IOMAP if r["group"] == "digital out" and r["mesa_channel"]]
    sheets = [safety(), power(), analog(), encoders(),
              io_sheet(105, 1, 3, "EINGÄNGE 7i77 E0.0–E1.7 (NEU)", "inputs 7i77 E0.0–E1.7 (new)", di[:16], "7i77", "Eingänge IN0–15", "-X02404 (E0–E1)"),
              io_sheet(106, 2, 3, "EINGÄNGE 7i77 E2.0–E3.7 (NEU)", "inputs 7i77 E2.0–E3.7 (new)", di[16:32], "7i77", "Eingänge IN16–31", "-X02404 (E2–E3)"),
              io_sheet(107, 3, 3, "AUSGÄNGE 7i77 A2.x / A0.x (NEU)", "outputs 7i77 A2.x / A0.x (new)",
                       sorted(do, key=lambda r: int(r["mesa_channel"].split("-")[1])), "7i77", "Ausgänge OUT0–15", "-X02402 / -X502"),
              io_sheet(108, 1, 1, "BEDIENFELD 7i84 E4.0–E5.7 (NEU)", "operating panel 7i84 E4.0–E5.7 (new)", dp[:16], "7i84", "Eingänge IN0–15", "-X02405 (E4–E5)")]
    for d in sheets:
        p = os.path.join(OUT, f"r{d['pdf_page']}.json")
        json.dump(d, open(p, "w"), ensure_ascii=False, indent=1)
        print(p, len(d["elements"]), "elements", len(d["nets"]), "nets")


if __name__ == "__main__":
    main()
