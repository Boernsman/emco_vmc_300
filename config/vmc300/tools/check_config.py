#!/usr/bin/env python3
"""Static check of the LinuxCNC configuration without LinuxCNC (CI / before a machine test).

    python3 tools/check_config.py vmc300.ini sim.ini

Checks, per INI:
  - every HAL file exists; every [SECTION]KEY used in HAL is defined in the INI
  - every component instance referenced by setp/net/addf has been loaded (loadrt names= / count=)
  - every loaded realtime instance is addf'd to a thread
  - no pin appears in two nets
  - no signal has two writers ('<=' sources or 'sets' on a written signal)
  - signals that are read but never written (warning)
This is a plausibility check, not a substitute for halrun on a LinuxCNC machine.
"""
import os, re, sys

BUILTIN = ("hm2_", "motion.", "joint.", "axis.", "iocontrol.", "halui.", "spindle.", "ini.",
           "bitcrush_mill.", "hal_manualtoolchange.")
NO_FUNCT = {"weighted_sum", "trivkins", "motmod", "hostmot2", "hm2_eth"}          # these add a shared function (process_wsums)


def read_ini(path):
    # LinuxCNC INIs may repeat keys (HALFILE, REMAP) -> collect them manually
    multi = {}
    sec = None
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        m = re.match(r"^\[(.+)\]$", line)
        if m:
            sec = m.group(1); continue
        if not line or line[0] in "#;" or "=" not in line or sec is None:
            continue
        k, v = [x.strip() for x in line.split("=", 1)]
        multi.setdefault((sec, k), []).append(v)
    return multi


def check(ini_path):
    base = os.path.dirname(os.path.abspath(ini_path))
    ini = read_ini(ini_path)
    errs, warns = [], []
    get = lambda s, k: ini.get((s, k), [None])[0]
    files = ini.get(("HAL", "HALFILE"), []) + ini.get(("HAL", "POSTGUI_HALFILE"), [])
    loaded, addfed, pin_net, writers, readers, sets, bidir = {}, set(), {}, {}, {}, set(), set()

    def subst(text, fn, ln):
        def r(m):
            sec, key = m.group(1), m.group(2)
            v = get(sec, key)
            if v is None:
                errs.append(f"{fn}:{ln}: [{sec}]{key} not defined in {os.path.basename(ini_path)}")
                return "UNDEF"
            return v
        return re.sub(r"\[([A-Z0-9_]+)\]\(?([A-Z0-9_]+)\)?", r, text)

    for fn in files:
        p = os.path.join(base, fn)
        if not os.path.exists(p):
            errs.append(f"HAL file missing: {fn}"); continue
        for ln, raw in enumerate(open(p, encoding="utf-8"), 1):
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            line = subst(line, fn, ln)
            tok = line.split()
            cmd = tok[0]
            if cmd == "loadrt":
                comp = tok[1]
                m = re.search(r"names=([^\s]+)", line)
                if m:
                    for n in m.group(1).split(","):
                        loaded[n] = comp
                elif comp == "weighted_sum":
                    m = re.search(r"wsum_sizes=([^\s]+)", line)
                    for i, _ in enumerate((m.group(1) if m else "1").split(",")):
                        loaded[f"wsum.{i}"] = comp
                else:
                    m = re.search(r"count=(\d+)", line)
                    for i in range(int(m.group(1)) if m else 1):
                        loaded[f"{comp}.{i}"] = comp
            elif cmd == "loadusr":
                n = tok[-1]
                loaded[n] = "usr"; addfed.add(n)
            elif cmd == "addf":
                f = tok[1]
                if f == "process_wsums":
                    addfed.update(k for k, v in loaded.items() if v == "weighted_sum")
                    continue
                inst = f.rsplit(".", 1)[0] if f.count(".") >= 1 else f
                for cand in (f, inst, f.rsplit(".", 2)[0]):
                    if cand in loaded:
                        addfed.add(cand); break
            elif cmd in ("setp", "net"):
                if cmd == "setp":
                    pins = [tok[1]]
                else:
                    sig = tok[1]
                    rest = tok[2:]
                    mode = "?"
                    pins = []
                    for t in rest:
                        if t in ("<=", "=>", "<=>"):
                            mode = t; continue
                        pins.append(t)
                        if t in pin_net and pin_net[t] != sig:
                            errs.append(f"{fn}:{ln}: pin {t} already in net {pin_net[t]}, now {sig}")
                        pin_net[t] = sig
                        src_first = (mode == "?" and "=>" in rest)          # 'net sig src => dst'
                        if mode == "<=>":                                  # I/O pins (index-enable)
                            sets.add(sig) if False else readers.setdefault(sig, []).append(t)
                            bidir.add(sig)
                        elif mode == "<=" or src_first:
                            writers.setdefault(sig, []).append(f"{t} ({fn}:{ln})")
                        else:
                            readers.setdefault(sig, []).append(t)
                for pn in pins:
                    if pn.startswith(BUILTIN):
                        continue
                    if not any(pn.startswith(n + ".") for n in loaded):
                        errs.append(f"{fn}:{ln}: {pn}: component not loaded")
            elif cmd == "sets":
                sets.add(tok[1])
    for n, comp in loaded.items():
        if comp != "usr" and n not in addfed and comp not in NO_FUNCT:
            warns.append(f"loaded but never addf'd: {n} ({comp})")
    for sig, w in writers.items():
        if len(w) > 1:
            errs.append(f"signal {sig} has {len(w)} writers: {', '.join(w)}")
        if sig in sets:
            errs.append(f"signal {sig} is set with 'sets' but also written by {w[0]}")
    for sig in readers:
        if sig not in writers and sig not in sets and sig not in bidir:
            warns.append(f"signal {sig} is read but never written (source missing or written by a '=>' pin)")
    return errs, warns


if __name__ == "__main__":
    bad = 0
    for ini in sys.argv[1:] or ["vmc300.ini"]:
        e, w = check(ini)
        print(f"{ini}: {len(e)} errors, {len(w)} warnings")
        for x in e: print("  ERROR", x)
        for x in w: print("  warn ", x)
        bad |= bool(e)
    sys.exit(1 if bad else 0)
