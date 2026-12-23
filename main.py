#!/usr/bin/env python3
"""Clearly Innocent: a wide-eyed cat beside a toppled coffee mug.

Stdlib-only flat illustration rendered at 2x and downsampled to a
1024x1024 PNG at /output/entry.png. Deterministic, no assets.
"""
import math
import os
import struct
import zlib

S = 2            # supersample factor
W = H = 1024     # final size
SW, SH = W * S, H * S


def hx(c):
    return (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))


# palette
WALL_TOP, WALL_BOT = hx("#f7e8d0"), hx("#f3d9b8")
ARCH = hx("#f9f0dd")
FRAME, FRAME_IN = hx("#b5794a"), hx("#cfe4e2")
TABLE, TABLE_D, TABLE_L = hx("#b07a4e"), hx("#96633c"), hx("#c48d5c")
SHADOW = hx("#8a5a35")
CAT, CAT_D, CREAM = hx("#e8913a"), hx("#c96f24"), hx("#fdf3e3")
PINK, NOSE = hx("#f2a7a0"), hx("#d96a6a")
INK = hx("#2e2320")
MUG, MUG_D, MUG_L = hx("#1f7a7d"), hx("#155e61"), hx("#35a3a6")
COFFEE, COFFEE_L = hx("#5b3421"), hx("#7c4a2d")
WHITE = (255, 255, 255)

buf = bytearray(SW * SH * 3)


def span(y, x0, x1, col):
    if y < 0 or y >= SH:
        return
    x0 = max(0, x0)
    x1 = min(SW - 1, x1)
    if x1 < x0:
        return
    row = y * SW * 3
    buf[row + x0 * 3:row + (x1 + 1) * 3] = bytes(col) * (x1 - x0 + 1)


def rect(x, y, w, h, col):
    for yy in range(int(y * S), int((y + h) * S)):
        span(yy, int(x * S), int((x + w) * S) - 1, col)


def ellipse(cx, cy, rx, ry, col):
    y0, y1 = int((cy - ry) * S), int((cy + ry) * S)
    for yy in range(y0, y1 + 1):
        t = ((yy / S) - cy) / ry
        if abs(t) >= 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(yy, int((cx - dx) * S), int((cx + dx) * S), col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def polygon(pts, col):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        xs = []
        for i in range(len(pts)):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % len(pts)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, int(xs[i] * S), int(xs[i + 1] * S), col)


def thick_line(x1, y1, x2, y2, w, col):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * S))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, col)


def arc(cx, cy, r, a0, a1, w, col):
    steps = max(8, int(abs(a1 - a0) * r))
    px = py = None
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        if px is not None:
            thick_line(px, py, x, y, w, col)
        px, py = x, y


def blob(cx, cy, rx, ry, wobble, col, phase=0.0):
    pts = []
    for i in range(72):
        a = 2 * math.pi * i / 72
        r = 1 + wobble * math.sin(3 * a + phase) + 0.5 * wobble * math.sin(5 * a + 1.7)
        pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    polygon(pts, col)


def draw():
    # wall gradient
    for yy in range(SH):
        t = yy / SH
        col = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t) for i in range(3))
        span(yy, 0, SW - 1, col)
    # soft arch backdrop behind the cat
    ellipse(390, 430, 300, 330, ARCH)
    rect(90, 430, 600, 290, ARCH)
    # small framed fish picture, top right
    rect(742, 92, 196, 150, FRAME)
    rect(758, 108, 164, 118, FRAME_IN)
    polygon([(800, 167), (862, 132), (862, 202)], MUG)          # fish body
    polygon([(862, 167), (900, 138), (900, 196)], MUG_D)        # fish tail
    circle(820, 158, 7, WHITE)
    circle(820, 158, 3.5, INK)
    # tabletop surface, then a darker front edge below it
    rect(0, 712, 1024, 150, TABLE_L)
    rect(0, 712, 1024, 12, hx("#d29e6b"))
    rect(0, 862, 1024, 162, TABLE)
    rect(0, 862, 1024, 8, TABLE_D)
    for y in (760, 812):
        rect(0, y, 1024, 4, hx("#bd8757"))
    for x in (220, 540, 860):
        rect(x, 870, 5, 154, TABLE_D)
    # soft shadows
    ellipse(392, 812, 235, 34, SHADOW)
    ellipse(752, 812, 185, 30, SHADOW)

    # ---- coffee spill, spreading from the mug mouth to the right ----
    blob(838, 824, 168, 46, 0.16, COFFEE, phase=0.6)
    blob(760, 806, 96, 30, 0.2, COFFEE, phase=2.1)
    blob(872, 818, 96, 24, 0.18, COFFEE_L, phase=1.2)
    for (x, y, r) in [(968, 780, 13), (986, 842, 10), (700, 862, 11),
                      (928, 884, 8), (640, 828, 8), (1002, 800, 7)]:
        ellipse(x, y, r, r * 0.55, COFFEE)
    # one faint paw print in the spill -- evidence, denied
    ellipse(884, 830, 17, 12, hx("#8a5a38"))
    for (x, y) in [(862, 812), (878, 804), (896, 804), (910, 814)]:
        ellipse(x, y, 7, 9, hx("#8a5a38"))

    # ---- toppled mug, lying on its side, mouth to the right ----
    # handle flipped up behind the body: one thick loop, wall showing through
    arc(686, 652, 46, math.pi * 0.9, math.pi * 2.1, 30, MUG_D)
    arc(686, 652, 46, math.pi * 0.98, math.pi * 2.02, 13, WALL_BOT)
    # body: tilted cylinder
    polygon([(648, 640), (832, 668), (832, 800), (648, 782)], MUG)
    polygon([(648, 640), (832, 668), (832, 706), (648, 684)], MUG_L)
    polygon([(648, 748), (832, 762), (832, 800), (648, 782)], MUG_D)
    ellipse(648, 711, 26, 72, MUG_D)                 # base
    ellipse(648, 711, 14, 48, MUG)                   # base inset
    # white stripe with a tiny paw emblem
    polygon([(712, 650), (742, 654), (742, 792), (712, 790)], CREAM)
    ellipse(727, 726, 11, 9, MUG_D)
    for (x, y) in [(714, 710), (724, 704), (734, 704), (742, 712)]:
        circle(x, y, 4.5, MUG_D)
    # mouth: rim and the last of the coffee
    ellipse(832, 734, 34, 67, CREAM)
    ellipse(834, 734, 25, 56, COFFEE)
    ellipse(838, 752, 15, 34, COFFEE_L)
    # a drip escaping the rim, plus splash droplets still in the air
    thick_line(848, 786, 856, 812, 13, COFFEE)
    circle(857, 816, 9, COFFEE)
    for (x, y, r) in [(896, 742, 7), (928, 716, 5), (884, 702, 4), (952, 752, 4)]:
        ellipse(x, y, r, r * 1.35, COFFEE)

    # ---- the cat: sitting tall, paws together, utterly innocent ----
    # tail curled around the right side, tip striped
    arc(520, 730, 105, -0.4, 1.9, 52, CAT)
    arc(520, 730, 105, 1.15, 1.9, 52, CAT_D)
    arc(520, 730, 105, 0.55, 0.85, 52, CAT_D)
    # haunches and body
    ellipse(392, 700, 196, 128, CAT)
    polygon([(272, 800), (300, 520), (484, 520), (512, 800)], CAT)
    ellipse(392, 640, 122, 165, CAT)
    ellipse(392, 672, 82, 128, CREAM)                # chest
    # side stripes
    for (x, y, a) in [(292, 600, 0.5), (288, 656, 0.4), (492, 600, -0.5), (496, 656, -0.4)]:
        thick_line(x, y, x + 44 * math.sin(a + 1.2), y + 30, 15, CAT_D)
    # front legs straight down, paws neatly side by side
    rect(338, 648, 44, 142, CAT)
    rect(402, 648, 44, 142, CAT)
    ellipse(360, 796, 34, 20, CREAM)
    ellipse(424, 796, 34, 20, CREAM)
    for x in (348, 360, 372, 412, 424, 436):
        thick_line(x, 784, x, 800, 4, CAT_D)
    # ears
    polygon([(262, 330), (238, 168), (372, 248)], CAT)
    polygon([(522, 330), (546, 168), (412, 248)], CAT)
    polygon([(282, 306), (268, 206), (348, 256)], PINK)
    polygon([(502, 306), (516, 206), (436, 256)], PINK)
    # head
    ellipse(392, 392, 178, 158, CAT)
    ellipse(392, 448, 104, 78, CREAM)                # muzzle
    # forehead stripes
    for (x, y1, y2) in [(348, 252, 306), (392, 242, 302), (436, 252, 306)]:
        thick_line(x, y1, x, y2, 16, CAT_D)
    # cheek stripes
    thick_line(228, 420, 282, 436, 13, CAT_D)
    thick_line(556, 420, 502, 436, 13, CAT_D)
    # huge innocent eyes, glancing at the mug
    for cx in (322, 462):
        circle(cx, 392, 47, WHITE)
        circle(cx + 13, 396, 24, INK)
        circle(cx + 20, 386, 8, WHITE)
        circle(cx + 4, 408, 4, WHITE)
    # raised brows: who, me?
    arc(322, 352, 52, math.pi * 1.15, math.pi * 1.85, 9, CAT_D)
    arc(462, 352, 52, math.pi * 1.15, math.pi * 1.85, 9, CAT_D)
    # nose and tiny w mouth
    polygon([(374, 452), (410, 452), (392, 472)], NOSE)
    arc(376, 470, 17, 0.15, math.pi * 0.95, 6, INK)
    arc(408, 470, 17, 0.05, math.pi * 0.85, 6, INK)
    # whiskers
    for (x1, y1, x2, y2) in [(300, 452, 196, 430), (300, 470, 200, 478),
                             (484, 452, 588, 430), (484, 470, 584, 478)]:
        thick_line(x1, y1, x2, y2, 5, hx("#d9c6ae"))
    # blush
    ellipse(272, 462, 30, 16, PINK)
    ellipse(512, 462, 30, 16, PINK)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        r0 = (2 * y) * SW * 3
        r1 = (2 * y + 1) * SW * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            for c in range(3):
                raw.append((buf[i0 + c] + buf[i0 + 3 + c] +
                            buf[i1 + c] + buf[i1 + 3 + c]) // 4)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n" +
           chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) +
           chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
           chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    draw()
    write_png("/output/entry.png")
