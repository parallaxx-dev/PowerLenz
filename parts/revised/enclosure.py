"""PowerLenz enclosure, revision I: sleeve open at both ends and a pull-out cartridge.

Run:  ~/.local/share/cad-venv/bin/python enclosure.py
Frame = the board STEP's frame: X along the board (mains end at X=0), Y from -86 to 0, Z up, board underside at Z=0.
Power comes in at the mains end (far plate); clamp lead and antenna leave at the other end (locking end cap).
Cap, board tray and far plate are one cartridge. Two pins through the release holes free the latches.
"""
import math
import re
from pathlib import Path
from build123d import (Align, Axis, Box, Circle, Color, Compound, Cone, Cylinder, Plane, Polyline, Pos, Rot, Spline, Text, export_step, export_stl,
                       extrude, fillet, import_step, make_face, sweep)

HERE = Path(__file__).resolve().parent
BOARD_STEP = HERE / "board" / "powerlenz-board.step"      # coloured KiCad export of the same board
FONTS = HERE / "fonts"
LOGO = HERE.parent.parent / "documentation/brand/kit/01-logo/svg/sixteen-amps-symbol-navy.svg"
LOGO_W = 30.0                                            # symbol width on the sleeve, mm
LOW = (Align.MIN, Align.MIN, Align.MIN)
CEN = (Align.CENTER, Align.CENTER, Align.MIN)

WALL = 3.0
XF, XE = -45.0, 172.0                # the two open ends of the sleeve
IN_X0 = -42.0                        # inner face of the far plate zone
ONE_TIME = False
TRAY_TOP = -5.25                     # tray plate: FLOOR+0.25 to TRAY_TOP
IN_Y0, IN_Y1 = -96.0, 20.0
FLOOR, CEIL = -7.0, 25.0
BIG_R, SMALL_R = 14.0, 4.0           # one large rounded long edge (front, top), the others small
FIT = 0.25
BOARD_T = 1.5
CAP_T, BAND, SKIRT = 4.0, 1.2, 14.0
LATCH_Y, LATCH_W, BARB = (-18.0, -62.0), 12.0, 1.2
INLAY = 0.8
# everything lives on the cartridge's end face. CHECK EVERY BOUGHT PART'S SIZE.
INLET_Y, INLET_Z = -22.0, 5.0
CUT_W, CUT_H, SNAP_PANEL, INLET_DEPTH = 27.5, 19.8, 1.5, 30.0
GLAND_Y, GLAND_Z, GLAND_HOLE, GLAND_NUT = 2.0, 7.0, 12.8, 16.0
ANT_Y, ANT_Z, SMA_HOLE = -66.0, 7.0, 6.5
LED_Y, LED_HOLE, ARM_Z = 3.0, 3.2, (20.5, 22.0)      # arm clears the tallest part (19.8)
LEDS = [("POWER", 128.0, "#1A9D5C"), ("WI-FI", 142.0, "#F2A900"), ("ALERT", 156.0, "#C62828")]
BOARD_HOLES = [(4, -4), (150, -4), (4, -82), (150, -82)]
CT_W, CT_L, CT_T, CT_HOLE = 34.0, 58.0, 24.0, 13.0
CT_X0 = XE + 70.0
# four countersunk M3 x 8 screws from underneath lock the cartridge in the sleeve; they sit clear of the board
BASE_SCREWS = [(-22.0, 11.0), (-22.0, -90.0), (120.0, 11.0), (120.0, -90.0)]
NAVY, OFFWHITE, BRASS, BRASS_DEEP, GRAPHITE, PCB_GREEN = "#14213D", "#EDE8DC", "#C9A66B", "#A9823F", "#1C1E23", "#14573A"


def block(x0, x1, y0, y1, z0, z1, r=0.0):
    b = Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=LOW)
    return fillet(b.edges().filter_by(Axis.Z), r) if r else b


def cyl(x, y, z0, z1, d):
    return Pos(x, y, z0) * Cylinder(d / 2, z1 - z0, align=CEN)


def along_y(x, y0, y1, z, d):
    return Pos(x, y0, z) * Rot(-90, 0, 0) * Cylinder(d / 2, y1 - y0, align=CEN)


def prism(x0, x1, inset=0.0):
    """The sleeve's cross-section pushed inwards by `inset` from the OUTSIDE face, extruded along X."""
    y0, y1 = IN_Y0 - WALL + inset, IN_Y1 + WALL - inset
    z0, z1 = FLOOR - WALL + inset, CEIL + WALL - inset
    s = block(x0, x1, y0, y1, z0, z1)
    big = [e for e in s.edges().filter_by(Axis.X) if abs(e.center().Y - y1) < 0.01 and abs(e.center().Z - z1) < 0.01]
    s = fillet(big, max(BIG_R - inset, 1.0))
    rest = [e for e in s.edges().filter_by(Axis.X) if e.length > (x1 - x0) - 0.01
            and (abs(e.center().Y - y0) < 0.01 or abs(e.center().Y - y1) < 0.01) and (abs(e.center().Z - z0) < 0.01 or abs(e.center().Z - z1) < 0.01)]
    return fillet(rest, max(SMALL_R - inset, 0.6)) if rest else s


def along_x(x0, x1, y, z, d):
    return Pos(x0, y, z) * Rot(0, 90, 0) * Cylinder(d / 2, x1 - x0, align=CEN)


def sleeve_blank():
    s = prism(XF, XE) - prism(XF - 1, XE + 1, WALL)
    # ledges that keep the tray edges down while it slides
    for ya, yb in ((IN_Y0 - 0.1, IN_Y0 + 1.6), (IN_Y1 - 1.6, IN_Y1 + 0.1)):
        s += block(XF + 6, XE - SKIRT - 1, ya, yb, TRAY_TOP + 0.25, TRAY_TOP + 1.75)
    for y in LATCH_Y:                                  # pockets that catch the barbs
        for z0, z1 in ((CEIL - 0.1, CEIL + 1.35), (FLOOR - 1.35, FLOOR + 0.1)):
            s -= block(XE - SKIRT + 1.6, XE - SKIRT + 5.1, y - LATCH_W / 2 - 0.4, y + LATCH_W / 2 + 0.4, z0, z1)
        if not ONE_TIME:                               # release pin holes
            for z0, z1 in ((CEIL, CEIL + WALL + 1), (FLOOR - WALL - 1, FLOOR)):
                s -= cyl(XE - SKIRT + 3.4, y, z0, z1, 2.6)
    for x, y in BASE_SCREWS:                           # clearance hole with a countersink, so the heads sit flush
        z = FLOOR - WALL
        s -= cyl(x, y, z - 0.1, FLOOR + 0.1, 3.4)
        s -= Pos(x, y, z - 0.01) * Cone(3.3, 1.7, 1.7, align=CEN)
    for _, x, _c in LEDS:                              # light windows
        s -= cyl(x, LED_Y, CEIL - 0.1, CEIL + WALL + 1, LED_HOLE)
    return s


def sleeve():
    s = sleeve_blank()
    for solid in [v for group in top_marks().values() for v in group] + top_labels():
        s -= solid
    return s


def window(x):
    """Clear light pipe glued flush into the top (bought or printed in clear)."""
    return cyl(x, LED_Y, CEIL, CEIL + WALL, LED_HOLE - 0.05)


def accent():
    """Brass line where the cap meets the sleeve."""
    return prism(XE, XE + BAND) - prism(XE - 1, XE + BAND + 1, 1.6)


def far_ring():
    """Brass line on the far plate."""
    return prism(XF, XF + 0.8, WALL + FIT) - prism(XF - 1, XF + 1.8, WALL + FIT + 1.2)


def tray():
    """Board tray with four screw posts, the LED arm and the far plate that carries the power inlet. Part of the end cap."""
    t = block(XF + 2, XE + 0.01, IN_Y0 + 1.7, IN_Y1 - 1.7, FLOOR + FIT, TRAY_TOP)
    for x, y in BOARD_HOLES:
        t += cyl(x, y, TRAY_TOP - 0.1, 0.0, 8.0)
    t += block(124.0, XE + 0.01, 0.4, 5.8, ARM_Z[0], ARM_Z[1])
    for x, y in BASE_SCREWS:
        t += cyl(x, y, TRAY_TOP - 0.1, 0.0, 6.6)
    plate = prism(XF, XF + CAP_T, WALL + FIT) - far_ring()
    y0, y1, z0, z1 = INLET_Y - CUT_W / 2, INLET_Y + CUT_W / 2, INLET_Z - CUT_H / 2, INLET_Z + CUT_H / 2
    t += plate
    t -= block(XF - 1, XF + CAP_T + 0.1, y0, y1, z0, z1)
    t -= block(XF + SNAP_PANEL, XF + CAP_T + 0.01, y0 - 2.0, y1 + 2.0, z0 - 0.4, z1 + 2.0)
    for x, y in BASE_SCREWS:
        t -= cyl(x, y, FLOOR, -0.6, 2.6)               # pilot for the base screw
    return t


def base_screw(x, y):
    """Countersunk M3 x 8 screw with a cross recess (bought part)."""
    z = FLOOR - WALL
    head = Pos(x, y, z) * Cone(3.15, 1.5, 1.65, align=CEN)
    screw = head + cyl(x, y, z + 1.6, z + 8.0, 2.5)
    return screw - block(x - 1.7, x + 1.7, y - 0.35, y + 0.35, z - 0.1, z + 1.0) - block(x - 0.35, x + 0.35, y - 1.7, y + 1.7, z - 0.1, z + 1.0)


def cap_blank():
    s = prism(XE, XE + CAP_T) - accent()
    s += prism(XE - SKIRT, XE + 0.01, WALL + FIT) - prism(XE - SKIRT - 1, XE + 1, WALL + FIT + 1.5)
    s += tray()
    for y in LATCH_Y:                                  # free the latch arms (skirt and tray) with slots
        for z in (CEIL - FIT, FLOOR + FIT):
            for side in (-1, 1):
                yy = y + side * (LATCH_W / 2 + 0.6)
                s -= block(XE - SKIRT - 1, XE - 1.0, yy - 0.6, yy + 0.6, z - 1.9, z + 1.9)
        s -= block(XE - SKIRT - 4, XE - SKIRT, y - LATCH_W / 2 - 1.2, y + LATCH_W / 2 + 1.2, FLOOR, TRAY_TOP + 0.1)
    for y in LATCH_Y:
        for z, d in ((CEIL - FIT, 1), (FLOOR + FIT, -1)):
            a, b = XE - SKIRT + 0.2, XE - SKIRT + 4.8
            tri = make_face(Polyline((a, 0, z - d * 0.2), (b, 0, z + d * BARB), (b, 0, z - d * 0.2), (a, 0, z - d * 0.2)))
            s += Pos(0, y, 0) * extrude(tri, amount=LATCH_W / 2, both=True)
    for x, y in BOARD_HOLES:
        s -= cyl(x, y, -5.0, 0.1, 2.6)                 # pilot for an M3 self-tapping screw
    face = XE + CAP_T
    s -= along_x(XE - 2, face + 1, GLAND_Y, GLAND_Z, GLAND_HOLE)
    s -= along_x(XE - 2, face + 1, ANT_Y, ANT_Z, SMA_HOLE)
    return s


def cap():
    s = cap_blank()
    for solid in cap_labels() + far_label():
        s -= solid
    return s


def inlet():
    """C14 inlet placeholder on the far plate: flange outside, body and terminals inside."""
    f, y, z = XF, INLET_Y, INLET_Z
    s = block(f - 3, f, y - 16, y + 16, z - 11.0, z + 11.5)
    s += block(f, f + 19, y - CUT_W / 2 + 0.15, y + CUT_W / 2 - 0.15, z - CUT_H / 2 + 0.15, z + CUT_H / 2 - 0.15)
    s -= block(f - 4, f + 15, y - 12, y + 12, z - 8, z + 8, 3.0)
    for dy, dz in ((-7, -2), (7, -2), (0, 3)):
        s += block(f + 3, f + 15.5, y + dy - 0.8, y + dy + 0.8, z + dz - 2, z + dz + 2)
        s += block(f + 18.9, f + INLET_DEPTH, y + dy - 0.5, y + dy + 0.5, z + dz - 2.4, z + dz + 2.4)
    return s


def power_cord():
    """C13 connector, mains flex and a three-pin wall plug (bought as one cord)."""
    f, y, z = XF, INLET_Y, INLET_Z
    body = block(f - 30, f - 3.05, y - 14, y + 14, z - 10, z + 10, 4.0)
    nose = block(f - 3.1, f + 12, y - 11.6, y + 11.6, z - 7.6, z + 7.6, 2.5) - inlet()
    floor_z = FLOOR - WALL + 3.75
    a, end = (f - 29.5, y, z), (f - 120, y + 40, floor_z)
    path = Spline(a, (f - 62, y + 2, floor_z), (f - 92, y + 26, floor_z), end, tangents=[(-1, 0, 0), (-1, 0.35, 0)])
    cord = sweep(Plane(origin=path @ 0, z_dir=path % 0) * Circle(3.7), path)
    d = Pos(*end) * Rot(0, 0, 161)
    plug = d * block(0, 30, -15, 15, -3.75, 18, 8.0)
    for dy, dz, dia in ((-9.5, 3, 5.0), (9.5, 3, 5.0), (0, 13, 7.0)):
        plug += d * (Pos(29.9, dy, dz) * Rot(0, 90, 0) * Cylinder(dia / 2, 17, align=CEN))
    return body + nose + cord + plug


def gland():
    x = XE + CAP_T
    g = along_x(x, x + 4, GLAND_Y, GLAND_Z, GLAND_NUT + 1) + along_x(x + 4, x + 13, GLAND_Y, GLAND_Z, GLAND_HOLE - 2)
    g += along_x(XE, x, GLAND_Y, GLAND_Z, GLAND_HOLE - 0.4) + along_x(XE - 5, XE, GLAND_Y, GLAND_Z, GLAND_NUT)
    return g - along_x(XE - 6, x + 14, GLAND_Y, GLAND_Z, GLAND_HOLE * 0.45)


def antenna():
    """SMA bulkhead with a folding whip, shown upright (bought part)."""
    face = XE + CAP_T
    s = along_x(XE - 6, face + 6, ANT_Y, ANT_Z, SMA_HOLE - 0.2) + along_x(XE - 3, XE, ANT_Y, ANT_Z, 9.5) + along_x(face, face + 3, ANT_Y, ANT_Z, 9.5)
    s += along_x(face + 5.5, face + 17, ANT_Y, ANT_Z, 9.0)
    s += cyl(face + 12.5, ANT_Y, ANT_Z, ANT_Z + 16, 10.0) + cyl(face + 12.5, ANT_Y, ANT_Z + 15.5, ANT_Z + 95, 8.0)
    return s


def led(x):
    """3 mm LED standing on the cartridge arm, just under its window."""
    d = cyl(x, LED_Y, ARM_Z[1] - 0.05, CEIL - 0.35, LED_HOLE - 0.2)
    return fillet(d.edges().group_by(Axis.Z)[-1], 0.9)


def clamp():
    z0 = FLOOR - WALL
    s = block(CT_X0, CT_X0 + CT_L, GLAND_Y - CT_W / 2, GLAND_Y + CT_W / 2, z0, z0 + CT_T, 8.0)
    s = fillet(s.edges().group_by(Axis.Z)[-1], 2.0)
    s -= block(CT_X0 + 30, CT_X0 + 30 + CT_HOLE, GLAND_Y - CT_HOLE / 2, GLAND_Y + CT_HOLE / 2, z0 - 1, z0 + CT_T + 1, 2.0)
    for a, b in ((CT_HOLE / 2, CT_W / 2 + 1), (-CT_W / 2 - 1, -CT_HOLE / 2)):
        s -= block(CT_X0 + 36, CT_X0 + 37, GLAND_Y + a, GLAND_Y + b, z0 + CT_T - 1.2, z0 + CT_T + 1)
    return s


def lead():
    x = XE + CAP_T + 13
    z = FLOOR - WALL + CT_T / 2
    path = Spline((x - 1, GLAND_Y, GLAND_Z), ((x + CT_X0) / 2, GLAND_Y + 6, (GLAND_Z + z) / 2), (CT_X0 + 0.5, GLAND_Y, z), tangents=[(1, 0, 0), (1, 0, 0)])
    return sweep(Plane(origin=path @ 0, z_dir=path % 0) * Circle(1.8), path)


def _text(words, size, font="PlexSans-SemiBold.ttf", align=(Align.CENTER, Align.CENTER)):
    return Text(words, font_size=size, font_path=str(FONTS / font), align=align)


def _logo_faces(width):
    """The Sixteen Amps symbol from the brand kit as flat faces, centred on the origin."""
    svg = LOGO.read_text()
    vx, vy, vw, vh = (float(v) for v in re.search(r'viewBox="([^"]+)"', svg).group(1).split())
    k = width / vw
    place = lambda x, y: ((x - vx - vw / 2) * k, (vy + vh / 2 - y) * k)                   # SVG y runs downwards
    loops = []
    for run in re.search(r' d="([^"]+)"', svg).group(1).split("M")[1:]:
        pts = []
        for x, y in re.findall(r"(-?[\d.]+) (-?[\d.]+)", run):
            q = place(float(x), float(y))
            if not pts or math.dist(q, pts[-1]) > 0.12:
                pts.append(q)
        if math.dist(pts[0], pts[-1]) <= 0.12:
            pts.pop()
        loops.append(pts)

    def inside(pt, loop):
        x, y, hit = *pt, False
        for (ax, ay), (bx, by) in zip(loop, loop[1:] + loop[:1]):
            if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
                hit = not hit
        return hit

    depth = [sum(inside(a[0], b) for b in loops if b is not a) for a in loops]            # even: outline, odd: counter
    face = lambda pts: make_face(Polyline(*pts, close=True))
    faces = []
    for a, d in zip(loops, depth):
        if d % 2 == 0:
            f = face(a)
            for b, e_ in zip(loops, depth):
                if e_ == d + 1 and inside(b[0], a):
                    f -= face(b)
            faces.append(f)
    return faces


def top_marks():
    """The Sixteen Amps symbol and the PowerLenz name on the sleeve, reading from the front (+Y)."""
    top, size, gap = CEIL + WALL, 19.0, 10.0
    font, corner = "Bricolage-Bold.ttf", (Align.MIN, Align.MIN)
    whole, lenz = _text("PowerLenz", size, font, corner).bounding_box(), _text("Lenz", size, font, corner).bounding_box()
    total = LOGO_W + gap + whole.size.X
    mid, cy = (IN_X0 + XE) / 2, (IN_Y0 + IN_Y1) / 2 - 5
    x0 = mid - total / 2
    tx, ty = x0 + LOGO_W + gap, cy - whole.size.Y / 2
    flat = lambda sk, x, y: Pos(x, y, top - INLAY) * extrude(sk, amount=INLAY, dir=(0, 0, 1))
    mark = [s for f in _logo_faces(LOGO_W) for s in flat(f, x0 + LOGO_W / 2, cy).solids()]
    navy = list(flat(_text("Power", size, font, corner), tx, ty).solids()) + mark
    brass = list(flat(_text("Lenz", size, font, corner), tx + whole.size.X - lenz.size.X, ty).solids())
    turn = lambda v: Pos(mid, cy, 0) * (Rot(0, 0, 180) * (Pos(-mid, -cy, 0) * v))
    return {"navy": [turn(v) for v in navy], "brass": [turn(v) for v in brass]}


def top_labels():
    """LED names on top, beside each window, read from the front."""
    out = []
    for name, x, _c in LEDS:
        flat = Pos(0, 0, CEIL + WALL - INLAY) * extrude(_text(name, 3.0), amount=INLAY)
        out += list((Pos(x, LED_Y - 6.0, 0) * (Rot(0, 0, 180) * flat)).solids())
    return out


def cap_labels():
    out = []
    for words, y, z in (("CT", GLAND_Y - 15.0, 7.0), ("Wi-Fi", ANT_Y + 15.0, 7.0)):
        plane = Plane(origin=(XE + CAP_T, y, z), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
        out += list((plane * extrude(_text(words, 3.8), amount=-0.6)).solids())
    return out


def far_label():
    plane = Plane(origin=(XF, INLET_Y - 47, INLET_Z), x_dir=(0, -1, 0), z_dir=(-1, 0, 0))
    return list((plane * extrude(_text("230 V ~ 50 Hz", 4.6), amount=-0.6)).solids())


def parts_and_colours():
    mk = top_marks()
    return [("sleeve", sleeve(), OFFWHITE), ("cartridge", cap(), NAVY), ("accent-band", accent(), BRASS),
            ("wordmark-navy", Compound(children=mk["navy"] + top_labels()), NAVY), ("wordmark-brass", Compound(children=mk["brass"]), BRASS_DEEP),
            ("cap-labels", Compound(children=cap_labels() + far_label()), OFFWHITE), ("far-ring", far_ring(), BRASS), ("inlet-C14", inlet(), GRAPHITE), ("power-cord", power_cord(), GRAPHITE),
            ("gland-clamp", gland(), GRAPHITE), ("antenna", antenna(), GRAPHITE), ("ct-clamp", clamp(), GRAPHITE), ("ct-lead", lead(), GRAPHITE)] + [
            (f"led-{n.lower().replace('-', '')}", led(x), c) for n, x, c in LEDS] + [
            (f"window-{n.lower().replace('-', '')}", window(x), c) for n, x, c in LEDS] + [
            ("base-screws", Compound(children=[base_screw(x, y) for x, y in BASE_SCREWS]), "#9AA0AA")]


def main():
    made = []
    for name, part, colour in parts_and_colours():
        assert part.is_valid, name
        part.label, part.color = name, Color(colour)
        made.append(part)
        export_stl(part, str(HERE / f"{name}.stl"), tolerance=0.04, angular_tolerance=0.12)
    for name, fn in (("sleeve", sleeve), ("cartridge", cap)):
        p = fn()
        assert p.is_valid and len(p.solids()) == 1, (name, len(p.solids()))
        export_step(p, str(HERE / f"powerlenz-{name}.step"))
    board = import_step(str(BOARD_STEP))
    board.label = "board"                                    # keeps the colours from KiCad
    export_step(Compound(label="PowerLenz_rev_I", children=[*made, board]), str(HERE / "powerlenz-assembly.step"))
    b = Compound(children=[sleeve(), cap()]).bounding_box()
    print("outside size:", round(b.size.X, 1), "x", round(b.size.Y, 1), "x", round(b.size.Z, 1), "mm")


if __name__ == "__main__":
    main()
