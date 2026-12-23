# Posters and signs

Print material for Orkide Thai, drawn in code: a Python script generates the
spruce, adds the website's orchid and lets Chrome render the PDFs and the PNG.
Not part of the website; folders starting with an underscore are never published.

## Layout

- `fonts/`: shared fonts with their licences. Charm (close to the logo's
  lettering) for the name and greetings, Figtree for facts.
- One folder per job, with its own `build.py` and the finished files.
- `julstangt-2026/`: Christmas closing. **The one to copy from.** Its
  `web_spruce.py` draws `svg/spruce.svg` for the website's closing notice.

## Make a new one

1. Copy `julstangt-2026/` to `<job>-<year>/`, directly under `_print/` (the
   script finds the fonts and the orchid by relative path). Delete the copied
   PDFs and PNG.
2. In `build.py`, change the texts at the top, the `<title>`, the output
   names at the bottom and the docstring.
3. Run `python3 _print/<job>-<year>/build.py` (needs google-chrome).
4. Look at every output (`pdftoppm -r 100 -png` for the PDFs) and fix flaws.

For a sign that is not about Christmas, replace the art (`colour_art`,
`line_art`) and keep the orchids, fonts, colours and page setup.

## What to deliver

- Facebook: PNG in colour, 4:5, 1080 x 1350. More pixels are only scaled down.
- Printer: A4 PDF in black line art, little ink. Redraw as outlines; do not
  just turn the colours grey.
- Optional: A4 PDF in colour.

## Check

- Dates, weekday and time, against the website's opening hours and
  `_data/closure.yml`.
- Charm has long tails: "J" and "g" can hit the line below.
- Keep art about 5 mm from the paper edge; printers clip there.

## Shared code

Copy for now. When a third job needs the same functions, move them to a
common file in `_print/`.
