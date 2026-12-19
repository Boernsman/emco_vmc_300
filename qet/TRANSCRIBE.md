# Transcribing one EMCO VMC300 circuit-diagram sheet into JSON

Each scanned sheet becomes one JSON file `qet/pages/p<NN>.json` (NN = 2-digit PDF page of
`BRN3C2AF484E5BC_000596.pdf`). `qet/tools/build.py` turns these into QElectroTech folios.

## Image and coordinates

Work on the upright (rotated) image of the page: `qet/scans/r150/p-NN.jpg` (150 dpi, ~1719x1208 px,
title block bottom right). For fine detail render a 300 dpi crop yourself, e.g.

```
pdftoppm -f NN -l NN -r 300 -gray -jpeg ../BRN3C2AF484E5BC_000596.pdf /tmp/x && magick /tmp/x-NN.jpg -rotate 90 -crop WxH+X+Y /tmp/crop.jpg
```

(coordinates of a 300 dpi image are exactly 2x those of the 150 dpi image).

**All coordinates in the JSON are pixel coordinates of the 150 dpi upright image.**
Give the frame calibration so the builder can map them onto the QElectroTech sheet:

```json
"frame": {"x1": 122, "x8": 1412, "ytop": 72, "ybottom": 1040}
```

- `x1` = x of the left border of column 1 = the **outer** left frame line (there is a second vertical
  margin line ~65 px further right; that is NOT it). The column numbers 1…7 are printed centred in their
  columns, each column is ~193 px wide; check: (x8 − x1) ≈ 7 × column width ≈ 1350.
- `x8` = x of the left border of column 8 (the legend column "No./8" on the right)
- `ytop` = y of the top frame line, `ybottom` = y of the top edge of the title block.

`qet/pages/p46.json` is a complete worked example (sheet 9 of =1FA0.M1) — read it first, together with
its image `qet/scans/r150/p-46.jpg`.

Be as precise as you can (±5 px). Symbols that sit in one vertical current path must get the same x.

## File layout

```json
{
  "pdf_page": 46,
  "sheet": {
    "plant": "=1FA0.M1",          // "=" field of the title block (Anlage)
    "location": "+1FP1",          // "+" field (Ort), "" if none
    "blatt": "9",                 // "Blatt" number
    "of": "9",                    // "v." number (total sheets of this plant), "" if unreadable
    "title_de": "EMCO - MASCHINENSTEUERTAFEL",
    "title_en": "EMCO - operating panel",
    "kind": "Stromlaufplan / SB/2", // text bottom-left of the Benennung field
    "date": "06.02.89", "drawn_by": "Nelwek",
    "drawing_no": "VMC300/810M/ST/D",
    "revisions": ["1 Teilapparat Nr.<7> neu 18.12.89"]   // change rows in the title block, if any
  },
  "frame": {...},
  "elements": [...],
  "outlines": [...],
  "nets": [...],
  "texts": [...],
  "uncertain": ["free text: things you could not read or are unsure about"]
}
```

## elements

```json
{"id": "k1", "type": "coil", "x": 640, "y": 420, "rot": 0,
 "label": "-K1", "comment": "24V DC"}
```

- `id`: unique within the page, short, lowercase (used only to reference pins in `nets`).
- `x`,`y`: the visual **centre** of the symbol (for motors: centre of the circle; for boxes see below).
- `rot`: 0, 90, 180 or 270 (clockwise). 0 = as listed below (two-terminal symbols vertical, pin `1` on top).
  rot 90 puts pin 1 on the right, rot 270 puts pin 1 on the left.
- `label`: device tag exactly as printed, e.g. `-K1`, `=1FB1.D1-Q1`, `-X2:15`, `X202:3`. For a terminal of
  a terminal strip use `-X2:15` (strip + terminal number). If the tag carries a different plant than the
  sheet (`=1FA1.C1-F1`), write the full tag.
- `comment`: technical data printed next to the device (rating, type, voltage, part no.), short; "" if none.
  Use `\n` for at most 2 lines.

### Symbol types and their pin names

| type | what | pins |
|---|---|---|
| `coil` | relay / contactor coil (master, cross-referenced) | `A1` (top), `A2` (bottom) |
| `coil_timer` | time relay coil | `A1`, `A2` |
| `coil_valve` | solenoid valve coil (Y…) | `1`, `2` |
| `coil_brake` | brake coil | `1`, `2` |
| `no` / `nc` | NO / NC contact of a relay, contactor or breaker | `1` (top), `2` (bottom) |
| `co` | changeover contact | `NC` (top-left), `NO` (top-right), `C` (bottom common) |
| `no_power3` | 3 main contacts of a contactor | top `1`,`3`,`5`, bottom `2`,`4`,`6` (left→right) |
| `pb_no` / `pb_nc` | push button | `1`, `2` |
| `estop` | emergency stop (NC, mushroom) | `1`, `2` |
| `sw_no` / `sw_nc` | manually operated switch (selector, toggle) | `1`, `2` |
| `key_no` | key switch | `1`, `2` |
| `ls_no` / `ls_nc` | limit / position switch | `1`, `2` |
| `ps_no` / `ps_nc` | pressure switch | `1`, `2` |
| `fs_no` / `fs_nc` | float / level switch | `1`, `2` |
| `ts_nc` | thermal contact / thermostat | `1`, `2` |
| `mech_no` / `mech_nc` | other mechanically operated contact | `1`, `2` |
| `prox` | proximity sensor (3-wire) | `+` (top), `-` (bottom), `OUT` (right) |
| `fuse` | fuse | `1`, `2` |
| `cb` | 1-pole circuit breaker (MCB) | `1`, `2` |
| `fuse3` | 3 fuses in one group | top `1`,`3`,`5`, bottom `2`,`4`,`6` |
| `cb3` | 3-pole breaker / main switch | top `1`,`3`,`5`, bottom `2`,`4`,`6` |
| `mpcb3` | motor protection breaker 3-pole | top `1`,`3`,`5`, bottom `2`,`4`,`6` |
| `ol3` | thermal overload relay 3-pole | top `1`,`3`,`5`, bottom `2`,`4`,`6` |
| `lamp` | indicator / work lamp | `1`, `2` |
| `led` | LED | `1` (anode, top), `2` |
| `res` / `cap` / `diode` / `choke` / `varistor` | passive parts (diode: `1` anode top) | `1`, `2` |
| `motor3` | 3-phase motor (circle) | `U`,`V`,`W` (all on top, left→right) |
| `motor_dc` | DC motor | `A1`,`A2` (top) |
| `motor1` | single-phase motor | `1`,`2` (top) |
| `fan` | fan | `1`,`2` (top) |
| `tacho` | tacho generator TG | `1`,`2` (top) |
| `trafo1` | 1-phase transformer | primary `1`,`2` (top), secondary `3`,`4` (bottom) |
| `trafo3` | 3-phase transformer | primary `U1`,`V1`,`W1` (top), secondary `U2`,`V2`,`W2` (bottom) |
| `terminal` | terminal of a terminal strip (small circle) | `1` (top), `2` (bottom) |
| `pin` | contact of a plug connector (fork/socket symbol) | `1` (top), `2` (bottom) |
| `pe` | protective earth | `PE` (top) |
| `gnd` | chassis/signal ground | `GND` (top) |
| `ref` | off-sheet reference at a wire end (e.g. `1L/2.2`) | `1` (the wire side; rot 0 = wire comes from the left) |
| `box` | any other device drawn as a rectangle (drive, PSU, board, encoder, rectifier, PLC card…) | see below |

Anything that fits none of these: use `box`.

### box

```json
{"id": "a1", "type": "box", "x": 300, "y": 200, "w": 160, "h": 120, "label": "=1FC1.U1-A1",
 "comment": "BUS 21-7.5", "text": "Achsantrieb X\nservo drive", "symbol": "drive", "dashed": false,
 "pins": [{"name": "X1:1", "side": "n", "x": 320, "y": 200},
          {"name": "4",    "side": "s", "x": 360, "y": 320}]}
```

- here `x`,`y` = **top-left** corner, `w`,`h` = size, in image pixels.
- `pins`: every connection point on the box edge, with the printed pin name (must be unique within the box;
  add a suffix like `4b` if repeated) and the side (`n` top, `s` bottom, `w` left, `e` right) and its
  position (x,y on that edge).
- `symbol`: `"drive"` draws a converter symbol inside, otherwise omit.
- `text`: short description inside the box (≤ 4 lines).
- `dashed`: true when drawn dashed.

## outlines

Dashed/dash-dot rectangles that only group things (device enclosures, operating panel, cable shields) and
have no pins of their own:

```json
{"x": 270, "y": 370, "w": 580, "h": 420, "label": "-A7", "dashed": true}
```

## nets

Each net is one electrically connected wire run, listing pins **in the order the wire visits them**
(so the builder can draw it as a chain, e.g. along a supply rail from left to right):

```json
{"nodes": ["f1:2", "k1:A1", "k3:A1"], "name": "24V"}
```

- node = `<element id>:<pin name>`.
- `name` (optional) = potential name printed on the line (`L1`, `+24V`, `0V`, `1L1`, `X02402:3`…).
- A wire that leaves the sheet ends at a `ref` element (`"r1:1"`).
- A wire that ends at a bare line end with only a text: put a `ref` element there with the text as label.
- Wires that cross without a dot are NOT connected.

## texts

Free texts that are not labels/comments of an element: column-8 legend entries, path numbers `<2>`,
headings, notes, voltage annotations (`3 x 380V 1L1...3`), cross-reference marks under coils, etc.

```json
{"x": 1450, "y": 140, "text": "Stromsteuertanzeige / actual value of current"}
```

`x`,`y` = top-left of the text. Keep each text to one line; split long blocks. For the legend in
column 8 merge the German and English entry of the same number into one text `"2 LED Hauptantrieb EIN / LED main drive ON"`
placed at the German entry's position. Skip the title block, column numbers and the frame itself.

## Quality rules

- Read every label and value carefully; zoom (300 dpi crop) where the 150 dpi image is unclear.
  Never invent values: put doubtful ones in `uncertain` and use your best reading with a trailing `?`.
- Every pin used in `nets` must exist on its element. Every element should normally appear in a net.
- Validate with `python3 qet/tools/check_page.py qet/pages/pNN.json` (exits non-zero and lists problems).
