#!/usr/bin/env python3
"""Sofa Fluff Denial v2 - the sworn oath.

A golden retriever sits bolt upright amid the exploded stuffing of a
teal sofa, one front paw raised high in a solemn oath of innocence,
the other paw placed reverently on the gutted pillow itself - like a
witness swearing on a Bible. Eyes closed, chin up. The fluff stuck to
his head, ear and raised paw tells the real story.

Pure-stdlib raster cartoon, drawn at 2x and box-downsampled to a
1024x1024 PNG for clean anti-aliased edges. Deterministic: two runs
produce identical bytes. Writes /output/entry.png when available,
otherwise entry.png next to this file.
"""

import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024               # output size
BW = W * S                 # buffer size
buf = bytearray(BW * BW * 3)

# ---------------------------------------------------------------- palette
INK = (56, 34, 22)
WALL_TOP = (252, 234, 203)
WALL_BOT = (244, 206, 156)
FLOOR = (182, 118, 64)
FLOOR_DARK = (152, 94, 47)
FLOOR_LINE = (124, 73, 36)
RUG = (178, 67, 58)
RUG_DARK = (147, 50, 46)
CREAM = (255, 242, 216)
SOFA = (46, 126, 121)
SOFA_LIGHT = (64, 155, 147)
SOFA_DARK = (34, 98, 94)
SOFA_DEEP = (22, 64, 62)
PILLOW = (233, 164, 60)
PILLOW_DARK = (197, 128, 39)
GOLD = (234, 169, 62)
GOLD_LIGHT = (248, 199, 93)
GOLD_DARK = (197, 122, 39)
GOLD_DEEP = (165, 97, 29)
MUZZLE = (255, 240, 208)
NOSE = (50, 35, 28)
PAD = (168, 92, 82)
PAD_DARK = (140, 70, 62)
COLLAR = (202, 59, 59)
TAG = (246, 198, 66)
FLUFF = (255, 253, 248)
FLUFF_SHADE = (221, 227, 237)
FLUFF_LINE = (118, 108, 103)
WHITE = (255, 255, 255)
SHADOW = (128, 76, 40)


# ---------------------------------------------------------------- canvas
def span(y, x0, x1, c):
    if y < 0 or y >= BW:
        return
    x0 = max(0, int(x0))
    x1 = min(BW - 1, int(x1))
    if x1 < x0:
        return
    i = (y * BW + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, int(y0 * S)), min(BW, int((y1 + 1) * S))):
        span(y, x0 * S, (x1 + 1) * S - 1, c)


def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def rrect(x0, y0, x1, y1, r, c):
    for yy in range(int(y0), int(y1) + 1):
        inset = 0
        if yy < y0 + r:
            dy = (y0 + r) - yy
            inset = r - math.sqrt(max(0.0, r * r - dy * dy))
        elif yy > y1 - r:
            dy = yy - (y1 - r)
            inset = r - math.sqrt(max(0.0, r * r - dy * dy))
        for y in range(yy * S, yy * S + S):
            span(y, (x0 + inset) * S, (x1 - inset) * S, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, xs[i] * S, xs[i + 1] * S, c)


def capsule(x0, y0, x1, y1, w, c):
    """Thick round-capped segment (a leg, a tail, a stroke)."""
    r = w / 2.0
    dx, dy = x1 - x0, y1 - y0
    length2 = dx * dx + dy * dy or 1.0
    for yy in range(int((min(y0, y1) - r - 1) * S),
                    int((max(y0, y1) + r + 1) * S) + 1):
        y = yy / S
        run = None
        for xx in range(int((min(x0, x1) - r - 1) * S),
                        int((max(x0, x1) + r + 1) * S) + 1):
            x = xx / S
            t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / length2))
            px, py = x0 + t * dx, y0 + t * dy
            inside = (x - px) ** 2 + (y - py) ** 2 <= r * r
            if inside and run is None:
                run = xx
            elif not inside and run is not None:
                span(yy, run, xx - 1, c)
                run = None
        if run is not None:
            span(yy, run, int((max(x0, x1) + r + 1) * S), c)


def polyline(points, w, c, close=False):
    pts = list(points) + ([points[0]] if close else [])
    for i in range(len(pts) - 1):
        capsule(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], w, c)
    for x, y in points:
        circle(x, y, w / 2.0, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    steps = max(10, int(abs(a1 - a0) * max(rx, ry) / 5))
    prev = None
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / steps)
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev is not None:
            capsule(prev[0], prev[1], p[0], p[1], w, c)
        prev = p


def o_ellipse(cx, cy, rx, ry, fill, ow=7, outline=INK):
    ellipse(cx, cy, rx, ry, outline)
    if ow:
        ellipse(cx, cy, rx - ow, ry - ow, fill)
    else:
        ellipse(cx, cy, rx, ry, fill)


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
        rect(0, y, W - 1, y, lerp(WALL_TOP, WALL_BOT, y / 706))
    for x in (64, 960):
        rect(x, 40, x + 5, 660, (233, 193, 141))
    rect(40, 40, 984, 45, (233, 193, 141))
    rect(0, 672, W - 1, 706, CREAM)
    rect(0, 672, W - 1, 678, (215, 183, 141))
    rect(0, 706, W - 1, H - 1, FLOOR)
    for i, y in enumerate(range(706, H, 64)):
        rect(0, y, W - 1, y + 4, FLOOR_LINE)
        rect(0, y + 5, W - 1, y + 16, FLOOR_DARK)
        for x in range((i * 197) % 340, W, 340):
            rect(x, y, x + 4, y + 63, FLOOR_LINE)
    ellipse(512, 914, 480, 108, RUG_DARK)
    ellipse(512, 910, 464, 100, RUG)
    ellipse(512, 908, 410, 82, (191, 83, 71))
    for x in range(150, 900, 62):
        circle(x, 954 - abs(x - 512) // 9, 7, (239, 197, 151))
    # one crooked picture, knocked askew by the incident
    o_poly([(92, 92), (298, 66), (320, 238), (114, 266)], (141, 93, 52), 8)
    poly([(114, 108), (286, 86), (304, 224), (132, 246)], (189, 223, 236))
    circle(246, 136, 24, (251, 206, 85))
    poly([(118, 242), (194, 158), (250, 242)], (105, 161, 97))
    poly([(194, 242), (260, 176), (302, 222), (298, 242)], (83, 139, 83))
    # straight picture with a paw print (right)
    o_rrect(738, 80, 936, 250, 10, (141, 93, 52), 8)
    rrect(758, 100, 916, 230, 6, CREAM)
    ellipse(837, 186, 39, 29, GOLD_DARK)
    for dx, dy in ((-45, -33), (-16, -47), (16, -47), (45, -33)):
        ellipse(837 + dx, 186 + dy, 15, 20, GOLD_DARK)


# ---------------------------------------------------------------- sofa
def draw_sofa():
    ellipse(512, 820, 468, 62, SHADOW)
    for x in (150, 838):
        o_rrect(x, 772, x + 38, 848, 8, (111, 69, 38), 6)
    o_rrect(104, 318, 920, 664, 58, SOFA, 8)
    rrect(134, 346, 890, 636, 44, SOFA_DARK)
    o_rrect(148, 372, 458, 628, 42, SOFA_LIGHT, 7)
    o_rrect(566, 372, 876, 628, 42, SOFA_LIGHT, 7)
    o_rrect(440, 380, 584, 628, 36, SOFA, 7)
    for cx in (303, 721):
        for cy in (452, 548):
            circle(cx, cy, 10, SOFA_DEEP)
            circle(cx - 3, cy - 3, 4, SOFA_LIGHT)
    o_rrect(148, 618, 876, 798, 36, SOFA, 8)
    capsule(512, 636, 512, 742, 7, SOFA_DEEP)
    rrect(176, 632, 484, 726, 26, SOFA_LIGHT)
    rrect(540, 632, 848, 726, 26, SOFA_LIGHT)
    rect(176, 736, 848, 744, SOFA_DEEP)
    o_rrect(66, 452, 228, 788, 62, SOFA_DARK, 8)
    o_rrect(796, 452, 958, 788, 62, SOFA_DARK, 8)
    ellipse(147, 500, 62, 30, SOFA_LIGHT)
    ellipse(877, 500, 62, 30, SOFA_LIGHT)
    arc(147, 620, 52, 120, 90, 270, 6, SOFA_DEEP)
    arc(877, 620, 52, 120, -90, 90, 6, SOFA_DEEP)
    # the crime scene: left cushion blown open
    poly(jagged(292, 486, 118, 96, 9), SOFA_DEEP)
    poly(jagged(292, 486, 92, 72, 9), (15, 43, 42))
    for a in range(0, 360, 45):
        x = 292 + 108 * math.cos(math.radians(a))
        y = 486 + 88 * math.sin(math.radians(a))
        tipx = 292 + 148 * math.cos(math.radians(a + 14))
        tipy = 486 + 122 * math.sin(math.radians(a + 14))
        poly([(x, y), (tipx, tipy),
              (292 + 104 * math.cos(math.radians(a + 34)),
               486 + 84 * math.sin(math.radians(a + 34)))], SOFA_DARK)
    puff(268, 462, 1.25)
    puff(348, 522, 0.95)
    puff(206, 540, 0.8)
    for x0, y0, x1, y1 in [(292, 420, 238, 356), (330, 440, 398, 372),
                           (250, 520, 176, 574), (352, 500, 430, 540)]:
        capsule(x0, y0, x1, y1, 7, FLUFF)
        bit(x1, y1, 0.9)
    # right cushion: a guilty slash leaking stuffing, low enough to see
    poly(jagged(756, 574, 84, 32, 7), SOFA_DEEP)
    puff(756, 564, 0.8)
    bit(830, 516, 1.0)
    bit(688, 618, 0.85)


# ---------------------------------------------------------------- dog
def draw_dog():
    ellipse(525, 904, 305, 52, SHADOW)
    # tail sweeping low along the floor to the left, tip dusted with fluff
    polyline([(392, 826), (268, 884), (178, 884), (128, 846)], 84, INK)
    polyline([(392, 826), (268, 884), (178, 884), (128, 846)], 68, GOLD)
    polyline([(268, 884), (178, 884), (128, 846)], 34, GOLD_LIGHT)
    # haunches
    o_ellipse(378, 790, 112, 104, GOLD, 8)
    o_ellipse(678, 790, 112, 104, GOLD, 8)
    ellipse(346, 754, 52, 62, GOLD_LIGHT)
    ellipse(710, 754, 52, 62, GOLD_LIGHT)
    # body bolt upright with pride
    o_ellipse(528, 682, 204, 218, GOLD, 8)
    ellipse(416, 640, 62, 150, GOLD_DARK)
    ellipse(640, 640, 62, 150, GOLD_DARK)
    ellipse(528, 682, 196, 210, GOLD)
    # left front leg first, so the chest overlaps its shoulder
    o_rrect(392, 596, 474, 866, 38, GOLD, 8)
    rect(410, 640, 428, 842, GOLD_LIGHT)
    o_ellipse(528, 708, 126, 176, MUZZLE, 0, MUZZLE)
    for i in range(4):                       # soft chest fur tufts
        y = 620 + i * 58
        arc(528, y, 52, 30, 25, 155, 9, GOLD_LIGHT)
    # ---- the oath arm: raised high on the viewer's right
    capsule(648, 612, 786, 452, 92, INK)
    capsule(648, 612, 786, 452, 76, GOLD)
    capsule(668, 596, 782, 470, 30, GOLD_LIGHT)
    # raised paw, pads to the viewer: "I swear"
    o_ellipse(806, 402, 60, 74, GOLD_LIGHT, 8)
    ellipse(806, 428, 34, 27, PAD)
    ellipse(806, 420, 34, 20, PAD_DARK)
    ellipse(806, 428, 30, 23, PAD)
    for dx, dy in ((-38, -34), (-13, -48), (13, -48), (38, -34)):
        o_ellipse(806 + dx, 402 + dy, 14, 19, PAD, 5)
    # hind paw, tucked against the haunch
    o_ellipse(700, 892, 82, 40, GOLD_LIGHT, 8)
    capsule(676, 870, 676, 900, 6, INK)
    capsule(724, 870, 724, 900, 6, INK)
    # ears, long and silky
    o_ellipse(360, 398, 64, 138, GOLD_DARK, 8)
    o_ellipse(696, 398, 64, 138, GOLD_DARK, 8)
    ellipse(364, 420, 36, 102, GOLD_DEEP)
    ellipse(692, 420, 36, 102, GOLD_DEEP)
    for x in (346, 372, 684, 710):
        arc(x, 470, 12, 52, 20, 160, 6, GOLD_DEEP)
    # head held high, chin up
    o_ellipse(528, 358, 182, 160, GOLD, 8)
    ellipse(528, 282, 118, 56, GOLD_LIGHT)
    o_ellipse(424, 434, 86, 68, GOLD_LIGHT, 0, GOLD_LIGHT)
    o_ellipse(632, 434, 86, 68, GOLD_LIGHT, 0, GOLD_LIGHT)
    for sx in (-1, 1):
        for i in range(3):
            y = 416 + i * 34
            poly([(528 + sx * 150, y), (528 + sx * 206, y + 26),
                  (528 + sx * 146, y + 44)], GOLD)
            capsule(528 + sx * 152, y + 2, 528 + sx * 202, y + 26, 6, INK)
    # muzzle
    o_ellipse(528, 444, 108, 74, MUZZLE, 7)
    ellipse(528, 482, 62, 30, (250, 226, 188))
    o_ellipse(528, 408, 44, 31, NOSE, 5, INK)
    ellipse(512, 396, 15, 9, (141, 117, 105))
    capsule(528, 438, 528, 460, 7, INK)
    # solemn little mouth: a flat, dignified wobble
    polyline([(486, 472), (507, 464), (528, 472), (549, 464), (570, 472)],
             8, INK)
    for dx in (-58, -38, 38, 58):
        circle(528 + dx, 442, 4, GOLD_DARK)
        circle(528 + dx, 460, 4, GOLD_DARK)
    # eyes serenely closed, brows raised in saintly innocence
    arc(450, 330, 40, 30, 18, 162, 10, INK)
    arc(606, 330, 40, 30, 18, 162, 10, INK)
    arc(450, 296, 44, 28, 198, 342, 11, GOLD_DEEP)
    arc(606, 296, 44, 28, 198, 342, 11, GOLD_DEEP)
    # collar + tag, curved to sit on the neck
    collar = [(428, 498), (628, 498), (612, 540), (560, 556),
              (496, 556), (444, 540)]
    poly(collar, COLLAR)
    polyline(collar, 7, INK, True)
    o_ellipse(528, 562, 27, 27, TAG, 6)
    ellipse(528, 568, 11, 9, GOLD_DEEP)
    for dx, dy in ((-13, -8), (0, -13), (13, -8)):
        circle(528 + dx, 562 + dy, 5, GOLD_DEEP)


# ---------------------------------------------------------------- evidence
def draw_evidence():
    # the gutted pillow on the floor, front-left - the "Bible" of the oath
    pillow = [(252, 806), (330, 790), (428, 792), (488, 822),
              (514, 874), (496, 930), (430, 958), (330, 962),
              (258, 946), (218, 898), (222, 846)]
    o_poly(pillow, PILLOW, 8)
    inner = [(272, 826), (338, 812), (422, 814), (468, 838),
             (488, 876), (474, 920), (424, 940), (336, 942),
             (278, 928), (244, 892), (248, 852)]
    polyline(inner, 6, PILLOW_DARK, close=True)
    # torn hole on the left half, stuffing spilling out of it
    poly(jagged(322, 880, 66, 42, 8), (121, 75, 24))
    puff(278, 894, 0.8)
    puff(366, 912, 0.6)
    capsule(272, 852, 224, 822, 7, FLUFF)
    bit(216, 816, 0.9)
    # his leg continues over the pillow edge (side lines only, no cap),
    # paw planted solemnly on top of the pillow
    rect(400, 792, 466, 856, GOLD)
    rect(412, 792, 428, 848, GOLD_LIGHT)
    capsule(397, 822, 397, 850, 7, INK)
    capsule(469, 822, 469, 850, 7, INK)
    o_ellipse(433, 856, 70, 42, GOLD_LIGHT, 8)
    ellipse(433, 840, 44, 18, MUZZLE)
    for dx in (-28, 0, 28):
        capsule(433 + dx, 838, 433 + dx, 868, 7, INK)
    # fluff heaped around the sitter, kept low
    for cx, cy, s in [(118, 968, 1.05), (906, 964, 1.05), (742, 984, 0.95),
                      (560, 992, 0.85), (300, 988, 0.8)]:
        puff(cx, cy, s)
    for cx, cy, s in [(838, 930, 0.7), (648, 964, 0.65), (180, 926, 0.65)]:
        puff(cx, cy, s)
    # airborne stuffing
    for cx, cy, s in [(148, 196, 0.8), (876, 300, 0.65), (238, 306, 0.6),
                      (116, 420, 0.7), (922, 428, 0.7), (330, 126, 0.55),
                      (700, 116, 0.6)]:
        puff(cx, cy, s)
    for cx, cy, s in [(196, 140, 1.1), (140, 560, 0.9), (896, 566, 0.95),
                      (404, 166, 0.85), (628, 174, 0.9), (70, 700, 0.9),
                      (960, 706, 0.9), (452, 94, 0.8), (908, 170, 0.9)]:
        bit(cx, cy, s)
    # the evidence, worn with dignity
    puff(612, 214, 0.95)          # on top of his head
    bit(368, 296, 0.8)            # in the left ear
    bit(770, 330, 0.85)           # clinging to the raised paw
    # revision: a strand of stuffing dangles from the oath paw itself -
    # the evidence is literally hanging off the gesture of innocence
    polyline([(842, 448), (856, 492), (846, 532)], 8, FLUFF_LINE)
    polyline([(842, 448), (856, 492), (846, 532)], 5, FLUFF)
    bit(846, 548, 0.95)
    bit(452, 736, 0.75)           # on the chest
    bit(138, 838, 0.9)            # on the tail tip


# ---------------------------------------------------------------- output
def downsample():
    out = bytearray(W * H * 3)
    for y in range(H):
        r0 = (2 * y) * BW * 3
        r1 = (2 * y + 1) * BW * 3
        o = y * W * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (buf[i0] + buf[i0 + 3] + buf[i1] + buf[i1 + 3]) >> 2
            out[j + 1] = (buf[i0 + 1] + buf[i0 + 4] +
                          buf[i1 + 1] + buf[i1 + 4]) >> 2
            out[j + 2] = (buf[i0 + 2] + buf[i0 + 5] +
                          buf[i1 + 2] + buf[i1 + 5]) >> 2
    return bytes(out)


def write_png(path, pixels):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += pixels[y * W * 3:(y + 1) * W * 3]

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
    draw_evidence()
    pixels = downsample()
    try:
        os.makedirs("/output", exist_ok=True)
        out = "/output/entry.png"
        write_png(out, pixels)
    except OSError:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "entry.png")
        write_png(out, pixels)
    print(out)


if __name__ == "__main__":
    main()
