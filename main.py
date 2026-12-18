#!/usr/bin/env python3
"""Sofa Fluff Denial v7 — "I MADE A SWEATER!"

A proud golden retriever sits in the middle of an exploded teal sofa,
holding up a red sweater it has just knitted from the pillow stuffing.
Pure standard library: the scene is painted pixel by pixel on a 2x
supersampled canvas (scanline shapes, seeded fur/knit/fluff strokes),
box-downsampled to 1024x1024, and encoded as PNG by hand (zlib/struct).
Deterministic: repeated runs produce byte-identical entry.png/preview.png.
"""

import math
import random
import struct
import zlib

W = H = 1024
SS = 2                      # supersample factor
CW, CH = W * SS, H * SS
rng = random.Random(20261218)

# ---------------------------------------------------------------- palette
INK      = (74, 44, 32)     # warm brown outline
WALL_TOP = (250, 222, 178)
WALL_BOT = (243, 188, 138)
FLOOR    = (166, 106, 66)
FLOOR_D  = (138, 84, 50)
SOFA     = (31, 122, 128)   # teal
SOFA_D   = (22, 92, 100)
SOFA_L   = (52, 152, 156)
GOLD     = (232, 168, 76)   # golden retriever
GOLD_D   = (196, 128, 48)
GOLD_L   = (248, 205, 128)
CREAM    = (255, 240, 214)
EAR      = (176, 106, 44)
NOSE     = (52, 34, 30)
PINK     = (244, 130, 140)
RED      = (204, 48, 52)    # the sweater
RED_D    = (160, 32, 40)
RED_L    = (232, 92, 88)
FLUFF    = (255, 252, 246)
FLUFF_S  = (206, 216, 228)  # fluff shadow
WOOD     = (222, 178, 116)
YELLOW   = (255, 198, 64)
WHITE    = (255, 255, 255)


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self):
        self.buf = bytearray(CW * CH * 3)

    def span(self, y, x0, x1, color):
        """Fill horizontal span on supersampled row y, x in 1024-space."""
        yy = int(round(y * SS))
        if yy < 0 or yy >= CH:
            return
        a = max(0, int(round(x0 * SS)))
        b = min(CW - 1, int(round(x1 * SS)))
        if b < a:
            return
        row = yy * CW * 3
        self.buf[row + a * 3: row + (b + 1) * 3] = bytes(color) * (b - a + 1)

    def rect(self, x0, y0, x1, y1, color):
        for yy in range(int(y0 * SS), int(y1 * SS) + 1):
            self.span(yy / SS, x0, x1, color)

    def ellipse(self, cx, cy, rx, ry, color):
        for yy in range(int((cy - ry) * SS), int((cy + ry) * SS) + 1):
            y = yy / SS
            t = (y - cy) / ry
            if abs(t) >= 1.0:
                continue
            dx = rx * math.sqrt(1.0 - t * t)
            self.span(y, cx - dx, cx + dx, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def polygon(self, pts, color):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
            y = yy / SS
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(y, xs[i], xs[i + 1], color)

    def rrect(self, x0, y0, x1, y1, r, color):
        for yy in range(int(y0 * SS), int(y1 * SS) + 1):
            y = yy / SS
            inset = 0.0
            if y < y0 + r:
                inset = r - math.sqrt(max(0.0, r * r - (y - y0 - r) ** 2))
            elif y > y1 - r:
                inset = r - math.sqrt(max(0.0, r * r - (y - y1 + r) ** 2))
            self.span(y, x0 + inset, x1 - inset, color)

    def line(self, p1, p2, width, color):
        dist = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        steps = max(2, int(dist / max(1.5, width * 0.35)))
        for i in range(steps + 1):
            t = i / steps
            self.circle(p1[0] + (p2[0] - p1[0]) * t,
                        p1[1] + (p2[1] - p1[1]) * t, width / 2.0, color)

    def polyline(self, pts, width, color):
        for a, b in zip(pts, pts[1:]):
            self.line(a, b, width, color)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color):
        steps = max(8, int(abs(a1 - a0) * 40))
        pts = [(cx + rx * math.cos(a0 + (a1 - a0) * i / steps),
                cy + ry * math.sin(a0 + (a1 - a0) * i / steps))
               for i in range(steps + 1)]
        self.polyline(pts, width, color)

    def downsample(self):
        """Box-downsample SSx to 1024x1024 RGB bytes."""
        out = bytearray(W * H * 3)
        src, stride = self.buf, CW * 3
        for y in range(H):
            r0 = (2 * y) * stride
            r1 = r0 + stride
            o = y * W * 3
            for x in range(W):
                i = x * 6
                j = o + x * 3
                out[j]     = (src[r0 + i]     + src[r0 + i + 3] +
                              src[r1 + i]     + src[r1 + i + 3]) >> 2
                out[j + 1] = (src[r0 + i + 1] + src[r0 + i + 4] +
                              src[r1 + i + 1] + src[r1 + i + 4]) >> 2
                out[j + 2] = (src[r0 + i + 2] + src[r0 + i + 5] +
                              src[r1 + i + 2] + src[r1 + i + 5]) >> 2
        return bytes(out)


def rot_ellipse_pts(cx, cy, rx, ry, deg, n=40):
    a = math.radians(deg)
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + rx * math.cos(t) * ca - ry * math.sin(t) * sa,
             cy + rx * math.cos(t) * sa + ry * math.sin(t) * ca)
            for t in (2 * math.pi * i / n for i in range(n))]


def starburst(cx, cy, r_out, r_in, spikes, rot=0.0):
    pts = []
    for i in range(spikes * 2):
        r = r_out if i % 2 == 0 else r_in
        t = rot + math.pi * i / spikes
        pts.append((cx + r * math.cos(t), cy + r * math.sin(t) * 0.82))
    return pts


# ---------------------------------------------------------------- texture
def puff(c, cx, cy, r):
    """One stuffing puff: shadow cluster + bright cluster on top."""
    blobs = [(0, 0, 1.0), (-0.62, 0.18, 0.66), (0.62, 0.18, 0.66),
             (-0.34, -0.34, 0.62), (0.36, -0.32, 0.6), (0, 0.34, 0.72)]
    for dx, dy, s in blobs:
        c.circle(cx + dx * r, cy + dy * r + r * 0.16, r * s, FLUFF_S)
    for dx, dy, s in blobs:
        c.circle(cx + dx * r, cy + dy * r, r * s * 0.94, FLUFF)
    c.arc(cx, cy + r * 0.1, r * 0.55, r * 0.4, 0.25, 1.5, 3.5, FLUFF_S)


def fluff_field(c, cx, cy, spread_x, spread_y, count, rmin, rmax):
    items = []
    for _ in range(count):
        x = cx + rng.gauss(0, spread_x)
        y = cy + rng.gauss(0, spread_y)
        items.append((y, x, rng.uniform(rmin, rmax)))
    for y, x, r in sorted(items):       # back-to-front
        puff(c, x, y, r)


def fur(c, cx, cy, rx, ry, count, colors, length=16):
    for _ in range(count):
        t = rng.uniform(0, 2 * math.pi)
        d = math.sqrt(rng.uniform(0, 0.92))
        x = cx + rx * d * math.cos(t)
        y = cy + ry * d * math.sin(t)
        ang = math.pi / 2 + rng.gauss(0, 0.45)   # strokes flow downward
        ln = rng.uniform(length * 0.5, length)
        c.line((x, y), (x + ln * math.cos(ang), y + ln * math.sin(ang)),
               3.2, rng.choice(colors))


def sparkle(c, cx, cy, r, color=YELLOW):
    c.polygon([(cx, cy - r), (cx + r * 0.22, cy - r * 0.22), (cx + r, cy),
               (cx + r * 0.22, cy + r * 0.22), (cx, cy + r),
               (cx - r * 0.22, cy + r * 0.22), (cx - r, cy),
               (cx - r * 0.22, cy - r * 0.22)], color)


# ---------------------------------------------------------------- text
GLYPHS = {
    'I': [[(0.5, 0), (0.5, 1)], [(0.15, 0), (0.85, 0)], [(0.15, 1), (0.85, 1)]],
    'M': [[(0, 1), (0, 0), (0.5, 0.58), (1, 0), (1, 1)]],
    'A': [[(0, 1), (0.5, 0), (1, 1)], [(0.24, 0.66), (0.76, 0.66)]],
    'D': [[(0.05, 0), (0.05, 1)],
          [(0.05, 0), (0.55, 0.04), (0.92, 0.28), (0.92, 0.72),
           (0.55, 0.96), (0.05, 1)]],
    'E': [[(0.88, 0), (0.05, 0), (0.05, 1), (0.88, 1)],
          [(0.05, 0.5), (0.66, 0.5)]],
    'S': [[(0.88, 0.16), (0.62, 0.02), (0.3, 0.06), (0.14, 0.24),
           (0.24, 0.42), (0.62, 0.52), (0.86, 0.64), (0.84, 0.86),
           (0.55, 1.0), (0.22, 0.96), (0.1, 0.82)]],
    'W': [[(0, 0), (0.24, 1), (0.5, 0.34), (0.76, 1), (1, 0)]],
    'T': [[(0, 0), (1, 0)], [(0.5, 0), (0.5, 1)]],
    'R': [[(0.05, 1), (0.05, 0), (0.62, 0), (0.9, 0.2), (0.62, 0.48),
           (0.05, 0.48)], [(0.52, 0.48), (0.94, 1)]],
    '!': [[(0.5, 0), (0.5, 0.68)]],
}


def draw_text(c, text, cx, cy, height, color, width):
    lw = height * 0.74
    gap = height * 0.30
    total = len(text) * lw + (len(text) - 1) * gap
    x = cx - total / 2.0
    for ch in text:
        if ch != ' ':
            for stroke in GLYPHS[ch]:
                pts = [(x + px * lw, cy - height / 2.0 + py * height)
                       for px, py in stroke]
                c.polyline(pts, width, color)
            if ch == '!':
                c.circle(x + lw / 2.0, cy + height * 0.42, width * 0.62, color)
        x += lw + gap


# ---------------------------------------------------------------- scene
def build():
    c = Canvas()

    # wall + wallpaper dots
    for yy in range(0, 760):
        t = yy / 760.0
        col = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                    for i in range(3))
        c.rect(0, yy, W, yy + 1, col)
    for gy in range(46, 740, 74):
        for gx in range(40 + (gy // 74 % 2) * 37, 1024, 74):
            c.circle(gx, gy, 5, (238, 196, 146))

    # crooked picture frames (the explosion shook them)
    for (fx, fy, rot) in [(118, 268, -9), (906, 262, 11)]:
        frame = rot_ellipse_pts(fx, fy, 62, 78, rot, 4)
        # rotate a rectangle properly
        a = math.radians(rot)
        rect = [(-58, -74), (58, -74), (58, 74), (-58, 74)]
        frame = [(fx + x * math.cos(a) - y * math.sin(a),
                  fy + x * math.sin(a) + y * math.cos(a)) for x, y in rect]
        c.polygon(frame, INK)
        inner = [(fx + x * 0.82 * math.cos(a) - y * 0.86 * math.sin(a),
                  fy + x * 0.82 * math.sin(a) + y * 0.86 * math.cos(a))
                 for x, y in rect]
        c.polygon(inner, (196, 228, 232))
        c.circle(fx - 18, fy - 30, 16, YELLOW)          # wonky sun
        c.polygon([(fx - 44, fy + 56), (fx - 6, fy + 6),
                   (fx + 24, fy + 56)], (110, 176, 120))

    # floor + planks + rug
    c.rect(0, 756, W, H, FLOOR)
    for yy in range(792, 1024, 46):
        c.rect(0, yy, W, yy + 4, FLOOR_D)
    for xx in range(90, 1024, 210):
        c.rect(xx, 756, xx + 4, H, FLOOR_D)
    c.ellipse(512, 946, 452, 96, (148, 52, 58))
    c.ellipse(512, 946, 452, 96, (148, 52, 58))
    c.ellipse(512, 940, 424, 84, (172, 66, 66))
    c.ellipse(512, 936, 380, 70, (188, 82, 76))

    # ------------------------------------------------ exploded sofa
    c.ellipse(512, 806, 470, 58, (120, 70, 44))        # shadow
    c.rrect(58, 322, 966, 712, 64, INK)
    c.rrect(68, 332, 956, 702, 58, SOFA)
    # back cushions
    for i, x0 in enumerate([92, 372, 652]):
        c.rrect(x0, 356, x0 + 256, 640, 42, SOFA_L if i == 1 else SOFA)
        c.rrect(x0 + 14, 370, x0 + 242, 626, 36,
                SOFA if i == 1 else (38, 134, 140))
    # fabric weave dots on sofa
    for _ in range(900):
        x = rng.uniform(84, 940)
        y = rng.uniform(348, 690)
        c.circle(x, y, 2.4, SOFA_D if rng.random() < 0.5 else SOFA_L)
    # torn starbursts with stuffing bursting out (left + right cushions)
    for (tx, ty, tr) in [(212, 470, 108), (812, 458, 118), (512, 392, 74)]:
        c.polygon(starburst(tx, ty, tr, tr * 0.52, 9, rng.uniform(0, 3)), INK)
        c.polygon(starburst(tx, ty, tr * 0.9, tr * 0.46, 9, 0.2), FLUFF)
        fluff_field(c, tx, ty, tr * 0.42, tr * 0.3, 7, 20, 38)
    # seat cushions, one flipped onto the floor
    c.rrect(120, 636, 470, 736, 34, INK)
    c.rrect(128, 644, 462, 728, 30, SOFA_L)
    c.rrect(554, 636, 904, 736, 34, INK)
    c.rrect(562, 644, 896, 728, 30, SOFA_L)
    # armrests
    for ax in (52, 852):
        c.rrect(ax, 512, ax + 120, 782, 48, INK)
        c.rrect(ax + 9, 521, ax + 111, 773, 42, SOFA)
        c.ellipse(ax + 60, 540, 46, 26, SOFA_L)
    # stuffing spilling over the seat
    fluff_field(c, 250, 690, 120, 26, 10, 22, 42)
    fluff_field(c, 782, 686, 120, 26, 10, 22, 42)
    fluff_field(c, 512, 716, 200, 22, 8, 20, 36)
    # a sprung spring, because of course
    pts = [(150 + i * 9, 612 + (26 if i % 2 else -6)) for i in range(9)]
    c.polyline(pts, 7, (150, 156, 166))

    # ------------------------------------------------ the dog (sitting)
    # tail sweeping out to the right, fluff on the tip
    c.arc(700, 856, 190, 74, -0.5, 0.85, 58, INK)
    c.arc(700, 856, 190, 74, -0.5, 0.85, 46, GOLD_D)
    c.arc(700, 852, 190, 74, -0.5, 0.85, 30, GOLD)
    puff(c, 884, 812, 34)
    # haunches + torso
    c.ellipse(356, 812, 128, 118, INK)
    c.ellipse(668, 812, 128, 118, INK)
    c.ellipse(356, 806, 118, 108, GOLD)
    c.ellipse(668, 806, 118, 108, GOLD)
    torso = [(372, 520), (652, 520), (700, 856), (324, 856)]
    c.polygon([(x + (14 if x > 512 else -14), y) for x, y in torso], INK)
    c.polygon(torso, GOLD)
    c.ellipse(512, 700, 150, 190, GOLD_L)              # chest
    fur(c, 512, 700, 210, 190, 420, [GOLD_D, GOLD_L, GOLD], 18)
    fur(c, 356, 806, 105, 95, 130, [GOLD_D, GOLD_L], 15)
    fur(c, 668, 806, 105, 95, 130, [GOLD_D, GOLD_L], 15)

    # ears (behind head)
    for (ex, rot) in [(348, 24), (676, -24)]:
        c.polygon(rot_ellipse_pts(ex, 452, 72, 150, rot), INK)
        c.polygon(rot_ellipse_pts(ex, 452, 62, 140, rot), EAR)
        fur(c, ex, 470, 44, 110, 90, [GOLD_D, (150, 86, 36)], 15)
    # head
    c.ellipse(512, 408, 196, 172, INK)
    c.ellipse(512, 408, 186, 162, GOLD)
    c.ellipse(512, 338, 150, 92, GOLD_L)               # forehead light
    fur(c, 512, 392, 168, 142, 380, [GOLD_D, GOLD_L, GOLD], 14)
    # muzzle
    c.ellipse(512, 486, 112, 78, INK)
    c.ellipse(512, 482, 104, 71, CREAM)
    c.ellipse(512, 448, 46, 32, NOSE)
    c.ellipse(496, 437, 15, 9, (120, 96, 90))          # nose shine
    c.line((512, 478), (512, 502), 7, INK)
    c.arc(478, 492, 36, 26, 0.15, 1.65, 8, INK)        # smug grin
    c.arc(546, 492, 36, 26, 1.49, 2.99, 8, INK)
    c.ellipse(512, 528, 30, 20, PINK)                  # tongue tip
    c.line((512, 514), (512, 540), 4, (214, 96, 108))
    # eyes: half-lidded, looking down at the viewer, very pleased
    for ex in (436, 588):
        c.ellipse(ex, 398, 40, 44, WHITE)
        c.ellipse(ex, 406, 21, 25, (58, 36, 26))
        c.circle(ex - 7, 396, 7, WHITE)
        c.arc(ex, 392, 42, 40, math.pi * 1.08, math.pi * 1.92, 13, GOLD_D)
        c.arc(ex, 384, 46, 34, math.pi * 1.15, math.pi * 1.85, 8, INK)
    # raised proud brows + blush
    c.arc(436, 330, 44, 22, math.pi * 1.12, math.pi * 1.88, 9, GOLD_D)
    c.arc(588, 330, 44, 22, math.pi * 1.12, math.pi * 1.88, 9, GOLD_D)
    c.ellipse(392, 468, 34, 18, (246, 168, 138))
    c.ellipse(632, 468, 34, 18, (246, 168, 138))
    puff(c, 628, 272, 30)                              # one puff on the head
    puff(c, 356, 300, 22)

    # ------------------------------------------------ THE SWEATER
    # knitting needles first (behind the garment, tips up-out)
    c.line((352, 640), (238, 452), 13, INK)
    c.line((352, 640), (238, 452), 8, WOOD)
    c.circle(232, 444, 17, INK)
    c.circle(232, 444, 12, RED)
    c.line((672, 640), (786, 452), 13, INK)
    c.line((672, 640), (786, 452), 8, WOOD)
    c.circle(792, 444, 17, INK)
    c.circle(792, 444, 12, RED)

    sweater = [(386, 596), (638, 596),          # shoulders
               (742, 664), (700, 756),          # right sleeve out/down
               (640, 724), (640, 826),          # right side + hem
               (384, 826), (384, 724),          # hem + left side
               (324, 756), (282, 664)]          # left sleeve
    cx_s, cy_s = 512, 711
    c.polygon([(cx_s + (x - cx_s) * 1.045, cy_s + (y - cy_s) * 1.04)
               for x, y in sweater], INK)
    c.polygon(sweater, RED)
    # knit stitches: rows of little V's on the body
    for row_y in range(636, 806, 26):
        for col_x in range(402, 626, 26):
            c.polyline([(col_x - 8, row_y - 7), (col_x, row_y + 7),
                        (col_x + 8, row_y - 7)], 4.5,
                       RED_D if (row_y // 26 + col_x // 26) % 2 else RED_L)
    # sleeve shading + cuffs
    c.polygon([(640, 724), (700, 756), (742, 664), (700, 640)], RED_D)
    c.polygon([(384, 724), (324, 756), (282, 664), (324, 640)], RED_D)
    c.line((330, 742), (292, 668), 20, CREAM)
    c.line((694, 742), (732, 668), 20, CREAM)
    # ribbed collar + hem
    c.arc(512, 600, 74, 34, 0.1, math.pi - 0.1, 26, CREAM)
    for hx in range(396, 632, 18):
        c.line((hx, 792), (hx, 822), 6, RED_D)
    c.rect(384, 788, 640, 796, RED_D)
    # cream heart on the chest
    c.circle(484, 688, 30, CREAM)
    c.circle(540, 688, 30, CREAM)
    c.polygon([(456, 700), (568, 700), (512, 770)], CREAM)
    # loose yarn tail from the hem, ending in a fluff ball
    c.polyline([(612, 826), (648, 862), (622, 892), (664, 910)], 6, RED)
    puff(c, 688, 916, 26)

    # front legs + paws gripping the needles
    for (sx, px) in [(392, 352), (632, 672)]:
        c.line((sx, 600), (px, 648), 74, INK)
        c.line((sx, 600), (px, 648), 60, GOLD)
        fur(c, (sx + px) / 2, 624, 26, 26, 40, [GOLD_D, GOLD_L], 12)
        c.ellipse(px, 652, 44, 36, INK)
        c.ellipse(px, 650, 37, 30, GOLD_L)
        for toe in (-18, 0, 18):
            c.line((px + toe, 632), (px + toe, 650), 5, GOLD_D)
    # hind paws
    for px in (352, 672):
        c.ellipse(px, 918, 72, 40, INK)
        c.ellipse(px, 914, 64, 34, GOLD_L)
        for toe in (-30, 0, 30):
            c.line((px + toe, 892), (px + toe, 914), 6, GOLD_D)

    # yarn balls (one red, one made of pure stuffing) + strands
    for (bx, by, col, dark) in [(196, 884, RED, RED_D),
                                (836, 896, FLUFF, FLUFF_S)]:
        c.circle(bx, by, 56, INK)
        c.circle(bx, by, 49, col)
        for k in range(5):
            c.arc(bx, by, 44 - k * 3, 30 - k * 2,
                  rng.uniform(0, 3), rng.uniform(3.4, 6), 5, dark)
    c.polyline([(232, 452), (196, 620), (216, 790), (196, 840)], 5, RED)
    c.polyline([(792, 452), (838, 640), (816, 800), (836, 852)], 5, FLUFF_S)

    # ------------------------------------------------ foreground fluff
    fluff_field(c, 170, 952, 130, 40, 14, 26, 54)
    fluff_field(c, 862, 958, 130, 40, 14, 26, 54)
    fluff_field(c, 512, 986, 260, 26, 12, 24, 48)
    fluff_field(c, 118, 806, 60, 60, 8, 22, 44)
    fluff_field(c, 912, 800, 60, 60, 8, 22, 44)
    # stray puffs still floating in the air
    for (fx, fy, fr) in [(150, 392, 26), (884, 380, 30), (238, 252, 20),
                         (796, 238, 22), (120, 560, 24), (916, 572, 26)]:
        puff(c, fx, fy, fr)
    # proud sparkles around the sweater
    for (sx, sy, sr) in [(268, 596, 26), (758, 592, 26), (512, 852, 22),
                         (306, 806, 18), (722, 812, 18)]:
        sparkle(c, sx, sy, sr)

    # ------------------------------------------------ speech bubble
    c.polygon([(648, 168), (706, 168), (640, 262)], INK)   # tail outline
    c.polygon([(652, 166), (698, 166), (644, 250)], WHITE)
    c.rrect(96, 26, 928, 196, 56, INK)
    c.rrect(106, 36, 918, 186, 48, WHITE)
    draw_text(c, "I MADE A", 512, 84, 62, INK, 15)
    draw_text(c, "SWEATER!", 512, 152, 62, RED_D, 15)

    # whisper of painterly grain — just enough to break flat fills,
    # sparse and pale so the cartoon stays clean and the PNG stays light
    for _ in range(3200):
        x = rng.uniform(0, W)
        y = rng.uniform(0, H)
        c.circle(x, y, rng.uniform(0.8, 1.6),
                 (255, 248, 236) if rng.random() < 0.6 else (214, 186, 158))

    return c.downsample()


# ---------------------------------------------------------------- PNG out
def write_png(path, rgb):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(1)                       # Sub filter
        row = rgb[y * stride:(y + 1) * stride]
        prev = bytearray(3)
        enc = bytearray(stride)
        for i, v in enumerate(row):
            enc[i] = (v - prev[i % 3]) & 0xFF
            prev[i % 3] = v
        raw += enc

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    rgb = build()
    n1 = write_png("entry.png", rgb)
    n2 = write_png("preview.png", rgb)
    print(f"entry.png {W}x{H} {n1} bytes; preview.png {n2} bytes")


if __name__ == "__main__":
    main()
