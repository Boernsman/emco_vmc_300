# EMCO VMC 300 – electrical documentation and Mesa / LinuxCNC retrofit

The EMCO VMC 300 is a vertical machining centre from around 1990 with a SINUMERIK 810M control and Baumüller
drives. This repository holds a redrawn electrical documentation and a retrofit design that replaces the 810M with a
**Mesa 7i92T + 7i77 + 7i84** running **LinuxCNC 2.9**, keeping all drives, motors and encoders.

| Path | Content |
|---|---|
| `qet/VMC300.qet`, `qet/VMC300.pdf` | [QElectroTech](https://qelectrotech.org) project: 46 redrawn circuit diagrams, **8 retrofit draft sheets** (safety circuit, power/Mesa, setpoints, encoders, I/O), 39 terminal plans with native terminal strips, components list (215 entries), coil↔contact cross-references |
| `qet/pages`, `qet/klemm`, `qet/parts` | transcriptions (JSON) the project is generated from; `qet/tools/build.py` rebuilds it |
| `qet/REVIEW.md` | readings that were uncertain in the scans – check against the paper originals |
| `qet/*.csv` | BOM, terminal plan, components list |
| `docs/io-map.csv` | every 810M interface signal (I/O, setpoints, enables, encoders) mapped to a Mesa channel / HAL pin |
| `config/vmc300/` | LinuxCNC config: HAL/INI, safety/fault logic, spindle orient, spindle-driven carousel tool changer (component + M6 remap), `bitcrush_mill` QtVCP screen, **simulation** (`sim.ini`), **`setup.sh`** for the LinuxCNC PC, Mesa flashing notes – see its [README](config/vmc300/README.md) |
| `docs/retrofit-bom.csv` | parts to buy for the retrofit |
| `PLAN.md` | retrofit plan, findings from the documentation, hardware decision |

![bitcrush_mill screen](docs/images/bitcrush_mill_preview.png)

> **Safety:** this machine contains mains voltage and moving parts. The retrofit is a design that has **not been
> tested on a machine**. Every value marked **[TBD-M]** / **[POL]** must be measured before anything is connected.
> The E-stop chain must be hardwired through a safety relay. Use at your own risk – see [LICENSE](LICENSE).

Rebuild the QElectroTech project (macOS/Linux, QElectroTech ≥ 0.200 with its bundled `qet_mcp.py`):

```
python3 qet/tools/build.py --no-scans
```

The last step (`qet/tools/textlayout.py`, needs `pdftotext` from poppler) moves labels, comments and notes
so that no text overlaps another text, a wire, a symbol or the title block. It can also be run on its own on a
finished project; `--refresh-boxes` swaps changed device-box symbols in without a rebuild.

Related: [EMCO PC Turn 50 retrofit](https://github.com/Boernsman/emco_pc_turn_50). See [NOTICE.md](NOTICE.md).
