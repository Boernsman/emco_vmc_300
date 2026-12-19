# Transcribing the EMCO "Gerätestückliste / appliance list" into JSON

Source: `BRN3C2AF484E5BC_000596.pdf` (original scan, not in this repo), pages 10–24 (typed list, portrait).
150 dpi images: render with `pdftoppm -r 150`.
For small or faint text render 300 dpi: `pdftoppm -f N -l N -r 300 -gray -jpeg BRN3C2AF484E5BC_000596.pdf <scratch>/x`
and crop with `magick`.

Output: `qet/parts/gNN.json` (NN = PDF page, 2 digits):

```json
{
  "pdf_page": 11,
  "list_page": "2",
  "date": "06.04.90",
  "rows": [
    {"plant": "=1FA0.E2", "location": "+1FL1", "bmk": "-F1", "path": "1.4", "part_no": "ZEE750080",
     "description": "GLASROHRSICHERUNG 2,5A/M 5X30", "order_no": "", "manufacturer": "WICKMANN", "function": ""}
  ],
  "uncertain": []
}
```

Column mapping: `Anlage` → plant, `Ort` → location, `BMK` → bmk, `Pfad` → path, `SachNr.` → part_no.
The right block has up to three kinds of lines: technical description (first line(s)), order number
(Bestellnummer), function text (Funktionstext), and the manufacturer (right-aligned, usually on the
last line). Join several description lines with " " into `description`. Put a line that is clearly an
order/type number of the manufacturer into `order_no`, and a functional explanation ("Hauptschalter",
"Achsantrieb X") into `function`. If unsure, keep it in `description`.

- One row per entry (entries are separated by dashed lines), in printed order.
- If a row leaves Anlage/Ort blank (continuation of the one above), repeat the previous values.
- Copy exactly as printed (umlauts as printed, upper case kept). Doubts → `?` and `uncertain`.
- Also record header/footer remarks that are not entries in `uncertain` only if relevant.

Validate: `python3 -c "import json,sys; [json.load(open(f)) for f in sys.argv[1:]]; print('ok')" qet/parts/g*.json`
and check every row has plant, bmk and description.
