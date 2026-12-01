# PowerLenz evaluation posters (draft)

Three A2 portrait posters, read left to right: **1 The idea · 2 How it works · 3 What we are building**.

**Design: Focal.** Each sheet opens on a black spotlight stage (sheet 1: the oversized clamp and the combined signal; sheet 2: the circuit diagram; sheet 3: the whole product), with a compact tile grid below and the team block at the bottom right. The logo is the Sixteen Amps symbol with the PowerLenz name.

Print files with 3 mm bleed (426 x 600 mm), previews, `side-by-side.png` and one combined PDF are in `output/`.

Sources: [`SOURCES.md`](SOURCES.md).

## Before printing

1. **Team block:** check the group number, names, roll numbers and mentor (`TEAM` at the top of `src/build.py`).
2. **No user study** is shown. Poster 1 has a use-cases tile in that place; add survey results back if the evaluation asks for them.
3. **Enclosure:** the renders come from `../../parts/revised/` (revision I), a model built around our board. Its fit has not been checked.
4. Check the claims: the posters describe the design as aims (nothing built or tested yet). Update that if it changes.
5. Print a section of each sheet at 100% on A4 to check the small text, and a colour proof on the glossy stock.

## Printer notes

- Trim size A2 (420 x 594 mm); the PDFs include 3 mm bleed on every side and have no crop marks.
- Colours are RGB. Ask the print shop to convert to their glossy CMYK profile and show a proof; check the navy and brass.
- Fonts are embedded.

## Rebuild

```
cd ../../parts/revised
~/.local/share/cad-venv/bin/python enclosure.py                  # model and STL files
~/.local/share/poster-venv/bin/python render/render.py           # product views; poster views go to assets/renders/
cd ../../documentation/posters/src
python3 fetch_fonts.py                                           # once
~/.local/share/poster-venv/bin/python render.py && python3 crop.py ../assets/renders/clamp.png   # poster 1 clamp
python3 build.py && ~/.local/share/poster-venv/bin/python export.py
```

The coloured board is exported with `kicad-cli` (GLB and STEP) from the `circuit_design` branch into `parts/revised/board/`; the navy mask and brass traces are applied in the renderer.

## Look

Colours are in `src/themes.py`; layout and styles in `src/build.py` (`GRIDS`, `focal_css()`, `relayout()`). Bricolage Grotesque for headings, IBM Plex Sans for text and large readings, Roboto for numbers and prices. The current clamp is a 3D model of an SCT-013-000 type split-core clamp, drawn in `src/render.html`.

Signal graphics and the app screen are illustrations, not measurements.
