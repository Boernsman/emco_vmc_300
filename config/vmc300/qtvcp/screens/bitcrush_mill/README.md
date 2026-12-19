# bitcrush_mill: QtVCP screen for the EMCO VMC 300 retrofit

![Layout preview](../../../../../docs/images/bitcrush_mill_preview.png)

*Rendering with sample values: `python3 build/qtvcp/render_preview.py` (needs PyQt5, no LinuxCNC). It also writes
`docs/images/bitcrush_mill_settings.png`. The toolpath preview and program listing are drawn by the script.*

1280×800 touch screen for LinuxCNC **2.9.x** QtVCP, the mill sibling of `bitcrush_lathe` (EMCO PC Turn 50): same
stylesheet, colours, fonts, cards, top bar, mode tabs and bottom bar. Stock `qtvcp.widgets` classes only.

| File | Purpose |
|---|---|
| `bitcrush_mill.ui` | Generated layout – do not edit, run `python3 build/qtvcp/gen_ui.py > config/vmc300/qtvcp/screens/bitcrush_mill/bitcrush_mill.ui` |
| `bitcrush_mill.qss` | Stylesheet (lathe QSS + `droMill` role, belt rules removed) |
| `bitcrush_mill_handler.py` | Tabs, pills, spindle text/bar, progress, parts, single block, Lube button, status grid, tool changer indicators |
| `../../../bin/emco-qtvcp` | Launcher that scales the 1280×800 layout to the monitor (`[DISPLAY]SCREEN_SCALE`) |

## Differences from bitcrush_lathe
- X / Y / Z DRO cards (joints 0/1/2, 44 px DRO instead of 56 px so three axes and the spindle fit), Touch off / Zero; no diameter/radius label, the X card shows the active G5x.
- Pill `G54 · mm · G17`; name/subtitle `VMC 300` / `EMCO · Mesa 7i92T/7i77` (name is replaced by `[EMC]MACHINE`).
- Preview `GCodeGraphics` `_view = p`, buttons P / Z / X / Y (`view_change_action`), Fit (handler), Clear. Without a program, Fit uses the soft limits.
- Spindle card: actual / commanded rpm, direction, override, speed bar, CCW / Stop / CW. No G96/G97 segment, no belt selector.
- Tool card: number, comment, Ø, wells *Length (Z)* (`tool_offset_status` index 2) and *Diameter* (`tool_diameter_status`); turret replaced by four tool-changer indicators.
- Bottom bar: Flood M8 (`flood_action`), Mist M7 (`mist_action`, coolant pump 2), Lube (one-shot pin) instead of Coolant/Light.
- Manual page: X± / Y± cross, Z+ / Z− column, jog rate, Home all.
- No EMCO panel softkeys (the VMC panel has none wired to the screen).

## HAL pins (component `bitcrush_mill`, nets in `hal/postgui.hal`)
| Pin | Dir | Shown as |
|---|---|---|
| `estop-ok`, `safety-ok`, `drive-supply-ok`, `door-closed`, `x/y/z-ready`, `spindle-ready`, `lube-level-ok` | in bit | high = green, low = red |
| `x/y/z-home`, `spindle-zero-speed`, `lube-pressure` | in bit | high = blue |
| `therm-spindle`, `therm-fan`, `therm-coolant`, `therm-lube` | in bit | high = red (fault) |
| `atc-strobe`, `atc-pos1`, `atc-zpos`, `atc-precontrol` | in bit | tool card indicators, high = blue |
| `lube-manual` | out bit | 500 ms pulse on Lube; postgui.hal ORs it into `os.lube.in` (one lube cycle, only while machine is on) |
| `parts-done` | out s32 | completed program runs, reset on file load |

## Known limitations
- Tool change is automatic (M6 remap + `vmc300_atc`, see hal/atc.hal); the indicators show the carousel sensors. `toolDialog_option` is off.
- Polarity of the [POL] inputs (therm-*, lube level, door, home switches) is unverified – the colours follow the raw signals.
- Single block, part counter, Fit and M1 behave as on the lathe (see bitcrush_lathe README).
- Not tested on a running LinuxCNC; the .ui was loaded with stub widgets and the property names were checked against 2.9.
