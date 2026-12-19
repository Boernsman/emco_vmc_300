#!/usr/bin/env python3
"""Build docs/io-map.csv from the transcribed drawings (qet/pages) and terminal plans (qet/klemm).

Every original signal of the SINUMERIK 810M interface gets one row with its proposed Mesa channel
(7i92T + 7i77 + 7i84, see PLAN.md §3). Re-run after fixing a transcription:
    python3 qet/tools/iomap.py
"""
import csv, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
QET = os.path.dirname(HERE)
ROOT = os.path.dirname(QET)
OUT = os.path.join(ROOT, "docs", "io-map.csv")
HAL = "hm2_7i92.0."            # 7i77 = sserial ch 0 (field I/O) + ch 1 (analog); 7i84 on 7i77 expansion port

COLS = ["id", "group", "orig_address", "function", "orig_sheet_ref", "orig_connector_pin", "orig_field_pin",
        "voltage", "type", "mesa_board", "mesa_channel", "hal_pin", "status", "notes"]


def table(page, colx):
    """Rows of an I/O table page as dicts keyed by column name (columns located by x position)."""
    d = json.load(open(os.path.join(QET, "pages", f"p{page}.json")))
    lines = {}
    for t in d["texts"]:
        lines.setdefault(round(t["y"] / 8), []).append(t)
    keys = sorted(lines)
    rows = []
    for i, k in enumerate(keys):
        ts = lines[k]
        first = min(ts, key=lambda t: t["x"])
        if not re.match(r"^[EA]\d\.\d$", first["text"]):
            continue
        r = {}
        cand = list(ts)
        # a PIN printed one line lower belongs to the same row (layout of the scan)
        if i + 1 < len(keys) and not any(re.match(r"^[EA]\d\.\d$", t["text"]) for t in lines[keys[i + 1]]):
            cand += lines[keys[i + 1]]
        pins = []
        for t in sorted(cand, key=lambda t: t["x"]):
            txt = t["text"].strip()
            if t is first:
                r["addr"] = txt; continue
            if re.match(r"^PIN \d+$", txt):
                pins.append(txt); continue
            name = min(colx, key=lambda c: abs(colx[c] - t["x"]))
            if abs(colx[name] - t["x"]) < 60 and name not in r:
                r[name] = txt
        # plain "PIN n" cells: first = CNC-side ribbon pin, second = field connector pin
        pin_cols = [c for c in colx if c not in ("addr", "func", "ref", "p24", "gnd")]
        for c, v in zip(pin_cols, pins):
            r[c] = v
        rows.append(r)
    return rows


def klemm(n):
    return json.load(open(os.path.join(QET, "klemm", f"k{n:02d}.json")))


def main():
    out = []
    add = lambda **k: out.append({c: k.get(c, "") for c in COLS})

    # ---------------- digital inputs E0.0..E3.7  (-A50 via X02404 / -X530 X0) -> 7i77 inputs 0..31
    for r in table(39, {"addr": 110, "func": 220, "ref": 562, "x02404": 712, "x530": 815, "p24": 935}):
        a = r["addr"]; byte, bit = map(int, a[1:].split("."))
        n = byte * 8 + bit
        func = r.get("func", "")
        if func.startswith("PIN"):
            func = ""
        status = "used" if func else "spare"
        notes = ""
        if a == "E0.0":
            func = "Not-Aus Numerik (E-stop chain OK)"
            notes = "new: feedback contact of the safety relay; E-stop no longer goes through the CNC"
        if a == "E1.0":
            status = "used"; notes = "bridge to +24V in original (always 1) - can be freed"
        add(id=f"DI{n:02d}", group="digital in", orig_address=a, function=func, orig_sheet_ref=r.get("ref", ""),
            orig_connector_pin=f"-A50 X02404 {r.get('x02404', '')}".strip(),
            orig_field_pin=f"-X530 X0 {r.get('x530', '')}".strip() + (f" ({r['p24']})" if r.get("p24") else ""),
            voltage="24V DC", type="input", mesa_board="7i77", mesa_channel=f"input-{n:02d}",
            hal_pin=f"{HAL}7i77.0.0.input-{n:02d}", status=status, notes=notes)

    # ---------------- digital inputs E4.0..E7.7 (-A51 via X02405, operating panel) -> 7i84 inputs 0..31
    for r in table(40, {"addr": 195, "func": 282, "ref": 618, "x02405": 762}):
        a = r["addr"]; byte, bit = map(int, a[1:].split("."))
        n = (byte - 4) * 8 + bit
        func = r.get("func", "")
        status = "spare" if (not func or "FREI" in func) else "used"
        notes = "5-bit code, decode in HAL" if "Override" in func else ""
        add(id=f"DI{32 + n:02d}", group="digital in (panel)", orig_address=a, function=func,
            orig_sheet_ref=("=1FA0.M1/" + r["ref"]) if r.get("ref") else "",
            orig_connector_pin=f"-A51 X02405 {r.get('x02405', '')}".strip(), orig_field_pin="panel -A7 / =1FP1",
            voltage="24V DC", type="input", mesa_board="7i84", mesa_channel=f"input-{n:02d}",
            hal_pin=f"{HAL}7i84.0.2.input-{n:02d}", status=status, notes=notes)

    # ---------------- digital outputs A0..A3 (-A52 via X02402 / -X502)
    rows = table(41, {"addr": 195, "func": 282, "ref": 618, "x02402": 766, "x502": 865, "gnd": 960})
    out_map = {}
    k77 = 0
    for r in rows:          # machine outputs A2.x first on the 7i77, then panel LEDs A0.x
        if r["addr"].startswith("A2"):
            out_map[r["addr"]] = ("7i77", k77); k77 += 1
    for r in rows:
        if r["addr"].startswith("A0"):
            out_map[r["addr"]] = ("7i77", k77); k77 += 1
    for r in rows:
        a = r["addr"]
        func = r.get("func", "")
        if func.startswith("PIN"):
            func = ""
        status = "spare" if (not func or "FREI" in func) else "used"
        board, ch = out_map.get(a, ("", None))
        add(id=f"DO_{a}", group="digital out", orig_address=a, function=func, orig_sheet_ref=r.get("ref", ""),
            orig_connector_pin=f"-A52 X02402 {r.get('x02402', '')}".strip(),
            orig_field_pin=(f"-X502 {r['x502']}" + (f" ({r['gnd']})" if r.get("gnd") else "")) if r.get("x502")
            else ("panel -A7 -X202" if a.startswith("A0") else ""),
            voltage="24V DC", type="output", mesa_board=board,
            mesa_channel=f"output-{ch:02d}" if ch is not None else "",
            hal_pin=f"{HAL}7i77.0.0.output-{ch:02d}" if ch is not None else "", status=status,
            notes="" if ch is not None else "unused in original - not mapped")

    # ---------------- analog setpoints + drive enables (X141.1 / X141.2 -> +1FL1-X11)
    axes = [("X", 0, 63, "X-Achse"), ("Y", 1, 63, "Y-Achse"), ("Z", 2, 63, "Z-Achse"),
            ("A (TANI 125)", 3, 65, "Teilapparat"), ("Spindle", 5, 65, "Hauptantrieb")]
    for name, ch, kp, key in axes:
        k = klemm(kp)
        rows = [r for r in k["rows"] if key in r.get("signal", "")]
        for r in rows:
            sig = r["signal"]
            conn = f"{k['strip']}:{r['terminal']}"
            if sig.startswith("Sollwert"):
                pol = "+" if "Sollwert +" in sig else "-"
                add(id=f"AO{ch}{'p' if pol == '+' else 'n'}", group="analog out", orig_address=f"setpoint {name} {pol}",
                    function=sig, orig_sheet_ref=r.get("xref", ""), orig_connector_pin=conn, orig_field_pin=r.get("to", ""),
                    voltage="±10V", type="analog out (diff.)", mesa_board="7i77", mesa_channel=f"analog{ch} {'out' if pol == '+' else 'GND/ref'}",
                    hal_pin=f"{HAL}7i77.0.1.analogout{ch}", status="used",
                    notes="drive input is differential: + to AOUT, - to 7i77 analog ground")
            elif sig.startswith("RFG"):
                add(id=f"ENA{ch}{'a' if '+24V' in sig else 'b'}", group="drive enable", orig_address=f"RFG {name}",
                    function=sig + " (Reglerfreigabe = drive enable, contact)", orig_sheet_ref=r.get("xref", ""),
                    orig_connector_pin=conn, orig_field_pin=r.get("to", ""), voltage="24V DC", type="enable contact",
                    mesa_board="7i77", mesa_channel=f"analog{ch} enable (ENA{ch})",
                    hal_pin=f"{HAL}7i77.0.1.{'spinena' if ch == 5 else 'analogena'}", status="used",
                    notes="original is a relay contact switching +24V to the drive; check ENA rating, else interposing relay")
            elif "Schirm" in sig:
                add(id=f"SH{ch}", group="shield", orig_address=f"shield {name}", function=sig, orig_connector_pin=conn,
                    orig_field_pin=r.get("to", ""), type="shield", mesa_board="7i77", status="used",
                    notes="shield to cabinet ground at one end")

    # ---------------- encoders (X131.1 X, X111.1 Y, X121.1 Z, X111.2 TANI, X131.2 spindle)
    sigmap = {"Ua1": "A+", "/Ua1": "A-", "Ua2": "B+", "/Ua2": "B-", "Ua0": "Z+", "/Ua0": "Z-",
              "+5V": "+5V", "0V": "GND", "Sh": "shield"}
    for name, ch, kp, dev in [("X", 0, 57, "DG 60 KON 1000 Imp"), ("Y", 1, 53, "DG 60 KON 1000 Imp"),
                              ("Z", 2, 55, "DG 60 KON 1000 Imp"), ("A (TANI 125)", 3, 59, "DG 60 KON 1000 Imp"),
                              ("Spindle", 4, 61, "Heidenhain ROD 426E 1024 Imp")]:
        k = klemm(kp)
        for r in k["rows"]:
            s = sigmap.get(r.get("signal", ""), r.get("signal", ""))
            add(id=f"ENC{ch}_{s}_{r['terminal']}", group="encoder", orig_address=f"encoder {name} {r.get('signal', '')}",
                function=f"{dev} – {s}", orig_sheet_ref=r.get("xref", ""), orig_connector_pin=f"{k['strip']}:{r['terminal']}",
                orig_field_pin=r.get("from", ""), voltage="5V TTL diff. (RS-422)", type="encoder",
                mesa_board="7i77", mesa_channel=f"encoder {ch} {s}",
                hal_pin=f"{HAL}encoder.{ch:02d}" if s not in ("+5V", "GND", "shield") else "",
                status="used", notes="7i77 supplies +5V to the encoder" if s == "+5V" else "")

    # ---------------- handwheel and new signals
    add(id="ENC5", group="encoder", orig_address="handwheel -A10/-B1 A1,B1", function="Siemens 6FC9320-5DA handwheel",
        orig_sheet_ref="=1FA0.M1/5.9", orig_connector_pin="-A10 / -XMPG1", voltage="5V (single-ended?)", type="encoder",
        mesa_board="7i77", mesa_channel="encoder 5 (MPG)", hal_pin=f"{HAL}encoder.05", status="used",
        notes="[TBD-M] check signal level; single-ended needs the 7i77 TTL/single-ended setting")
    add(id="NEW_ESTOP", group="safety", orig_address="+1FP1-S1 (3 NC poles)", function="E-stop chain",
        orig_sheet_ref="=1FA0.M1/5.5", orig_connector_pin="via 810M -A2 NC-ON relay", voltage="24V DC",
        type="safety", mesa_board="safety relay", status="new",
        notes="E-stop + door (=1FP1.M1) into a safety relay; its output drops A2.0 contactor and the drive enables")
    add(id="NEW_MACHINE_ON", group="safety", orig_address="-", function="LinuxCNC machine-on / watchdog OK to safety relay",
        voltage="24V DC", type="output", mesa_board="7i84", mesa_channel="output-00",
        hal_pin=f"{HAL}7i84.0.2.output-00", status="new", notes="in series with the safety relay start/enable")

    add(id="NEW_ATC_K1", group="tool changer", orig_address="=1FD1.M1-K1", function="Momentenbegrenzung: spindle torque limit while the spindle turns the carousel",
        orig_sheet_ref="=1FD1.M1/1.6, =1FB1.M1/2.8", orig_connector_pin="coil +24V via NC of +1FU1-S1 (X530 X0:9 -> S1 -> X0:8), A2 to GND X10:13",
        voltage="24V DC", type="hardwired", mesa_board="", mesa_channel="",
        hal_pin="", status="used", notes="stays hardwired - drops when the head actuates S1; state read on E0.3 (7i77 input-03)")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS, delimiter=";")
        w.writeheader()
        w.writerows(out)
    used = sum(1 for r in out if r["status"] == "used")
    print(f"{OUT}: {len(out)} rows ({used} used)")
    by = {}
    for r in out:
        if r["status"] in ("used", "new"):
            by.setdefault(r["group"], 0); by[r["group"]] += 1
    print(by)


if __name__ == "__main__":
    main()
