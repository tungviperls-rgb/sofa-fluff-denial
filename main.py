#!/usr/bin/env python3
"""Sofa Fluff Denial v6 - "THE VACUUM DID IT!"

A proud golden retriever sits amid an exploded sofa, one paw pointing at a
robot vacuum that is bursting with pillow fluff. Pure stdlib: the 1024x1024
PNG is drawn pixel by pixel and encoded by hand (zlib + struct), fully
deterministic (fixed seed), so repeated runs produce identical bytes.
"""
import math
import random
import struct
import zlib

W = H = 1024
rng = random.Random(20261219)
buf = bytearray(W * H * 3)

# ---------------------------------------------------------------- palette
NAVY = (38, 44, 74)
CREAM = (255, 246, 226)
WALL_TOP = (250, 222, 178)
WALL_BOT = (244, 196, 150)
FLOOR = (176, 118, 74)
FLOOR_D = (148, 94, 56)
RUG = (196, 84, 76)
RUG_D = (164, 62, 58)
SOFA = (38, 128, 132)
SOFA_D = (26, 96, 104)
SOFA_L = (64, 158, 160)
GOLD = (232, 168, 76)
GOLD_D = (196, 128, 48)
GOLD_DD = (160, 98, 34)
GOLD_L = (248, 202, 120)
CHEST = (252, 230, 184)
FLUFF = (255, 252, 244)
FLUFF_S = (216, 222, 232)
FLUFF_D = (178, 190, 208)
CHARCOAL = (52, 56, 68)
CHARCOAL_L = (86, 92, 110)
RED = (214, 64, 56)
PINK = (244, 160, 140)


def clamp(v):
    return 0 if v < 0 else 255 if v > 255 else v


def px(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if alpha >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = color
        else:
            buf[i] = clamp(int(buf[i] * (1 - alpha) + color[0] * alpha))
            buf[i + 1] = clamp(int(buf[i + 1] * (1 - alpha) + color[1] * alpha))
            buf[i + 2] = clamp(int(buf[i + 2] * (1 - alpha) + color[2] * alpha))


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            px(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = int(rx * math.sqrt(1 - t * t))
        for x in range(max(0, cx - dx), min(W, cx + dx + 1)):
            px(x, y, color, alpha)


def ellipse_ring(cx, cy, rx, ry, color, thick=4, alpha=1.0):
    steps = max(24, int(2 * math.pi * max(rx, ry) / 3))
    for s in range(steps + 1):
        a = 2 * math.pi * s / steps
        x = int(cx + rx * math.cos(a))
        y = int(cy + ry * math.sin(a))
        ellipse(x, y, thick, thick, color, alpha)


def rrect(x0, y0, x1, y1, r, color, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        if y < y0 + r:
            dy = y0 + r - y
            inset = r - int(math.sqrt(max(0, r * r - dy * dy)))
        elif y > y1 - r:
            dy = y - (y1 - r)
            inset = r - int(math.sqrt(max(0, r * r - dy * dy)))
        else:
            inset = 0
        for x in range(max(0, x0 + inset), min(W, x1 - inset)):
            px(x, y, color, alpha)


def polygon(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(max(0, int(nodes[i])), min(W, int(nodes[i + 1]) + 1)):
                px(x, y, color, alpha)


def line(x0, y0, x1, y1, color, thick=3, alpha=1.0):
    dist = max(1, int(math.hypot(x1 - x0, y1 - y0)))
    for s in range(dist + 1):
        t = s / dist
        ellipse(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t),
                thick, thick, color, alpha)


def polyline(points, color, thick=3, alpha=1.0):
    for i in range(len(points) - 1):
        line(points[i][0], points[i][1], points[i + 1][0],
             points[i + 1][1], color, thick, alpha)


def arc(cx, cy, rx, ry, a0, a1, color, thick=3, alpha=1.0):
    steps = max(12, int(abs(a1 - a0) * max(rx, ry) / 3))
    prev = None
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        p = (int(cx + rx * math.cos(a)), int(cy + ry * math.sin(a)))
        if prev:
            line(prev[0], prev[1], p[0], p[1], color, thick, alpha)
        prev = p


# ---------------------------------------------------------------- texture
def strokes_in_ellipse(cx, cy, rx, ry, count, colors, length=(10, 26),
                       angle=1.35, alpha=0.55, thick=2):
    """Short painterly fur / fabric strokes clipped to an ellipse."""
    for _ in range(count):
        a = rng.uniform(0, 2 * math.pi)
        r = math.sqrt(rng.uniform(0, 0.92))
        x = cx + rx * r * math.cos(a)
        y = cy + ry * r * math.sin(a)
        ln = rng.uniform(*length)
        ang = angle + rng.uniform(-0.45, 0.45)
        line(int(x), int(y), int(x + ln * math.cos(ang)),
             int(y + ln * math.sin(ang)), rng.choice(colors), thick, alpha)


def fluff_cluster(cx, cy, spread, count, rmin=14, rmax=42):
    """A pile of pillow stuffing: shaded overlapping puffs with curls."""
    puffs = []
    for _ in range(count):
        a = rng.uniform(0, 2 * math.pi)
        d = spread * math.sqrt(rng.uniform(0, 1))
        puffs.append((int(cx + d * math.cos(a)),
                      int(cy + d * 0.55 * math.sin(a)),
                      rng.randint(rmin, rmax)))
    puffs.sort(key=lambda p: p[1])
    for x, y, r in puffs:
        ellipse(x + 4, y + 6, r, int(r * 0.82), FLUFF_S)
        ellipse(x, y, r, int(r * 0.82), FLUFF)
        ellipse(x - r // 3, y - r // 3, max(4, r // 2),
                max(3, r // 3), (255, 255, 255))
        for _ in range(3):
            arc(x + rng.randint(-r // 2, r // 2),
                y + rng.randint(-r // 3, r // 3),
                rng.randint(6, max(7, r // 2)), rng.randint(4, max(5, r // 3)),
                rng.uniform(0, 3), rng.uniform(3.4, 6.2), FLUFF_D, 2, 0.7)


# ---------------------------------------------------------------- text
FONT = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'D': ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'G': ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    'J': ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    'Q': ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    'V': ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    'W': ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    'X': ["10001", "01010", "00100", "00100", "00100", "01010", "10001"],
    'Y': ["10001", "01010", "00100", "00100", "00100", "00100", "00100"],
    'Z': ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    '!': ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    ' ': ["00000"] * 7,
}


def text_width(s, scale, spacing):
    return len(s) * (5 * scale + spacing) - spacing


def draw_text(s, cx, y, scale, color, spacing=None):
    if spacing is None:
        spacing = scale
    x = cx - text_width(s, scale, spacing) // 2
    for ch in s:
        glyph = FONT[ch]
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == '1':
                    # slightly oversized blocks = bold, rounded feel
                    rrect(x + col * scale, y + row * scale,
                          x + (col + 1) * scale + 2,
                          y + (row + 1) * scale + 2, 3, color)
        x += 5 * scale + spacing


# ---------------------------------------------------------------- room
def draw_room():
    for y in range(0, 748):
        t = y / 748
        c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                  for i in range(3))
        rect(0, y, W, y + 1, c)
    # wallpaper diamonds
    for gy in range(46, 740, 92):
        for gx in range(46, W, 92):
            ox = 46 if (gy // 92) % 2 else 0
            polygon([(gx + ox, gy - 13), (gx + ox + 13, gy),
                     (gx + ox, gy + 13), (gx + ox - 13, gy)],
                    (255, 236, 196), 0.5)
            ellipse(gx + ox, gy, 3, 3, (232, 178, 120), 0.6)
    # crooked picture frame, knocked sideways by the blast
    polygon([(806, 66), (972, 96), (950, 252), (784, 222)], (120, 78, 44))
    polygon([(822, 84), (954, 110), (936, 234), (802, 208)], (250, 240, 214))
    # paw print inside the frame
    ellipse(878, 178, 30, 24, (196, 140, 96))
    for dx, dy in [(-38, -22), (-13, -36), (14, -36), (38, -20)]:
        ellipse(878 + dx, 178 + dy, 11, 14, (196, 140, 96))
    line(806, 66, 878, 30, NAVY, 2, 0.5)
    line(972, 96, 878, 30, NAVY, 2, 0.5)
    # floor planks
    rect(0, 748, W, H, FLOOR)
    for y in range(748, H, 46):
        rect(0, y, W, y + 4, FLOOR_D)
    for i in range(90):
        x = rng.randint(0, W - 120)
        y = rng.randint(756, H - 8)
        line(x, y, x + rng.randint(50, 130), y, FLOOR_D, 2, 0.45)
    rect(0, 736, W, 752, (214, 164, 112))
    # rug with border pattern
    ellipse(512, 912, 470, 108, RUG_D)
    ellipse(512, 908, 452, 100, RUG)
    ellipse_ring(512, 908, 408, 84, (240, 196, 150), 3, 0.8)
    for s in range(40):
        a = 2 * math.pi * s / 40
        ellipse(int(512 + 428 * math.cos(a)), int(908 + 92 * math.sin(a)),
                7, 5, (240, 196, 150), 0.85)
    strokes_in_ellipse(512, 908, 440, 96, 700,
                       [RUG_D, (214, 104, 92), (180, 70, 64)],
                       (8, 20), 0.15, 0.5, 2)


# ---------------------------------------------------------------- sofa
def draw_sofa():
    # shadow
    ellipse(512, 758, 480, 42, (120, 74, 44), 0.45)
    # backrest
    rrect(52, 348, 972, 668, 70, SOFA_D)
    rrect(66, 360, 958, 656, 62, SOFA)
    # back cushions
    for x0 in (96, 392, 688):
        rrect(x0, 386, x0 + 272, 640, 44, SOFA_L)
        rrect(x0 + 10, 396, x0 + 262, 630, 38, SOFA)
        for bx in (x0 + 68, x0 + 136, x0 + 204):
            for by in (462, 552):
                ellipse(bx, by, 7, 7, SOFA_D)
    # arms
    for cx in (96, 928):
        ellipse(cx, 560, 72, 150, SOFA_D)
        ellipse(cx, 548, 60, 138, SOFA)
        ellipse(cx, 452, 58, 44, SOFA_L)
    # seat cushions, one flipped up by the explosion
    rrect(150, 628, 470, 724, 34, SOFA_L)
    rrect(160, 636, 460, 716, 30, (52, 144, 148))
    polygon([(540, 716), (880, 716), (812, 560), (612, 560)], SOFA_L)
    polygon([(556, 706), (862, 706), (800, 576), (622, 576)],
            (52, 144, 148))
    # torn holes with stuffing bursting out
    for cx, cy, rx, ry in [(228, 512, 86, 64), (800, 492, 96, 72),
                           (712, 648, 66, 40), (310, 672, 58, 34)]:
        ellipse(cx, cy, rx, ry, (18, 62, 68))
        ellipse(cx, cy, rx - 12, ry - 10, (12, 44, 50))
        fluff_cluster(cx, cy, rx - 8, 16, 16, 40)
    # exposed springs on the left cushion
    for sx in (176, 232, 288):
        for k in range(4):
            ellipse_ring(sx, 596 - k * 16, 20 - k * 2, 9, (150, 158, 170), 3)
    # fabric weave
    strokes_in_ellipse(512, 520, 440, 150, 1600,
                       [SOFA_D, SOFA_L, (44, 140, 144)], (7, 16), 0.1, 0.4, 2)
    # loose threads hanging from tears
    for x, y in [(170, 560), (860, 548), (660, 676), (352, 692)]:
        pts = [(x + int(14 * math.sin(t / 9)), y + t) for t in range(0, 64, 8)]
        polyline(pts, CREAM, 2, 0.9)


# ---------------------------------------------------------------- vacuum
def draw_vacuum():
    cx, cy = 812, 856
    ellipse(cx, cy + 66, 168, 34, (110, 66, 40), 0.5)
    # fluff erupting from under and behind it
    fluff_cluster(cx - 118, cy + 34, 66, 12, 16, 38)
    fluff_cluster(cx + 124, cy + 30, 60, 12, 16, 38)
    # body
    ellipse(cx, cy + 18, 158, 82, (34, 38, 50))
    ellipse(cx, cy, 158, 84, CHARCOAL)
    ellipse(cx, cy - 16, 140, 66, CHARCOAL_L)
    ellipse(cx, cy - 26, 112, 48, (104, 112, 132))
    ellipse_ring(cx, cy - 8, 146, 72, (30, 34, 46), 4)
    # lidar turret + red alarm light
    ellipse(cx - 58, cy - 62, 34, 22, CHARCOAL)
    ellipse(cx - 58, cy - 70, 26, 15, (120, 128, 148))
    ellipse(cx - 58, cy - 74, 10, 7, RED)
    ellipse(cx - 58, cy - 74, 22, 15, RED, 0.25)
    # panicked LED eyes on the front band
    for ex in (cx - 52, cx + 44):
        ellipse(ex, cy + 26, 30, 24, (16, 20, 30))
        ellipse(ex, cy + 26, 24, 19, (190, 240, 255))
        ellipse(ex + 8, cy + 20, 8, 10, NAVY)      # pupils darting away
        ellipse(ex + 11, cy + 16, 3, 4, (255, 255, 255))
    # raised "eyebrow" light strips
    line(cx - 84, cy - 6, cx - 26, cy - 18, (140, 230, 255), 5)
    line(cx + 18, cy - 18, cx + 76, cy - 6, (140, 230, 255), 5)
    # grille mouth, stuffed with fluff
    rrect(cx - 34, cy + 48, cx + 30, cy + 70, 10, (16, 20, 30))
    for gx in range(cx - 26, cx + 26, 10):
        line(gx, cy + 52, gx, cy + 66, (120, 200, 220), 3)
    fluff_cluster(cx - 2, cy + 56, 30, 7, 10, 24)
    # fluff mound bursting from its top hatch
    fluff_cluster(cx + 52, cy - 62, 62, 15, 16, 40)
    fluff_cluster(cx - 108, cy - 30, 40, 8, 12, 30)
    # side brush spinning out a strand of stuffing
    for a in (0.4, 1.5, 2.6, 3.7, 4.8, 5.9):
        line(cx + 132, cy + 52, int(cx + 132 + 44 * math.cos(a)),
             int(cy + 52 + 20 * math.sin(a)), (240, 200, 90), 4)
    strokes_in_ellipse(cx, cy - 10, 140, 66, 260,
                       [(64, 70, 88), (96, 104, 126)], (8, 18), 0.2, 0.5, 2)


# ---------------------------------------------------------------- dog
def draw_dog():
    # tail sweeping behind, tip full of fluff
    polyline([(262, 800), (176, 838), (120, 812), (104, 748)], GOLD_D, 30)
    polyline([(262, 800), (176, 838), (120, 812), (104, 748)], GOLD, 20)
    fluff_cluster(108, 738, 34, 8, 12, 28)
    # haunches + body, chest out with pride
    ellipse(292, 806, 104, 118, GOLD_D)
    ellipse(540, 806, 104, 118, GOLD_D)
    ellipse(416, 706, 182, 216, GOLD)
    ellipse(416, 726, 128, 178, GOLD_L)
    ellipse(430, 742, 92, 148, CHEST)
    strokes_in_ellipse(416, 706, 176, 210, 1500,
                       [GOLD_D, GOLD_L, (240, 186, 96)], (12, 28), 1.5, 0.5, 2)
    strokes_in_ellipse(430, 742, 88, 144, 500,
                       [(240, 214, 160), (255, 242, 204)], (10, 24), 1.5, 0.5, 2)
    # hind paws planted wide, toes spread
    for cx in (268, 566):
        ellipse(cx, 928, 84, 40, GOLD)
        ellipse(cx, 920, 76, 34, GOLD_L)
        for dx in (-38, 0, 38):
            line(cx + dx, 902, cx + dx, 934, GOLD_DD, 4)
    # left front leg straight down like a statue
    polyline([(330, 700), (322, 856)], GOLD, 34)
    polyline([(330, 700), (322, 856)], GOLD_L, 22)
    ellipse(320, 884, 52, 30, GOLD_L)
    for dx in (-24, 0, 24):
        line(320 + dx, 866, 320 + dx, 892, GOLD_DD, 4)
    # right foreleg pointing accusingly at the vacuum
    polyline([(512, 648), (612, 686), (688, 712)], GOLD_D, 36)
    polyline([(512, 648), (612, 686), (688, 712)], GOLD, 26)
    ellipse(706, 716, 42, 30, GOLD_L)               # pointing paw
    line(726, 706, 762, 700, GOLD_L, 13)            # extended toe
    ellipse(766, 700, 12, 10, GOLD_L)
    for dx in (-16, 4):
        line(700 + dx, 694, 706 + dx, 720, GOLD_DD, 4)
    strokes_in_ellipse(600, 682, 92, 34, 220, [GOLD_D, GOLD_L],
                       (10, 22), 0.5, 0.5, 2)
    # ears: long floppy, darker, wavy edge of circles
    for side, ex in ((-1, 282), (1, 552)):
        for k in range(9):
            t = k / 8
            ellipse(int(ex + side * 26 * math.sin(t * 2.6)),
                    int(392 + t * 196), int(58 - 16 * t), 52, GOLD_D)
        for k in range(7):
            t = k / 6
            ellipse(int(ex + side * 20 * math.sin(t * 2.6)),
                    int(410 + t * 160), int(40 - 12 * t), 40, GOLD_DD, 0.55)
        strokes_in_ellipse(ex, 492, 48, 104, 320, [GOLD_DD, GOLD],
                           (12, 26), 1.55, 0.5, 2)
    # head held high
    ellipse(417, 438, 158, 146, GOLD)
    ellipse(417, 414, 140, 122, GOLD_L)
    strokes_in_ellipse(417, 432, 150, 138, 1100,
                       [GOLD_D, GOLD_L, (240, 186, 96)], (10, 24), 1.2, 0.45, 2)
    # cream muzzle pushed toward the vacuum (3/4 proud profile)
    ellipse(472, 512, 96, 64, CHEST)
    ellipse(486, 498, 78, 48, (255, 240, 206))
    strokes_in_ellipse(472, 512, 90, 58, 300,
                       [(240, 214, 160), (255, 248, 224)], (8, 18), 1.4, 0.5, 2)
    # nose up in the air
    ellipse(548, 478, 34, 26, (44, 36, 40))
    ellipse(536, 468, 12, 8, (120, 108, 112))
    # smug closed-mouth smirk curling up on the vacuum side
    polyline([(540, 502), (528, 528), (492, 544), (448, 542)], (90, 58, 40), 6)
    arc(452, 524, 26, 20, 0.4, 2.4, (90, 58, 40), 5)
    # half-lidded eyes, pupils slid sideways at the vacuum
    for ex, ey in [(356, 428), (470, 422)]:
        ellipse(ex, ey, 30, 26, (255, 252, 246))
        ellipse(ex + 13, ey + 2, 13, 15, (52, 36, 28))
        ellipse(ex + 17, ey - 4, 4, 5, (255, 255, 255))
        # heavy proud eyelid
        polygon([(ex - 32, ey - 26), (ex + 32, ey - 26),
                 (ex + 30, ey - 8), (ex - 30, ey - 4)], GOLD)
        arc(ex, ey - 4, 31, 24, math.pi * 1.08, math.pi * 1.92,
            GOLD_DD, 6)
    # raised innocent eyebrows
    arc(356, 392, 34, 20, math.pi * 1.15, math.pi * 1.85, GOLD_DD, 7)
    arc(472, 386, 34, 20, math.pi * 1.15, math.pi * 1.85, GOLD_DD, 7)
    # blush of pure innocence
    ellipse(322, 506, 30, 17, PINK, 0.45)
    ellipse(516, 548, 24, 13, PINK, 0.35)
    # incriminating fluff: on one ear, the pointing paw, the chest
    fluff_cluster(300, 356, 40, 9, 14, 32)
    fluff_cluster(700, 688, 30, 7, 10, 24)
    fluff_cluster(486, 640, 34, 8, 12, 28)


# ---------------------------------------------------------------- scene
def draw_scene():
    draw_room()
    draw_sofa()
    # fluff trail: sofa -> across the rug -> vacuum (the "escape route")
    for cx, cy, sp, n in [(180, 772, 90, 16), (330, 806, 80, 14),
                          (500, 842, 76, 13), (640, 868, 64, 12)]:
        fluff_cluster(cx, cy, sp, n, 15, 40)
    draw_vacuum()
    draw_dog()
    # big piles the dog is sitting in
    fluff_cluster(196, 916, 104, 18, 18, 46)
    fluff_cluster(636, 928, 88, 15, 16, 42)
    fluff_cluster(416, 962, 130, 16, 16, 42)
    # fluff still floating in the air after the blast
    for _ in range(46):
        x = rng.randint(40, 984)
        y = rng.randint(250, 720)
        r = rng.randint(7, 20)
        ellipse(x + 3, y + 4, r, int(r * 0.8), FLUFF_S, 0.9)
        ellipse(x, y, r, int(r * 0.8), FLUFF, 0.95)
        arc(x, y, r // 2 + 3, r // 3 + 2, 0.4, 4.2, FLUFF_D, 2, 0.7)
    # evidence tag planted by the vacuum
    polygon([(618, 952), (716, 940), (722, 982), (624, 994)], CREAM)
    polygon([(618, 952), (716, 940), (722, 982), (624, 994)], NAVY, 0.0)
    line(618, 952, 716, 940, NAVY, 4)
    line(716, 940, 722, 982, NAVY, 4)
    line(722, 982, 624, 994, NAVY, 4)
    line(624, 994, 618, 952, NAVY, 4)
    draw_text("EXHIBIT A", 670, 952, 3, NAVY, 3)
    # speech bubble with the big accusation
    polygon([(548, 224), (612, 224), (512, 348)], NAVY)
    polygon([(556, 218), (602, 218), (518, 332)], (255, 255, 255))
    rrect(48, 26, 772, 238, 46, NAVY)
    rrect(58, 36, 762, 228, 40, (255, 255, 255))
    draw_text("THE VACUUM", 410, 56, 11, NAVY, 8)
    draw_text("DID IT!", 410, 148, 11, RED, 8)


def revision_pass():
    """One genuine revision after the first render, fixing what the eye
    check found: the right eye was buried under a fluff puff, the pointing
    paw was hidden by stuffing, the vacuum's panicked face was too small to
    read at thumbnail size, the EXHIBIT A tag text overflowed its card, and
    the fluff curls read as soap bubbles. Redraw those beats larger and
    softer, on top of the base scene."""
    # softer stuffing puffs (no curl arcs) over the main piles and tears
    def soft_puff(x, y, r):
        ellipse(x + 4, y + 6, r, int(r * 0.8), FLUFF_S)
        ellipse(x, y, r, int(r * 0.8), FLUFF)
        ellipse(x - r // 3, y - r // 3, max(4, r // 2), max(3, r // 3),
                (255, 255, 255))

    for cx, cy, spread, count in [(800, 492, 80, 13),
                                  (196, 916, 92, 14), (636, 928, 76, 12),
                                  (416, 962, 116, 13), (180, 772, 76, 11),
                                  (864, 792, 58, 11)]:
        for _ in range(count):
            a = rng.uniform(0, 2 * math.pi)
            d = spread * math.sqrt(rng.uniform(0, 1))
            soft_puff(int(cx + d * math.cos(a)),
                      int(cy + d * 0.55 * math.sin(a)),
                      rng.randint(18, 42))
    # sofa cushion seam + arm outlines so it reads as a sofa, not a blob
    # (only the seam clear of the dog; the other would cross its face)
    line(688, 404, 688, 624, SOFA_D, 5, 0.55)
    for cx in (96, 928):
        ellipse_ring(cx, 548, 60, 136, SOFA_D, 4, 0.6)
    # left front leg outline (it read as a plain stick)
    line(300, 724, 296, 852, GOLD_DD, 4, 0.7)
    line(352, 724, 348, 852, GOLD_DD, 4, 0.7)
    # redraw both eyes: wide, innocent, pupils slid sideways at the vacuum
    for ex, ey in [(356, 428), (470, 422)]:
        ellipse(ex, ey, 38, 34, GOLD_L)
        strokes_in_ellipse(ex, ey, 36, 32, 60, [GOLD_D, GOLD_L],
                           (8, 16), 1.2, 0.4, 2)
        ellipse(ex, ey, 27, 24, (255, 252, 246))
        ellipse(ex + 13, ey + 1, 13, 16, (52, 36, 28))
        ellipse(ex + 17, ey - 5, 4, 5, (255, 255, 255))
        arc(ex, ey - 2, 28, 25, math.pi * 1.05, math.pi * 1.95, GOLD_DD, 6)
        arc(ex, ey - 40, 34, 20, math.pi * 1.15, math.pi * 1.85, GOLD_DD, 7)
    # pointing paw back on top of the stuffing, toe aimed at the vacuum
    ellipse(706, 716, 48, 33, GOLD)
    ellipse(706, 712, 44, 29, GOLD_L)
    line(730, 706, 772, 698, GOLD_L, 14)
    ellipse(776, 698, 13, 11, GOLD_L)
    arc(706, 714, 46, 31, -0.6, 2.6, GOLD_DD, 4)
    for dx in (-18, 2):
        line(700 + dx, 692, 706 + dx, 720, GOLD_DD, 4)
    soft_puff(668, 682, 20)
    # vacuum face bigger: panicked LED eyes staring back at the dog
    for ex in (756, 862):
        ellipse(ex, 884, 36, 29, (16, 20, 30))
        ellipse(ex, 884, 30, 24, (196, 242, 255))
        ellipse(ex - 11, 878, 10, 13, NAVY)
        ellipse(ex - 8, 873, 3, 4, (255, 255, 255))
    line(716, 842, 782, 830, (140, 230, 255), 6)
    line(828, 830, 894, 842, (140, 230, 255), 6)
    rrect(778, 908, 848, 932, 10, (16, 20, 30))
    for gx in range(788, 844, 11):
        line(gx, 912, gx, 928, (120, 200, 220), 3)
    soft_puff(812, 922, 22)
    # evidence tag redrawn wider, text fits inside the card
    polygon([(598, 946), (742, 934), (748, 988), (604, 1000)], CREAM)
    polyline([(598, 946), (742, 934), (748, 988), (604, 1000),
              (598, 946)], NAVY, 4)
    draw_text("EXHIBIT A", 673, 956, 2, NAVY, 2)


def grain():
    """Deterministic painterly grain over the whole canvas. Amplitude is
    kept small (+-2) so the dense stroke texture stays rich while the PNG
    lands well under 1 MiB."""
    state = 987654321
    for i in range(0, len(buf), 3):
        state = (state * 1103515245 + 12345) & 0x7FFFFFFF
        n = ((state >> 16) % 5) - 2
        buf[i] = clamp(buf[i] + n)
        buf[i + 1] = clamp(buf[i + 1] + n)
        buf[i + 2] = clamp(buf[i + 2] + n)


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
    return len(png)


def main():
    draw_scene()
    revision_pass()
    grain()
    n1 = write_png("entry.png")
    n2 = write_png("preview.png")
    print(f"entry.png {W}x{H} {n1} bytes; preview.png {n2} bytes")


if __name__ == "__main__":
    main()
