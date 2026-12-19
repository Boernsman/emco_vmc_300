# Transcribing one EMCO terminal-plan page (Klemmenplan / Steckerleiste) into JSON

Source: `BRN3C2AF484E5BC_000518.pdf` (78 pages). Upright 150 dpi images: `qet/scans/k150/p-NN.jpg`
(NN = 2-digit page). Output: `qet/klemm/kNN.json`. Worked example: `qet/klemm/k01.json` (page 1).

The 150 dpi image is too coarse for the small plotter text. **Read every row from 300 dpi crops**:

```
pdftoppm -f N -l N -r 300 -gray -jpeg BRN3C2AF484E5BC_000518.pdf <scratch>/k && \
magick <scratch>/k-NN.jpg -rotate 270 <scratch>/kNN.jpg      # upright, ~3433x2415
magick <scratch>/kNN.jpg -crop 1700x600+700+400 <scratch>/c1.jpg   # then crop band by band
```
(If a page comes out upside down after -rotate 270, use -rotate 90 instead and note it in `uncertain`.)

## Page layout (left → right)

1. left cable block: `Nr. Typ Querschn. Kabel` + `Aderbezeichnung` (cable/core on the "von" side) — usually empty
2. **von** `=Anlage+Ort-BMK:Anschl` — device/terminal the field wire comes FROM
3. **Querverweis** — circuit-diagram reference (`=1FA0.C0/1.2` = plant/sheet.path)
4. circle column: `o` = terminal; a dot with a vertical bar joining it to the next row's dot = **bridge** (jumper)
5. **Klemmen-Nr.** — terminal number
6. **nach** `=Anlage+Ort-BMK:Anschl` — device the wire goes TO
7. right cable block: `Aderbezeichnung` + `Nr. Typ Querschn. Kabel` (cable/core on the "nach" side)
8. **Bemerkung / Signal** — signal names (one per row, aligned with the rows)

Header: `Anschlußleiste +1FL1-X2` (or `Steckerleiste …`): the strip/connector designation → `strip`.
Title block: `=` and `+` fields, Blatt / v., title (Benennung, DE + EN line), Datum, Bearb., revision rows.

## JSON

```json
{
  "pdf_page": 3,
  "strip": "+1FL1-X2",
  "kind": "Anschlußleiste",              // or "Steckerleiste" etc. as printed
  "sheet": {"plant": "=10", "location": "+1FL1", "blatt": "2", "of": "21",
            "title_de": "KLEMMEN-PLAN (SCHRANK)", "title_en": "terminal strip (switch cabinet)",
            "date": "01.03.89", "drawn_by": "Nelwek", "drawing_no": "VMC300/810M/ST/D",
            "revisions": ["1 KLEMME +1FL1-X2:5 NEU 27.05.89", "2 KLEMME 33/43/53 Änderung 18.12.89"]},
  "rows": [
    {"terminal": "1", "from": "=1FA0.E3-F1", "xref": "=1FA0.E0/1.2", "to": "=1FA0.E3-M1",
     "bridge": true, "signal": "", "cable_from": "", "core_from": "", "cable_to": "", "core_to": ""}
  ],
  "notes": ["free text on the page that is not part of a row, e.g. 'Gerätelüfter 1 BUC' block in Bemerkung"],
  "uncertain": ["row/field: what is unclear"]
}
```

Rules
- One row per table line that has **any** content, top to bottom, in printed order. Skip completely empty lines
  (circle only, no number, no text).
- A line that only continues the previous terminal (second wire on the same terminal, number cell empty): make a
  row with `"terminal": ""` — the generator attaches it to the terminal above.
- Same terminal number printed twice: keep both rows as printed.
- `bridge: true` when this terminal's dot is joined by a bar to the **next** row's terminal.
- Copy designations exactly as printed, including `=`/`+`/`-`/`:`. The plotter font draws `0` like `8`/`O`
  and `A` like `R` — use context (the same tags appear across rows/pages: `=1FA0.C0`, `=1FB1.U1`, `+1FL1`, `+1FU1`)
  and mark real doubts with `?` and in `uncertain`.
- Signal names (Bemerkung column) belong to the row they are printed beside. Vertical markers in that column
  (like `1L1 ┤` brackets spanning rows) → put the marker text on each spanned row's `signal` if it clearly
  applies, else into `notes`.
- Omit optional keys that are empty (cable_*/core_*), keep `terminal`, `from`, `xref`, `to`, `bridge`, `signal`.

Validate: `python3 qet/tools/check_klemm.py qet/klemm/kNN.json` (must report 0 errors).
