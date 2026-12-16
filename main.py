#!/usr/bin/env python3
"""Sofa Fluff Denial - a proud golden retriever who definitely did not
touch the sofa cushion. Pure-stdlib raster cartoon, encoded as PNG.

Draws a 1024x1024 editorial-cartoon scene with hand-rolled primitives
(ellipses, polygons, capsules, arcs, fluff puffs) and writes entry.png
to /output when available, otherwise next to this file. Deterministic.
"""

import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)

# ---------------------------------------------------------------- palette
INK = (58, 36, 24)          # warm dark-brown outline
WALL_TOP = (250, 231, 199)
WALL_BOT = (243, 205, 155)
FLOOR = (178, 116, 64)
FLOOR_DARK = (148, 92, 47)
FLOOR_LINE = (122, 72, 36)
RUG = (176, 66, 58)
RUG_DARK = (146, 50, 46)
CREAM = (255, 241, 214)
SOFA = (47, 127, 122)
SOFA_LIGHT = (63, 154, 146)
SOFA_DARK = (35, 99, 95)
SOFA_DEEP = (23, 66, 64)
PILLOW = (232, 163, 61)
PILLOW_DARK = (196, 128, 40)
GOLD = (233, 168, 62)
GOLD_LIGHT = (247, 198, 92)
GOLD_DARK = (196, 122, 40)
GOLD_DEEP = (166, 98, 30)
MUZZLE = (255, 240, 208)
NOSE = (51, 36, 29)
COLLAR = (201, 59, 59)
TAG = (245, 197, 66)
FLUFF = (255, 253, 248)
FLUFF_SHADE = (222, 228, 238)
FLUFF_LINE = (120, 110, 105)
WHITE = (255, 255, 255)
SHADOW = (128, 76, 40)


# ---------------------------------------------------------------- canvas
def span(y, x0, x1, c):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, int(y0)), min(H, int(y1) + 1)):
        span(y, x0, x1, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def rrect(x0, y0, x1, y1, r, c):
    for y in range(int(y0), int(y1) + 1):
        inset = 0
        if y < y0 + r:
            dy = (y0 + r) - y
            inset = r - math.sqrt(max(0.0, r * r - dy * dy))
        elif y > y1 - r:
            dy = y - (y1 - r)
            inset = r - math.sqrt(max(0.0, r * r - dy * dy))
        span(y, x0 + inset, x1 - inset, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(y, xs[i], xs[i + 1], c)


def line(x0, y0, x1, y1, w, c):
    r = w / 2.0
    dx, dy = x1 - x0, y1 - y0
    length2 = dx * dx + dy * dy or 1.0
    for y in range(int(min(y0, y1) - r - 1), int(max(y0, y1) + r + 2)):
        for x in range(int(min(x0, x1) - r - 1), int(max(x0, x1) + r + 2)):
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / length2))
            px, py = x0 + t * dx, y0 + t * dy
            if (x - px) ** 2 + (y - py) ** 2 <= r * r:
                span(y, x, x, c)


def polyline(points, w, c, close=False):
    pts = list(points) + ([points[0]] if close else [])
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], w, c)
    for x, y in points:
        circle(x, y, w / 2.0, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    steps = max(8, int(abs(a1 - a0) * max(rx, ry) / 6))
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        circle(cx + rx * math.cos(a), cy + ry * math.sin(a), w / 2.0, c)


def o_ellipse(cx, cy, rx, ry, fill, ow=7, outline=INK):
    ellipse(cx, cy, rx, ry, outline)
    ellipse(cx, cy, rx - ow, ry - ow, fill)


def o_rrect(x0, y0, x1, y1, r, fill, ow=7, outline=INK):
    rrect(x0, y0, x1, y1, r, outline)
    rrect(x0 + ow, y0 + ow, x1 - ow, y1 - ow, max(4, r - ow), fill)


def o_poly(points, fill, ow=7, outline=INK):
    poly(points, fill)
    polyline(points, ow, outline, close=True)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------------------------------------------------------- fluff
def puff(cx, cy, s=1.0):
    """One cloud of sofa stuffing: outlined lobes, shaded underside."""
    lobes = [(-38, 6, 30), (-14, -16, 34), (16, -18, 36), (40, 4, 29),
             (-4, 12, 34), (26, 14, 26), (-30, 16, 24)]
    for dx, dy, r in lobes:
        circle(cx + dx * s, cy + dy * s, (r + 4) * s, FLUFF_LINE)
    for dx, dy, r in lobes:
        circle(cx + dx * s, cy + dy * s, r * s, FLUFF)
    for dx, dy, r in [(-16, 20, 20), (18, 22, 18), (0, 26, 16)]:
        ellipse(cx + dx * s, cy + dy * s, r * s, r * 0.55 * s, FLUFF_SHADE)
    for dx, dy, r in [(-14, -24, 13), (16, -26, 14)]:
        ellipse(cx + dx * s, cy + dy * s, r * s, r * 0.6 * s, WHITE)


def bit(cx, cy, s=1.0):
    """A single drifting wisp of stuffing."""
    ellipse(cx, cy, 20 * s, 13 * s, FLUFF_LINE)
    ellipse(cx, cy - 2 * s, 16 * s, 10 * s, FLUFF)
    ellipse(cx - 6 * s, cy - 6 * s, 8 * s, 5 * s, WHITE)


def jagged(cx, cy, rx, ry, spikes):
    pts = []
    for i in range(spikes * 2):
        a = math.pi * i / spikes
        f = 1.0 if i % 2 == 0 else 0.62
        pts.append((cx + rx * f * math.cos(a), cy + ry * f * math.sin(a)))
    return pts


# ---------------------------------------------------------------- room
def draw_room():
    for y in range(0, 706):
        span(y, 0, W - 1, lerp(WALL_TOP, WALL_BOT, y / 706))
    # wall panel moulding lines
    for x in (64, 960):
        rect(x, 40, x + 5, 660, (232, 192, 140))
    rect(40, 40, 984, 45, (232, 192, 140))
    # baseboard
    rect(0, 672, W - 1, 706, CREAM)
    rect(0, 672, W - 1, 678, (214, 182, 140))
    # floor boards
    rect(0, 706, W - 1, H - 1, FLOOR)
    for i, y in enumerate(range(706, H, 64)):
        rect(0, y, W - 1, y + 4, FLOOR_LINE)
        rect(0, y + 5, W - 1, y + 16, FLOOR_DARK)
        for x in range((i * 197) % 340, W, 340):
            rect(x, y, x + 4, y + 63, FLOOR_LINE)
    # rug
    ellipse(512, 912, 478, 108, RUG_DARK)
    ellipse(512, 908, 462, 100, RUG)
    ellipse(512, 906, 408, 82, (190, 82, 70))
    for x in range(150, 900, 62):
        circle(x, 952 - abs(x - 512) // 9, 7, (238, 196, 150))
    # crooked picture, knocked askew by the incident (left)
    o_poly([(96, 96), (300, 70), (322, 240), (118, 268)], (140, 92, 52), 8)
    poly([(118, 112), (288, 90), (306, 226), (136, 248)], (188, 222, 235))
    circle(248, 138, 24, (250, 205, 84))                       # sun
    poly([(122, 244), (196, 160), (252, 244)], (104, 160, 96))  # hills
    poly([(196, 244), (262, 178), (304, 224), (300, 244)], (82, 138, 82))
    # straight picture with a paw print (right)
    o_rrect(724, 84, 928, 258, 10, (140, 92, 52), 8)
    rrect(744, 104, 908, 238, 6, CREAM)
    ellipse(826, 192, 40, 30, GOLD_DARK)
    for dx, dy in ((-46, -34), (-16, -48), (16, -48), (46, -34)):
        ellipse(826 + dx, 192 + dy, 15, 20, GOLD_DARK)


# ---------------------------------------------------------------- sofa
def draw_sofa():
    ellipse(512, 818, 468, 62, SHADOW)                      # ground shadow
    for x in (150, 838):                                     # legs
        o_rrect(x, 772, x + 38, 848, 8, (110, 68, 38), 6)
    # backrest
    o_rrect(104, 318, 920, 664, 58, SOFA, 8)
    rrect(134, 346, 890, 636, 44, SOFA_DARK)
    # back cushions
    o_rrect(148, 372, 458, 628, 42, SOFA_LIGHT, 7)
    o_rrect(566, 372, 876, 628, 42, SOFA_LIGHT, 7)
    o_rrect(440, 380, 584, 628, 36, SOFA, 7)
    for cx in (303, 721):                                    # buttons
        for cy in (452, 548):
            circle(cx, cy, 10, SOFA_DEEP)
            circle(cx - 3, cy - 3, 4, SOFA_LIGHT)
    # seat + base
    o_rrect(148, 618, 876, 798, 36, SOFA, 8)
    line(512, 636, 512, 742, 7, SOFA_DEEP)
    rrect(176, 632, 484, 726, 26, SOFA_LIGHT)
    rrect(540, 632, 848, 726, 26, SOFA_LIGHT)
    rect(176, 736, 848, 744, SOFA_DEEP)
    # arms
    o_rrect(66, 452, 228, 788, 62, SOFA_DARK, 8)
    o_rrect(796, 452, 958, 788, 62, SOFA_DARK, 8)
    ellipse(147, 500, 62, 30, SOFA_LIGHT)
    ellipse(877, 500, 62, 30, SOFA_LIGHT)
    arc(147, 620, 52, 120, 90, 270, 6, SOFA_DEEP)
    arc(877, 620, 52, 120, -90, 90, 6, SOFA_DEEP)
    # ---- the crime scene: left cushion blown open
    hole = jagged(292, 486, 118, 96, 9)
    poly(hole, SOFA_DEEP)
    poly(jagged(292, 486, 92, 72, 9), (16, 44, 43))
    for a in range(0, 360, 45):                              # fabric flaps
        x = 292 + 108 * math.cos(math.radians(a))
        y = 486 + 88 * math.sin(math.radians(a))
        tipx = 292 + 148 * math.cos(math.radians(a + 14))
        tipy = 486 + 122 * math.sin(math.radians(a + 14))
        poly([(x, y), (tipx, tipy),
              (292 + 104 * math.cos(math.radians(a + 34)),
               486 + 84 * math.sin(math.radians(a + 34)))], SOFA_DARK)
    puff(268, 462, 1.25)                                     # stuffing burst
    puff(348, 522, 0.95)
    puff(206, 540, 0.8)
    for x0, y0, x1, y1 in [(292, 420, 238, 356), (330, 440, 398, 372),
                           (250, 520, 176, 574), (352, 500, 430, 540)]:
        line(x0, y0, x1, y1, 7, FLUFF)
        bit(x1, y1, 0.9)
    # right cushion: a guilty slash, smaller leak
    poly(jagged(742, 500, 86, 34, 7), SOFA_DEEP)
    puff(742, 492, 0.85)
    bit(812, 440, 1.0)
    bit(676, 552, 0.85)
    # throw pillow on the floor, gutted (left)
    o_poly([(96, 806), (268, 772), (306, 888), (134, 926)], PILLOW, 8)
    poly([(130, 818), (252, 792), (278, 874), (156, 900)], PILLOW_DARK)
    poly(jagged(204, 846, 52, 36, 8), (120, 74, 24))
    puff(204, 838, 0.8)
    # cushion dragged to the floor (right)
    o_poly([(742, 812), (916, 780), (948, 894), (776, 930)], SOFA_LIGHT, 8)
    poly(jagged(848, 852, 58, 34, 8), SOFA_DEEP)
    puff(852, 844, 0.85)


# ---------------------------------------------------------------- dog
def draw_dog():
    ellipse(512, 902, 300, 52, SHADOW)
    # tail sweeping out to the right, tip dusted with fluff
    polyline([(640, 806), (756, 852), (848, 828), (884, 762)], 78, INK)
    polyline([(640, 806), (756, 852), (848, 828), (884, 762)], 62, GOLD)
    polyline([(756, 852), (848, 828), (884, 762)], 30, GOLD_LIGHT)
    # haunches
    o_ellipse(362, 788, 112, 104, GOLD, 8)
    o_ellipse(662, 788, 112, 104, GOLD, 8)
    ellipse(330, 752, 52, 62, GOLD_LIGHT)
    ellipse(694, 752, 52, 62, GOLD_LIGHT)
    # body, sitting bolt upright with pride
    o_ellipse(512, 682, 204, 218, GOLD, 8)
    ellipse(400, 640, 62, 150, GOLD_DARK)                    # side shading
    ellipse(624, 640, 62, 150, GOLD_DARK)
    ellipse(512, 682, 196, 210, GOLD)                        # restore centre
    o_ellipse(512, 706, 128, 178, MUZZLE, 0, MUZZLE)         # cream chest
    for i in range(5):                                       # chest fur tufts
        y = 586 + i * 52
        poly([(462, y), (512, y + 40), (562, y), (512, y + 14)], GOLD_LIGHT)
    # front legs, straight as table legs: total innocence
    o_rrect(404, 648, 480, 884, 34, GOLD, 8)
    o_rrect(544, 648, 620, 884, 34, GOLD, 8)
    rect(420, 676, 438, 856, GOLD_LIGHT)
    rect(560, 676, 578, 856, GOLD_LIGHT)
    # paws
    o_ellipse(328, 896, 84, 38, GOLD_LIGHT, 8)               # hind
    o_ellipse(696, 896, 84, 38, GOLD_LIGHT, 8)
    o_ellipse(442, 894, 66, 38, MUZZLE, 8)                   # front
    o_ellipse(582, 894, 66, 38, MUZZLE, 8)
    for cx in (442, 582, 328, 696):
        line(cx - 24, 876, cx - 24, 902, 6, INK)
        line(cx + 24, 876, cx + 24, 902, 6, INK)
    # ears, long and silky, framing the denial
    o_ellipse(344, 398, 64, 138, GOLD_DARK, 8)
    o_ellipse(680, 398, 64, 138, GOLD_DARK, 8)
    ellipse(348, 420, 36, 102, GOLD_DEEP)
    ellipse(676, 420, 36, 102, GOLD_DEEP)
    for x in (330, 356, 668, 694):                           # ear feathering
        arc(x, 470, 12, 52, 20, 160, 6, GOLD_DEEP)
    # head held high
    o_ellipse(512, 362, 182, 160, GOLD, 8)
    ellipse(512, 286, 118, 56, GOLD_LIGHT)                   # forehead light
    o_ellipse(408, 438, 86, 68, GOLD_LIGHT, 0, GOLD_LIGHT)   # cheeks
    o_ellipse(616, 438, 86, 68, GOLD_LIGHT, 0, GOLD_LIGHT)
    for sx in (-1, 1):                                       # cheek ruffs
        for i in range(3):
            y = 420 + i * 34
            poly([(512 + sx * 150, y), (512 + sx * 206, y + 26),
                  (512 + sx * 146, y + 44)], GOLD)
            line(512 + sx * 152, y + 2, 512 + sx * 202, y + 26, 6, INK)
    # muzzle, chin up
    o_ellipse(512, 448, 108, 74, MUZZLE, 7)
    ellipse(512, 486, 62, 30, (250, 226, 188))
    o_ellipse(512, 412, 44, 31, NOSE, 5, INK)
    ellipse(496, 400, 15, 9, (140, 116, 104))                # nose shine
    line(512, 442, 512, 466, 7, INK)
    arc(512, 452, 52, 34, 25, 130, 8, INK)                   # smug little smile
    line(562, 478, 588, 462, 8, INK)                         # smirk lift
    for dx in (-58, -38, 38, 58):                            # whisker dots
        circle(512 + dx, 446, 4, GOLD_DARK)
        circle(512 + dx, 464, 4, GOLD_DARK)
    # eyes glancing sideways, away from the cushion: "wasn't me"
    for cx in (434, 590):
        o_ellipse(cx, 348, 36, 40, WHITE, 7)
        circle(cx - 16, 344, 17, NOSE)                       # pupils look left
        circle(cx - 22, 336, 6, WHITE)
        arc(cx, 348, 40, 44, 180, 330, 8, INK)               # upper lid
    arc(434, 300, 42, 26, 195, 340, 11, GOLD_DEEP)           # raised brows
    arc(590, 300, 42, 26, 200, 345, 11, GOLD_DEEP)
    # collar + tag
    poly([(398, 506), (626, 506), (606, 556), (418, 556)], COLLAR)
    polyline([(398, 506), (626, 506), (606, 556), (418, 556)], 7, INK, True)
    o_ellipse(512, 566, 27, 27, TAG, 6)
    ellipse(512, 572, 11, 9, GOLD_DEEP)
    for dx, dy in ((-13, -8), (0, -13), (13, -8)):
        circle(512 + dx, 566 + dy, 5, GOLD_DEEP)


# ---------------------------------------------------------------- fluff storm
def draw_fluff():
    # piles heaped around the proud sitter, kept low so the gutted
    # floor pillows and all four paws stay visible as evidence
    for cx, cy, s in [(128, 966, 1.05), (292, 982, 0.95), (732, 982, 0.95),
                      (896, 962, 1.05), (512, 990, 0.85)]:
        puff(cx, cy, s)
    for cx, cy, s in [(196, 928, 0.7), (828, 928, 0.7), (388, 962, 0.65),
                      (640, 962, 0.65)]:
        puff(cx, cy, s)
    # airborne stuffing everywhere, smaller wisps rather than clouds
    for cx, cy, s in [(150, 196, 0.8), (866, 168, 0.85), (768, 300, 0.65),
                      (238, 306, 0.6), (118, 420, 0.7), (916, 428, 0.7),
                      (330, 128, 0.55), (694, 116, 0.6), (512, 84, 0.5)]:
        puff(cx, cy, s)
    for cx, cy, s in [(196, 140, 1.1), (820, 244, 1.0), (140, 560, 0.9),
                      (892, 566, 0.95), (404, 168, 0.85), (628, 176, 0.9),
                      (292, 664, 0.85), (736, 664, 0.85), (70, 700, 0.9),
                      (958, 706, 0.9), (452, 96, 0.8), (574, 130, 0.75)]:
        bit(cx, cy, s)
    # the evidence, worn with dignity
    puff(596, 222, 0.95)                                     # on top of head
    bit(470, 396, 0.85)                                      # stuck to the nose
    bit(352, 300, 0.8)                                       # in the left ear
    bit(668, 512, 0.85)                                      # on the shoulder
    bit(430, 742, 0.75)                                      # on the chest
    bit(884, 752, 0.9)                                       # on the tail tip
    bit(442, 862, 0.7)                                       # between the paws


# ---------------------------------------------------------------- output
def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    draw_room()
    draw_sofa()
    draw_dog()
    draw_fluff()
    try:
        os.makedirs("/output", exist_ok=True)
        out = "/output/entry.png"
        write_png(out)
    except OSError:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "entry.png")
        write_png(out)
    print(out)


if __name__ == "__main__":
    main()
