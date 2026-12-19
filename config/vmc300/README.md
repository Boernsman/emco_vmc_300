# LinuxCNC configuration – EMCO VMC 300, Mesa 7i92T + 7i77 + 7i84

LinuxCNC 2.9.x. Signal assignment: [`docs/io-map.csv`](../../docs/io-map.csv). Background: [`PLAN.md`](../../PLAN.md).

> **Not tested on the machine.** Every value marked **[TBD-M]** (INI) and every input marked **[POL]**
> (`hal/hw/mesa.hal`) must be measured/checked before the drives are powered.

## Quick start

```
./setup.sh --iface enp3s0          # real machine: packages, network for the Mesa, install, autostart
./setup.sh --sim --skip-net        # simulation only (any LinuxCNC 2.9 PC, no Mesa card)
linuxcnc ~/linuxcnc/configs/vmc300/sim.ini
```

Firmware for the 7i92T: [`firmware/README.md`](firmware/README.md) (`firmware/flash.sh`).

## Layout

| File | Content |
|---|---|
| `vmc300.ini` | machine; edit this one |
| `sim.ini` | **generated** by `tools/make_sim_ini.py` (same machine, simulated hardware) |
| `hal/core.hal` | kinematics + motion |
| `hal/hw/mesa.hal` | **hardware layer**: Mesa boards, X/Y/Z servo loops, every Mesa pin → named signal |
| `hal/hw/tani.hal` | optional 4th axis (TANI 125) |
| `hal/sim/sim.hal` | **simulation layer**: the same signals without hardware (inputs "OK", ideal servos, simulated carousel) |
| `hal/logic.hal` | E-stop chain, machine faults, drive-ready checks, door/clamping inhibit, outputs, handwheel |
| `hal/spindle.hal` | spindle command mux (speed / M19 orient / carousel), at-speed |
| `hal/atc.hal` | tool carousel, Z-limit raise for M6 |
| `hal/panel.hal` | EMCO operating panel keys, 5-bit override switch |
| `hal/lube.hal` | interval lubrication, lube button |
| `hal/postgui.hal` | signals for the `bitcrush_mill` screen |
| `nc_subroutines/vmc300_m6.ngc`, `python/` | M6 remap (tool change) |
| `subroutines/tani_move.ngc` | 4th axis: unclamp, move, clamp |
| `components/` | `vmc300_atc.comp`, `vmc300_carousel_sim.comp` |
| `qtvcp/screens/bitcrush_mill/`, `bin/emco-qtvcp` | touch screen 1280×800 |
| `systemd/` | autostart after desktop login (installed by `setup.sh`) |
| `tools/check_config.py` | static check of the HAL/INI without LinuxCNC |
| `tools/test_atc.py` | behaviour test of the tool changer (C compiler only) |

The logic files use only signal names, so the simulation swaps one file (`hal/hw/mesa.hal` →
`hal/sim/sim.hal`) and everything else, including the screen, runs unchanged.

## Safety logic (hal/logic.hal)

- The E-stop is hardwired through a safety relay; LinuxCNC follows its "chain OK" contact (E0.0) and
  adds its own enable in series (7i84 output-00).
- These drop the machine to E-stop: safety relay open, spindle-drive or spindle-fan over-temperature
  (E1.2, E1.1), and – only after the drive power has been on for 2 s – drive supply fault (E2.3) and
  spindle drive "not ready" 1 s after its enable (E2.7). Axis drives not ready → joint amp fault.
- Door open → feed hold + spindle inhibit. `[WORKHOLDING]INTERLOCK = 1` adds the clamping pressure
  switches (E1.5/E1.6) to that.
- No hard-limit inputs exist on this machine's I/O list: soft limits only.

## Simulation

All machine inputs are "OK". Change one while it runs, e.g. `halcmd sets door-closed 0`,
`halcmd sets therm-spindle 1`. The carousel is simulated: M6 moves Z up to `[ATC]CHANGE_Z`, the
spindle turns the carousel to the pocket and Z comes down again.

## Checks before committing

```
python3 tools/make_sim_ini.py
python3 tools/check_config.py vmc300.ini sim.ini
python3 tools/test_atc.py
```
