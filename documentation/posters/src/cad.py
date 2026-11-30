"""MOCK enclosure for PowerLenz: a placeholder concept, to be replaced by the team's own CAD.

Run with the CAD environment:  ~/.local/share/cad-venv/bin/python cad.py
Writes  cad/powerlenz-enclosure-mock.step  (editable in SolidWorks), STL parts for rendering,
and orthographic line drawings with the real dimensions of this mock.
Dimensions are provisional: only the 154 x 86 mm board outline and hole positions come from the PCB.
"""
import json
from pathlib import Path

from build123d import (Align, Axis, Box, Compound, Cylinder, Location, Pos, Rot, export_step, export_stl, fillet, chamfer)

OUT = Path(__file__).resolve().parent.parent / "cad"
W, H = 174.0, 120.0            # outer width and height (mm)
BASE_D, LID_D = 30.0, 16.0     # depth of base and lid
WALL, R = 2.4, 14.0
PCB_W, PCB_H = 154.0, 86.0
PCB_X, PCB_Y = -PCB_W / 2, -PCB_H / 2 - 4.0     # board lower-left corner in the box
STANDOFF = 7.0
LENS_X, LENS_Y, LENS_R = -44.0, 4.0, 21.0
CENTRE = (Align.CENTER, Align.CENTER, Align.MIN)


def rounded_block(w, h, d, r):
    box = Box(w, h, d, align=CENTRE)
    return fillet(box.edges().filter_by(Axis.Z), r)


def base():
    shell = rounded_block(W, H, BASE_D, R)
    shell = chamfer(shell.edges().group_by(Axis.Z)[0], 2.0)
    shell -= Pos(0, 0, WALL) * rounded_block(W - 2 * WALL, H - 2 * WALL, BASE_D, R - WALL)
    for hx, hy in ((4, 4), (150, 4), (4, 82), (150, 82)):       # PCB mounting holes
        boss = Pos(PCB_X + hx, PCB_Y + hy, WALL) * Cylinder(4.0, STANDOFF, align=CENTRE)
        shell += boss
        shell -= Pos(PCB_X + hx, PCB_Y + hy, WALL) * Cylinder(1.35, STANDOFF + 1, align=CENTRE)
    for sx in (-1, 1):                                          # wall-mounting ears
        for y in (-34.0, 34.0):
            ear = Pos(sx * (W / 2 + 5), y, 0) * rounded_block(14, 18, 4, 5)
            ear -= Pos(sx * (W / 2 + 7), y, -1) * Cylinder(2.4, 8, align=CENTRE)
            shell += ear
    for x in (-48.0, 48.0):                                     # cable glands: mains in, CT lead
        gland = Pos(x, -H / 2 + 1, BASE_D / 2 + 1) * Rot(90, 0, 0) * Cylinder(9.5, 9, align=CENTRE)
        gland += Pos(x, -H / 2 - 8, BASE_D / 2 + 1) * Rot(90, 0, 0) * Cylinder(7.5, 6, align=CENTRE)
        shell += gland
        shell -= Pos(x, -H / 2 + 6, BASE_D / 2 + 1) * Rot(90, 0, 0) * Cylinder(4.2, 30, align=CENTRE)
    for i in range(9):                                          # side ventilation slots
        for sx in (-1, 1):
            shell -= Pos(sx * (W / 2), -32 + i * 8, 10) * Box(8, 2.6, 13, align=CENTRE)
    return shell


def lid():
    body = rounded_block(W, H, LID_D, R)
    body = fillet(body.edges().group_by(Axis.Z)[-1], 5.0)
    body -= Pos(0, 0, -WALL) * rounded_block(W - 2 * WALL, H - 2 * WALL, LID_D, R - WALL)
    # the "lens": a stepped circular status window
    body -= Pos(LENS_X, LENS_Y, LID_D - 1.6) * Cylinder(LENS_R + 4, 3, align=CENTRE)
    body -= Pos(LENS_X, LENS_Y, -1) * Cylinder(LENS_R, LID_D + 4, align=CENTRE)
    for sx in (-1, 1):                                          # lid screws
        for sy in (-1, 1):
            x, y = sx * (W / 2 - 11), sy * (H / 2 - 11)
            body -= Pos(x, y, LID_D - 4) * Cylinder(3.2, 6, align=CENTRE)
            body -= Pos(x, y, -1) * Cylinder(1.6, LID_D + 4, align=CENTRE)
    return body


def lens():
    disc = Cylinder(LENS_R + 3.7, 2.0, align=CENTRE) + Pos(0, 0, -4) * Cylinder(LENS_R - 0.3, 4.2, align=CENTRE)
    return Pos(LENS_X, LENS_Y, LID_D - 1.5) * chamfer(disc.edges().group_by(Axis.Z)[-1], 1.2)


def polylines(shape, origin, up):
    visible, hidden = shape.project_to_viewport(origin, up, (0, 0, 0))

    def pts(edges):
        out = []
        for e in edges:
            n = max(2, int(e.length / 0.8) + 1)
            out.append([[round(p.X, 3), round(p.Y, 3)] for p in (e.position_at(i / (n - 1)) for i in range(n))])
        return out

    return {"visible": pts(visible), "hidden": pts(hidden)}


def main():
    OUT.mkdir(exist_ok=True)
    b, l, n = base(), lid(), lens()
    for name, part in (("base", b), ("lid", l), ("lens", n)):
        assert part.is_valid, name
        export_stl(part, str(OUT / f"{name}.stl"), tolerance=0.03, angular_tolerance=0.12)
    b.label, l.label, n.label = "base_MOCK", "lid_MOCK", "lens_MOCK"
    assembled = [b, Pos(0, 0, BASE_D) * l, Pos(0, 0, BASE_D) * n]
    export_step(Compound(label="PowerLenz_enclosure_MOCK", children=assembled), str(OUT / "powerlenz-enclosure-mock.step"))
    whole = Compound(children=[b, Pos(0, 0, BASE_D) * l, Pos(0, 0, BASE_D) * n])
    centred = Pos(0, 0, -(BASE_D + LID_D) / 2) * whole
    views = {"front": polylines(centred, (0, 0, 900), (0, 1, 0)),      # face with the lens
             "side": polylines(centred, (900, 0, 0), (0, 1, 0)),
             "bottom": polylines(centred, (0, -900, 0), (0, 0, 1))}    # gland face
    dims = {"W": W, "H": H, "D": BASE_D + LID_D, "ears": W + 24, "lens": 2 * LENS_R, "lens_x": LENS_X, "lens_y": LENS_Y,
            "base_d": BASE_D, "lid_d": LID_D, "pcb": [PCB_W, PCB_H, PCB_X, PCB_Y, WALL + STANDOFF]}
    (OUT / "views.json").write_text(json.dumps({"views": views, "dims": dims}))
    box = centred.bounding_box()
    print("mock enclosure:", round(box.size.X, 1), "x", round(box.size.Y, 1), "x", round(box.size.Z, 1), "mm")


if __name__ == "__main__":
    main()
