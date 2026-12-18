#!/usr/bin/env python3
"""Sofa Fluff Denial v5 -- "TALK TO MY LAWYER!"

One square 1024x1024 image, pure stdlib, no assets, no network.
A golden retriever sits in the wreckage of an exploded sofa cushion,
fluff worn as a crown, tie askew, one paw raised in a "no comment" stop
gesture and the other pointing at his legal counsel: a tiny chihuahua
lawyer in a navy suit, red tie and round glasses, briefcase in paw,
standing on a stack of law books. Press microphones thrust in from the
foreground. He will not be taking questions.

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
rng = random.Random(48347)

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
WALL_T, WALL_B = (240, 224, 192), (218, 190, 150)
FLOOR = (146, 102, 66)
TEAL, TEAL_D, TEAL_L = (31, 111, 107), (20, 79, 76), (52, 140, 133)
GOLD, GOLD_D, GOLD_L = (217, 154, 61), (176, 116, 40), (240, 190, 104)
CREAM = (250, 238, 214)
FLUFF, FLUFF_S, FLUFF_D = (252, 250, 244), (224, 222, 214), (188, 190, 196)
RED = (178, 52, 44)
NAVY, NAVY_D, NAVY_L = (38, 52, 96), (26, 36, 70), (58, 76, 128)
YELLOW = (250, 205, 40)
WHITE = (255, 253, 248)
TAN, TAN_D, TAN_L = (226, 176, 120), (188, 138, 84), (244, 206, 158)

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
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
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


def starburst(cx, cy, r, col=(255, 244, 180)):
    """Camera-flash star."""
    for i in range(8):
        a = i * math.tau / 8 + 0.2
        rr = r if i % 2 == 0 else r * 0.45
        line(cx, cy, cx + rr * math.cos(a), cy + rr * math.sin(a), 5, col)
    circle(cx, cy, r * 0.22, WHITE)


# ---------------------------------------------------------------- room

def room():
    for y in range(0, 786):  # wall gradient
        t = y / 786
        col = tuple(int(WALL_T[i] + (WALL_B[i] - WALL_T[i]) * t)
                    for i in range(3))
        hspan(y, 0, W - 1, col)
    for _ in range(2200):  # wall brush strokes
        x, y = rng.uniform(0, W), rng.uniform(0, 770)
        ln = rng.uniform(14, 42)
        c = rng.choice([(234, 214, 178), (226, 202, 164), (244, 228, 200)])
        line(x, y, x + ln, y + rng.uniform(-3, 3), 3, c)
    rect(0, 752, W, 786, (196, 168, 128))          # baseboard
    line(0, 752, W, 752, 4, (160, 134, 98))
    rect(0, 786, W, H, FLOOR)                       # floor
    for y in range(800, H, 34):                     # planks
        line(0, y, W, y, 3, (112, 76, 46))
    for x in range(-200, W + 200, 170):             # plank joints, skewed
        line(x, 786, x - 90, H, 3, (118, 80, 48))
    for _ in range(800):                            # wood grain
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

    # framed scales of justice, top right (bubble owns the top left)
    rect(738, 42, 982, 238, (96, 64, 40))
    rect(752, 56, 968, 224, (246, 240, 224))
    for _ in range(120):
        x, y = rng.uniform(758, 962), rng.uniform(62, 218)
        line(x, y, x + rng.uniform(8, 20), y, 2.4,
             rng.choice([(238, 230, 208), (250, 246, 234)]))
    cx = 860
    line(cx, 84, cx, 196, 7, (150, 116, 52))        # pillar
    circle(cx, 80, 10, (196, 152, 62))
    line(cx - 78, 98, cx + 78, 98, 6, (150, 116, 52))   # beam
    for sgn in (-1, 1):                             # pans
        px = cx + sgn * 78
        line(px, 98, px - 30, 142, 3.4, (120, 92, 44))
        line(px, 98, px + 30, 142, 3.4, (120, 92, 44))
        arc(px, 138, 34, 20, 0.1, math.pi - 0.1, 7, (196, 152, 62))
    poly([(cx - 34, 208), (cx + 34, 208), (cx + 20, 192), (cx - 20, 192)],
         (150, 116, 52))

    # shelf with law books, above the lawyer
    rect(748, 302, 984, 316, (110, 76, 48))
    book_cols = [NAVY, RED, (72, 110, 80), (120, 84, 40),
                 (88, 60, 110), (52, 96, 140)]
    x = 762
    for c in book_cols:
        h = rng.uniform(54, 74)
        rect(x, 302 - h, x + 27, 302, c)
        line(x + 4, 302 - h + 12, x + 23, 302 - h + 12, 3, YELLOW)
        line(x + 4, 302 - 12, x + 23, 302 - 12, 3, YELLOW)
        x += 32
    poly([(942, 302), (950, 270), (976, 270), (984, 302)], (188, 96, 62))
    for a in (-0.8, -0.4, 0, 0.4, 0.8):
        ex, ey = 963 + 30 * math.sin(a), 270 - 36 * math.cos(a)
        line(963, 274, ex, ey, 4, (64, 128, 72))
        ellipse(ex, ey, 12, 7, (84, 152, 88))

    # floor plant, far left, peeking over the sofa arm
    for a in (-1.1, -0.7, -0.35, 0, 0.35, 0.7):
        ex, ey = 52 + 58 * math.sin(a), 470 - 120 * math.cos(a)
        line(52, 500, ex, ey, 5, (58, 116, 66))
        for t in (0.55, 0.8, 1.0):
            lx, ly = 52 + (ex - 52) * t, 500 + (ey - 500) * t
            ellipse(lx, ly, 20, 11, rng.choice([(74, 140, 80), (92, 160, 92)]))


# ---------------------------------------------------------------- sofa

def sofa():
    shadow(395, 812, 385, 42, 0.66)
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
    fur(403, 520, 320, 180, 1300,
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
    fur(110, 650, 52, 130, 380, [TEAL_L, (26, 98, 94)], length=12, spread=0.1)
    fur(700, 650, 52, 130, 380, [TEAL_L, (26, 98, 94)], length=12, spread=0.1)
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
    # scattered legal papers with text lines
    for (px, py, ang) in ((430, 856, -0.2), (560, 848, 0.25), (300, 850, 0.1)):
        ca, sa = math.cos(ang), math.sin(ang)
        pts = []
        for dx, dy in ((-42, -28), (42, -28), (42, 28), (-42, 28)):
            pts.append((px + dx * ca - dy * sa, py + dx * sa + dy * ca))
        poly(pts, WHITE)
        for t in (-16, -6, 4, 14):
            x1, y1 = px - 32 * ca - t * sa, py - 32 * sa + t * ca
            x2, y2 = px + 32 * ca - t * sa, py + 32 * sa + t * ca
            line(x1, y1, x2, y2, 3, (150, 152, 160))
        circle(px + 26 * ca, py + 26 * sa + 14, 9, RED)   # wax seal


# ---------------------------------------------------------------- lawyer

def lawyer():
    """Tiny chihuahua counsel on a stack of law books, right side."""
    shadow(872, 818, 128, 26, 0.68)
    # stacked law books (his podium)
    books = [(772, 756, 992, 812, NAVY), (788, 702, 980, 758, RED),
             (800, 652, 966, 704, (72, 110, 80))]
    for x1, y1, x2, y2, c in books:
        rrect(x1, y1, x2, y2, 8, c)
        rect(x1 + 14, y1 + 8, x2 - 14, y1 + 15, YELLOW)
        rect(x1 + 14, y2 - 15, x2 - 14, y2 - 8, YELLOW)
        rect(x2 - 34, y1 + 6, x2 - 12, y2 - 6, CREAM)      # page block
        for yy in range(y1 + 12, y2 - 8, 7):
            line(x2 - 32, yy, x2 - 14, yy, 2.2, (190, 176, 150))
        fur((x1 + x2) / 2 - 20, (y1 + y2) / 2, (x2 - x1) / 2 - 40,
            (y2 - y1) / 2 - 6, 120, [c, NAVY_L if c == NAVY else c],
            length=10, spread=0.05)
    fluff_cluster(806, 648, 0.55, 9)                # fluff on the podium

    hx, hy = 880, 452                               # head centre
    # tail curling out behind the suit
    arc(946, 606, 34, 52, -0.6, 1.8, 17, TAN_D)
    arc(946, 606, 34, 52, -0.6, 1.8, 10, TAN)
    # suit body: navy jacket, white shirt V, red tie, gold buttons
    poly([(816, 652), (828, 522), (880, 500), (932, 522), (944, 652)],
         NAVY)
    fur(880, 586, 56, 62, 420, [NAVY_L, NAVY_D, NAVY], length=12,
        spread=0.08)
    poly([(852, 512), (908, 512), (880, 592)], WHITE)      # shirt
    poly([(870, 516), (890, 516), (886, 584), (880, 600), (874, 584)], RED)
    poly([(868, 508), (892, 508), (888, 528), (872, 528)], (150, 40, 34))
    poly([(852, 512), (880, 592), (846, 560)], NAVY_D)      # lapels
    poly([(908, 512), (880, 592), (914, 560)], NAVY_D)
    circle(852, 612, 6, YELLOW)
    circle(908, 612, 6, YELLOW)
    rect(820, 640, 940, 654, NAVY_D)                        # jacket hem
    # shoes poking out under the suit
    ellipse(848, 660, 26, 12, INK)
    ellipse(912, 660, 26, 12, INK)
    ellipse(840, 655, 10, 5, (110, 96, 88))
    ellipse(904, 655, 10, 5, (110, 96, 88))
    # left arm down holding the briefcase
    line(828, 540, 782, 606, 30, NAVY)
    line(828, 540, 782, 606, 30, NAVY)
    fur(805, 574, 26, 36, 140, [NAVY_L, NAVY_D], length=10)
    circle(778, 612, 15, TAN)                               # paw on handle
    arc(772, 624, 26, 16, math.pi, math.tau, 7, (90, 58, 34))
    rrect(716, 624, 830, 712, 10, (122, 80, 44))            # briefcase
    rrect(724, 632, 822, 704, 8, (142, 96, 54))
    fur(773, 668, 44, 30, 200, [(160, 112, 66), (110, 70, 38)], length=10)
    line(716, 660, 830, 660, 5, (90, 58, 34))
    rect(760, 650, 786, 672, YELLOW)                        # clasp
    rect(767, 656, 779, 666, (150, 112, 28))
    text(773, 678, "NO!", 4, WHITE)
    # right arm raised for silence
    line(930, 540, 972, 462, 30, NAVY)
    line(930, 540, 972, 462, 30, NAVY)
    fur(952, 500, 24, 42, 140, [NAVY_L, NAVY_D], length=10)
    ellipse(976, 444, 19, 24, TAN)                          # raised paw
    for dx, dy in ((-12, 428), (0, 422), (12, 428)):
        ellipse(976 + dx, dy, 7, 10, TAN_L)
    ellipse(976, 452, 11, 9, (206, 150, 130))
    # huge chihuahua ears, upright and alert, with rounded tips so he
    # reads as a little dog and not a cat in a suit
    for sgn in (-1, 1):
        poly([(hx + sgn * 34, hy - 38), (hx + sgn * 92, hy - 116),
              (hx + sgn * 84, hy - 18), (hx + sgn * 44, hy + 6)], TAN_D)
        circle(hx + sgn * 86, hy - 98, 15, TAN_D)           # rounded tip
        poly([(hx + sgn * 44, hy - 40), (hx + sgn * 82, hy - 98),
              (hx + sgn * 76, hy - 26), (hx + sgn * 50, hy - 2)],
             (246, 190, 178))
        circle(hx + sgn * 79, hy - 88, 9, (246, 190, 178))
        fur(hx + sgn * 62, hy - 58, 22, 42, 160, [TAN_L, TAN_D], length=10)
    # head: round, stern, unimpressed
    circle(hx, hy, 64, TAN)
    fur(hx, hy, 58, 58, 650, [TAN_L, TAN, TAN_D], length=10)
    ellipse(hx, hy - 34, 40, 26, TAN_L)                     # forehead
    ellipse(hx, hy + 30, 36, 27, CREAM)                     # muzzle
    fur(hx, hy + 30, 30, 21, 160, [CREAM, TAN_L], length=8)
    ellipse(hx, hy + 14, 13, 10, (52, 40, 38))              # nose
    ellipse(hx - 4, hy + 10, 5, 4, (120, 104, 100))
    line(hx - 16, hy + 42, hx + 16, hy + 42, 5, INK)        # flat stern mouth
    line(hx, hy + 24, hx, hy + 42, 4, INK)
    # round glasses over narrowed eyes, glare on the press
    for sgn in (-1, 1):
        ex = hx + sgn * 27
        ellipse(ex, hy - 12, 17, 15, WHITE)
        circle(ex - 5, hy - 10, 8, (74, 48, 30))            # eyes on the dog
        circle(ex - 5, hy - 10, 4, INK)
        circle(ex - 8, hy - 14, 2.6, WHITE)
        ellipse(ex, hy - 24, 18, 9, TAN)                    # heavy lid
        arc(ex, hy - 12, 24, 24, 0, math.tau, 5, INK)       # spectacle rim
        arc(ex, hy - 34, 17, 8, math.pi * 1.12, math.pi * 1.88, 6, TAN_D)
    line(hx - 3, hy - 14, hx + 3, hy - 14, 5, INK)          # bridge
    line(hx - 51, hy - 16, hx - 66, hy - 22, 4, INK)        # temples
    line(hx + 51, hy - 16, hx + 66, hy - 22, 4, INK)
    fluff_cluster(hx + 52, hy - 58, 0.34, 6)                # fluff on one ear
    # his own baffled mini bubble: "?"
    poly([(952, 300), (982, 300), (966, 348)], INK)
    poly([(957, 298), (977, 298), (966, 338)], WHITE)
    circle(967, 272, 32, INK)
    circle(967, 272, 27, WHITE)
    text(967, 253, "?", 6, RED)


# ---------------------------------------------------------------- dog

def dog():
    shadow(392, 856, 240, 36, 0.68)
    # tail curling out left, feathered
    for w, c in ((46, GOLD_D), (34, GOLD), (20, GOLD_L)):
        arc(228, 742, 74, 92, math.pi * 0.55, math.pi * 1.45, w, c)
    fur(186, 742, 40, 84, 300, [GOLD_L, GOLD, GOLD_D], length=18)
    # body + chest
    ellipse(392, 672, 188, 198, GOLD)
    fur(392, 672, 180, 190, 2200, [GOLD_L, GOLD, GOLD_D, (228, 172, 84)],
        length=19)
    ellipse(392, 712, 118, 146, (246, 222, 182))
    fur(392, 712, 108, 136, 1000, [CREAM, (240, 210, 164), GOLD_L],
        length=17)
    # hind paws planted in the fluff
    for px in (242, 542):
        ellipse(px, 838, 66, 36, GOLD)
        fur(px, 838, 58, 30, 240, [GOLD_L, GOLD_D], length=12)
        for dx in (-34, -12, 12, 34):
            line(px + dx, 818, px + dx, 846, 4, GOLD_D)
        ellipse(px, 852, 30, 14, (196, 138, 118))
    # askew red tie over the chest: dressed for court, badly
    poly([(368, 556), (404, 550), (428, 664), (398, 712), (366, 656)], RED)
    fur(396, 628, 22, 62, 160, [(206, 84, 72), (150, 40, 34)], length=10,
        spread=0.05)
    for yy in (592, 624, 656):
        line(376, yy, 414, yy - 14, 7, (250, 205, 40))
    poly([(362, 534), (408, 528), (404, 560), (368, 566)], (150, 40, 34))
    # ears: long, dark, droopy retriever ears outside the silhouette
    for sgn in (-1, 1):
        for i in range(11):
            t = i / 10
            ex = 392 + sgn * (146 + 34 * math.sin(t * math.pi * 0.85))
            ey = 362 + t * 252
            circle(ex, ey, 54 - 18 * t, (146, 94, 34))
        for i in range(11):
            t = i / 10
            ex = 392 + sgn * (140 + 30 * math.sin(t * math.pi * 0.85))
            ey = 372 + t * 236
            circle(ex, ey, 42 - 14 * t, (172, 118, 48))
        fur(392 + sgn * 156, 486, 44, 126, 800,
            [(196, 140, 62), (146, 94, 34), GOLD], length=22)
        arc(392 + sgn * 158, 486, 52, 132,
            math.pi * (0.62 if sgn < 0 else -0.38),
            math.pi * (1.38 if sgn < 0 else 0.38), 5, (122, 78, 28))
    # head
    ellipse(392, 424, 148, 142, GOLD)
    fur(392, 424, 140, 134, 1750, [GOLD_L, GOLD, (228, 172, 84)],
        length=15)
    ellipse(392, 372, 98, 66, (228, 172, 84))        # forehead light
    fur(392, 372, 90, 58, 460, [GOLD_L, GOLD], length=13)
    # muzzle + nose + smug mouth
    ellipse(392, 498, 96, 66, (246, 222, 182))
    fur(392, 498, 88, 58, 400, [CREAM, (240, 210, 164)], length=11)
    ellipse(392, 466, 40, 28, (52, 40, 38))
    ellipse(376, 455, 14, 9, (120, 104, 100))
    line(392, 492, 392, 514, 5, INK)
    arc(366, 506, 27, 18, math.pi * 0.15, math.pi * 0.95, 5, INK)
    arc(422, 504, 31, 20, math.pi * 0.05, math.pi * 0.85, 5, INK)  # smirk
    for sgn in (-1, 1):                             # whisker dots
        for dx, dy in ((44, 486), (58, 498), (46, 510)):
            circle(392 + sgn * dx, dy, 3, (150, 116, 84))
    # half-lidded eyes, sliding sideways toward his lawyer
    for ex in (322, 462):
        ellipse(ex, 410, 30, 24, WHITE)
        circle(ex + 11, 412, 14, (74, 48, 30))
        circle(ex + 11, 412, 7, INK)
        circle(ex + 16, 406, 4, WHITE)
        ellipse(ex, 392, 32, 17, GOLD)              # heavy lid
        fur(ex, 392, 28, 13, 90, [GOLD_L, GOLD_D], length=9)
        arc(ex, 404, 31, 21, math.pi * 1.08, math.pi * 1.92, 6, INK)
        arc(ex, 366, 30, 14, math.pi * 1.15, math.pi * 1.85, 7, GOLD_D)
    # stop paw (viewer left), pads to the press: no questions
    line(282, 618, 196, 466, 62, GOLD)
    line(282, 618, 196, 466, 62, GOLD)
    fur(238, 542, 44, 88, 600, [GOLD_L, GOLD, GOLD_D], length=17)
    ellipse(184, 428, 52, 60, GOLD)
    fur(184, 428, 46, 54, 360, [GOLD_L, GOLD_D], length=13)
    ellipse(184, 448, 28, 23, (196, 138, 118))       # main pad
    for dx, dy in ((-34, 406), (-12, 392), (12, 392), (34, 406)):
        ellipse(184 + dx, dy, 12, 15, (206, 150, 130))
    # pointing paw (viewer right), aimed straight at counsel
    line(502, 622, 656, 548, 58, GOLD)
    fur(580, 586, 84, 40, 600, [GOLD_L, GOLD, GOLD_D], length=16)
    ellipse(680, 540, 42, 38, GOLD)
    fur(680, 540, 36, 32, 300, [GOLD_L, GOLD_D], length=12)
    line(708, 528, 766, 514, 22, GOLD)              # accusing toe
    line(708, 528, 766, 514, 22, GOLD)
    fur(737, 521, 28, 12, 130, [GOLD_L, GOLD_D], length=10)
    poly([(766, 506), (786, 512), (766, 522)], CREAM)   # claw
    for dx, dy in ((668, 570), (692, 574), (712, 560)):  # curled toes
        circle(dx, dy, 15, GOLD)
        arc(dx, dy, 15, 15, 0.2, 2.6, 3.4, GOLD_D)
    # fluff crown + tuft stuck to the nose + fluff on the stop paw
    for cx, cy, s in ((306, 316, 0.95), (392, 292, 1.15), (478, 316, 0.95),
                      (348, 300, 0.8), (438, 300, 0.8)):
        fluff_cluster(cx, cy, s, 16)
    fluff_cluster(426, 448, 0.42, 8)
    fluff_cluster(146, 482, 0.5, 9)
    fluff_cluster(632, 600, 0.55, 10)


def floating_fluff():
    for cx, cy, s in ((120, 300, 0.5), (700, 330, 0.45), (238, 250, 0.4),
                      (668, 668, 0.5), (128, 656, 0.55), (762, 262, 0.38)):
        fluff_cluster(cx, cy, s, 9)
        arc(cx, cy + 34 * s, 30 * s, 10 * s, 0.2, 2.9, 3, (190, 168, 138))


def microphones():
    """Press microphones thrust in from the foreground corners."""
    # left mic, red TV flag
    line(18, 1030, 196, 862, 30, (52, 48, 50))
    line(18, 1030, 196, 862, 12, (92, 86, 90))
    poly([(150, 896), (238, 838), (282, 904), (194, 962)], RED)
    poly([(162, 890), (232, 844), (268, 898), (198, 944)], (206, 84, 72))
    text(216, 874, "TV", 5, WHITE)
    circle(258, 822, 46, (52, 48, 50))              # foam windscreen
    fur(258, 822, 40, 40, 320, [(92, 86, 90), (34, 32, 34)], length=9)
    arc(258, 822, 46, 46, 0, math.tau, 4, (120, 114, 118))
    # right mic, navy flag
    line(1010, 1030, 852, 880, 30, (52, 48, 50))
    line(1010, 1030, 852, 880, 12, (92, 86, 90))
    poly([(796, 902), (878, 962), (836, 1024), (752, 966)], NAVY)
    poly([(800, 912), (866, 958), (832, 1010), (766, 962)], NAVY_L)
    text(812, 944, "TV", 5, WHITE)
    circle(786, 864, 42, (52, 48, 50))
    fur(786, 864, 36, 36, 300, [(92, 86, 90), (34, 32, 34)], length=9)
    arc(786, 864, 42, 42, 0, math.tau, 4, (120, 114, 118))
    # camera flashes popping around the defendant
    starburst(128, 262, 40)
    starburst(716, 206, 34)
    starburst(660, 764, 28)


def grain():
    raw = rng.randbytes(W * H)
    for i, b in enumerate(raw):
        d = (b % 9) - 4
        j = i * 3
        buf[j] = max(0, min(255, buf[j] + d))
        buf[j + 1] = max(0, min(255, buf[j + 1] + d))
        buf[j + 2] = max(0, min(255, buf[j + 2] + d))


def speech():
    # tail first, then bubble, so the outline reads clean
    poly([(342, 196), (476, 196), (418, 316)], INK)
    poly([(356, 192), (462, 192), (418, 298)], WHITE)
    rrect(48, 26, 706, 222, 58, INK)
    rrect(56, 34, 698, 214, 52, WHITE)
    for _ in range(260):                            # paper texture
        x, y = rng.uniform(80, 674), rng.uniform(48, 200)
        line(x, y, x + rng.uniform(8, 20), y, 2.2, (242, 238, 228))
    text(377, 52, "TALK TO MY", 9, INK, spacing=11)
    text(377, 140, "LAWYER!", 9, RED, spacing=11)


def press_backdrop():
    """Navy step-and-repeat press panel behind counsel.

    The little lawyer is tan on a beige wall, so at thumbnail size he
    melts into the room. A dark press-conference backdrop with a
    tone-on-tone pawprint repeat gives him a silhouette, frames the
    right third of the scene, and sells the media scrum without
    adding any new characters or clutter.
    """
    rrect(784, 334, 1016, 672, 18, (172, 144, 108))   # soft drop shadow
    rrect(776, 326, 1008, 664, 18, NAVY_D)            # panel body
    rrect(786, 336, 998, 654, 14, (48, 64, 112))      # inner field, a
    # shade lighter than counsel's suit so the jacket keeps its outline
    for row, yy in enumerate(range(384, 640, 64)):    # pawprint repeat
        offset = 34 if row % 2 else 0
        for xx in range(822 + offset, 986, 68):
            pawprint(xx, yy, 0.62, (64, 82, 130))
            circle(xx + 34, yy - 30, 3, (96, 114, 164))
    line(786, 336, 998, 336, 3, (196, 152, 62))        # gold pinstripe
    line(786, 654, 998, 654, 3, (196, 152, 62))
    line(786, 336, 786, 654, 3, (196, 152, 62))
    line(998, 336, 998, 654, 3, (196, 152, 62))
    for gx, gy in ((786, 336), (998, 336), (786, 654), (998, 654)):
        circle(gx, gy, 6, (196, 152, 62))             # corner studs
        circle(gx - 2, gy - 2, 2, (240, 214, 140))


def press_nameplate():
    """Brass NO COMMENT plate on the book podium + flash lens rings.

    The plate turns the stack of law books into counsel's official
    podium and lands the joke in words a thumbnail can still read.
    Broken halo arcs around each camera flash (drawn here, under the
    starbursts the microphones add later) make the flashes feel like
    real press photography instead of decoration.
    """
    rrect(786, 762, 978, 806, 8, (90, 64, 28))        # plate shadow edge
    rrect(788, 764, 976, 804, 8, (206, 160, 70))      # brass face
    line(798, 769, 966, 769, 3, (244, 214, 138))      # top highlight
    line(798, 799, 966, 799, 3, (158, 114, 42))        # bottom shade
    line(793, 772, 793, 796, 3, (226, 184, 96))       # side sheen
    line(971, 772, 971, 796, 3, (172, 128, 50))
    for sx, sy in ((796, 771), (968, 771), (796, 797), (968, 797)):
        circle(sx, sy, 3.4, (120, 88, 36))            # corner screws
        line(sx - 2, sy, sx + 2, sy, 1.8, (70, 50, 22))
    text(882, 774, "NO COMMENT", 3, INK)
    for cx, cy, r in ((128, 262, 56), (716, 206, 48), (660, 764, 40)):
        arc(cx, cy, r, r, -0.4, 1.5, 3, (255, 240, 176))      # halo arcs
        arc(cx, cy, r, r, 2.7, 4.4, 3, (255, 240, 176))
        arc(cx, cy, r + 13, r + 13, 0.6, 2.2, 2, (242, 224, 178))
        arc(cx, cy, r + 13, r + 13, 3.8, 5.3, 2, (242, 224, 178))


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
    press_backdrop()    # behind counsel, over the wall
    lawyer()
    dog()
    press_nameplate()   # on the podium, under the flash starbursts
    floating_fluff()
    marker(300, 936, "1")       # pawprint trail
    marker(146, 806, "2")       # leaked cushion shell
    marker(700, 812, "3")       # escaped spring
    microphones()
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
