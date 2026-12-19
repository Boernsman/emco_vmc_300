# Custom HAL components

| File | Purpose |
|---|---|
| `vmc300_atc.comp` | tool carousel state machine (hal/atc.hal, PLAN.md §10) |
| `vmc300_carousel_sim.comp` | simulated carousel sensors for `sim.ini` (hal/sim/sim.hal) |

`setup.sh` installs both (`sudo halcompile --install …`, needs `linuxcnc-uspace-dev`).
Behaviour test without LinuxCNC (any PC with a C compiler): `python3 tools/test_atc.py`.
