#!/usr/bin/env python3
"""stdlib_draw — pure-stdlib drawing toolkit for make.fun IMAGE bounties.

Why this exists: the grader runs `python3 -P -s /bot/main.py` in the pinned
official python image — STDLIB ONLY (no PIL, no network), read-only /bot,
cwd /, 60 s limit. Our first puppy entry drew flat vector art (41 KB PNG,
rank #1,361) while the winners' images were rich watercolour scenes with
drop shadows, props and backgrounds (143 KB-1 MB). This toolkit closes that
gap using only the standard library.

Design rule — "bake the blend": per-pixel alpha compositing in pure Python
is far too slow for 1024x1024, so softness is produced by drawing many
concentric / offset shapes whose colours are pre-blended towards the colour
underneath (which the caller knows: sky gradient, grass gradient, fur
gradient). Everything is span fills (C-level slice assignment), so a full
1024x1024 scene renders in a few seconds.

How to use in an entry (copy this file into the repo root next to main.py):

    # main.py — the sys.path bootstrap is REQUIRED: the grader runs with
    # -P, which removes the script directory from sys.path, so a plain
    # `import stdlib_draw` fails in the grader (it works locally!).
    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import stdlib_draw as sd

    cv = sd.Canvas(2048, 2048, (255, 244, 230))
    sd.vgrad(cv, 0, 0, 2048, 1150, [(0.0, (168, 216, 240)),
                                    (1.0, (255, 240, 200))])
    ... draw the scene ...
    sd.save(cv, sd.output_path("entry.png"), 1024, 1024)

Determinism: no `random` module — speckles/tufts use a fixed-seed LCG, so
the same code always produces byte-identical PNG output (the kit check
requires reproducible thinking).

Only stdlib imports: math, os, struct, zlib.
"""

import math
import os
import struct
import zlib

# --------------------------------------------------------------------------
# colour helpers (colours are (r, g, b) tuples, 0-255)
# --------------------------------------------------------------------------


def mix(c1, c2, f):
    """Blend c1 towards c2 by f (0 -> c1, 1 -> c2)."""
    return (int(c1[0] + (c2[0] - c1[0]) * f + 0.5),
            int(c1[1] + (c2[1] - c1[1]) * f + 0.5),
            int(c1[2] + (c2[2] - c1[2]) * f + 0.5))


def shade(c, f):
    """Multiply colour towards black by f (f < 1 darkens, f > 1 lightens)."""
    return (max(0, min(255, int(c[0] * f + 0.5))),
            max(0, min(255, int(c[1] * f + 0.5))),
            max(0, min(255, int(c[2] * f + 0.5))))


def tint(c, f):
    """Blend colour towards white by f."""
    return mix(c, (255, 255, 255), f)


def smoothstep(a, b, x):
    """0 below a, 1 above b, smooth S-curve between."""
    if x <= a:
        return 0.0
    if x >= b:
        return 1.0
    t = (x - a) / (b - a)
    return t * t * (3.0 - 2.0 * t)


def _stops_color(stops, t):
    """Colour at position t (0..1) on a sorted [(pos, colour), ...] ramp."""
    if t <= stops[0][0]:
        return stops[0][1]
    if t >= stops[-1][0]:
        return stops[-1][1]
    for i in range(len(stops) - 1):
        p0, c0 = stops[i]
        p1, c1 = stops[i + 1]
        if p0 <= t <= p1:
            f = 0.0 if p1 == p0 else (t - p0) / (p1 - p0)
            return mix(c0, c1, f)
    return stops[-1][1]


def vgrad_color(stops, y, y0, y1):
    """Colour of a vertical gradient (same stops as vgrad) at row y."""
    t = 0.0 if y1 == y0 else (y - y0) / float(y1 - y0)
    return _stops_color(stops, max(0.0, min(1.0, t)))


# --------------------------------------------------------------------------
# deterministic pseudo-random (fixed seed, no `random` module)
# --------------------------------------------------------------------------


class LCG:
    """Tiny linear congruential generator — deterministic across runs."""

    def __init__(self, seed=12345):
        self.s = seed & 0x7FFFFFFF

    def next(self):
        self.s = (self.s * 1103515245 + 12345) & 0x7FFFFFFF
        return self.s

    def rand(self):
        """Float in [0, 1)."""
        return self.next() / 2147483648.0

    def randint(self, a, b):
        return a + self.next() % (b - a + 1)

    def uniform(self, a, b):
        return a + (b - a) * self.rand()

    def choice(self, seq):
        return seq[self.next() % len(seq)]


# --------------------------------------------------------------------------
# canvas
# --------------------------------------------------------------------------

_PATTERNS = {}


def _pattern(color):
    p = _PATTERNS.get(color)
    if p is None:
        p = bytes(color) * 4096
        _PATTERNS[color] = p
    return p


class Canvas:
    """RGB canvas as a list of bytearray rows (3 bytes per pixel)."""

    def __init__(self, w, h, color):
        self.w = w
        self.h = h
        self.rows = [bytearray(bytes(color) * w) for _ in range(h)]

    def span(self, y, x0, x1, color):
        """Fill row y from x0 (inclusive) to x1 (exclusive) with color."""
        if y < 0 or y >= self.h or x1 <= 0 or x0 >= self.w:
            return
        if x0 < 0:
            x0 = 0
        if x1 > self.w:
            x1 = self.w
        if x1 <= x0:
            return
        row = self.rows[y]
        a, b = x0 * 3, x1 * 3
        row[a:b] = _pattern(color)[:b - a]

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            self.span(y, x0, x1 + 1, color)

    def _ellipse(self, cx, cy, rx, ry, color):
        if rx <= 0 or ry <= 0:
            return
        for y in range(max(0, cy - ry), min(self.h, cy + ry + 1)):
            dy = (y - cy) / ry
            dx = rx * math.sqrt(max(0.0, 1.0 - dy * dy))
            self.span(y, int(cx - dx), int(cx + dx) + 1, color)

    def ellipse(self, cx, cy, rx, ry, color, outline=None, ow=0):
        if outline is not None and ow > 0:
            self._ellipse(cx, cy, rx + ow, ry + ow, outline)
        self._ellipse(cx, cy, rx, ry, color)

    def grad_ellipse(self, cx, cy, rx, ry, c_top, c_bottom,
                     outline=None, ow=0):
        """Ellipse filled with a vertical gradient (top colour -> bottom)."""
        if outline is not None and ow > 0:
            self._ellipse(cx, cy, rx + ow, ry + ow, outline)
        if rx <= 0 or ry <= 0:
            return
        for y in range(max(0, cy - ry), min(self.h, cy + ry + 1)):
            dy = (y - cy) / ry
            dx = rx * math.sqrt(max(0.0, 1.0 - dy * dy))
            t = (y - (cy - ry)) / float(2 * ry)
            self.span(y, int(cx - dx), int(cx + dx) + 1,
                      mix(c_top, c_bottom, t))

    def _rot_ellipse(self, cx, cy, rx, ry, angle_deg, color):
        if rx <= 0 or ry <= 0:
            return
        th = math.radians(angle_deg)
        u, v = math.cos(th), math.sin(th)
        a2, b2 = float(rx * rx), float(ry * ry)
        A = u * u / a2 + v * v / b2
        R = int(math.sqrt(a2 * v * v + b2 * u * u)) + 1
        for y in range(max(0, cy - R), min(self.h, cy + R + 1)):
            dy = y - cy
            B = 2.0 * dy * u * v * (1.0 / a2 - 1.0 / b2)
            C = dy * dy * (v * v / a2 + u * u / b2) - 1.0
            disc = B * B - 4.0 * A * C
            if disc < 0:
                continue
            sq = math.sqrt(disc)
            x0 = cx + (-B - sq) / (2.0 * A)
            x1 = cx + (-B + sq) / (2.0 * A)
            self.span(y, int(x0), int(x1) + 1, color)

    def rotated_ellipse(self, cx, cy, rx, ry, angle_deg, color,
                        outline=None, ow=0):
        if outline is not None and ow > 0:
            self._rot_ellipse(cx, cy, rx + ow, ry + ow, angle_deg, outline)
        self._rot_ellipse(cx, cy, rx, ry, angle_deg, color)

    def polygon(self, pts, color):
        ys = [p[1] for p in pts]
        ymin = max(0, int(math.floor(min(ys))))
        ymax = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(ymin, ymax + 1):
            xs = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.span(y, int(xs[i]), int(xs[i + 1]) + 1, color)

    def thick_line(self, x0, y0, x1, y1, color, width):
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        r = width / 2.0
        if L == 0:
            self._ellipse(int(x0), int(y0), int(r), int(r), color)
            return
        nx, ny = -dy / L * r, dx / L * r
        self.polygon([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                      (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], color)
        self._ellipse(int(x0), int(y0), int(r), int(r), color)
        self._ellipse(int(x1), int(y1), int(r), int(r), color)

    def arc(self, cx, cy, rx, ry, start_deg, end_deg, color, width):
        steps = max(8, int(abs(end_deg - start_deg) / 3))
        prev = None
        for i in range(steps + 1):
            a = math.radians(start_deg + (end_deg - start_deg) * i / steps)
            x = cx + rx * math.cos(a)
            y = cy + ry * math.sin(a)
            if prev is not None:
                self.thick_line(prev[0], prev[1], x, y, color, width)
            prev = (x, y)

    def _rrect(self, x0, y0, x1, y1, r, color):
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for ccx, ccy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                         (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self._ellipse(ccx, ccy, r, r, color)

    def rounded_rect(self, x0, y0, x1, y1, r, color, outline=None, ow=0):
        if outline is not None and ow > 0:
            self._rrect(x0 - ow, y0 - ow, x1 + ow, y1 + ow, r + ow, outline)
        self._rrect(x0, y0, x1, y1, r, color)

    def grad_rect(self, x0, y0, x1, y1, c_top, c_bottom):
        """Axis-aligned rectangle with a vertical gradient."""
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            t = 0.0 if y1 == y0 else (y - y0) / float(y1 - y0)
            self.span(y, x0, x1 + 1, mix(c_top, c_bottom, t))


# --------------------------------------------------------------------------
# gradients
# --------------------------------------------------------------------------


def vgrad(cv, x0, y0, x1, y1, stops):
    """Fill a rectangle with a vertical gradient.

    stops: sorted [(pos 0..1, colour), ...]. One span per row — fast.
    """
    for y in range(max(0, y0), min(cv.h, y1 + 1)):
        t = 0.0 if y1 == y0 else (y - y0) / float(y1 - y0)
        cv.span(y, x0, x1 + 1, _stops_color(stops, max(0.0, min(1.0, t))))


def hgrad(cv, x0, y0, x1, y1, stops, segments=48):
    """Fill a rectangle with a horizontal gradient (segments per row)."""
    w = float(x1 - x0)
    if w <= 0:
        return
    for y in range(max(0, y0), min(cv.h, y1 + 1)):
        for k in range(segments):
            xa = x0 + w * k / segments
            xb = x0 + w * (k + 1) / segments
            t = (k + 0.5) / segments
            cv.span(y, int(xa), int(xb) + 1,
                    _stops_color(stops, max(0.0, min(1.0, t))))


def radial_glow(cv, cx, cy, rx, ry, glow_color, base_color_fn,
                inner=0.55, outer=1.0, segments=48):
    """Soft radial glow: full glow_colour inside `inner`, fading to the
    background colour (given by base_color_fn(y)) by `outer`.

    base_color_fn(y) must return the colour that is already on the canvas
    at row y (e.g. `lambda y: vgrad_color(sky_stops, y, 0, 1150)`).
    Use for sun glow, cheek blush, light pools — anything soft.
    """
    for y in range(max(0, cy - ry), min(cv.h, cy + ry + 1)):
        dy = (y - cy) / ry
        if abs(dy) >= 1.0:
            continue
        hw = rx * math.sqrt(1.0 - dy * dy)
        x0, x1 = cx - hw, cx + hw
        step = (x1 - x0) / segments
        base = base_color_fn(y)
        for k in range(segments):
            xa = x0 + step * k
            xb = x0 + step * (k + 1)
            xm = (xa + xb) / 2.0
            d = math.sqrt(((xm - cx) / rx) ** 2 + dy * dy)
            f = 1.0 - smoothstep(inner, outer, d)
            if f <= 0.0:
                continue
            if f >= 1.0:
                cv.span(y, int(xa), int(xb) + 1, glow_color)
            else:
                cv.span(y, int(xa), int(xb) + 1, mix(base, glow_color, f))


# --------------------------------------------------------------------------
# shadows, texture, organic shapes
# --------------------------------------------------------------------------


def soft_shadow(cv, cx, cy, rx, ry, dx, dy, shadow_color, max_alpha,
                base_color_fn, steps=10):
    """Soft drop shadow: an ellipse offset by (dx, dy), drawn as `steps`
    nested rings whose colour is pre-blended towards base_color_fn(y).

    base_color_fn(y) returns the floor/ground colour at row y (usually a
    vertical-gradient lookup). max_alpha ~0.25-0.4 looks natural.
    """
    scx, scy = cx + dx, cy + dy
    for y in range(max(0, scy - int(ry * 1.9)),
                   min(cv.h, scy + int(ry * 1.9) + 1)):
        base = base_color_fn(y)
        for i in range(steps - 1, -1, -1):
            # i = 0 outermost (faintest, widest), i = steps-1 innermost
            scale = 1.0 + (steps - 1 - i) * 0.09
            rxi, ryi = rx * scale, ry * scale
            dyy = (y - scy) / ryi
            if abs(dyy) >= 1.0:
                continue
            hw = rxi * math.sqrt(1.0 - dyy * dyy)
            alpha = max_alpha * (i + 1) / float(steps)
            cv.span(y, int(scx - hw), int(scx + hw) + 1,
                    mix(base, shadow_color, alpha))


def speckle(cv, x0, y0, x1, y1, n, colors, seed=777, rmin=1, rmax=4):
    """Watercolour paper grain: n tiny deterministic dots in `colors`.

    Dots are small (1-4 px at working resolution) so they read as texture,
    not objects. They also break up flat colour areas, which is what makes
    the PNG (and the picture) look rich instead of clip-art flat.
    """
    rng = LCG(seed)
    w = max(1, x1 - x0)
    h = max(1, y1 - y0)
    for _ in range(n):
        x = x0 + rng.randint(0, w - 1)
        y = y0 + rng.randint(0, h - 1)
        r = rng.randint(rmin, rmax)
        cv.ellipse(x, y, r, r, rng.choice(colors))


def fur_tufts(cv, cx, cy, rx, ry, colors, n, length, seed=99,
              width=7, inward=False):
    """Fur edge: n short strokes radiating from an ellipse boundary.

    Each stroke starts on the ellipse edge and points outward (or inward),
    alternating through `colors`. Use along a body/head outline to turn a
    smooth cartoon edge into a furry one.
    """
    rng = LCG(seed)
    for i in range(n):
        a = 2.0 * math.pi * i / n + rng.uniform(-0.06, 0.06)
        ex = cx + rx * math.cos(a)
        ey = cy + ry * math.sin(a)
        ln = length * rng.uniform(0.6, 1.3)
        d = -1.0 if inward else 1.0
        x1 = ex + d * ln * math.cos(a)
        y1 = ey + d * ln * math.sin(a)
        cv.thick_line(ex, ey, x1, y1, rng.choice(colors), width)


def bezier(cv, p0, p1, p2, p3, color, width, steps=24):
    """Cubic Bezier curve as a chain of thick-line segments."""
    prev = None
    for i in range(steps + 1):
        t = i / float(steps)
        mt = 1.0 - t
        x = (mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0]
             + 3 * mt * t * t * p2[0] + t ** 3 * p3[0])
        y = (mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1]
             + 3 * mt * t * t * p2[1] + t ** 3 * p3[1])
        if prev is not None:
            cv.thick_line(prev[0], prev[1], x, y, color, width)
        prev = (x, y)


def sparkle(cv, x, y, s, color):
    """4-point star sparkle (diamond + tiny centre dot)."""
    cv.polygon([(x, y - 2 * s), (x + int(0.45 * s), y - int(0.45 * s)),
                (x + 2 * s, y), (x + int(0.45 * s), y + int(0.45 * s)),
                (x, y + 2 * s), (x - int(0.45 * s), y + int(0.45 * s)),
                (x - 2 * s, y), (x - int(0.45 * s), y - int(0.45 * s))],
               color)
    cv.ellipse(x, y, max(1, s // 3), max(1, s // 3), color)


def cloud(cv, x, y, s, white, shade_c):
    """Soft cloud: a row of overlapping ellipses with a shaded underside."""
    blobs = [(-2.2, 0.25, 1.5, 1.0), (-1.1, -0.15, 1.7, 1.15),
             (0.0, -0.35, 1.9, 1.25), (1.2, -0.1, 1.6, 1.1),
             (2.2, 0.3, 1.4, 0.95)]
    for dx, dy, rx, ry in blobs:
        cv.ellipse(int(x + dx * s), int(y + dy * s + 0.35 * s),
                   int(rx * s), int(ry * s), shade_c)
    for dx, dy, rx, ry in blobs:
        cv.ellipse(int(x + dx * s), int(y + dy * s),
                   int(rx * s), int(ry * s), white)


# --------------------------------------------------------------------------
# PNG output (hand-rolled encoder: zlib + struct, colour type 2, 8-bit)
# --------------------------------------------------------------------------


def downsample(rows, w, h, factor=2):
    """Box-average a canvas down by `factor` (2x: 2048 -> 1024)."""
    ow, oh = w // factor, h // factor
    out = []
    for oy in range(oh):
        orow = bytearray(ow * 3)
        for ox in range(ow):
            r = g = b = 0
            for fy in range(factor):
                row = rows[oy * factor + fy]
                base = ox * factor * 3
                for fx in range(factor):
                    i = base + fx * 3
                    r += row[i]
                    g += row[i + 1]
                    b += row[i + 2]
            n = factor * factor
            orow[ox * 3] = (r + n // 2) // n
            orow[ox * 3 + 1] = (g + n // 2) // n
            orow[ox * 3 + 2] = (b + n // 2) // n
        out.append(orow)
    return out


def _chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    c += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return c


def write_png(path, rows, w, h):
    """Write RGB rows as a PNG (colour type 2, 8-bit, filter 0 per row)."""
    raw = bytearray()
    for row in rows:
        raw.append(0)
        raw += row
    data = zlib.compress(bytes(raw), 6)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += _chunk(b"IDAT", data)
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def output_path(name="entry.png"):
    """Where the grader expects the file ($MAKEFUN_OUTPUT_DIR, else ./output)."""
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "output")
    os.makedirs(out_dir, exist_ok=True)
    return os.path.join(out_dir, name)


def save(cv, path, out_w, out_h):
    """Downsample the working canvas to out_w x out_h and write the PNG.

    The file is chmod 0644: the grader reads /output as a different user,
    so it must be world-readable regardless of the process umask.
    """
    factor = cv.w // out_w
    rows = downsample(cv.rows, cv.w, cv.h, factor) if factor > 1 else cv.rows
    write_png(path, rows, out_w, out_h)
    os.chmod(path, 0o644)
    return path
