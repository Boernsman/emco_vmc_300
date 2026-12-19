# Mesa firmware (7i92T + 7i77 + 7i84)

The FPGA "firmware" is a **stock Mesa bitfile**; nothing has to be compiled.

| Item | Value |
|---|---|
| Board | 7i92T (Efinix T20 FPGA, Ethernet) |
| Daughter card | 7i77 on the 7i92T's 26-pin header P2 (or P1) via a DB25 cable |
| Expansion | 7i84 on the 7i77's serial expansion port → sserial channel 2 |
| Bitfile | the 7i92T configuration for **one 7i77** from Mesa's `7i92t.zip` (name like `7i92t_7i77d.bin`, **check the zip** – the name differs between releases) |
| IP | 10.10.10.10 (set the 7i92T IP jumpers, see its manual); PC NIC 10.10.10.1/24 |

## Steps
1. Install a **current mesaflash** (≥ 3.5; old versions can brick a 7i92T).
2. Download `7i92t.zip` from mesanet.com, unzip, pick the 7i77 bitfile.
3. `./flash.sh path/to/7i92t_7i77d.bin` – reads the board, writes the file, reloads, prints the pinout.
4. Check the pinout lists 6 encoders and the sserial port; then `halrun` + `loadrt hostmot2`
   + `loadrt hm2_eth board_ip=10.10.10.10` and `show pin 7i77` / `show pin 7i84` must list
   `hm2_7i92.0.7i77.0.0.input-00`, `...7i77.0.1.analogout0`, `...7i84.0.2.input-00`.
   If the 7i84 shows a different channel, change `7i84.0.2` in `hal/panel.hal` and `docs/io-map.csv`.
