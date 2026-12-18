"""Sofa Fluff Denial v3 — "The Witness".

A golden retriever sits proudly in the middle of an exploded sofa cushion,
chin up, wearing the stuffing like a powdered wig, glancing sideways with
maximum innocence. On the armrest, the household cat points one accusing
paw straight at him. The evidence is everywhere; the denial is total.

Pure-stdlib drawing on a 2048x2048 canvas, downsampled to 1024x1024.
Writes entry.png into $MAKEFUN_OUTPUT_DIR only.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stdlib_draw as sd

W = H = 2048

# ---------------------------------------------------------------- palette
WALL_TOP = (250, 238, 214)
WALL_BOT = (238, 214, 178)
FLOOR_TOP = (176, 128, 84)
FLOOR_BOT = (138, 94, 58)
RUG = (168, 74, 66)
RUG_DARK = (132, 52, 50)
RUG_CREAM = (240, 214, 170)
TEAL = (38, 122, 124)
TEAL_LIGHT = (62, 152, 150)
TEAL_DARK = (24, 88, 94)
TEAL_DEEP = (16, 58, 66)
MUSTARD = (224, 164, 62)
MUSTARD_DARK = (186, 128, 40)
FLUFF = (255, 252, 244)
FLUFF_SHADE = (226, 220, 204)
FLUFF_LINE = (196, 192, 178)
GOLD = (232, 168, 78)
GOLD_LIGHT = (246, 196, 110)
GOLD_DARK = (198, 128, 52)
GOLD_DEEP = (164, 100, 38)
CREAM = (252, 234, 196)
BROWN = (84, 52, 34)
DARK = (46, 34, 28)
PINK = (240, 150, 150)
RED = (198, 62, 56)
CAT = (128, 134, 146)
CAT_LIGHT = (168, 174, 186)
CAT_DARK = (92, 98, 112)
CAT_CREAM = (226, 228, 232)
GREEN = (96, 150, 92)


def fluff_cluster(cv, cx, cy, s, seed, shadow=True):
    """One billowing pile of cushion stuffing: shaded base, white lobes,
    little curl strokes so it reads as cotton, not snowballs."""
    rng = sd.LCG(seed)
    if shadow:
        cv.ellipse(cx + int(0.10 * s), cy + int(0.42 * s),
                   int(1.05 * s), int(0.34 * s), FLUFF_SHADE)
    lobes = [(-0.85, 0.18, 0.62), (-0.45, -0.22, 0.78), (0.0, -0.42, 0.92),
             (0.48, -0.20, 0.80), (0.88, 0.20, 0.60), (-0.25, 0.28, 0.72),
             (0.30, 0.30, 0.70)]
    for dx, dy, r in lobes:
        jx = rng.uniform(-0.06, 0.06)
        cv.ellipse(int(cx + (dx + jx) * s), int(cy + dy * s + 0.10 * s),
                   int(r * s), int(r * 0.82 * s), FLUFF_SHADE)
    for dx, dy, r in lobes:
        jx = rng.uniform(-0.06, 0.06)
        cv.ellipse(int(cx + (dx + jx) * s), int(cy + dy * s),
                   int(r * s), int(r * 0.82 * s), FLUFF)
    # cotton curls
    for _ in range(7):
        x = int(cx + rng.uniform(-0.95, 0.95) * s)
        y = int(cy + rng.uniform(-0.55, 0.35) * s)
        r = int(rng.uniform(0.10, 0.20) * s)
        cv.arc(x, y, r, int(r * 0.8), rng.uniform(0, 180),
               rng.uniform(200, 340), FLUFF_LINE, max(3, int(0.035 * s)))


def fluff_bit(cv, cx, cy, s, seed):
    """A single drifting tuft stuck on fur / floating in the air."""
    rng = sd.LCG(seed)
    for dx, dy, r in ((-0.5, 0.15, 0.55), (0.0, -0.25, 0.75),
                      (0.55, 0.15, 0.55), (0.05, 0.3, 0.6)):
        cv.ellipse(int(cx + dx * s), int(cy + dy * s),
                   int(r * s), int(r * 0.8 * s), FLUFF)
    cv.arc(cx, cy, int(0.34 * s), int(0.26 * s), 20, 300,
           FLUFF_LINE, max(3, int(0.07 * s)))


def dashed(cv, x0, y0, x1, y1, color, width=6, dash=26, gap=20):
    length = math.hypot(x1 - x0, y1 - y0)
    if length == 0:
        return
    ux, uy = (x1 - x0) / length, (y1 - y0) / length
    t = 0.0
    while t < length:
        t2 = min(length, t + dash)
        cv.thick_line(x0 + ux * t, y0 + uy * t, x0 + ux * t2, y0 + uy * t2,
                      color, width)
        t += dash + gap


def torn_hole(cv, cx, cy, rx, ry, seed):
    """A ripped cushion wound: dark interior, jagged fabric flaps,
    stuffing bursting out of it."""
    rng = sd.LCG(seed)
    pts = []
    for i in range(14):
        a = 2 * math.pi * i / 14
        rr = rng.uniform(0.72, 1.12)
        pts.append((cx + rx * rr * math.cos(a), cy + ry * rr * math.sin(a)))
    cv.polygon(pts, TEAL_DEEP)
    inner = [(cx + (x - cx) * 0.72, cy + (y - cy) * 0.72) for x, y in pts]
    cv.polygon(inner, (10, 38, 44))
    # fabric flaps peeling back
    for ang in (200, 250, 300, 340, 20):
        a = math.radians(ang)
        bx, by = cx + rx * 0.95 * math.cos(a), cy + ry * 0.95 * math.sin(a)
        tx, ty = cx + rx * 1.45 * math.cos(a), cy + ry * 1.5 * math.sin(a)
        px, py = -math.sin(a) * rx * 0.34, math.cos(a) * ry * 0.34
        cv.polygon([(bx - px, by - py), (bx + px, by + py), (tx, ty)],
                   TEAL_LIGHT)
    fluff_cluster(cv, cx, cy - int(ry * 0.25), int(rx * 0.62), seed + 5)


def draw_room(cv):
    # wall + floor
    wall_stops = [(0.0, WALL_TOP), (1.0, WALL_BOT)]
    sd.vgrad(cv, 0, 0, W, 1460, wall_stops)
    floor_stops = [(0.0, FLOOR_TOP), (1.0, FLOOR_BOT)]
    sd.vgrad(cv, 0, 1460, W, H, floor_stops)
    # skirting board
    cv.rect(0, 1418, W, 1462, (226, 200, 162))
    cv.rect(0, 1418, W, 1430, (240, 220, 186))
    # wall panelling lines
    for x in (300, 760, 1220, 1680):
        cv.rect(x, 90, x + 8, 1380, (232, 208, 172))
    cv.rect(0, 90, W, 98, (232, 208, 172))
    # floor planks + grain
    rng = sd.LCG(4242)
    for i, y in enumerate(range(1520, 2048, 92)):
        cv.rect(0, y, W, y + 7, sd.shade(FLOOR_BOT, 0.82))
        for _ in range(9):
            x = rng.randint(0, 1900)
            ln = rng.randint(90, 320)
            yy = y + rng.randint(16, 76)
            cv.thick_line(x, yy, x + ln, yy + rng.randint(-4, 4),
                          sd.mix(FLOOR_TOP, FLOOR_BOT, 0.55), 5)
    for x in range(140, 2048, 360):
        cv.rect(x, 1462, x + 7, H, sd.shade(FLOOR_BOT, 0.88))

    # window, left, with curtains and daylight
    sd.radial_glow(cv, 330, 470, 560, 560, (255, 246, 214),
                   lambda y: sd.vgrad_color(wall_stops, y, 0, 1460),
                   inner=0.25, outer=1.0)
    cv.rounded_rect(120, 170, 540, 800, 26, (146, 104, 70),
                    outline=(110, 76, 48), ow=8)
    sd.vgrad(cv, 148, 198, 512, 772,
             [(0.0, (196, 226, 240)), (0.7, (238, 244, 226)),
              (1.0, (250, 238, 196))])
    cv.ellipse(420, 320, 62, 62, (255, 226, 130))
    sd.cloud(cv, 270, 330, 52, (255, 255, 252), (214, 228, 234))
    sd.cloud(cv, 430, 520, 40, (255, 255, 252), (214, 228, 234))
    cv.rect(322, 198, 338, 772, (146, 104, 70))
    cv.rect(148, 472, 512, 488, (146, 104, 70))
    # curtains
    for x0, flip in ((96, 1), (470, -1)):
        for k in range(5):
            x = x0 + flip * k * 26
            cv.rounded_rect(min(x, x + 44), 140, max(x, x + 44), 850, 20,
                            sd.mix((196, 96, 84), (150, 62, 56), k / 4.0))
    cv.rect(80, 128, 580, 150, (110, 76, 48))
    cv.ellipse(76, 139, 22, 22, (196, 150, 80))
    cv.ellipse(584, 139, 22, 22, (196, 150, 80))
    # plant on the sill
    cv.polygon([(238, 800), (322, 800), (306, 884), (254, 884)],
               (178, 92, 62))
    cv.rect(232, 786, 328, 806, (150, 72, 48))
    for ang, ln in ((-70, 150), (-40, 190), (-12, 210), (18, 185),
                    (48, 150), (75, 120)):
        a = math.radians(ang - 90)
        ex, ey = 280 + ln * math.cos(a), 790 + ln * math.sin(a)
        sd.bezier(cv, (280, 790),
                  (280 + ln * 0.4 * math.cos(a), 790 + ln * 0.55 * math.sin(a)),
                  (ex - 30 * math.cos(a), ey + 26), (ex, ey), GREEN, 13)
        cv.rotated_ellipse(int(ex), int(ey), 44, 20, ang,
                           sd.tint(GREEN, 0.25))

    # crooked picture frame, right wall: the sofa in happier days
    cx, cy, tilt = 1690, 400, -0.09
    def rot(x, y):
        dx, dy = x - cx, y - cy
        return (cx + dx * math.cos(tilt) - dy * math.sin(tilt),
                cy + dx * math.sin(tilt) + dy * math.cos(tilt))
    frame = [rot(1460, 220), rot(1920, 220), rot(1920, 580), rot(1460, 580)]
    cv.polygon(frame, (146, 104, 70))
    inner = [rot(1492, 252), rot(1888, 252), rot(1888, 548), rot(1492, 548)]
    cv.polygon(inner, (244, 236, 214))
    # tiny intact sofa + tiny innocent dog inside the portrait
    sx, sy = rot(1690, 470)
    cv.rounded_rect(int(sx - 150), int(sy - 110), int(sx + 150),
                    int(sy + 40), 34, TEAL)
    cv.rounded_rect(int(sx - 185), int(sy - 50), int(sx - 120),
                    int(sy + 60), 26, TEAL_DARK)
    cv.rounded_rect(int(sx + 120), int(sy - 50), int(sx + 185),
                    int(sy + 60), 26, TEAL_DARK)
    cv.ellipse(int(sx), int(sy - 60), 52, 48, GOLD)
    cv.ellipse(int(sx - 56), int(sy - 48), 20, 36, GOLD_DARK)
    cv.ellipse(int(sx + 56), int(sy - 48), 20, 36, GOLD_DARK)
    cv.ellipse(int(sx - 18), int(sy - 68), 7, 9, DARK)
    cv.ellipse(int(sx + 18), int(sy - 68), 7, 9, DARK)
    cv.ellipse(int(sx), int(sy - 38), 14, 10, BROWN)
    # wall clock above sofa centre-left
    cv.ellipse(880, 300, 118, 118, (250, 246, 236),
               outline=(146, 104, 70), ow=16)
    for i in range(12):
        a = math.pi * i / 6
        cv.thick_line(880 + 88 * math.cos(a), 300 + 88 * math.sin(a),
                      880 + 102 * math.cos(a), 300 + 102 * math.sin(a),
                      BROWN, 8)
    cv.thick_line(880, 300, 880, 226, DARK, 13)
    cv.thick_line(880, 300, 946, 330, DARK, 13)
    cv.ellipse(880, 300, 14, 14, RED)
    # small shelf with books, centre-right wall
    cv.rect(1120, 640, 1420, 664, (146, 104, 70))
    book_cols = [(178, 84, 72), (84, 124, 150), (222, 178, 92),
                 (110, 156, 104), (150, 104, 160)]
    bx = 1140
    for i, col in enumerate(book_cols):
        bh = 150 + (i % 3) * 26
        cv.rounded_rect(bx, 640 - bh, bx + 46, 640, 6, col)
        cv.rect(bx + 6, 640 - bh + 22, bx + 40, 640 - bh + 34,
                sd.tint(col, 0.45))
        bx += 56

    # rug: layered ovals with a diamond border pattern
    cv.ellipse(1024, 1820, 940, 300, RUG_DARK)
    cv.ellipse(1024, 1812, 905, 282, RUG)
    cv.ellipse(1024, 1806, 760, 228, sd.tint(RUG, 0.14))
    for i in range(28):
        a = 2 * math.pi * i / 28
        x = 1024 + 838 * math.cos(a)
        y = 1810 + 256 * math.sin(a)
        if y < 1600:
            continue
        cv.polygon([(x, y - 22), (x + 22, y), (x, y + 22), (x - 22, y)],
                   RUG_CREAM)
    rng2 = sd.LCG(99)
    for _ in range(260):
        x = rng2.randint(220, 1830)
        y = rng2.randint(1620, 2020)
        if ((x - 1024) / 760.0) ** 2 + ((y - 1806) / 228.0) ** 2 < 1.0:
            cv.ellipse(x, y, rng2.randint(3, 7), rng2.randint(2, 4),
                       sd.mix(RUG, RUG_CREAM, 0.35))


def draw_sofa(cv):
    floor_stops = [(0.0, FLOOR_TOP), (1.0, FLOOR_BOT)]
    sd.soft_shadow(cv, 1024, 1580, 860, 120, 30, 60, (70, 44, 30), 0.35,
                   lambda y: sd.vgrad_color(floor_stops, y, 1460, 2048))
    # legs
    for x in (330, 1660):
        cv.polygon([(x, 1500), (x + 56, 1500), (x + 44, 1606),
                    (x + 10, 1606)], (110, 76, 48))
    # backrest
    cv.rounded_rect(300, 720, 1760, 1300, 110, TEAL_DARK)
    cv.grad_rect(330, 745, 1730, 1290, TEAL_LIGHT, TEAL)
    cv.rounded_rect(330, 745, 1730, 1290, 95, TEAL)
    cv.grad_rect(360, 770, 1700, 1260, TEAL_LIGHT, TEAL)
    # back cushions (three), seams + buttons + stitching
    for i, x0 in enumerate((380, 820, 1260)):
        x1 = x0 + 410
        cv.rounded_rect(x0, 790, x1, 1240, 70,
                        sd.mix(TEAL, TEAL_LIGHT, 0.35 if i == 1 else 0.12),
                        outline=TEAL_DARK, ow=7)
        dashed(cv, x0 + 34, 824, x1 - 34, 824, sd.tint(TEAL, 0.5), 6)
        dashed(cv, x0 + 34, 1206, x1 - 34, 1206, sd.tint(TEAL, 0.5), 6)
        for bx in (x0 + 110, x0 + 205, x0 + 300):
            for by in (930, 1090):
                cv.ellipse(bx, by, 15, 15, TEAL_DEEP)
                cv.ellipse(bx - 4, by - 4, 6, 6, TEAL_LIGHT)
    # seat cushions
    for x0 in (400, 850, 1300):
        cv.rounded_rect(x0, 1230, x0 + 420, 1420, 56, TEAL,
                        outline=TEAL_DARK, ow=7)
        cv.rounded_rect(x0 + 24, 1252, x0 + 396, 1330, 40,
                        sd.mix(TEAL, TEAL_LIGHT, 0.4))
    # base
    cv.rounded_rect(330, 1400, 1730, 1540, 44, TEAL_DARK)
    dashed(cv, 380, 1470, 1680, 1470, sd.tint(TEAL, 0.45), 6)
    # arms (right arm carries the cat)
    cv.rounded_rect(210, 980, 470, 1520, 90, TEAL_DARK)
    cv.rounded_rect(238, 1006, 442, 1496, 76, TEAL)
    cv.ellipse(340, 1040, 104, 62, TEAL_LIGHT)
    cv.rounded_rect(1590, 980, 1850, 1520, 90, TEAL_DARK)
    cv.rounded_rect(1618, 1006, 1822, 1496, 76, TEAL)
    cv.ellipse(1720, 1040, 104, 62, TEAL_LIGHT)
    # the crime scene: two ripped wounds in the back cushions, placed in
    # the strips of sofa the dog does not cover
    torn_hole(cv, 438, 946, 112, 150, 11)
    torn_hole(cv, 1446, 892, 92, 126, 23)
    # stuffing spilling over the seat
    fluff_cluster(cv, 520, 1330, 150, 31)
    fluff_cluster(cv, 1520, 1300, 132, 37)
    fluff_cluster(cv, 340, 1130, 92, 41)
    # one surviving throw pillow, mustard, slumped on the left seat
    cv.rotated_ellipse(610, 1246, 150, 118, -14, MUSTARD,
                       outline=MUSTARD_DARK, ow=7)
    cv.rotated_ellipse(610, 1230, 118, 86, -14, sd.tint(MUSTARD, 0.18))
    cv.ellipse(610, 1246, 16, 16, MUSTARD_DARK)
    dashed(cv, 492, 1180, 728, 1312, sd.tint(MUSTARD, 0.55), 6)


def draw_dog(cv):
    rug_base = lambda y: sd.mix(RUG, RUG_DARK, 0.4)
    sd.soft_shadow(cv, 980, 1760, 520, 110, 26, 46, (80, 36, 34), 0.38,
                   rug_base)
    # tail sweeping out to the right, stuffing stuck to the tip
    sd.bezier(cv, (1320, 1520), (1560, 1560), (1660, 1660), (1580, 1760),
              GOLD_DARK, 150)
    sd.bezier(cv, (1340, 1500), (1540, 1540), (1620, 1630), (1560, 1720),
              GOLD, 92)
    sd.bezier(cv, (1360, 1490), (1500, 1520), (1570, 1590), (1520, 1670),
              GOLD_LIGHT, 44)
    # hind legs + paws planted wide, king of the fluff
    cv.rotated_ellipse(600, 1560, 210, 150, 32, GOLD,
                       outline=GOLD_DEEP, ow=6)
    cv.rotated_ellipse(1360, 1560, 210, 150, -32, GOLD,
                       outline=GOLD_DEEP, ow=6)
    cv.ellipse(520, 1706, 128, 66, GOLD_LIGHT, outline=GOLD_DEEP, ow=6)
    cv.ellipse(1440, 1706, 128, 66, GOLD_LIGHT, outline=GOLD_DEEP, ow=6)
    for px in (520, 1440):
        for dx in (-46, 0, 46):
            cv.thick_line(px + dx, 1668, px + dx, 1712, GOLD_DEEP, 9)
    # body
    cv.grad_ellipse(980, 1340, 440, 470, GOLD_LIGHT, GOLD_DARK,
                    outline=GOLD_DEEP, ow=7)
    # chest bib
    cv.grad_ellipse(980, 1420, 262, 348, CREAM, sd.shade(CREAM, 0.88))
    for i in range(6):
        y = 1200 + i * 74
        cv.arc(980, y, 120 - i * 6, 62, 25, 155, sd.shade(CREAM, 0.8), 8)
    # front legs straight and proud
    for x0 in (792, 1062):
        cv.rounded_rect(x0, 1300, x0 + 118, 1700, 52, GOLD,
                        outline=GOLD_DEEP, ow=6)
        cv.rounded_rect(x0 + 16, 1320, x0 + 58, 1660, 20, GOLD_LIGHT)
        cv.ellipse(x0 + 59, 1718, 98, 58, GOLD_LIGHT,
                   outline=GOLD_DEEP, ow=6)
        for dx in (-38, 0, 38):
            cv.thick_line(x0 + 59 + dx, 1688, x0 + 59 + dx, 1726,
                          GOLD_DEEP, 9)
    # collar + tag
    cv.polygon([(760, 1064), (1200, 1064), (1168, 1146), (792, 1146)], RED)
    cv.polygon([(760, 1064), (1200, 1064), (1192, 1092), (768, 1092)],
               sd.tint(RED, 0.3))
    for x in range(820, 1160, 56):
        cv.ellipse(x, 1106, 10, 10, (250, 220, 150))
    cv.ellipse(980, 1176, 44, 44, (244, 196, 84), outline=(186, 138, 44),
               ow=7)
    sd.sparkle(cv, 980, 1176, 20, (255, 240, 190))

    # ears (behind head)
    cv.rotated_ellipse(648, 830, 138, 278, 16, GOLD_DARK,
                       outline=GOLD_DEEP, ow=6)
    cv.rotated_ellipse(1312, 830, 138, 278, -16, GOLD_DARK,
                       outline=GOLD_DEEP, ow=6)
    cv.rotated_ellipse(664, 850, 82, 196, 16, GOLD)
    cv.rotated_ellipse(1296, 850, 82, 196, -16, GOLD)
    # head
    cv.grad_ellipse(980, 800, 348, 322, GOLD_LIGHT, GOLD,
                    outline=GOLD_DEEP, ow=7)
    sd.fur_tufts(cv, 980, 800, 346, 320, [GOLD, GOLD_LIGHT], 70, 28,
                 seed=13, width=8)
    # cheeks
    cv.ellipse(760, 930, 128, 104, sd.mix(GOLD_LIGHT, CREAM, 0.55))
    cv.ellipse(1200, 930, 128, 104, sd.mix(GOLD_LIGHT, CREAM, 0.55))
    # blush: the only honest part of his face
    cv.ellipse(716, 884, 66, 38, sd.mix(GOLD_LIGHT, PINK, 0.55))
    cv.ellipse(1244, 884, 66, 38, sd.mix(GOLD_LIGHT, PINK, 0.55))
    # muzzle
    cv.grad_ellipse(980, 938, 196, 136, CREAM, sd.shade(CREAM, 0.9),
                    outline=sd.shade(CREAM, 0.72), ow=5)
    cv.ellipse(980, 874, 82, 58, BROWN)
    cv.ellipse(952, 854, 30, 17, sd.tint(BROWN, 0.55))
    cv.thick_line(980, 928, 980, 962, BROWN, 10)
    # smug closed smile, chin-up denial
    cv.arc(980, 946, 104, 66, 18, 162, BROWN, 13)
    cv.arc(876, 982, 30, 22, 300, 80, BROWN, 10)
    cv.arc(1084, 982, 30, 22, 100, 240, BROWN, 10)
    # freckle dots on muzzle
    for dx, dy in ((-120, -6), (-96, 16), (120, -6), (96, 16)):
        cv.ellipse(980 + dx, 938 + dy, 7, 7, sd.shade(CREAM, 0.62))
    # eyes: huge, shining, and sliding sideways toward the cat
    for ex in (848, 1112):
        cv.ellipse(ex, 764, 66, 78, (255, 255, 252),
                   outline=GOLD_DEEP, ow=6)
        cv.ellipse(ex + 38, 752, 32, 44, DARK)
        cv.ellipse(ex + 50, 734, 13, 16, (255, 255, 255))
        cv.ellipse(ex + 26, 772, 7, 9, (255, 255, 255))
        cv.arc(ex, 756, 70, 80, 195, 345, BROWN, 13)
        # raised innocent brows
        cv.arc(ex, 672, 72, 40, 200, 340, GOLD_DEEP, 15)
    # forehead wrinkle of pure innocence
    cv.arc(980, 640, 90, 36, 205, 335, GOLD_DARK, 9)

    # THE EVIDENCE, worn proudly: a powdered-wig of stuffing
    wig = [(700, 600, 74), (790, 540, 88), (900, 508, 96), (1020, 500, 100),
           (1140, 522, 92), (1240, 572, 80), (1300, 648, 66), (664, 676, 62)]
    for i, (x, y, r) in enumerate(wig):
        fluff_bit(cv, x, y, r, 100 + i)
    # one heroic tuft right on the nose, one on the ear, one on the chest
    # a slipped halo of innocence, tilted over the wig
    cv.arc(1076, 392, 168, 46, 8, 352, (216, 164, 60), 20)
    cv.arc(1076, 384, 168, 46, 190, 345, (250, 214, 120), 12)
    sd.sparkle(cv, 892, 356, 22, (250, 214, 120))
    sd.sparkle(cv, 1258, 330, 17, (250, 214, 120))
    fluff_bit(cv, 1062, 856, 52, 201)
    fluff_bit(cv, 618, 1010, 58, 202)
    fluff_bit(cv, 1120, 1290, 54, 203)
    fluff_bit(cv, 846, 1580, 48, 204)
    fluff_bit(cv, 1566, 1746, 66, 205)


def draw_cat(cv):
    """The witness, on the right armrest, pointing at the culprit."""
    cv.ellipse(1732, 1108, 196, 42, TEAL_DARK)
    cv.ellipse(1726, 1100, 168, 34, sd.mix(TEAL, TEAL_DARK, 0.55))
    # tail curled around the armrest, tip flicking
    sd.bezier(cv, (1840, 1020), (1960, 1060), (1970, 920), (1880, 850),
              CAT_DARK, 62)
    sd.bezier(cv, (1846, 1010), (1936, 1040), (1942, 936), (1872, 872),
              CAT, 38)
    for t in (0.55, 0.75, 0.92):
        x = 1840 + 130 * math.sin(t * 2.4)
        y = 1020 - 170 * t
        cv.thick_line(x - 26, y, x + 26, y - 18, CAT_DARK, 16)
    # body sitting upright
    cv.grad_ellipse(1726, 920, 158, 196, CAT_LIGHT, CAT,
                    outline=CAT_DARK, ow=6)
    cv.grad_ellipse(1726, 972, 92, 132, CAT_CREAM, sd.shade(CAT_CREAM, 0.9))
    # body stripes
    for i, y in enumerate((820, 880, 940)):
        cv.arc(1606, y, 46, 26, 300, 60, CAT_DARK, 13)
        cv.arc(1846, y, 46, 26, 120, 240, CAT_DARK, 13)
    # hind paw + front leg planted on the armrest
    cv.ellipse(1620, 1096, 84, 40, CAT, outline=CAT_DARK, ow=5)
    cv.ellipse(1832, 1096, 84, 40, CAT, outline=CAT_DARK, ow=5)
    for px in (1620, 1832):
        for dx in (-30, 0, 30):
            cv.thick_line(px + dx, 1074, px + dx, 1106, CAT_DARK, 8)
    cv.rounded_rect(1764, 920, 1836, 1086, 34, CAT, outline=CAT_DARK, ow=5)
    cv.ellipse(1800, 1092, 52, 34, CAT_LIGHT, outline=CAT_DARK, ow=5)
    # THE POINTING PAW, extended straight at the dog
    cv.thick_line(1620, 880, 1436, 812, CAT, 74)
    cv.thick_line(1612, 862, 1452, 798, CAT_LIGHT, 36)
    cv.ellipse(1418, 806, 58, 52, CAT_LIGHT, outline=CAT_DARK, ow=6)
    # toe beans facing the viewer: unmistakably a pointing paw
    cv.ellipse(1418, 822, 24, 19, PINK)
    for dx, dy in ((-34, -22), (-12, -34), (12, -34), (34, -22)):
        cv.ellipse(1418 + dx, 806 + dy, 12, 15, PINK)
    # head
    cv.polygon([(1612, 640), (1640, 492), (1732, 592)], CAT,
               )
    cv.polygon([(1840, 640), (1812, 492), (1720, 592)], CAT)
    cv.polygon([(1636, 612), (1652, 528), (1706, 590)], PINK)
    cv.polygon([(1816, 612), (1800, 528), (1746, 590)], PINK)
    cv.grad_ellipse(1726, 688, 152, 138, CAT_LIGHT, CAT,
                    outline=CAT_DARK, ow=6)
    # forehead stripes
    for dx in (-52, 0, 52):
        cv.thick_line(1726 + dx, 566, 1726 + dx, 618, CAT_DARK, 14)
    # half-lidded unimpressed eyes, locked on the dog
    for ex in (1668, 1784):
        cv.ellipse(ex, 692, 40, 34, (238, 246, 226), outline=CAT_DARK, ow=5)
        cv.ellipse(ex - 16, 696, 15, 24, (58, 96, 62))
        cv.ellipse(ex - 16, 696, 7, 20, DARK)
        cv.ellipse(ex - 21, 686, 5, 7, (255, 255, 255))
        # heavy lid
        cv.polygon([(ex - 44, 664), (ex + 44, 664), (ex + 40, 688),
                    (ex - 40, 688)], CAT)
        cv.thick_line(ex - 44, 688, ex + 44, 688, CAT_DARK, 10)
        # flat, judging brow
        cv.thick_line(ex - 42, 644, ex + 42, 652, CAT_DARK, 12)
    # nose + flat mouth of a cat who saw everything
    cv.polygon([(1708, 736), (1744, 736), (1726, 758)], PINK)
    cv.thick_line(1726, 758, 1726, 772, CAT_DARK, 8)
    cv.thick_line(1692, 782, 1760, 782, CAT_DARK, 9)
    # whiskers
    for dy, tilt in ((-16, -14), (2, 0), (20, 14)):
        cv.thick_line(1630, 748 + dy, 1496, 748 + dy + tilt,
                      (240, 240, 244), 6)
        cv.thick_line(1822, 748 + dy, 1956, 748 + dy + tilt,
                      (240, 240, 244), 6)
    # collar + bell
    cv.arc(1726, 806, 104, 52, 15, 165, TEAL, 26)
    cv.ellipse(1726, 862, 24, 24, (244, 196, 84), outline=(186, 138, 44),
               ow=5)
    cv.thick_line(1710, 868, 1742, 868, (186, 138, 44), 6)


def fabric_scrap(cv, cx, cy, s, color, dark, seed):
    """A torn scrap of sofa fabric in the stuffing, stitching and all —
    this is what stops the fluff reading as bath foam."""
    rng = sd.LCG(seed)
    pts = []
    for i in range(9):
        a = 2 * math.pi * i / 9
        rr = rng.uniform(0.62, 1.05)
        pts.append((cx + s * rr * math.cos(a), cy + s * 0.66 * rr *
                    math.sin(a)))
    cv.polygon(pts, color)
    inner = [(cx + (x - cx) * 0.78, cy + (y - cy) * 0.78) for x, y in pts]
    for i in range(len(inner)):
        x0, y0 = inner[i]
        x1, y1 = inner[(i + 1) % len(inner)]
        dashed(cv, x0, y0, x1, y1, sd.tint(color, 0.55), 5, dash=18, gap=14)
    cv.ellipse(cx, cy, int(s * 0.3), int(s * 0.2), dark)


def spring(cv, cx, cy, s):
    """A cushion spring poking out of the wreckage."""
    pts = [(cx + (s if i % 2 else -s), cy - i * s * 0.62)
           for i in range(6)]
    for i in range(len(pts) - 1):
        cv.thick_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                      (120, 126, 138), 13)
        cv.thick_line(pts[i][0], pts[i][1] - 4, pts[i + 1][0],
                      pts[i + 1][1] - 4, (196, 202, 214), 5)


def draw_foreground(cv):
    # the fluff mountain the king sits on — kept low enough that his
    # proud front paws stay visible on top of it
    fluff_cluster(cv, 420, 1846, 196, 301)
    fluff_cluster(cv, 1620, 1866, 204, 302)
    fluff_cluster(cv, 980, 1966, 272, 303)
    fluff_cluster(cv, 640, 1926, 176, 304)
    fluff_cluster(cv, 1340, 1936, 182, 305)
    fluff_cluster(cv, 220, 1970, 158, 306)
    fluff_cluster(cv, 1840, 1980, 164, 307)
    # torn fabric + springs mixed through the stuffing
    fabric_scrap(cv, 560, 1906, 118, TEAL, TEAL_DEEP, 601)
    fabric_scrap(cv, 1470, 1926, 108, TEAL_LIGHT, TEAL_DARK, 602)
    fabric_scrap(cv, 1030, 1996, 92, MUSTARD, MUSTARD_DARK, 603)
    fabric_scrap(cv, 250, 1836, 84, TEAL, TEAL_DEEP, 604)
    spring(cv, 716, 1936, 34)
    spring(cv, 1286, 1956, 30)
    # pawprints pressed into the fluff, leading from the torn cushion
    # straight to the suspect
    for i, (x, y) in enumerate(((470, 1796), (580, 1846), (700, 1806),
                                (806, 1856))):
        cv.ellipse(x, y, 34, 26, FLUFF_SHADE)
        for dx, dy in ((-30, -26), (-10, -36), (12, -36), (32, -24)):
            cv.ellipse(x + dx, y + dy, 11, 14, FLUFF_SHADE)
    # a second torn cushion shell, foreground left, still leaking
    cv.rotated_ellipse(330, 1666, 196, 128, -18, MUSTARD,
                       outline=MUSTARD_DARK, ow=8)
    cv.rotated_ellipse(330, 1650, 160, 96, -18, sd.tint(MUSTARD, 0.16))
    torn = [(268, 1606), (352, 1588), (404, 1652), (356, 1726),
            (272, 1714), (238, 1658)]
    cv.polygon(torn, sd.shade(MUSTARD_DARK, 0.72))
    fluff_cluster(cv, 330, 1640, 104, 308)
    dashed(cv, 196, 1586, 464, 1746, sd.tint(MUSTARD, 0.55), 6)
    # chew bone, half buried, also covered in evidence
    cv.rotated_ellipse(1690, 1690, 118, 40, 24, CREAM,
                       outline=sd.shade(CREAM, 0.7), ow=6)
    for x, y in ((1596, 1628), (1618, 1678), (1762, 1702), (1784, 1752)):
        cv.ellipse(x, y, 40, 40, CREAM, outline=sd.shade(CREAM, 0.7), ow=5)
    fluff_bit(cv, 1696, 1664, 46, 309)
    # tennis ball that rolled away from the scene
    cv.ellipse(1868, 1586, 62, 62, (168, 204, 92),
               outline=(120, 156, 62), ow=6)
    cv.arc(1836, 1586, 44, 58, 300, 60, (250, 250, 240), 10)
    cv.arc(1900, 1586, 44, 58, 120, 240, (250, 250, 240), 10)
    # drifting tufts still settling out of the air
    rng = sd.LCG(777)
    spots = [(240, 560), (520, 380), (760, 300), (1180, 300), (1420, 420),
             (1880, 760), (180, 1180), (420, 1420), (1560, 1420),
             (1920, 1300), (660, 1180), (1300, 1180)]
    for i, (x, y) in enumerate(spots):
        fluff_bit(cv, x + rng.randint(-30, 30), y + rng.randint(-24, 24),
                  rng.randint(30, 58), 400 + i)
    # tiny loose fibres scattered over the rug
    for _ in range(240):
        x = rng.randint(120, 1930)
        y = rng.randint(1500, 2010)
        cv.thick_line(x, y, x + rng.randint(-26, 26), y + rng.randint(-8, 8),
                      FLUFF, 5)


def main():
    cv = sd.Canvas(W, H, WALL_TOP)
    draw_room(cv)
    draw_sofa(cv)
    draw_dog(cv)
    draw_cat(cv)
    draw_foreground(cv)
    # watercolour grain over everything: breaks flat colour, adds craft
    sd.speckle(cv, 0, 0, W, H, 7000,
               [(238, 224, 196), (222, 208, 182), (250, 244, 228),
                (210, 194, 168)], seed=2026, rmin=1, rmax=3)
    sd.speckle(cv, 0, 1400, W, H, 1600,
               [(196, 150, 102), (240, 226, 200), (222, 196, 160)],
               seed=555, rmin=1, rmax=3)
    out_dir = os.environ["MAKEFUN_OUTPUT_DIR"]
    os.makedirs(out_dir, exist_ok=True)
    sd.save(cv, os.path.join(out_dir, "entry.png"), 1024, 1024)


if __name__ == "__main__":
    main()
