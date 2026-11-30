# PowerLenz evaluation posters (draft)

Three A2 portrait posters, read left to right: **1 The idea · 2 How it works · 3 What we are building**.

**Design: Focal.** Each sheet opens on a black spotlight stage (sheet 1: the oversized clamp and the combined signal; sheet 2: the circuit diagram; sheet 3: the whole product), with a compact tile grid below and the team block at the bottom right. The product name is typeset as Power**Lenz**; no company logo is used.

Print files with 3 mm bleed (426 x 600 mm), previews, `side-by-side.png` and one combined PDF are in `output/`.

Sources: [`SOURCES.md`](SOURCES.md).

## Before printing

1. **Team block:** fill in `TEAM` at the top of `src/build.py` (number, six names with roll numbers, mentor), then rebuild.
2. **User study** (poster 1) shows the survey questions only; add charts once responses exist.
3. **Enclosure:** the box in the renders and blueprint is still the generated stand-in from `src/cad.py`. The posters no longer label it a mock, so either adopt it as the team's concept or replace `cad/` and the renders with the team's own design.
4. Check the claims: the posters describe the design as aims (nothing built or tested yet). Update that if it changes.
5. Print a section of each sheet at 100% on A4 to check the small text, and a colour proof on the glossy stock.

## Printer notes

- Trim size A2 (420 x 594 mm); the PDFs include 3 mm bleed on every side and have no crop marks.
- Colours are RGB. Ask the print shop to convert to their glossy CMYK profile and show a proof; check the navy and brass.
- Fonts are embedded.

## Rebuild

```
cd src
python3 fetch_fonts.py                              # once: downloads the fonts
~/.local/share/cad-venv/bin/python cad.py           # stand-in enclosure (needs build123d)
~/.local/share/poster-venv/bin/python render.py     # clamp and enclosure renders (needs playwright, network for three.js)
for v in clamp hero exploded; do python3 crop.py ../assets/renders/$v.png; done
python3 build.py                                    # poster HTML
~/.local/share/poster-venv/bin/python export.py     # PDFs, previews and layout check
```

`assets/pcb.glb` was exported with `kicad-cli` from the board on `circuit_design`; `assets/renders/board.png` is `hardware/kicad/exports/3d/powerlenz-pcb-3d.png` from that branch, trimmed.

## Look

Colours are in `src/themes.py`; layout and styles in `src/build.py` (`GRIDS`, `focal_css()`, `relayout()`). Bricolage Grotesque for headings, IBM Plex Sans for text and large readings, Roboto for numbers and prices. The current clamp is a 3D model of an SCT-013-000 type split-core clamp, drawn in `src/render.html`.

Signal graphics and the app screen are illustrations, not measurements.
