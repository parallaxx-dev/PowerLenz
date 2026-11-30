"""Vector figures for the posters. Signals are synthetic, drawn to explain the idea.

Every figure uses millimetre user units so type sizes are predictable in print (1 pt = 0.3528 mm).
Colours come only from the theme tokens (Sixteen Amps palette).
"""
import math
import random

from themes import T

PT = 0.352778
INK, MUTE, HEAD, LINE, ACC, CARD = T["INK"], T["MUTE"], T["HEAD"], T["LINE"], T["ACC"], T["CARD"]
FEAT, FEAT_FG, FEAT_ACC, TINT = T["FEAT"], T["FEAT_FG"], T["FEAT_ACC"], T["TINT"]
TAG_FG = "#FFFFFF" if T["ACC"] == "#1E8C83" else "#14213D"
S1, S2, S3, S4 = T["S1"], T["S2"], T["S3"], T["S4"]
FACE = {"sans": "'IBM Plex Sans'", "head": "'Bricolage Grotesque'", "num": "'Roboto'"}


def t(x, y, words, pt=13, fill=INK, weight=400, family="sans", anchor="start", extra=""):
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-family="{FACE[family]}" font-size="{pt * PT:.3f}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{words}</text>')


def svg(w, h, body, cls="fig"):
    return f'<svg class="{cls}" viewBox="0 0 {w} {h}" width="{w}mm" height="{h}mm">{body}</svg>'


def line(pts, stroke, width=0.5, fill="none", extra=""):
    d = "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in pts)
    return f'<path d="{d}" stroke="{stroke}" stroke-width="{width}" fill="{fill}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def rect(x, y, w, h, fill, rx=2.5, stroke="none", sw=0.4, extra=""):
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def arrow(x1, y1, x2, y2, colour=INK, width=0.7, dash=""):
    a = math.atan2(y2 - y1, x2 - x1)
    head = [(x2 - 2.6 * math.cos(a - .5), y2 - 2.6 * math.sin(a - .5)), (x2, y2), (x2 - 2.6 * math.cos(a + .5), y2 - 2.6 * math.sin(a + .5))]
    return line([(x1, y1), (x2, y2)], colour, width, extra=f'stroke-dasharray="{dash}"' if dash else "") + line(head, colour, width)


# ---------------------------------------------------------------- what the clamp sees (poster 1)
N = 700


def _signals():
    random.seed(16)
    heater, fridge, fan, other = [], [], [], []
    for i in range(N):
        u = i / (N - 1)
        heater.append(1050.0 if 0.50 <= u < 0.80 else 0.0)
        f = 0.0
        for a, b in ((0.08, 0.30), (0.36, 0.47), (0.80, 0.95)):
            if a <= u < b:
                f = 120.0 + 330.0 * math.exp(-(u - a) / 0.007)     # compressor start-up surge
        fridge.append(f)
        fan.append(60.0 if 0.18 <= u < 0.88 else 0.0)
        other.append(70.0 + random.uniform(-7, 7) + (35.0 if 0.27 <= u < 0.33 else 0.0))
    total = [sum(v) for v in zip(heater, fridge, fan, other)]
    return total, heater, fridge, fan, other


def signal(w=224.0, h=128.0):
    """Top: the one combined signal, with a magnifier on the moment the heater switches on.
    Bottom: the same signal separated into appliances (the aim)."""
    total, heater, fridge, fan, other = _signals()
    left, right = 3.0, w - 3.0
    X = lambda i: left + (right - left) * i / (N - 1)
    body = t(0, 5, "WHAT THE CLAMP SEES", 12, MUTE, 700, extra='letter-spacing="0.4"')
    body += t(0, 12.5, "One combined signal", 17, HEAD, 700, "head")
    top, base, vmax = 22.0, 60.0, 1420.0
    Y = lambda v: base - (base - top) * v / vmax
    pts = [(X(i), Y(v)) for i, v in enumerate(total)]
    body += line([(X(0), base)] + pts + [(X(N - 1), base)], "none", 0, INK, 'fill-opacity="0.10"')
    body += line(pts, INK, 0.75) + line([(left, base), (right, base)], INK, 0.3)
    # magnifier over the switch-on step
    edge = int(0.50 * (N - 1))
    cx, cy, r = X(edge) - 30, 30.0, 15.5
    body += line([(X(edge), Y(total[edge + 3]) - 1), (cx + r * 0.72, cy + r * 0.72)], ACC, 0.5, extra='stroke-dasharray="1.2 1"')
    body += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{CARD}" stroke="{ACC}" stroke-width="1.6"/>'
    zoom = [(cx + (k / 50) * r * 0.86, cy + (6.5 if k < 0 else -5.5) + (0.8 * math.sin(k * 0.9) if k < 0 else 1.2 * math.exp(-k / 8) * math.sin(k * 1.4))) for k in range(-50, 51)]
    body += line(zoom, INK, 0.8)
    body += arrow(cx + 4.5, cy + 6.5, cx + 4.5, cy - 4.5, ACC, 0.55) + t(cx + 6.5, cy + 3.5, "ΔP", 12.5, INK, 700)
    body += t(cx - r - 3, cy - 2, "Something", 13, INK, 600, anchor="end") + t(cx - r - 3, cy + 3.6, "switched on.", 13, INK, 600, anchor="end")
    # separated lanes
    y0 = 73.0
    body += t(0, y0, "WHAT POWERLENZ AIMS TO SHOW", 12, MUTE, 700, extra='letter-spacing="0.4"')
    lanes = (("Water heater", heater, S1, 1050), ("Refrigerator", fridge, S2, 450), ("Ceiling fan", fan, S3, 100), ("Not identified", other, S4, 140))
    step = (h - y0 - 2) / 4
    lx = 44.0
    XL = lambda i: lx + (right - lx) * i / (N - 1)
    for k, (name, data, colour, peak) in enumerate(lanes):
        b = y0 + step * (k + 1)
        hh = step - 4.0
        p = [(XL(i), b - hh * min(v / peak, 1.0)) for i, v in enumerate(data)]
        body += line([(XL(0), b)] + p + [(XL(N - 1), b)], "none", 0, colour, 'fill-opacity="0.38"') + line(p, colour, 0.7)
        body += line([(lx, b), (right, b)], LINE, 0.3)
        body += f'<circle cx="2.2" cy="{b - 3.2}" r="2" fill="{colour}"/>' + t(6.5, b - 1.6, name, 13.5, INK, 600)
    return svg(w, h, body)


# ---------------------------------------------------------------- residential electricity, TWh (poster 1)
TWH = (("2016–17", 256), ("2017–18", 274), ("2018–19", 288), ("2019–20", 309), ("2020–21", 331),
       ("2021–22", 340), ("2022–23", 353), ("2023–24", 375), ("2024–25", 409))


def growth(w=120.0, h=62.0):
    base, top = h - 7.0, 9.0
    n = len(TWH)
    bw = (w - 4) / n - 2.2
    body = ""
    for k, (year, v) in enumerate(TWH):
        x = 2 + k * (bw + 2.2)
        bh = (base - top) * v / 409
        end = k in (0, n - 1)
        body += rect(x, base - bh, bw, bh, S1 if end else S3, 1.2, extra='' if end else 'fill-opacity="0.45"')
        if end:
            body += t(x + bw / 2, base - bh - 2.2, f"{v}", 15, INK, 700, "num", "middle")
            body += t(x + bw / 2, base + 5.4, year, 12, MUTE, 500, "num", "middle")
    body += line([(0, base), (w, base)], INK, 0.35)
    return svg(w, h, body)


# ---------------------------------------------------------------- appliance fingerprints (poster 2)
def signatures(w=120.0, h=104.0):
    ox, oy, aw, ah = 12.0, h - 12.0, w - 14.0, h - 18.0
    body = arrow(ox, oy, ox, oy - ah, INK, 0.5) + arrow(ox, oy, ox + aw, oy, INK, 0.5)
    body += t(ox + aw, oy + 7, "Real power, P", 12, MUTE, 500, anchor="end")
    body += t(5, oy - ah, "Reactive power, Q", 12, MUTE, 500, anchor="end", extra=f'transform="rotate(-90 5 {oy - ah})"')
    for k in range(1, 4):
        body += line([(ox, oy - ah * k / 4), (ox + aw, oy - ah * k / 4)], LINE, 0.3)
        body += line([(ox + aw * k / 4, oy), (ox + aw * k / 4, oy - ah)], LINE, 0.3)
    items = (("Water heater", "resistive", .86, .07, S1, 5.0, "end"),
             ("Induction", "large, distorted", .54, .44, S1, 4.4, "start"),
             ("Refrigerator", "motor, surge", .30, .72, S2, 4.2, "start"),
             ("Ceiling fan", "small motor", .10, .44, S3, 3.4, "start"),
             ("LED, phone", "many harmonics", .10, .13, S4, 3.0, "start"))
    for name, note, px, qy, colour, r, anchor in items:
        x, y = ox + aw * px, oy - ah * qy
        body += f'<circle cx="{x}" cy="{y}" r="{r * 1.9}" fill="{colour}" fill-opacity="0.22"/><circle cx="{x}" cy="{y}" r="{r * .7}" fill="{colour}"/>'
        dx = r * 2 + 1.5 if anchor == "start" else 0
        dy = -1.0 if anchor == "start" else -r * 2 - 5.5
        a = anchor if anchor == "start" else "middle"
        if name == "Water heater":
            dx, dy, a = -4, -r * 2 - 5.5, "middle"
        body += t(x + dx, y + dy, name, 13, INK, 600, anchor=a) + t(x + dx, y + dy + 5, note, 12, MUTE, anchor=a)
    return svg(w, h, body)


# ---------------------------------------------------------------- one mains cycle (poster 2)
def cycle(w=140.0, h=42.0):
    mid, amp = h / 2, h / 2 - 3
    X = lambda u: 2 + (w - 44) * u
    v = [(X(i / 300), mid - amp * math.sin(2 * math.pi * 1.5 * i / 300)) for i in range(301)]
    cur = [(X(i / 300), mid - amp * 0.6 * (math.sin(2 * math.pi * 1.5 * i / 300 - 0.75) + 0.16 * math.sin(6 * math.pi * 1.5 * i / 300 - 1.4))) for i in range(301)]
    body = line([(2, mid), (X(1), mid)], LINE, 0.35) + line(v, S1, 0.9) + line(cur, S2, 1.1)
    body += f'<circle cx="{X(1) + 6}" cy="{mid - 7}" r="1.6" fill="{S1}"/>' + t(X(1) + 9.5, mid - 5.5, "voltage", 13, INK, 600)
    body += f'<circle cx="{X(1) + 6}" cy="{mid + 4}" r="1.6" fill="{S2}"/>' + t(X(1) + 9.5, mid + 5.5, "current", 13, INK, 600)
    return svg(w, h, body)


# ---------------------------------------------------------------- architecture (poster 2)
def _node(x, y, w, h, title, dark=False, sub=""):
    fill, fg = (FEAT, FEAT_FG) if dark else (CARD, INK)
    out = rect(x, y, w, h, fill, 3, "none" if dark else INK, 0.45)
    ty = y + h / 2 + (1.8 if not sub else -0.6)
    out += t(x + w / 2, ty, title, 14.5, fg, 700, "head", "middle")
    if sub:
        out += t(x + w / 2, ty + 5.6, sub, 12, FEAT_ACC if dark else MUTE, 500, anchor="middle")
    return out


def _tag(x, y, value, dark=False, anchor="middle"):
    """A standalone value beside a component."""
    wpx = len(value) * 2.3 + 5
    x0 = {"middle": x - wpx / 2, "start": x, "end": x - wpx}[anchor]
    fill, fg = ACC, TAG_FG
    return rect(x0, y - 4.4, wpx, 6.6, fill, 3.3) + t(x0 + wpx / 2, y + 0.2, value, 12.5, fg, 700, "num", "middle")


def _zig(x, y, w, colour=None, sw=0.45):
    """Resistor symbol along x, centred on y."""
    c = colour or INK
    n = 6
    pts = [(x, y)] + [(x + w * (k + .5) / n, y + (-1.6 if k % 2 else 1.6)) for k in range(n)] + [(x + w, y)]
    return line(pts, c, sw)


def _cap(x, y, colour=None):
    """Capacitor from the line at y down to a short ground bar."""
    c = colour or INK
    return (line([(x, y), (x, y + 3.2)], c, 0.45) + line([(x - 2.6, y + 3.2), (x + 2.6, y + 3.2)], c, 0.6)
            + line([(x - 2.6, y + 4.6), (x + 2.6, y + 4.6)], c, 0.6) + line([(x, y + 4.6), (x, y + 7)], c, 0.45)
            + line([(x - 1.8, y + 7), (x + 1.8, y + 7)], c, 0.45))


def _clamp(x, y, colour=None):
    """Clamp diodes: one to the analog supply, one to ground."""
    c = colour or INK
    out = line([(x, y - 8), (x, y + 8)], c, 0.45)
    out += f'<path d="M{x - 1.8} {y - 3.4}L{x + 1.8} {y - 3.4}L{x} {y - 6.4}Z" fill="{c}"/>' + line([(x - 1.8, y - 6.6), (x + 1.8, y - 6.6)], c, 0.5)
    out += f'<path d="M{x - 1.8} {y + 6.4}L{x + 1.8} {y + 6.4}L{x} {y + 3.4}Z" fill="{c}"/>' + line([(x - 1.8, y + 3.2), (x + 1.8, y + 3.2)], c, 0.5)
    return out + f'<circle cx="{x}" cy="{y}" r="0.8" fill="{c}"/>'


def _blk(x, y, w, h, title, sub=(), dark=False, tf="head", tpt=13.5):
    fill, fg, sc = (FEAT, FEAT_FG, FEAT_ACC) if dark else (CARD, INK, MUTE)
    out = rect(x, y, w, h, fill, 2.6, "none" if dark else INK, 0.45)
    total = 5.2 + 4.6 * len(sub)
    ty = y + (h - total) / 2 + 4.4
    out += t(x + w / 2, ty, title, tpt, fg, 700, tf, "middle")
    for i, s_ in enumerate(sub):
        out += t(x + w / 2, ty + 5.2 + 4.6 * i, s_, 11.5, sc, 500, anchor="middle")
    return out


def chain(w=378.0, h=138.0):
    """Front end and data path, drawn from documentation/README.md (version 2 decisions)."""
    yi, yv, yp = 38.0, 76.0, 120.0
    body = rect(0, 0, 100, h, ACC, 3.5, extra='fill-opacity="0.15"')
    body += t(4, 6.5, "230 V AC SIDE", 12, INK, 700, extra='letter-spacing="0.4"')
    body += line([(104, 0), (104, h)], ACC, 0.8, extra='stroke-dasharray="2.6 1.8"')
    body += t(109, 6.5, "ISOLATED LOW-VOLTAGE SIDE", 12, INK, 700, extra='letter-spacing="0.4"')
    # mains source
    body += rect(4, 16, 18, 116, CARD, 2.6, INK, 0.45)
    body += t(13, 74, "Mains · 230 V · 50 Hz", 13.5, INK, 700, "head", "middle", 'transform="rotate(-90 13 74)"')
    # current path
    body += line([(22, yi), (66, yi)], INK, 0.8) + t(44, yi - 2.4, "live wire", 11.5, MUTE, 500, anchor="middle")
    body += _blk(66, yi - 12, 46, 24, "CT clamp", ("SCT-013-000",)) + _tag(89, yi + 18, "100 A : 50 mA")
    # voltage path: the step-down
    body += line([(22, yv), (28, yv)], INK, 0.6) + rect(28, yv - 9, 32, 18, CARD, 2.6, INK, 0.45)
    body += _zig(32, yv + 2.6, 24) + t(44, yv - 2.4, "3 × 39 kΩ", 12.5, INK, 700, "num", "middle")
    body += _tag(44, yv + 16, "about 2 mA")
    body += arrow(60, yv, 65.5, yv) + _blk(66, yv - 12, 46, 24, "ZMPT107-1", ("voltage trafo",)) + _tag(89, yv + 18, "2 mA : 2 mA")
    # burdens
    body += arrow(112, yi, 119.5, yi) + _blk(120, yi - 11, 38, 22, "13 Ω", ("burden",), tf="num") + _tag(139, yi + 17, "0.65 V at 100 A")
    body += arrow(112, yv, 119.5, yv) + _blk(120, yv - 11, 38, 22, "50 Ω", ("burden",), tf="num") + _tag(139, yv + 17, "0.1 V at 230 V")
    # signal conditioning, drawn per channel
    cx0, cx1 = 166.0, 232.0
    body += rect(cx0, 16, cx1 - cx0, 80, CARD, 2.6, INK, 0.45) + t((cx0 + cx1) / 2, 23, "Signal conditioning", 13.5, INK, 700, "head", "middle")
    for y in (yi, yv):
        body += arrow(158, y, cx0 - 0.5, y) + line([(cx0, y), (cx0 + 4, y)], INK, 0.45)
        body += _zig(cx0 + 4, y, 12) + t(cx0 + 10, y - 3.4, "1 kΩ", 11.5, INK, 600, "num", "middle")
        body += line([(cx0 + 16, y), (cx0 + 22, y)], INK, 0.45) + _clamp(cx0 + 22, y)
        body += line([(cx0 + 22, y), (cx0 + 28, y)], INK, 0.45) + _zig(cx0 + 28, y, 12) + t(cx0 + 34, y - 3.4, "100 Ω", 11.5, INK, 600, "num", "middle")
        body += line([(cx0 + 40, y), (cx1, y)], INK, 0.45) + _cap(cx0 + 50, y) + t(cx0 + 54, y + 6, "10 nF", 11.5, INK, 600, "num")
    body += t(cx0 + 22, yi + 13, "clamp", 11.5, MUTE, 500, anchor="middle")
    body += _tag((cx0 + cx1) / 2, 102, "RC filter corner 7.2 kHz")
    # converter and processor
    body += arrow(cx1, yi, 239.5, yi) + arrow(cx1, yv, 239.5, yv)
    body += _blk(240, 16, 46, 80, "ADS131M04", ("CH1 current ×1", "CH2 voltage ×2"), True)
    body += _tag(263, 31, "24-bit", True) + _tag(263, 85, "8 kS/s", True)
    body += arrow(286, 44, 299.5, 44) + t(293, 41, "SPI", 11.5, INK, 700, anchor="middle")
    body += arrow(300, 66, 286.5, 66) + t(293, 72, "clock", 11.5, INK, 700, anchor="middle")
    body += _blk(300, 16, 42, 80, "ESP32-S3", ("P, Q per cycle", "events"), True) + _tag(321, 31, "50 / s", True)
    # cloud and phone
    body += t(358, 11.5, "Wi-Fi · MQTT · TLS", 11.5, INK, 700, anchor="middle")
    body += arrow(342, 30, 345.5, 30) + _blk(346, 16, 30, 30, "Model", ("cloud first",), tpt=13)
    body += arrow(361, 46, 361, 59.5) + _blk(346, 60, 30, 36, "Phone", ("app",), tpt=13)
    # supply, its own path
    body += line([(22, yp), (28, yp)], INK, 0.6) + _blk(28, yp - 9, 32, 18, "Fuse, MOV", (), tpt=12.5) + _tag(44, yp + 14, "1 A · 560 V")
    body += arrow(60, yp, 65.5, yp) + _blk(66, yp - 10, 46, 20, "HLK-5M05", (), tpt=13) + _tag(89, yp + 15, "isolated 5 V")
    body += arrow(112, yp, 239.5, yp, ACC, 0.9) + t(176, yp - 2.4, "5 V", 12, INK, 700, "num", "middle")
    body += _blk(240, yp - 10, 46, 20, "LP5907", (), tpt=13) + _tag(289, yp, "3.3 V analog", anchor="start")
    body += arrow(263, yp - 10, 263, 96.5, ACC, 0.9)
    body += line([(200, yp), (200, yp + 13), (331, yp + 13)], ACC, 0.9) + arrow(331, yp + 13, 331, 96.5, ACC, 0.9)
    body += t(334, yp + 4, "5 V to board", 11.5, MUTE, 500)
    return svg(w, h, body)


# ---------------------------------------------------------------- engineering drawing (poster 3)
def drawing(data, w=200.0, h=110.0):
    views, d = data["views"], data["dims"]
    s = 0.62
    body = ""

    def place(name, cx, cy):
        return "".join(line([(cx + x * s, cy - y * s) for x, y in p], INK, 0.34) for p in views[name]["visible"])

    def dim(x1, y1, x2, y2, label, off=(0, -1.8), rot=False):
        out = line([(x1, y1), (x2, y2)], INK, 0.3)
        a = math.atan2(y2 - y1, x2 - x1)
        for x, y, g in ((x1, y1, 1), (x2, y2, -1)):
            out += line([(x + g * 2.2 * math.cos(a - .38), y + g * 2.2 * math.sin(a - .38)), (x, y), (x + g * 2.2 * math.cos(a + .38), y + g * 2.2 * math.sin(a + .38))], INK, 0.3)
        mx, my = (x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1]
        out += t(mx, my, label, 13, INK, 700, "num", "middle", f'transform="rotate(-90 {mx} {my})"' if rot else "")
        return out

    fx, fy = 82.0, 55.0
    body += place("front", fx, fy)
    W, H, D = d["W"] * s, d["H"] * s, d["D"] * s
    body += dim(fx - W / 2, fy - H / 2 - 8, fx + W / 2, fy - H / 2 - 8, f'{d["W"]:.0f}')
    body += dim(fx - W / 2 - 13, fy - H / 2, fx - W / 2 - 13, fy + H / 2, f'{d["H"]:.0f}', (-2, 0), True)
    lx, ly = fx + d["lens_x"] * s, fy - d["lens_y"] * s
    body += line([(lx + 9, ly + 12), (lx + 22, ly + 26), (lx + 38, ly + 26)], INK, 0.3) + t(lx + 24, ly + 24.5, f'Ø{d["lens"]:.0f} window', 12.5, INK, 600)
    sx = fx + W / 2 + 40
    body += place("side", sx, fy)
    body += dim(sx - D / 2, fy - H / 2 - 8, sx + D / 2, fy - H / 2 - 8, f'{d["D"]:.0f}')
    body += t(fx, fy + H / 2 + 13, "FRONT", 12, MUTE, 700, anchor="middle") + t(sx, fy + H / 2 + 13, "SIDE", 12, MUTE, 700, anchor="middle")
    body += t(0, h - 2.2, "dimensions in mm", 12, MUTE, 500)
    return svg(w, h, body)


# ---------------------------------------------------------------- icons
def icon(kind, colour=INK):
    paths = {
        "sense": '<circle cx="12" cy="12" r="6.5"/><path d="M1.5 12h21M12 5.5V2.8"/>',
        "sample": '<path d="M2 17V9M7 17V5M12 17v-5M17 17V3M22 17v-9"/><path d="M1 21h22"/>',
        "spot": '<circle cx="10" cy="10" r="8"/><path d="M16 16l6 6M5.5 13H10V7h4.5"/>',
        "explain": '<rect x="5.5" y="2" width="13" height="20" rx="3"/><path d="M9 8h6M9 12h6M9 16h3"/>',
        "cloud": '<path d="M7 18h10.5a4.5 4.5 0 0 0 .6-8.96A6 6 0 0 0 6.4 10.2 4 4 0 0 0 7 18z"/>',
        "phone": '<rect x="6" y="2" width="12" height="20" rx="2.6"/><path d="M10.5 18.5h3"/>',
        "chip": '<rect x="6" y="6" width="12" height="12" rx="1.5"/><path d="M9 2.5v3.5M15 2.5v3.5M9 18v3.5M15 18v3.5M2.5 9H6M2.5 15H6M18 9h3.5M18 15h3.5"/>',
    }
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="{colour}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{paths[kind]}</svg>'


# ---------------------------------------------------------------- app screen pieces (poster 2)
def day_curve(w=80.0, h=24.0, ink="#14213D", acc="#C9A66B"):
    """A typical day of household use (illustration): morning and evening peaks, 'now' at 7 pm."""
    def kw(hr):
        return (0.25 + 0.9 * math.exp(-((hr - 7.5) / 1.6) ** 2) + 0.45 * math.exp(-((hr - 13.5) / 2.5) ** 2)
                + 1.35 * math.exp(-((hr - 20.0) / 1.8) ** 2))
    now = 19.0
    X = lambda hr: 1 + (w - 2) * hr / 24
    Y = lambda v: h - 2 - (h - 5) * v / 1.8
    past = [(X(i / 10), Y(kw(i / 10))) for i in range(0, int(now * 10) + 1)]
    future = [(X(i / 10), Y(kw(i / 10))) for i in range(int(now * 10), 241)]
    body = line([(1, h - 2)] + past + [(X(now), h - 2)], "none", 0, ink, 'fill-opacity="0.12"')
    body += line(past, ink, 0.6) + line(future, ink, 0.45, extra='stroke-dasharray="0.9 0.9" stroke-opacity="0.45"')
    body += line([(1, h - 2), (w - 1, h - 2)], ink, 0.2, extra='stroke-opacity="0.4"')
    body += f'<circle cx="{X(now):.2f}" cy="{Y(kw(now)):.2f}" r="1.3" fill="{acc}" stroke="#fff" stroke-width="0.5"/>'
    return svg(w, h, body, "fig daycurve")


def gauge(value=0.62, size=30.0, ink="#14213D", acc="#C9A66B", track="#E6E3DC"):
    """Three-quarter ring: share of this home's usual evening peak."""
    cx = cy = size / 2
    r = size / 2 - 2.6
    def arc(frac):
        a0, a1 = math.radians(135), math.radians(135 + 270 * frac)
        x0, y0, x1, y1 = cx + r * math.cos(a0), cy + r * math.sin(a0), cx + r * math.cos(a1), cy + r * math.sin(a1)
        return f'M{x0:.2f} {y0:.2f}A{r} {r} 0 {1 if 270 * frac > 180 else 0} 1 {x1:.2f} {y1:.2f}'
    body = f'<path d="{arc(1)}" fill="none" stroke="{track}" stroke-width="3.4" stroke-linecap="round"/>'
    body += f'<path d="{arc(value)}" fill="none" stroke="{acc}" stroke-width="3.4" stroke-linecap="round"/>'
    body += t(cx, cy + 1.2, f"{round(value * 100)}%", 13, ink, 700, "num", "middle") + t(cx, cy + 5.6, "of usual peak", 6.5, ink, 500, anchor="middle", extra='fill-opacity="0.7"')
    return svg(size, size, body, "fig gauge")


def tab_icon(kind, colour):
    paths = {
        "home": '<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z"/>',
        "usage": '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
        "devices": '<rect x="3" y="4" width="8" height="8" rx="1.5"/><rect x="13" y="4" width="8" height="8" rx="1.5"/><rect x="3" y="14" width="8" height="6" rx="1.5"/><rect x="13" y="14" width="8" height="6" rx="1.5"/>',
        "alerts": '<path d="M6 16V11a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 21h4"/>',
        "bell": '<path d="M6 16V11a6 6 0 0 1 12 0v5l2 2H4z"/><path d="M10 21h4"/>',
    }
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="{colour}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{paths[kind]}</svg>'
