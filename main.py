#!/usr/bin/env python3
"""Sofa Fluff Denial v4 -- "THE HAMSTER DID IT!"

One square 1024x1024 image, pure stdlib, no assets, no network.
A golden retriever sits in the wreckage of an exploded sofa cushion,
fluff worn as a crown, one paw raised in oath, the other pointing
straight at a tiny hamster locked in its cage. The hamster wears a halo.
Numbered evidence markers dot the crime scene. He is innocent, obviously.

Deterministic: a fixed seed drives every stroke, so two runs produce a
byte-identical PNG. Output goes to $MAKEFUN_OUTPUT_DIR/entry.png when
that variable is set, else /output/entry.png when /output exists, else
./entry.png.
"""

import math
import os
import random
import struct
import zlib

W = H = 1024
rng = random.Random(48346)

# ---------------------------------------------------------------- canvas

buf = bytearray(W * H * 3)


def _clip_span(y, x1, x2):
    if y < 0 or y >= H:
        return None
    x1 = max(0, x1)
    x2 = min(W - 1, x2)
    if x2 < x1:
        return None
    return x1, x2


def hspan(y, x1, x2, col):
    s = _clip_span(int(y), int(x1), int(x2))
    if s is None:
        return
    x1, x2 = s
    i = (int(y) * W + x1) * 3
    buf[i:i + (x2 - x1 + 1) * 3] = bytes(col) * (x2 - x1 + 1)


def rect(x1, y1, x2, y2, col):
    for y in range(int(y1), int(y2) + 1):
        hspan(y, x1, x2, col)


def ellipse(cx, cy, rx, ry, col):
    if rx <= 0 or ry <= 0:
        return
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        hspan(y, cx - dx, cx + dx, col)


def circle(cx, cy, r, col):
    ellipse(cx, cy, r, r, col)


def rrect(x1, y1, x2, y2, r, col):
    for y in range(int(y1), int(y2) + 1):
        if y < y1 + r:
            dy = (y1 + r) - y
            inset = r - math.sqrt(max(0, r * r - dy * dy))
        elif y > y2 - r:
            dy = y - (y2 - r)
            inset = r - math.sqrt(max(0, r * r - dy * dy))
        else:
            inset = 0
        hspan(y, x1 + inset, x2 - inset, col)


def poly(points, col):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            hspan(y, xs[i], xs[i + 1], col)


def stamp(x, y, r, col):
    if r <= 1.6:
        rect(x - r, y - r, x + r, y + r, col)
    else:
        circle(x, y, r, col)


def line(x1, y1, x2, y2, w, col):
    dist = math.hypot(x2 - x1, y2 - y1)
    steps = max(1, int(dist / max(1.0, w * 0.35)))
    for i in range(steps + 1):
        t = i / steps
        stamp(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, col)


def arc(cx, cy, rx, ry, a1, a2, w, col):
    steps = max(8, int(abs(a2 - a1) * max(rx, ry) / max(1.0, w * 0.4)))
    for i in range(steps + 1):
        a = a1 + (a2 - a1) * i / steps
        stamp(cx + rx * math.cos(a), cy + ry * math.sin(a), w / 2, col)


def dashed(x1, y1, x2, y2, w, col, dash=12, gap=9):
    dist = math.hypot(x2 - x1, y2 - y1)
    if dist == 0:
        return
    ux, uy = (x2 - x1) / dist, (y2 - y1) / dist
    d = 0.0
    while d < dist:
        e = min(dist, d + dash)
        line(x1 + ux * d, y1 + uy * d, x1 + ux * e, y1 + uy * e, w, col)
        d = e + gap


def shadow(cx, cy, rx, ry, dark=0.72):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        if y < 0 or y >= H:
            continue
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        x1, x2 = max(0, int(cx - dx)), min(W - 1, int(cx + dx))
        base = (y * W) * 3
        for x in range(x1, x2 + 1):
            i = base + x * 3
            buf[i] = int(buf[i] * dark)
            buf[i + 1] = int(buf[i + 1] * dark)
            buf[i + 2] = int(buf[i + 2] * dark)


def jagged_blob(cx, cy, rx, ry, col, spikes=14):
    pts = []
    for i in range(spikes * 2):
        a = math.pi * i / spikes
        f = 1.0 if i % 2 == 0 else rng.uniform(0.55, 0.8)
        pts.append((cx + rx * f * math.cos(a), cy + ry * f * math.sin(a)))
    poly(pts, col)


# ---------------------------------------------------------------- palette

INK = (43, 32, 26)
WALL_T, WALL_B = (238, 220, 188), (216, 188, 148)
FLOOR = (146, 102, 66)
TEAL, TEAL_D, TEAL_L = (31, 111, 107), (20, 79, 76), (52, 140, 133)
GOLD, GOLD_D, GOLD_L = (217, 154, 61), (176, 116, 40), (240, 190, 104)
CREAM = (250, 238, 214)
FLUFF, FLUFF_S, FLUFF_D = (252, 250, 244), (224, 222, 214), (188, 190, 196)
RED = (178, 52, 44)
YELLOW = (250, 205, 40)
WHITE = (255, 253, 248)

# ---------------------------------------------------------------- texture

def fur(cx, cy, rx, ry, n, cols, length=16, spread=0.55):
    """Short painterly strokes inside an ellipse, flowing downward."""
    for _ in range(n):
        a = rng.uniform(0, math.tau)
        r = math.sqrt(rng.uniform(0, 1))
        x, y = cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)
        ang = math.pi / 2 + (x - cx) / max(rx, 1) * spread + rng.uniform(-0.25, 0.25)
        ln = length * rng.uniform(0.6, 1.4)
        line(x, y, x + ln * math.cos(ang), y + ln * math.sin(ang),
             rng.uniform(2.0, 3.4), rng.choice(cols))


def fluff_cluster(cx, cy, scale=1.0, n=16):
    """One burst of cushion stuffing: shaded puffs with curl strokes."""
    for _ in range(n):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(0, 34) * scale
        x, y = cx + d * math.cos(a), cy + d * 0.72 * math.sin(a)
        r = rng.uniform(13, 30) * scale
        circle(x + 3, y + 5, r, FLUFF_S)
        circle(x, y, r, FLUFF if rng.random() < 0.75 else CREAM)
    for _ in range(n):
        a = rng.uniform(0, math.tau)
        d = rng.uniform(0, 40) * scale
        x, y = cx + d * math.cos(a), cy + d * 0.72 * math.sin(a)
        r = rng.uniform(6, 14) * scale
        a1 = rng.uniform(0, math.tau)
        arc(x, y, r, r * 0.8, a1, a1 + rng.uniform(2.2, 4.2), 2.4, FLUFF_D)


def spring(cx, cy, w=54, h=86, col=(150, 152, 160)):
    turns = 5
    pts = []
    for i in range(turns * 16 + 1):
        t = i / (turns * 16)
        pts.append((cx + (w / 2) * math.sin(t * turns * math.tau),
                    cy - h / 2 + h * t))
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        line(x1, y1, x2, y2, 5, (105, 107, 115))
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        line(x1 - 1, y1 - 1, x2 - 1, y2 - 1, 2.4, col)


def pawprint(cx, cy, s=1.0, col=(196, 192, 182)):
    ellipse(cx, cy + 10 * s, 17 * s, 13 * s, col)
    for dx, dy in ((-20, -8), (-7, -15), (7, -15), (20, -8)):
        ellipse(cx + dx * s, cy + dy * s, 7 * s, 9 * s, col)


# ---------------------------------------------------------------- font

FONT = {
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    " ": ("00000",) * 7,
}


def text(cx, y, s, scale, col, spacing=None):
    spacing = scale if spacing is None else spacing
    w = len(s) * 5 * scale + (len(s) - 1) * spacing
    x = cx - w / 2
    for ch in s:
        glyph = FONT[ch]
        for row_i, row in enumerate(glyph):
            for col_i, bit in enumerate(row):
                if bit == "1":
                    rect(x + col_i * scale, y + row_i * scale,
                         x + (col_i + 1) * scale - 1,
                         y + (row_i + 1) * scale - 1, col)
        x += 5 * scale + spacing
    return w


def marker(cx, cy, num):
    """Yellow crime-scene evidence tent with a number."""
    poly([(cx - 30, cy + 26), (cx + 30, cy + 26), (cx + 12, cy - 30),
          (cx - 12, cy - 30)], YELLOW)
    poly([(cx + 12, cy - 30), (cx + 30, cy + 26), (cx + 44, cy + 26),
          (cx + 26, cy - 30)], (214, 168, 24))
    line(cx - 30, cy + 26, cx - 12, cy - 30, 4, INK)
    line(cx - 12, cy - 30, cx + 12, cy - 30, 4, INK)
    line(cx + 12, cy - 30, cx + 30, cy + 26, 4, INK)
    line(cx - 30, cy + 26, cx + 30, cy + 26, 4, INK)
    text(cx, cy - 18, num, 5, INK)


# ---------------------------------------------------------------- room

def room():
    for y in range(0, 786):  # wall gradient
        t = y / 786
        col = tuple(int(WALL_T[i] + (WALL_B[i] - WALL_T[i]) * t)
                    for i in range(3))
        hspan(y, 0, W - 1, col)
    for _ in range(2600):  # wall brush strokes
        x, y = rng.uniform(0, W), rng.uniform(0, 770)
        ln = rng.uniform(14, 42)
        c = rng.choice([(232, 211, 176), (224, 200, 162), (242, 226, 198)])
        line(x, y, x + ln, y + rng.uniform(-3, 3), 3, c)
    rect(0, 752, W, 786, (196, 168, 128))          # baseboard
    line(0, 752, W, 752, 4, (160, 134, 98))
    rect(0, 786, W, H, FLOOR)                       # floor
    for y in range(800, H, 34):                     # planks
        line(0, y, W, y, 3, (112, 76, 46))
    for x in range(-200, W + 200, 170):             # plank joints, skewed
        line(x, 786, x - 90, H, 3, (118, 80, 48))
    for _ in range(900):                            # wood grain
        x, y = rng.uniform(0, W), rng.uniform(790, H)
        ln = rng.uniform(24, 90)
        c = rng.choice([(164, 116, 76), (130, 90, 56), (176, 128, 84)])
        line(x, y, x + ln, y + rng.uniform(-2, 2), 2.2, c)

    # rug, in perspective, with border + diamond pattern + fringe
    poly([(70, H), (235, 798), (835, 798), (995, H)], (158, 62, 52))
    poly([(105, H), (262, 822), (812, 822), (955, H)], (176, 76, 60))
    poly([(140, H), (290, 848), (788, 848), (915, H)], (146, 56, 48))
    for row in range(3):
        y = 880 + row * 52
        for i in range(7):
            x = 215 + i * 102 + (row % 2) * 48
            s = 17 + row * 3
            poly([(x, y - s), (x + s, y), (x, y + s), (x - s, y)],
                 (232, 196, 140))
            circle(x, y, 4, (90, 110, 108))
    for x in range(90, 985, 16):
        line(x, 1006, x - 6, 1023, 3, (226, 200, 158))

    # framed landscape, top right (bubble owns the top left)
    rect(728, 42, 978, 222, (96, 64, 40))
    rect(742, 56, 964, 208, (168, 205, 220))
    circle(905, 96, 26, (250, 214, 110))
    poly([(742, 208), (820, 118), (888, 208)], (96, 140, 96))
    poly([(830, 208), (905, 132), (964, 208)], (74, 118, 82))
    for _ in range(160):
        x, y = rng.uniform(746, 960), rng.uniform(60, 204)
        line(x, y, x + rng.uniform(8, 22), y, 2.4,
             rng.choice([(150, 190, 208), (110, 152, 110), (196, 220, 228)]))

    # shelf with books + tiny plant, above the cage
    rect(748, 302, 984, 316, (110, 76, 48))
    book_cols = [(178, 52, 44), (52, 96, 140), (72, 140, 96),
                 (232, 168, 60), (128, 80, 150), (200, 110, 60)]
    x = 762
    for c in book_cols:
        h = rng.uniform(52, 72)
        rect(x, 302 - h, x + 26, 302, c)
        line(x + 4, 302 - h + 10, x + 22, 302 - h + 10, 3, CREAM)
        x += 31
    poly([(930, 302), (938, 268), (966, 268), (974, 302)], (188, 96, 62))
    for a in (-0.9, -0.45, 0, 0.45, 0.9):
        ex, ey = 952 + 34 * math.sin(a), 268 - 40 * math.cos(a)
        line(952, 272, ex, ey, 4, (64, 128, 72))
        ellipse(ex, ey, 13, 8, (84, 152, 88))

    # floor plant, far left, peeking over the sofa arm
    for a in (-1.1, -0.7, -0.35, 0, 0.35, 0.7):
        ex, ey = 52 + 58 * math.sin(a), 470 - 120 * math.cos(a)
        line(52, 500, ex, ey, 5, (58, 116, 66))
        for t in (0.55, 0.8, 1.0):
            lx, ly = 52 + (ex - 52) * t, 500 + (ey - 500) * t
            ellipse(lx, ly, 20, 11, rng.choice([(74, 140, 80), (92, 160, 92)]))


# ---------------------------------------------------------------- sofa

def sofa():
    shadow(405, 812, 385, 42, 0.66)
    rrect(58, 338, 748, 742, 46, TEAL_D)            # back frame
    rrect(74, 354, 732, 726, 38, TEAL)
    for i in range(3):                              # back cushions
        x1 = 96 + i * 212
        rrect(x1, 372, x1 + 196, 610, 30, (36, 122, 117))
        rrect(x1 + 10, 382, x1 + 186, 600, 24, (41, 130, 124))
        for bx in (x1 + 52, x1 + 98, x1 + 144):     # tufting buttons
            for by in (440, 520):
                circle(bx, by, 7, TEAL_D)
                arc(bx, by, 15, 11, 0.3, 2.8, 2.4, TEAL_L)
        dashed(x1 + 16, 392, x1 + 180, 392, 3, TEAL_L)
    fur(403, 520, 320, 180, 1500,
        [TEAL_L, (26, 98, 94), (62, 152, 144)], length=13, spread=0.1)
    rrect(96, 612, 712, 742, 28, (36, 122, 117))    # seat cushions
    line(403, 618, 403, 736, 5, TEAL_D)
    dashed(112, 630, 696, 630, 3, TEAL_L)
    rrect(38, 498, 182, 806, 52, TEAL_D)            # arms
    rrect(52, 512, 168, 792, 44, TEAL)
    ellipse(110, 528, 58, 34, TEAL_L)
    rrect(628, 498, 772, 806, 52, TEAL_D)
    rrect(642, 512, 758, 792, 44, TEAL)
    ellipse(700, 528, 58, 34, TEAL_L)
    fur(110, 650, 52, 130, 420, [TEAL_L, (26, 98, 94)], length=12, spread=0.1)
    fur(700, 650, 52, 130, 420, [TEAL_L, (26, 98, 94)], length=12, spread=0.1)
    rect(70, 742, 740, 800, TEAL_D)                 # front skirt
    for x in range(96, 730, 44):
        line(x, 748, x, 796, 4, (14, 62, 60))

    # torn wounds: jagged dark holes, springs, bursting fluff
    jagged_blob(196, 478, 86, 104, (24, 44, 44))
    jagged_blob(196, 478, 66, 84, (14, 30, 30))
    spring(178, 500, 46, 110)
    fluff_cluster(196, 452, 1.25, 22)
    fluff_cluster(150, 540, 1.0, 16)
    jagged_blob(612, 462, 78, 96, (24, 44, 44))
    jagged_blob(612, 462, 58, 76, (14, 30, 30))
    spring(632, 486, 42, 96)
    fluff_cluster(612, 438, 1.15, 20)
    fluff_cluster(656, 528, 0.95, 15)
    for cx, cy in ((196, 478), (612, 462)):         # ripped seam stitches
        for a in [i * math.tau / 12 for i in range(12)]:
            x, y = cx + 92 * math.cos(a), cy + 108 * math.sin(a)
            line(x, y, x + 14 * math.cos(a), y + 14 * math.sin(a), 3, CREAM)

    # stuffing mountain on the seat + spill over the front
    for cx, cy, s in ((250, 660, 1.5), (400, 690, 1.8), (555, 660, 1.5),
                      (320, 730, 1.4), (490, 735, 1.4), (405, 770, 1.6)):
        fluff_cluster(cx, cy, s, 24)


def floor_wreckage():
    # leaked cushion shell, bottom left
    shadow(168, 902, 130, 26, 0.7)
    poly([(58, 884), (150, 828), (282, 852), (300, 902), (120, 922),
          (52, 906)], (196, 148, 52))
    poly([(84, 880), (158, 844), (262, 862), (272, 892), (128, 906)],
         (214, 166, 66))
    jagged_blob(196, 876, 62, 26, (120, 86, 30))
    fluff_cluster(210, 862, 1.05, 18)
    dashed(70, 894, 292, 894, 3, (140, 104, 36))
    # fabric scraps
    for cx, cy, c in ((352, 928, TEAL), (618, 852, (196, 148, 52)),
                      (96, 958, TEAL_L), (742, 946, TEAL)):
        jagged_blob(cx, cy, rng.uniform(34, 52), rng.uniform(16, 24), c,
                    spikes=9)
    # fluff piles across the rug, pawprint trail through them
    for cx, cy, s in ((330, 880, 1.3), (500, 905, 1.5), (665, 878, 1.25),
                      (420, 962, 1.5), (610, 968, 1.35), (250, 968, 1.2),
                      (760, 918, 1.0)):
        fluff_cluster(cx, cy, s, 20)
    pawprint(318, 896, 1.0)
    pawprint(392, 928, 1.1)
    pawprint(472, 900, 1.0)
    pawprint(548, 936, 1.15)
    spring(716, 884, 44, 74)                        # escaped spring
    # fallen books
    poly([(806, 952), (884, 936), (896, 972), (818, 990)], RED)
    poly([(818, 950), (880, 938), (888, 964), (826, 978)], CREAM)
    poly([(852, 986), (928, 974), (934, 1004), (858, 1016)], (52, 96, 140))


# ---------------------------------------------------------------- hamster

def hamster_cage():
    # side table
    shadow(898, 806, 118, 24, 0.7)
    rect(812, 612, 830, 800, (96, 64, 40))
    rect(966, 612, 984, 800, (96, 64, 40))
    rect(812, 720, 984, 734, (110, 76, 48))
    rrect(788, 586, 1008, 616, 8, (128, 90, 56))
    line(788, 592, 1008, 592, 4, (160, 118, 76))
    # cage: tray, bedding, bars, wheel, bottle, bowl
    rrect(800, 540, 996, 592, 10, (88, 140, 150))
    rect(808, 512, 988, 546, (238, 226, 196))
    for _ in range(240):
        x, y = rng.uniform(812, 984), rng.uniform(516, 542)
        line(x, y, x + rng.uniform(6, 16), y + rng.uniform(-2, 2), 2.4,
             rng.choice([(214, 192, 150), (246, 236, 210), (196, 170, 128)]))
    fluff_cluster(852, 528, 0.55, 10)               # bedding nest
    ellipse(948, 448, 42, 42, (196, 84, 72))        # exercise wheel
    ellipse(948, 448, 33, 33, (238, 226, 196))
    for a in [i * math.tau / 8 for i in range(8)]:
        line(948, 448, 948 + 33 * math.cos(a), 448 + 33 * math.sin(a),
             4, (196, 84, 72))
    circle(948, 448, 7, (120, 50, 44))
    line(948, 490, 948, 540, 6, (120, 50, 44))
    ellipse(832, 528, 26, 12, (52, 96, 140))         # seed bowl
    for _ in range(26):
        circle(rng.uniform(814, 850), rng.uniform(518, 528), 3,
               rng.choice([(232, 196, 120), (176, 140, 84)]))
    # the accused: tiny, haloed, paws up in shock
    hx, hy = 888, 478
    ellipse(hx, hy + 34, 46, 40, (232, 150, 78))    # body
    fur(hx, hy + 34, 42, 36, 260, [(246, 178, 104), (214, 128, 62)],
        length=9)
    ellipse(hx, hy + 48, 28, 26, CREAM)             # belly
    circle(hx - 30, hy - 26, 15, (232, 150, 78))    # ears
    circle(hx + 30, hy - 26, 15, (232, 150, 78))
    circle(hx - 30, hy - 26, 8, (246, 190, 178))
    circle(hx + 30, hy - 26, 8, (246, 190, 178))
    circle(hx, hy - 6, 38, (240, 166, 92))          # head
    fur(hx, hy - 6, 34, 30, 220, [(252, 190, 116), (220, 138, 70)],
        length=8)
    ellipse(hx - 20, hy + 12, 17, 13, CREAM)        # cheek pouches
    ellipse(hx + 20, hy + 12, 17, 13, CREAM)
    circle(hx - 15, hy - 14, 8, INK)                # wide eyes, on the dog
    circle(hx + 15, hy - 14, 8, INK)
    circle(hx - 18, hy - 17, 3, WHITE)
    circle(hx + 12, hy - 17, 3, WHITE)
    arc(hx - 15, hy - 30, 11, 7, math.pi * 1.15, math.pi * 1.85, 3.4, INK)
    arc(hx + 15, hy - 30, 11, 7, math.pi * 1.15, math.pi * 1.85, 3.4, INK)
    ellipse(hx, hy + 4, 6, 5, (214, 110, 110))      # nose
    ellipse(hx, hy + 18, 8, 10, (120, 52, 48))      # shocked O mouth
    rect(hx - 5, hy + 10, hx + 4, hy + 17, WHITE)   # buck teeth
    for sgn in (-1, 1):                             # whiskers
        for dy in (-3, 3, 9):
            line(hx + sgn * 24, hy + 6 + dy, hx + sgn * 58, hy + dy,
                 2.2, (150, 130, 116))
    line(hx - 38, hy + 30, hx - 62, hy - 6, 13, (232, 150, 78))   # paws up
    line(hx + 38, hy + 30, hx + 62, hy - 6, 13, (232, 150, 78))
    circle(hx - 64, hy - 10, 11, (246, 200, 186))
    circle(hx + 64, hy - 10, 11, (246, 200, 186))
    ellipse(hx - 26, hy + 72, 16, 8, (246, 200, 186))
    ellipse(hx + 26, hy + 72, 16, 8, (246, 200, 186))
    arc(hx, hy - 62, 34, 11, 0, math.tau, 7, YELLOW)              # halo
    arc(hx, hy - 62, 34, 11, 0, math.tau, 3, (255, 238, 150))
    # glass + bars over everything
    for x in range(806, 992, 17):
        line(x, 356, x, 544, 3.4, (140, 150, 158))
    line(800, 356, 996, 356, 7, (110, 120, 128))
    line(800, 448, 996, 448, 4, (140, 150, 158))
    line(800, 544, 996, 544, 6, (110, 120, 128))
    line(800, 356, 800, 544, 7, (110, 120, 128))
    line(996, 356, 996, 544, 7, (110, 120, 128))
    rrect(872, 392, 924, 448, 8, (120, 130, 138))   # cage door
    rrect(878, 398, 918, 442, 6, (238, 226, 196))
    for x in range(884, 916, 10):
        line(x, 400, x, 440, 3, (140, 150, 158))
    circle(914, 420, 5, INK)
    # water bottle on the side
    rrect(758, 402, 792, 486, 12, (150, 200, 222))
    rect(758, 430, 792, 478, (104, 168, 208))
    line(792, 478, 816, 500, 7, (120, 130, 138))
    circle(818, 502, 5, (90, 100, 108))
    for _ in range(40):
        circle(rng.uniform(764, 786), rng.uniform(436, 474), 2.4, WHITE)


# ---------------------------------------------------------------- dog

def dog():
    shadow(402, 856, 240, 36, 0.68)
    # tail curling out left, feathered
    for w, c in ((46, GOLD_D), (34, GOLD), (20, GOLD_L)):
        arc(238, 742, 74, 92, math.pi * 0.55, math.pi * 1.45, w, c)
    fur(196, 742, 40, 84, 320, [GOLD_L, GOLD, GOLD_D], length=18)
    # body + chest
    ellipse(402, 672, 188, 198, GOLD)
    fur(402, 672, 180, 190, 2400, [GOLD_L, GOLD, GOLD_D, (228, 172, 84)],
        length=19)
    ellipse(402, 712, 118, 146, (246, 222, 182))
    fur(402, 712, 108, 136, 1100, [CREAM, (240, 210, 164), GOLD_L],
        length=17)
    # hind paws planted in the fluff
    for px in (252, 552):
        ellipse(px, 838, 66, 36, GOLD)
        fur(px, 838, 58, 30, 260, [GOLD_L, GOLD_D], length=12)
        for dx in (-34, -12, 12, 34):
            line(px + dx, 818, px + dx, 846, 4, GOLD_D)
        ellipse(px, 852, 30, 14, (196, 138, 118))
    # ears: long, dark, droopy retriever ears hanging OUTSIDE the head and
    # body silhouette, so he reads as a golden retriever, not a teddy bear
    for sgn in (-1, 1):
        for i in range(11):
            t = i / 10
            ex = 402 + sgn * (146 + 34 * math.sin(t * math.pi * 0.85))
            ey = 362 + t * 252
            circle(ex, ey, 54 - 18 * t, (146, 94, 34))
        for i in range(11):
            t = i / 10
            ex = 402 + sgn * (140 + 30 * math.sin(t * math.pi * 0.85))
            ey = 372 + t * 236
            circle(ex, ey, 42 - 14 * t, (172, 118, 48))
        fur(402 + sgn * 156, 486, 44, 126, 850,
            [(196, 140, 62), (146, 94, 34), GOLD], length=22)
        arc(402 + sgn * 158, 486, 52, 132,
            math.pi * (0.62 if sgn < 0 else -0.38),
            math.pi * (1.38 if sgn < 0 else 0.38), 5, (122, 78, 28))
    # head: slightly narrower than the ears are wide, longer face
    ellipse(402, 424, 148, 142, GOLD)
    fur(402, 424, 140, 134, 1900, [GOLD_L, GOLD, (228, 172, 84)],
        length=15)
    ellipse(402, 372, 98, 66, (228, 172, 84))        # forehead light
    fur(402, 372, 90, 58, 500, [GOLD_L, GOLD], length=13)
    # muzzle + nose + smug mouth: a proper retriever snout
    ellipse(402, 498, 96, 66, (246, 222, 182))
    fur(402, 498, 88, 58, 420, [CREAM, (240, 210, 164)], length=11)
    ellipse(402, 466, 40, 28, (52, 40, 38))
    ellipse(386, 455, 14, 9, (120, 104, 100))
    line(402, 492, 402, 514, 5, INK)
    arc(376, 506, 27, 18, math.pi * 0.15, math.pi * 0.95, 5, INK)
    arc(432, 504, 31, 20, math.pi * 0.05, math.pi * 0.85, 5, INK)  # smirk
    for sgn in (-1, 1):                             # whisker dots
        for dx, dy in ((44, 486), (58, 498), (46, 510)):
            circle(402 + sgn * dx, dy, 3, (150, 116, 84))
    # half-lidded eyes, sliding sideways toward the hamster
    for ex in (332, 472):
        ellipse(ex, 410, 30, 24, WHITE)
        circle(ex + 11, 412, 14, (74, 48, 30))
        circle(ex + 11, 412, 7, INK)
        circle(ex + 16, 406, 4, WHITE)
        ellipse(ex, 392, 32, 17, GOLD)              # heavy lid
        fur(ex, 392, 28, 13, 90, [GOLD_L, GOLD_D], length=9)
        arc(ex, 404, 31, 21, math.pi * 1.08, math.pi * 1.92, 6, INK)
        arc(ex, 366, 30, 14, math.pi * 1.15, math.pi * 1.85, 7, GOLD_D)
    # collar + tag
    arc(402, 548, 118, 52, math.pi * 0.12, math.pi * 0.88, 26, RED)
    arc(402, 548, 118, 52, math.pi * 0.12, math.pi * 0.88, 8, (206, 84, 72))
    circle(402, 606, 17, YELLOW)
    circle(402, 606, 17, YELLOW)
    arc(402, 606, 13, 13, 0, math.tau, 3, (196, 152, 24))
    pawprint(402, 604, 0.42, (176, 132, 20))
    # raised oath paw (viewer left), pads to camera
    line(292, 618, 200, 462, 62, GOLD)
    line(292, 618, 200, 462, 62, GOLD)
    fur(246, 540, 44, 88, 650, [GOLD_L, GOLD, GOLD_D], length=17)
    ellipse(188, 424, 50, 58, GOLD)
    fur(188, 424, 44, 52, 380, [GOLD_L, GOLD_D], length=13)
    ellipse(188, 442, 27, 22, (196, 138, 118))       # main pad
    for dx, dy in ((-32, 404), (-11, 390), (11, 390), (32, 404)):
        ellipse(188 + dx, dy, 11, 14, (206, 150, 130))
    # pointing paw (viewer right), aimed at the cage
    line(512, 622, 664, 548, 58, GOLD)
    fur(588, 586, 84, 40, 650, [GOLD_L, GOLD, GOLD_D], length=16)
    ellipse(688, 540, 42, 38, GOLD)
    fur(688, 540, 36, 32, 320, [GOLD_L, GOLD_D], length=12)
    line(716, 528, 772, 516, 22, GOLD)              # accusing toe
    line(716, 528, 772, 516, 22, GOLD)
    fur(744, 522, 28, 12, 140, [GOLD_L, GOLD_D], length=10)
    poly([(772, 508), (792, 514), (772, 524)], CREAM)   # claw
    for dx, dy in ((676, 570), (700, 574), (720, 560)):  # curled toes
        circle(dx, dy, 15, GOLD)
        arc(dx, dy, 15, 15, 0.2, 2.6, 3.4, GOLD_D)
    # fluff crown + tuft stuck to the nose + fluff on the oath paw
    for cx, cy, s in ((316, 316, 0.95), (402, 292, 1.15), (488, 316, 0.95),
                      (358, 300, 0.8), (448, 300, 0.8)):
        fluff_cluster(cx, cy, s, 16)
    fluff_cluster(436, 448, 0.42, 8)
    fluff_cluster(150, 478, 0.5, 9)
    fluff_cluster(640, 600, 0.55, 10)


def floating_fluff():
    for cx, cy, s in ((120, 300, 0.5), (700, 330, 0.45), (238, 250, 0.4),
                      (668, 668, 0.5), (128, 656, 0.55), (762, 262, 0.38)):
        fluff_cluster(cx, cy, s, 9)
        arc(cx, cy + 34 * s, 30 * s, 10 * s, 0.2, 2.9, 3, (190, 168, 138))


def grain():
    raw = rng.randbytes(W * H)
    for i, b in enumerate(raw):
        d = (b % 13) - 6
        j = i * 3
        buf[j] = max(0, min(255, buf[j] + d))
        buf[j + 1] = max(0, min(255, buf[j + 1] + d))
        buf[j + 2] = max(0, min(255, buf[j + 2] + d))


def speech():
    # tail first, then bubble, so the outline reads clean
    poly([(352, 196), (486, 196), (428, 316)], INK)
    poly([(366, 192), (472, 192), (428, 298)], WHITE)
    rrect(48, 26, 706, 222, 58, INK)
    rrect(56, 34, 698, 214, 52, WHITE)
    for _ in range(300):                            # paper texture
        x, y = rng.uniform(80, 674), rng.uniform(48, 200)
        line(x, y, x + rng.uniform(8, 20), y, 2.2, (242, 238, 228))
    text(377, 52, "THE HAMSTER", 9, INK, spacing=11)
    text(377, 140, "DID IT!", 9, RED, spacing=11)
    # small baffled "?" bubble over the hamster
    poly([(838, 300), (872, 300), (884, 352)], INK)
    poly([(844, 298), (868, 298), (882, 342)], WHITE)
    circle(856, 272, 34, INK)
    circle(856, 272, 29, WHITE)
    text(856, 252, "?", 6, INK)


# ---------------------------------------------------------------- output

def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += buf[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    room()
    sofa()
    floor_wreckage()
    hamster_cage()
    dog()
    floating_fluff()
    marker(300, 936, "1")       # pawprint trail
    marker(146, 806, "2")       # leaked cushion shell
    marker(716, 812, "3")       # escaped spring
    grain()
    speech()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
    elif os.path.isdir("/output"):
        path = "/output/entry.png"
    else:
        path = "entry.png"
    write_png(path)
    print(path)


if __name__ == "__main__":
    main()
