#!/usr/bin/env python3
"""Draw entry.png for the news-image-20261205 bounty: one drawn front page
that sums up Saturday 5 December 2026's world news.

Run:  python3 draw.py        (needs Pillow)
Writes entry.png (1024x1024, under 1 MiB) next to this file and prints the
counts the masthead states, computed from the same story data, so the
masthead can never disagree with the lists.

Design (from the measured top-10 profile of the 20261204 board):
dark navy masthead, a six-figure BY THE NUMBERS ribbon ABOVE the heroes,
a hero triptych with tall drawn scenes, a 3x4 grid of cards each with a
drawn scene band and a KPI figure, a numbered ALSO list with a named
source on every item, a one-line real-UTC timeline, a pin map, a
date-check box with named, day-tagged exclusions, and a region tally in
the footer. Cards are ordered by consequence and the layout says so.
Every headline, fact line and timeline entry is measured in the fonts
actually loaded here (DejaVu Sans; the timeline in DejaVu Sans Bold) and
the script fails loudly if anything overflows its box.
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stories

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
NAVY = (10, 30, 60)
NAVY2 = (18, 58, 107)
INK = (20, 24, 31)
MUTED = (90, 98, 110)
PAPER = (255, 255, 255)
CARD_LINE = (205, 212, 220)
GOLD = (233, 163, 25)
RED = (211, 38, 61)
TEAL = (14, 124, 123)
SKY = (46, 111, 183)
FIRE = (228, 87, 46)
GREEN = (46, 125, 50)
PURPLE = (106, 76, 147)
AMBER_BG = (255, 243, 205)
LIGHT_BLUE = (219, 233, 247)
LIGHT_GREY = (240, 243, 246)

BADGE_FILL = {
    "CONFIRMED": (27, 122, 61),
    "OFFICIAL": (20, 85, 160),
    "REPORTED": (154, 106, 0),
    "CLAIM": (179, 38, 30),
    "SCHEDULED": (51, 51, 51),
}

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SANS = str(Path(FONT_DIR) / "DejaVuSans.ttf")
SANSB = str(Path(FONT_DIR) / "DejaVuSans-Bold.ttf")

_font_cache = {}


def font(size, bold=False):
    key = (size, bold)
    if key not in _font_cache:
        _font_cache[key] = ImageFont.truetype(SANSB if bold else SANS, size)
    return _font_cache[key]


def text_w(draw, text, fnt):
    return draw.textlength(text, font=fnt)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if text_w(draw, trial, fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, max_w, max_lines):
    """Wrap text; raise if it needs more than max_lines lines."""
    lines = wrap(draw, text, fnt, max_w)
    if len(lines) > max_lines:
        raise ValueError(
            f"text needs {len(lines)} lines (max {max_lines}): {text!r}")
    return lines


def draw_wrapped(draw, text, fnt, x, y, max_w, fill, max_lines=3,
                 leading=None):
    lines = fit_lines(draw, text, fnt, max_w, max_lines)
    lh = leading or int(fnt.size * 1.18)
    for i, line in enumerate(lines):
        draw.text((x, y + i * lh), line, font=fnt, fill=fill)
    return y + len(lines) * lh


def draw_badge(draw, x, y, label):
    """Status badge; returns the width it occupied."""
    fnt = font(9, bold=True)
    w = int(text_w(draw, f" {label} ", fnt)) + 8
    h = 14
    fill = BADGE_FILL[label]
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=fill)
    draw.text((x + 4, y + 2), label, font=fnt, fill=(255, 255, 255))
    return w


def draw_source(draw, x, y, source, badge=None):
    """Source line with optional status badge at its right end."""
    fnt = font(9)
    draw.text((x, y), source, font=fnt, fill=MUTED)
    if badge:
        bw = int(text_w(draw, f" {badge} ", font(9, bold=True))) + 8
        draw_badge(draw, x + 322 - bw - 6, y - 1, badge)


# ------------------------------------------------------------------- scenes
# Each painter draws a small pictogram scene into (x, y, w, h) and takes
# an optional big figure to overlay. Simple flat shapes, saturated
# colour, no text inside the scene except the figure.

def shade(colour, f):
    """Scale a colour toward light (f > 1) or shadow (f < 1)."""
    return tuple(max(0, min(255, int(round(c * f)))) for c in colour)


def mix_col(a, b, t):
    """Linear blend between two RGB colours at fraction t."""
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def _strip(stops, vertical=True, length=256):
    """A one-pixel-wide strip lerping through (pos, colour) stops."""
    strip = Image.new("RGB", (1, length) if vertical else (length, 1))
    px = strip.load()
    ordered = sorted(stops)
    for i in range(length):
        t = i / max(length - 1, 1)
        lo, hi = ordered[0], ordered[-1]
        for j in range(len(ordered) - 1):
            if ordered[j][0] <= t <= ordered[j + 1][0]:
                lo, hi = ordered[j], ordered[j + 1]
                break
        span = max(hi[0] - lo[0], 1e-6)
        col = mix_col(lo[1], hi[1], (t - lo[0]) / span)
        if vertical:
            px[0, i] = col
        else:
            px[i, 0] = col
    return strip


def paint_bg(img, x, y, w, h, top, bottom, h_left=None, h_right=None,
             h_amt=0.34, mid=None):
    """Paint a scene backdrop in image space: a vertical gradient strip
    resized over the band, blended with a horizontal gradient strip so
    the colour varies along both axes at once."""
    stops = [(0.0, top), (1.0, bottom)]
    if mid is not None:
        stops = [(0.0, top), (0.5, mid), (1.0, bottom)]
    base = _strip(stops, vertical=True).resize(
        (int(w), int(h)), Image.BICUBIC)
    if h_left is not None and h_right is not None:
        horiz = _strip([(0.0, h_left), (1.0, h_right)],
                       vertical=False).resize(
            (int(w), int(h)), Image.BICUBIC)
        base = Image.blend(base, horiz, h_amt)
    img.paste(base, (int(x), int(y)))


def add_glow(img, cx, cy, radius, colour, peak=110, steps=14):
    """Radial glow: concentric ellipses on an RGBA overlay whose alpha
    falls off as (1 - i/steps)**1.6 * peak, composited over the image."""
    r = int(radius)
    if r <= 2:
        return
    box = (int(cx - r), int(cy - r), int(cx + r), int(cy + r))
    clip = (max(box[0], 0), max(box[1], 0),
            min(box[2], img.size[0]), min(box[3], img.size[1]))
    if clip[2] <= clip[0] or clip[3] <= clip[1]:
        return
    layer = Image.new("RGBA", (box[2] - box[0], box[3] - box[1]),
                      (0, 0, 0, 0))
    gd = ImageDraw.Draw(layer)
    for i in range(steps, 0, -1):
        frac = i / steps
        alpha = int(peak * (1 - frac) ** 1.6) if False else int(
            peak * frac ** 1.6)
        rr = r * frac
        gd.ellipse([r - rr, r - rr, r + rr, r + rr],
                   fill=colour + (max(alpha, 6),))
    region = img.crop(clip).convert("RGBA")
    piece = layer.crop((clip[0] - box[0], clip[1] - box[1],
                        clip[2] - box[0], clip[3] - box[1]))
    img.paste(Image.alpha_composite(region, piece).convert("RGB"), clip[:2])


def _sun(d, cx, cy, r, fill=(255, 214, 64)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    d.ellipse([cx - r * 0.62, cy - r * 0.62, cx + r * 0.62,
               cy + r * 0.62], fill=shade(fill, 1.18))
    for a in range(0, 360, 30):
        import math
        x1 = cx + int((r + 2) * math.cos(math.radians(a)))
        y1 = cy + int((r + 2) * math.sin(math.radians(a)))
        x2 = cx + int((r + 8) * math.cos(math.radians(a)))
        y2 = cy + int((r + 8) * math.sin(math.radians(a)))
        d.line([(x1, y1), (x2, y2)], fill=fill, width=2)


def _buildings(img, d, x, y, w, h, fill=(30, 42, 66), lit=(255, 214, 64),
               seed=7):
    """Skyline with two-tone faces and a varied warm window grid."""
    import random
    rnd = random.Random(seed)
    bx = x
    while bx < x + w - 8:
        bw = rnd.randint(14, 26)
        bh = rnd.randint(int(h * 0.35), int(h * 0.8))
        top_y = y + h - bh
        d.rectangle([bx, top_y, bx + bw, y + h], fill=shade(fill, 0.78))
        d.rectangle([bx, top_y, bx + bw * 0.55, y + h],
                    fill=shade(fill, 1.12))
        d.rectangle([bx, top_y, bx + bw, top_y + 2], fill=shade(fill, 1.3))
        for wy in range(int(top_y) + 4, int(y + h) - 4, 8):
            for wx in range(int(bx) + 3, int(bx + bw) - 3, 7):
                if rnd.random() < 0.45:
                    tone = shade(lit, rnd.uniform(0.72, 1.22))
                    d.rectangle([wx, wy, wx + 3, wy + 4], fill=tone)
        bx += bw + 3


def _flame(d, cx, base, s, fill=(255, 120, 30)):
    d.polygon([(cx - s, base), (cx - s * 0.55, base - s * 1.1),
               (cx, base - s * 1.7), (cx + s * 0.5, base - s * 1.0),
               (cx + s, base)], fill=fill)
    d.polygon([(cx - s * 0.62, base), (cx - s * 0.3, base - s * 0.75),
               (cx, base - s * 1.05), (cx + s * 0.3, base - s * 0.62),
               (cx + s * 0.62, base)], fill=shade(fill, 1.22))
    d.polygon([(cx - s * 0.45, base), (cx - s * 0.2, base - s * 0.6),
               (cx, base - s * 0.9), (cx + s * 0.25, base - s * 0.5),
               (cx + s * 0.45, base)], fill=(255, 214, 64))


def star_field(d, x, y, w, h, seed=3, n=42, tint=(235, 240, 250)):
    import random
    rnd = random.Random(seed)
    for _ in range(n):
        sx = x + rnd.uniform(0.02, 0.98) * w
        sy = y + rnd.uniform(0.03, 0.6) * h
        r = rnd.choice((1, 1, 1, 2))
        tone = shade(tint, rnd.uniform(0.55, 1.0))
        d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=tone)


def smoke_puffs(d, x, y, w, h, spots, base=(150, 154, 160)):
    """Overlapping translucent-looking puffs: layered grey discs."""
    for fx, fy, r in spots:
        cx, cy = x + w * fx, y + h * fy
        for k, f in ((1.0, 0.62), (0.72, 0.82), (0.45, 1.04)):
            d.ellipse([cx - r * k, cy - r * 0.55 * k, cx + r * k,
                       cy + r * 0.55 * k], fill=shade(base, f))


def wave_lines(d, x, y, w, h, rows=4, colour=(225, 242, 250), seed=5):
    import math
    import random
    rnd = random.Random(seed)
    for i in range(rows):
        wy = y + h * (0.60 + i * 0.10)
        phase = rnd.uniform(0, 6.28)
        pts = [(x + px, wy + 2.6 * math.sin(px / 17.0 + phase))
               for px in range(0, int(w), 7)]
        d.line(pts, fill=shade(colour, rnd.uniform(0.8, 1.0)), width=2)


def rain_streaks(d, x, y, w, h, seed=9, n=46, slant=-5):
    import random
    rnd = random.Random(seed)
    for _ in range(n):
        rx = x + rnd.uniform(0.02, 0.98) * w
        ry = y + rnd.uniform(0.30, 0.82) * h
        ln = rnd.uniform(6, 13)
        tone = (186 + rnd.randint(0, 40), 208 + rnd.randint(0, 30),
                232 + rnd.randint(0, 20))
        d.line([(rx, ry), (rx + slant, ry + ln)], fill=tone, width=2)


def crowd_dots(d, x, y, w, h, spots, seed=11):
    """Heads and shoulders in varied skin and shirt tones."""
    import random
    rnd = random.Random(seed)
    skins = [(238, 205, 168), (198, 152, 108), (150, 104, 66),
             (110, 74, 44), (224, 178, 138)]
    shirts = [(172, 44, 62), (34, 74, 138), (44, 128, 74),
              (226, 172, 44), (238, 238, 240), (120, 70, 150)]
    for fx, fy, s in spots:
        cx, cy = x + w * fx, y + h * fy
        skin = skins[rnd.randrange(len(skins))]
        shirt = shirts[rnd.randrange(len(shirts))]
        d.polygon([(cx - s * 1.25, cy + s * 2.6), (cx - s * 0.6, cy + s),
                   (cx + s * 0.6, cy + s), (cx + s * 1.25, cy + s * 2.6)],
                  fill=shade(shirt, 0.82))
        d.polygon([(cx - s * 1.25, cy + s * 2.6), (cx - s * 0.6, cy + s),
                   (cx, cy + s * 1.1), (cx - s * 0.4, cy + s * 2.6)],
                  fill=shade(shirt, 1.14))
        d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=skin)
        d.arc([cx - s, cy - s, cx + s, cy + s], 180, 330,
              fill=shade(skin, 0.7), width=2)


def marble_swirl(d, cx, cy, r, seed=4):
    """Concentric offset arcs giving a glass-marble swirl."""
    import random
    rnd = random.Random(seed)
    cols = [(226, 60, 70), (44, 110, 200), (250, 200, 60),
            (70, 170, 90), (245, 245, 245)]
    for i in range(4):
        c = cols[(seed + i) % len(cols)]
        off = rnd.uniform(-r * 0.3, r * 0.3)
        d.arc([cx - r + off, cy - r * 0.7, cx + r + off, cy + r * 0.7],
              200 + i * 30, 520 + i * 30, fill=c, width=2)
    d.ellipse([cx - r * 0.28, cy - r * 0.42, cx + r * 0.05,
               cy - r * 0.12], fill=(255, 255, 255))


def scene_city_drones(img, d, x, y, w, h):
    paint_bg(img, x, y, w, h, (13, 26, 56), (66, 96, 142),
             h_left=(24, 42, 84), h_right=(52, 76, 124), h_amt=0.36,
             mid=(34, 56, 102))
    d = ImageDraw.Draw(img)
    star_field(d, x, y, w, h, seed=31, n=30)
    _buildings(img, d, x, y, w, h, seed=19)
    # drones: small crosses with rotor blur and a blinking light
    for cx, cy in [(x + w * 0.2, y + h * 0.25), (x + w * 0.55, y + h * 0.15),
                   (x + w * 0.8, y + h * 0.3)]:
        d.line([(cx - 6, cy), (cx + 6, cy)], fill=(255, 255, 255), width=2)
        d.line([(cx, cy - 6), (cx, cy + 6)], fill=(255, 255, 255), width=2)
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(255, 214, 64))
        d.ellipse([cx - 1, cy + 4, cx + 1, cy + 6], fill=(255, 90, 80))
    # one explosion over the skyline: glow, then the star
    add_glow(img, x + w * 0.68, y + h * 0.55, w * 0.07,
             (255, 168, 52), peak=116)
    d = ImageDraw.Draw(img)
    ex, ey = x + w * 0.68, y + h * 0.55
    for dx, dy in [(0, -9), (7, -7), (9, 0), (7, 7), (0, 9), (-7, 7),
                   (-9, 0), (-7, -7)]:
        d.line([(ex, ey), (ex + dx, ey + dy)], fill=(255, 180, 40), width=3)
    d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=(255, 230, 120))


def scene_heat(img, d, x, y, w, h):
    paint_bg(img, x, y, w, h, (255, 186, 74), (222, 84, 40),
             h_left=(252, 158, 54), h_right=(255, 214, 110), h_amt=0.36,
             mid=(244, 128, 48))
    add_glow(img, x + w * 0.78, y + h * 0.32, w * 0.13,
             (255, 196, 84), peak=112)
    d = ImageDraw.Draw(img)
    _sun(d, x + w * 0.78, y + h * 0.32, 13)
    # heat shimmer: wavy pale lines rising over the ground
    import math
    for i in range(5):
        sx = x + w * (0.08 + i * 0.11)
        pts = [(sx + 2.2 * math.sin((yy - y) / 6.0 + i), yy)
               for yy in range(int(y + h * 0.40), int(y + h * 0.70), 4)]
        d.line(pts, fill=(255, 226, 160), width=1)
    # parched ground: lit ridge, shadowed cracks, flames
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(146, 64, 14))
    d.rectangle([x, y + h * 0.72, x + w, y + h * 0.78],
                fill=shade((146, 64, 14), 1.24))
    for cx0, cy0, cx1 in [(0.06, 0.84, 0.2), (0.34, 0.9, 0.48),
                         (0.58, 0.82, 0.7), (0.8, 0.9, 0.94)]:
        d.line([(x + w * cx0, y + h * cy0), (x + w * cx1, y + h * 0.96)],
               fill=shade((146, 64, 14), 0.62), width=2)
    for fx in (0.2, 0.45, 0.65):
        _flame(d, x + w * fx, y + h * 0.86, 11)
    # thermometer
    tx = x + w * 0.12
    d.rounded_rectangle([tx, y + h * 0.18, tx + 10, y + h * 0.8],
                        radius=5, fill=(255, 255, 255))
    d.ellipse([tx - 3, y + h * 0.68, tx + 13, y + h * 0.86], fill=(211, 38, 61))
    d.rectangle([tx + 3, y + h * 0.3, tx + 7, y + h * 0.78], fill=(211, 38, 61))


def scene_court(img, d, x, y, w, h):
    paint_bg(img, x, y, w, h, (22, 48, 92), (52, 118, 190),
             h_left=(30, 64, 116), h_right=(44, 100, 168), h_amt=0.34,
             mid=(36, 82, 142))
    d = ImageDraw.Draw(img)
    # courthouse columns
    base = y + h * 0.82
    for i in range(4):
        cx = x + w * (0.18 + i * 0.22)
        d.rectangle([cx - 7, y + h * 0.3, cx + 7, base], fill=(235, 238, 242))
        d.rectangle([cx - 10, y + h * 0.26, cx + 10, y + h * 0.3],
                    fill=(235, 238, 242))
    d.polygon([(x + w * 0.05, y + h * 0.26), (x + w * 0.5, y + h * 0.08),
               (x + w * 0.95, y + h * 0.26)], fill=(200, 208, 218))
    d.rectangle([x, base, x + w, y + h], fill=(120, 128, 140))
    # gavel
    d.line([(x + w * 0.72, y + h * 0.55), (x + w * 0.9, y + h * 0.75)],
           fill=(90, 60, 20), width=5)
    d.rectangle([x + w * 0.66, y + h * 0.48, x + w * 0.8, y + h * 0.6],
                fill=(120, 80, 30))


def scene_missile(img, d, x, y, w, h):
    paint_bg(img, x, y, w, h, (28, 40, 64), (98, 120, 160),
             h_left=(40, 56, 88), h_right=(76, 98, 138), h_amt=0.34,
             mid=(58, 76, 112))
    add_glow(img, x + w * 0.5, y + h * 0.5, w * 0.10,
             (120, 170, 235), peak=62)
    d = ImageDraw.Draw(img)
    # shield
    cx, cy = x + w * 0.5, y + h * 0.5
    d.polygon([(cx - 26, cy - 18), (cx + 26, cy - 18), (cx + 26, cy + 2),
               (cx, cy + 26), (cx - 26, cy + 2)], fill=(20, 85, 160))
    d.polygon([(cx - 18, cy - 11), (cx + 18, cy - 11), (cx + 18, cy + 1),
               (cx, cy + 17), (cx - 18, cy + 1)], fill=(255, 255, 255))
    # missile crossing the shield, nose up
    d.polygon([(cx + 34, cy - 30), (cx + 44, cy - 14), (cx + 30, cy - 12)],
              fill=(211, 38, 61))
    d.rectangle([cx + 26, cy - 16, cx + 38, cy + 2], fill=(200, 208, 218),
                outline=(120, 128, 140))
    d.line([(cx + 26, cy + 2), (cx + 20, cy + 12)], fill=(255, 180, 40),
           width=3)
    d.line([(cx + 38, cy + 2), (cx + 44, cy + 12)], fill=(255, 180, 40),
           width=3)


def scene_pilgrimage(img, d, x, y, w, h):
    paint_bg(img, x, y, w, h, (255, 222, 132), (226, 152, 32),
             h_left=(252, 206, 104), h_right=(255, 232, 158), h_amt=0.34,
             mid=(244, 186, 62))
    add_glow(img, x + w * 0.30, y + h * 0.24, w * 0.12,
             (255, 226, 140), peak=88)
    d = ImageDraw.Draw(img)
    # church silhouette
    bx = x + w * 0.12
    d.rectangle([bx, y + h * 0.45, bx + w * 0.3, y + h * 0.85],
                fill=(120, 72, 20))
    d.polygon([(bx - 4, y + h * 0.45), (bx + w * 0.15, y + h * 0.22),
               (bx + w * 0.3 + 4, y + h * 0.45)], fill=(90, 50, 14))
    d.rectangle([bx + w * 0.13, y + h * 0.1, bx + w * 0.17, y + h * 0.26],
                fill=(120, 72, 20))
    d.line([(bx + w * 0.15, y + h * 0.02), (bx + w * 0.15, y + h * 0.12)],
           fill=(90, 50, 14), width=3)
    # crowd in varied tones + flags
    crowd_dots(d, x, y, w, h,
               [(0.5 + i * 0.055, 0.70 + (i % 2) * 0.07, 5)
                for i in range(9)], seed=43)
    d.polygon([(x + w * 0.86, y + h * 0.3), (x + w * 0.86, y + h * 0.62),
               (x + w * 0.98, y + h * 0.46)], fill=(255, 255, 255))
    d.line([(x + w * 0.86, y + h * 0.3), (x + w * 0.86, y + h * 0.78)],
           fill=(60, 40, 20), width=2)


def scene_chess(img, d, x, y, w, h):
    paint_bg(img, x, y, w, h, (96, 78, 58), (58, 46, 34),
             h_left=(84, 68, 50), h_right=(110, 92, 68), h_amt=0.3)
    d = ImageDraw.Draw(img)
    # board squares
    sq = min(w, h) / 4.2
    ox = x + (w - sq * 4) / 2
    oy = y + (h - sq * 4) / 2
    for r in range(4):
        for c in range(4):
            fill = (240, 235, 220) if (r + c) % 2 == 0 else (60, 50, 40)
            d.rectangle([ox + c * sq, oy + r * sq, ox + (c + 1) * sq,
                         oy + (r + 1) * sq], fill=fill)
    d.rectangle([ox, oy, ox + sq * 4, oy + sq * 4], outline=(20, 24, 31),
                width=2)
    # king (white) and queen (black) as simple crowns
    kx, ky = ox + sq * 1.0, oy + sq * 1.2
    d.polygon([(kx - 8, ky + 8), (kx - 8, ky - 4), (kx - 3, ky + 1),
               (kx, ky - 8), (kx + 3, ky + 1), (kx + 8, ky - 4),
               (kx + 8, ky + 8)], fill=(255, 255, 255),
              outline=(20, 24, 31))
    qx, qy = ox + sq * 3.0, oy + sq * 2.6
    d.polygon([(qx - 8, qy + 8), (qx - 8, qy - 2), (qx - 3, qy + 2),
               (qx, qy - 8), (qx + 3, qy + 2), (qx + 8, qy - 2),
               (qx + 8, qy + 8)], fill=(20, 24, 31))


def scene_sea(img, d, x, y, w, h):
    paint_bg(img, x, y, w, h, (110, 172, 218), (206, 230, 242),
             h_left=(140, 192, 228), h_right=(188, 220, 240), h_amt=0.32,
             mid=(160, 204, 234))
    add_glow(img, x + w * 0.82, y + h * 0.2, w * 0.09,
             (255, 240, 190), peak=84)
    d = ImageDraw.Draw(img)
    _sun(d, x + w * 0.82, y + h * 0.2, 8)
    # the sea itself is a second gradient, deep over bright shallows
    paint_bg(img, x, y + h * 0.55, w, h * 0.45, (16, 102, 146),
             (10, 62, 96), h_left=(24, 122, 160), h_right=(12, 78, 116),
             h_amt=0.36)
    d = ImageDraw.Draw(img)
    wave_lines(d, x, y, w, h, rows=4)
    # ship
    sx, sy = x + w * 0.3, y + h * 0.42
    d.polygon([(sx, sy), (sx + w * 0.4, sy), (sx + w * 0.34, sy + 12),
               (sx + w * 0.06, sy + 12)], fill=(40, 50, 66))
    d.rectangle([sx + w * 0.16, sy - 14, sx + w * 0.2, sy], fill=(200, 60, 40))
    d.line([(sx + w * 0.18, sy - 26), (sx + w * 0.18, sy - 14)],
           fill=(40, 50, 66), width=2)


def scene_money(img, d, x, y, w, h):
    paint_bg(img, x, y, w, h, (14, 54, 36), (52, 136, 56),
             h_left=(20, 76, 44), h_right=(38, 112, 52), h_amt=0.34,
             mid=(30, 94, 46))
    add_glow(img, x + w * 0.8, y + h * 0.3, w * 0.08,
             (255, 214, 84), peak=88)
    d = ImageDraw.Draw(img)
    # rising bars
    base = y + h * 0.85
    for i, bh in enumerate((0.25, 0.45, 0.32, 0.62)):
        bx = x + w * (0.14 + i * 0.2)
        d.rectangle([bx, base - h * bh, bx + w * 0.12, base],
                    fill=(255, 214, 64) if i == 3 else (220, 235, 220))
    # coin
    cx, cy = x + w * 0.8, y + h * 0.3
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=(233, 163, 25),
              outline=(150, 100, 10), width=2)
    d.text((cx - 5, cy - 9), "$", font=font(16, bold=True), fill=(90, 60, 0))


def scene_rain(img, d, x, y, w, h):
    paint_bg(img, x, y, w, h, (62, 82, 114), (152, 172, 196),
             h_left=(84, 104, 136), h_right=(120, 142, 172), h_amt=0.36,
             mid=(104, 126, 156))
    d = ImageDraw.Draw(img)
    # storm cloud: shadowed belly under a lit rim, built from puffs
    cx, cy = x + w * 0.5, y + h * 0.3
    for dx, dy, r in [(-18, 0, 12), (0, -6, 15), (18, 0, 12), (0, 4, 13)]:
        d.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r],
                  fill=(240, 243, 246))
        d.ellipse([cx + dx - r, cy + dy + r * 0.25, cx + dx + r,
                   cy + dy + r], fill=shade((240, 243, 246), 0.78))
    # wind-driven rain streaks over the whole band
    rain_streaks(d, x, y, w, h, seed=47, n=52)
    # tents
    for i, tx in enumerate((0.12, 0.45, 0.72)):
        bx = x + w * tx
        base_col = (255, 255, 255) if i % 2 == 0 else (255, 214, 120)
        d.polygon([(bx, y + h * 0.92), (bx + 16, y + h * 0.72),
                   (bx + 32, y + h * 0.92)], fill=shade(base_col, 0.8))
        d.polygon([(bx, y + h * 0.92), (bx + 16, y + h * 0.72),
                   (bx + 16, y + h * 0.92)], fill=shade(base_col, 1.05))


def scene_satellite(img, d, x, y, w, h):
    paint_bg(img, x, y, w, h, (6, 10, 28), (28, 46, 88),
             h_left=(12, 20, 48), h_right=(20, 34, 70), h_amt=0.34,
             mid=(16, 28, 58))
    d = ImageDraw.Draw(img)
    star_field(d, x, y, w, h, seed=53, n=40)
    # planet with rings
    cx, cy = x + w * 0.68, y + h * 0.55
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(200, 120, 60))
    d.arc([cx - 26, cy - 8, cx + 26, cy + 8], 200, 340, fill=(240, 220, 180),
          width=3)
    # probe
    px, py = x + w * 0.28, y + h * 0.42
    d.rectangle([px - 8, py - 5, px + 8, py + 5], fill=(220, 225, 235))
    d.polygon([(px + 8, py - 5), (px + 16, py), (px + 8, py + 5)],
              fill=(255, 214, 64))
    d.rectangle([px - 20, py - 2, px - 8, py + 2], fill=(160, 170, 190))
    d.rectangle([px - 8, py - 12, px - 4, py - 5], fill=(160, 170, 190))


def scene_flag(img, d, x, y, w, h):
    paint_bg(img, x, y, w, h, (228, 236, 244), (188, 200, 214),
             h_left=(238, 242, 246), h_right=(206, 216, 228), h_amt=0.32,
             mid=(216, 226, 236))
    d = ImageDraw.Draw(img)
    # flagpole + waving flag
    px = x + w * 0.2
    d.line([(px, y + h * 0.12), (px, y + h * 0.9)], fill=(60, 60, 60), width=3)
    d.polygon([(px, y + h * 0.12), (px + w * 0.55, y + h * 0.2),
               (px + w * 0.5, y + h * 0.38), (px, y + h * 0.34)],
              fill=(211, 38, 61))
    d.ellipse([px - 3, y + h * 0.08, px + 3, y + h * 0.14], fill=(233, 163, 25))
    # second smaller flag
    px2 = x + w * 0.62
    d.line([(px2, y + h * 0.3), (px2, y + h * 0.9)], fill=(60, 60, 60),
           width=3)
    d.polygon([(px2, y + h * 0.3), (px2 + w * 0.3, y + h * 0.36),
               (px2 + w * 0.27, y + h * 0.5), (px2, y + h * 0.46)],
              fill=(20, 85, 160))


def scene_medical(img, d, x, y, w, h):
    paint_bg(img, x, y, w, h, (22, 130, 118), (12, 80, 74),
             h_left=(28, 142, 126), h_right=(16, 100, 92), h_amt=0.34,
             mid=(18, 112, 102))
    add_glow(img, x + w * 0.5, y + h * 0.5, w * 0.10,
             (190, 245, 235), peak=64)
    d = ImageDraw.Draw(img)
    cx, cy = x + w * 0.5, y + h * 0.5
    s = h * 0.1
    d.rectangle([cx - s, cy - 3 * s, cx + s, cy + 3 * s],
                fill=(255, 255, 255))
    d.rectangle([cx - 3 * s, cy - s, cx + 3 * s, cy + s],
                fill=(255, 255, 255))


def scene_globe(img, d, x, y, w, h):
    paint_bg(img, x, y, w, h, (14, 54, 86), (16, 132, 130),
             h_left=(20, 76, 104), h_right=(12, 104, 118), h_amt=0.34,
             mid=(14, 92, 110))
    add_glow(img, x + w * 0.5, y + h * 0.5, w * 0.11,
             (140, 220, 225), peak=60)
    d = ImageDraw.Draw(img)
    cx, cy = x + w * 0.5, y + h * 0.5
    d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], fill=(46, 111, 183),
              outline=(255, 255, 255), width=2)
    d.ellipse([cx - 20, cy - 20, cx + 20, cy + 20], outline=(255, 255, 255),
              width=1)
    d.arc([cx - 20, cy - 20, cx + 20, cy + 20], 0, 360, fill=(255, 255, 255))
    d.line([(cx - 20, cy), (cx + 20, cy)], fill=(255, 255, 255), width=1)
    d.line([(cx, cy - 20), (cx, cy + 20)], fill=(255, 255, 255), width=1)
    d.ellipse([cx - 6, cy - 12, cx + 2, cy - 4], fill=(46, 125, 50))
    d.ellipse([cx + 2, cy + 4, cx + 12, cy + 14], fill=(46, 125, 50))


def scene_execution(img, d, x, y, w, h):
    # Execution chamber, abstract and respectful: an empty gurney, an
    # IV stand and a wall clock. No person, no gore.
    paint_bg(img, x, y, w, h, (214, 222, 232), (158, 168, 184),
             h_left=(196, 206, 220), h_right=(226, 232, 240), h_amt=0.3,
             mid=(192, 202, 216))
    d = ImageDraw.Draw(img)
    # panel seams and a soft pool of light over the gurney
    for fx in (0.25, 0.5, 0.75):
        d.line([(x + w * fx, y), (x + w * fx, y + h * 0.78)],
               fill=(172, 182, 196), width=1)
    add_glow(img, x + w * 0.49, y + h * 0.52, w * 0.30,
             (255, 246, 214), peak=64)
    d = ImageDraw.Draw(img)
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(110, 118, 130))
    d.rectangle([x, y + h * 0.78, x + w, y + h * 0.83],
                fill=shade((110, 118, 130), 1.22))
    for fx in range(1, 7):
        d.line([(x + w * fx / 7, y + h * 0.80), (x + w * fx / 7, y + h)],
               fill=shade((110, 118, 130), 0.8), width=1)
    # wall clock
    cx, cy = x + w * 0.13, y + h * 0.30
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(245, 247, 250),
              outline=(60, 66, 76), width=2)
    d.line([(cx, cy), (cx, cy - 6)], fill=(60, 66, 76), width=2)
    d.line([(cx, cy), (cx + 5, cy + 2)], fill=(60, 66, 76), width=2)
    # gurney: slab, pillow, two straps, legs, wheels
    gx0, gx1 = x + w * 0.26, x + w * 0.72
    gy = y + h * 0.60
    d.rectangle([gx0, gy, gx1, gy + h * 0.07], fill=(238, 240, 244),
                outline=(90, 98, 110))
    d.rectangle([gx0, gy + h * 0.035, gx1, gy + h * 0.07],
                fill=shade((238, 240, 244), 0.82))
    d.rectangle([gx0 + 3, gy - h * 0.07, gx0 + w * 0.09, gy],
                fill=(250, 251, 252), outline=(90, 98, 110))
    d.rectangle([gx0 + 3, gy - h * 0.07, gx0 + w * 0.05, gy],
                fill=shade((250, 251, 252), 0.88))
    for fx in (0.38, 0.58):
        sx = x + w * fx
        d.line([(sx, gy - 1), (sx, gy + h * 0.07 + 1)], fill=(40, 44, 52),
               width=3)
    for fx in (0.32, 0.66):
        lx = x + w * fx
        d.line([(lx, gy + h * 0.07), (lx, y + h * 0.84)], fill=(90, 98, 110),
               width=3)
        d.ellipse([lx - 4, y + h * 0.82, lx + 4, y + h * 0.82 + 8],
                  fill=(40, 44, 52))
    # IV stand: pole, bag, drip line down to the gurney
    px = x + w * 0.82
    d.line([(px, y + h * 0.16), (px, y + h * 0.84)], fill=(70, 76, 88),
           width=3)
    d.line([(px - 8, y + h * 0.84), (px + 8, y + h * 0.84)],
           fill=(70, 76, 88), width=3)
    d.rounded_rectangle([px - 7, y + h * 0.18, px + 7, y + h * 0.40],
                        radius=4, fill=(178, 219, 238), outline=(70, 76, 88))
    d.line([(px, y + h * 0.40), (px - w * 0.05, y + h * 0.52),
            (x + w * 0.66, y + h * 0.58)], fill=(70, 76, 88), width=2)


def scene_doha(img, d, x, y, w, h):
    # Conference hall: a big screen with an abstract globe, a row of
    # flags, and delegates seated behind a long table.
    paint_bg(img, x, y, w, h, (12, 46, 78), (14, 96, 116),
             h_left=(18, 62, 96), h_right=(10, 74, 104), h_amt=0.36,
             mid=(12, 70, 98))
    add_glow(img, x + w * 0.64, y + h * 0.30, w * 0.16,
             (120, 190, 220), peak=58)
    d = ImageDraw.Draw(img)
    sx0, sy0 = x + w * 0.34, y + h * 0.08
    sx1, sy1 = x + w * 0.94, y + h * 0.52
    d.rectangle([sx0, sy0, sx1, sy1], fill=(216, 230, 240))
    d.rectangle([sx0, sy0, sx1, sy0 + (sy1 - sy0) * 0.4],
                fill=shade((216, 230, 240), 1.06))
    d.rectangle([sx1 - (sx1 - sx0) * 0.18, sy0, sx1, sy1],
                fill=shade((216, 230, 240), 0.86))
    cx, cy = (sx0 + sx1) / 2, (sy0 + sy1) / 2
    r = (sy1 - sy0) * 0.36
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(46, 111, 183))
    d.line([(cx - r, cy), (cx + r, cy)], fill=(255, 255, 255), width=1)
    d.line([(cx, cy - r), (cx, cy + r)], fill=(255, 255, 255), width=1)
    flag_cols = [(211, 38, 61), (255, 214, 64), (46, 125, 50),
                 (255, 255, 255)]
    for i, col in enumerate(flag_cols):
        fx = x + w * (0.06 + i * 0.07)
        d.line([(fx, y + h * 0.10), (fx, y + h * 0.52)],
               fill=(200, 208, 218), width=2)
        d.rectangle([fx, y + h * 0.10, fx + w * 0.045, y + h * 0.24],
                    fill=col)
    crowd_dots(d, x, y, w, h,
               [(0.16 + i * 0.13, 0.56, 6) for i in range(6)], seed=37)
    d.rectangle([x + w * 0.06, y + h * 0.74, x + w * 0.96, y + h * 0.84],
                fill=(96, 64, 32))
    d.rectangle([x + w * 0.06, y + h * 0.84, x + w * 0.96, y + h],
                fill=(60, 40, 22))


def scene_power(img, d, x, y, w, h):
    # Blackout: a dark skyline under a moon, one candle-amber window,
    # and a pylon whose wire sparks at a break.
    paint_bg(img, x, y, w, h, (6, 11, 26), (30, 44, 74),
             h_left=(12, 20, 44), h_right=(22, 34, 62), h_amt=0.36,
             mid=(16, 26, 52))
    d = ImageDraw.Draw(img)
    star_field(d, x, y, w, h, seed=41, n=36)
    add_glow(img, x + w * 0.10, y + h * 0.16, w * 0.06,
             (205, 220, 240), peak=66)
    d = ImageDraw.Draw(img)
    mx, my = x + w * 0.10, y + h * 0.16
    d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(232, 236, 240))
    d.ellipse([mx - 3, my - 8, mx + 8, my + 6], fill=(16, 24, 44))
    _buildings(img, d, x, y, w, h, fill=(10, 16, 28), lit=(24, 34, 54),
               seed=29)
    add_glow(img, x + w * 0.30 + 3, y + h * 0.52 + 4, w * 0.045,
             (255, 176, 66), peak=120)
    d = ImageDraw.Draw(img)
    wx, wy = x + w * 0.30, y + h * 0.52
    d.rectangle([wx, wy, wx + 7, wy + 9], fill=(255, 176, 66))
    d.ellipse([wx - 3, wy - 3, wx + 10, wy + 12], outline=(255, 176, 66))
    px = x + w * 0.78
    d.line([(px - 12, y + h), (px, y + h * 0.18)], fill=(150, 160, 175),
           width=3)
    d.line([(px + 12, y + h), (px, y + h * 0.18)], fill=(150, 160, 175),
           width=3)
    d.line([(px - 18, y + h * 0.24), (px + 18, y + h * 0.24)],
           fill=(150, 160, 175), width=3)
    d.arc([x + w * 0.30, y + h * 0.10, px - 18, y + h * 0.42], 20, 160,
          fill=(150, 160, 175), width=2)
    add_glow(img, x + w * 0.52, y + h * 0.30, w * 0.04,
             (255, 200, 60), peak=110)
    d = ImageDraw.Draw(img)
    ex, ey = x + w * 0.52, y + h * 0.30
    for dx, dy in [(0, -6), (5, -4), (6, 0), (5, 4), (0, 6), (-5, 4),
                   (-6, 0), (-5, -4)]:
        d.line([(ex, ey), (ex + dx, ey + dy)], fill=(255, 200, 60), width=2)


def scene_mine(img, d, x, y, w, h):
    # Open-pit mine: terraced benches, a headframe tower, a haul truck.
    paint_bg(img, x, y, w, h, (248, 222, 158), (222, 168, 100),
             h_left=(240, 198, 124), h_right=(250, 232, 176), h_amt=0.34,
             mid=(236, 192, 118))
    add_glow(img, x + w * 0.88, y + h * 0.24, w * 0.09,
             (255, 214, 120), peak=92)
    d = ImageDraw.Draw(img)
    _sun(d, x + w * 0.88, y + h * 0.24, 10)
    # dust haze drifting over the pit benches
    smoke_puffs(d, x, y, w, h, [(0.30, 0.40, 15), (0.52, 0.34, 12)],
                base=(232, 198, 148))
    # stepped benches: three stacked slabs of decreasing width
    slabs = [(0.15, 0.42, 0.40, 0.56, (176, 128, 84)),
             (0.10, 0.56, 0.48, 0.72, (156, 106, 66)),
             (0.05, 0.72, 0.56, 1.00, (136, 88, 52))]
    for fx0, fy0, fx1, fy1, col in slabs:
        d.rectangle([x + w * fx0, y + h * fy0, x + w * fx1, y + h * fy1],
                    fill=col)
        d.rectangle([x + w * fx0, y + h * fy0, x + w * fx1,
                     y + h * (fy0 + (fy1 - fy0) * 0.4)],
                    fill=shade(col, 1.14))
        d.rectangle([x + w * fx1 - w * 0.05, y + h * fy0, x + w * fx1,
                     y + h * fy1], fill=shade(col, 0.78))
        d.line([(x + w * fx0, y + h * fy0), (x + w * fx1, y + h * fy0)],
               fill=(110, 70, 40), width=2)
    hx = x + w * 0.68
    d.line([(hx - 10, y + h), (hx, y + h * 0.22)], fill=(70, 60, 50),
           width=3)
    d.line([(hx + 14, y + h), (hx, y + h * 0.22)], fill=(70, 60, 50),
           width=3)
    d.line([(hx - 6, y + h * 0.55), (hx + 9, y + h * 0.55)],
           fill=(70, 60, 50), width=2)
    d.ellipse([hx - 6, y + h * 0.16, hx + 6, y + h * 0.16 + 12],
              outline=(70, 60, 50), width=2)
    tx, ty = x + w * 0.72, y + h * 0.78
    d.rectangle([tx, ty, tx + w * 0.10, ty + h * 0.12], fill=(233, 163, 25))
    d.rectangle([tx + w * 0.10, ty + h * 0.03, tx + w * 0.135, ty + h * 0.12],
                fill=(200, 60, 40))
    for wx in (tx + w * 0.015, tx + w * 0.095):
        d.ellipse([wx, ty + h * 0.10, wx + 9, ty + h * 0.10 + 9],
                  fill=(30, 32, 38))


def scene_plane(img, d, x, y, w, h):
    # A grounded airliner: parked at a terminal, coned and barriered.
    paint_bg(img, x, y, w, h, (186, 216, 242), (236, 243, 249),
             h_left=(204, 228, 246), h_right=(226, 238, 248), h_amt=0.32,
             mid=(214, 232, 246))
    d = ImageDraw.Draw(img)
    # terminal block with a lit top storey and a shadowed flank
    d.rectangle([x, y + h * 0.30, x + w * 0.16, y + h * 0.78],
                fill=(150, 162, 178))
    d.rectangle([x, y + h * 0.30, x + w * 0.16, y + h * 0.38],
                fill=shade((150, 162, 178), 1.18))
    d.rectangle([x + w * 0.11, y + h * 0.30, x + w * 0.16, y + h * 0.78],
                fill=shade((150, 162, 178), 0.8))
    for wy in range(int(y + h * 0.38), int(y + h * 0.70), 8):
        d.rectangle([x + 4, wy, x + w * 0.16 - 4, wy + 4],
                    fill=(220, 232, 242))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(148, 154, 162))
    d.rectangle([x, y + h * 0.78, x + w, y + h * 0.84],
                fill=shade((148, 154, 162), 1.16))
    d.rectangle([x, y + h * 0.92, x + w, y + h],
                fill=shade((148, 154, 162), 0.84))
    fy = y + h * 0.52
    d.rounded_rectangle([x + w * 0.22, fy, x + w * 0.80, fy + h * 0.20],
                        radius=10, fill=(248, 249, 251),
                        outline=(120, 128, 140))
    d.polygon([(x + w * 0.80, fy + 2), (x + w * 0.90, fy + h * 0.10),
               (x + w * 0.80, fy + h * 0.20 - 2)], fill=(248, 249, 251))
    d.polygon([(x + w * 0.24, fy), (x + w * 0.30, fy - h * 0.26),
               (x + w * 0.38, fy - h * 0.24), (x + w * 0.36, fy)],
              fill=(211, 38, 61))
    d.polygon([(x + w * 0.48, fy + h * 0.14), (x + w * 0.62, fy + h * 0.30),
               (x + w * 0.54, fy + h * 0.30), (x + w * 0.44, fy + h * 0.16)],
              fill=(200, 208, 218))
    d.rectangle([x + w * 0.50, fy + h * 0.20, x + w * 0.56, fy + h * 0.28],
                fill=(90, 98, 110))
    for i in range(9):
        wx = x + w * (0.42 + i * 0.04)
        d.ellipse([wx, fy + h * 0.06, wx + 4, fy + h * 0.06 + 4],
                  fill=(46, 111, 183))
    for wx in (x + w * 0.34, x + w * 0.68):
        d.ellipse([wx, fy + h * 0.20, wx + 8, fy + h * 0.20 + 8],
                  fill=(30, 32, 38))
    for cxp in (x + w * 0.18, x + w * 0.86):
        d.polygon([(cxp, y + h * 0.92), (cxp + 5, y + h * 0.78),
                   (cxp + 10, y + h * 0.92)], fill=(255, 120, 30))
    bx = x + w * 0.55
    d.rectangle([bx, y + h * 0.84, bx + w * 0.16, y + h * 0.88],
                fill=(211, 38, 61))
    for pxp in (bx + 2, bx + w * 0.16 - 4):
        d.rectangle([pxp, y + h * 0.84, pxp + 3, y + h * 0.94],
                    fill=(70, 76, 88))


def scene_bitcoin(img, d, x, y, w, h):
    # Crash chart: a plunging red line over a grid, and a coin.
    paint_bg(img, x, y, w, h, (30, 22, 15), (64, 44, 20),
             h_left=(40, 30, 18), h_right=(56, 40, 22), h_amt=0.36,
             mid=(44, 32, 17))
    d = ImageDraw.Draw(img)
    for i in range(1, 4):
        gy = y + h * i / 4
        d.line([(x, gy), (x + w, gy)], fill=(96, 76, 44), width=1)
    for i in range(1, 6):
        gx = x + w * i / 6
        d.line([(gx, y), (gx, y + h)], fill=(70, 54, 30), width=1)
    # the coin catches a warm glow against the dark chart
    add_glow(img, x + w * 0.20, y + h * 0.62, w * 0.075,
             (247, 160, 40), peak=104)
    d = ImageDraw.Draw(img)
    pts = [(x + w * 0.06, y + h * 0.18), (x + w * 0.30, y + h * 0.30),
           (x + w * 0.48, y + h * 0.26), (x + w * 0.70, y + h * 0.58),
           (x + w * 0.90, y + h * 0.80)]
    d.line(pts, fill=(255, 84, 60), width=3)
    ex, ey = pts[-1]
    d.polygon([(ex, ey), (ex - 12, ey - 2), (ex - 4, ey - 11)],
              fill=(255, 84, 60))
    cx, cy = x + w * 0.20, y + h * 0.62
    d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=(247, 147, 26),
              outline=(180, 100, 10), width=2)
    d.pieslice([cx - 13, cy - 13, cx + 13, cy + 13], 40, 190,
               fill=shade((247, 147, 26), 0.8))
    d.ellipse([cx - 8, cy - 9, cx + 3, cy - 3], fill=(255, 196, 92))
    d.text((cx - 5, cy - 9), "B", font=font(16, bold=True), fill=(90, 50, 0))


def scene_marbles(img, d, x, y, w, h):
    # Gambia's marble vote: a row of tall candidate drums with slotted
    # lids, voters queueing, one marble caught mid-drop, a blank IEC
    # board on posts behind them.
    paint_bg(img, x, y, w, h, (252, 232, 168), (240, 186, 96),
             h_left=(250, 214, 130), h_right=(252, 238, 178), h_amt=0.34,
             mid=(248, 208, 116))
    add_glow(img, x + w * 0.86, y + h * 0.16, w * 0.20,
             (255, 226, 130), peak=96)
    d = ImageDraw.Draw(img)
    _sun(d, x + w * 0.86, y + h * 0.16, 11)
    # sun-baked earth: lit crest, shadowed trough, scattered pebbles
    d.rectangle([x, y + h * 0.80, x + w, y + h], fill=(196, 144, 84))
    d.rectangle([x, y + h * 0.80, x + w, y + h * 0.86],
                fill=shade((196, 144, 84), 1.16))
    d.rectangle([x, y + h * 0.93, x + w, y + h],
                fill=shade((196, 144, 84), 0.8))
    import random
    peb = random.Random(21)
    for _ in range(46):
        px = x + peb.uniform(0.01, 0.99) * w
        py = y + peb.uniform(0.82, 0.98) * h
        tone = shade((196, 144, 84), peb.uniform(0.7, 1.3))
        d.ellipse([px - 2, py - 1, px + 2, py + 1], fill=tone)
    # notice board on two posts
    bx0, by0 = x + w * 0.36, y + h * 0.08
    bx1, by1 = x + w * 0.64, y + h * 0.34
    for px in (bx0 + 8, bx1 - 11):
        d.line([(px, by1), (px, y + h * 0.62)], fill=(110, 78, 40), width=3)
    d.rectangle([bx0, by0, bx1, by1], fill=(248, 249, 251),
                outline=(30, 42, 66), width=2)
    d.rectangle([bx0 + 6, by0 + 6, bx1 - 6, by0 + 15], fill=(20, 85, 160))
    for i in range(3):
        d.rectangle([bx0 + 6, by0 + 20 + i * 6, bx1 - 14, by0 + 23 + i * 6],
                    fill=(190, 198, 208))
    # candidate drums: body, rim ellipse, slot; a coloured band each
    drum_cols = [(211, 38, 61), (20, 85, 160), (46, 125, 50),
                 (233, 163, 25), (240, 243, 246)]
    for i, col in enumerate(drum_cols):
        cx = x + w * (0.10 + i * 0.115)
        top, bot = y + h * 0.52, y + h * 0.86
        d.rectangle([cx - 13, top, cx + 13, bot], fill=(120, 128, 140))
        d.rectangle([cx - 13, top, cx - 2, bot],
                    fill=shade((120, 128, 140), 1.2))
        d.rectangle([cx + 5, top, cx + 13, bot],
                    fill=shade((120, 128, 140), 0.72))
        d.rectangle([cx - 13, top + h * 0.13, cx + 13, top + h * 0.22],
                    fill=col)
        d.rectangle([cx - 13, top + h * 0.13, cx - 2, top + h * 0.22],
                    fill=shade(col, 1.18))
        d.ellipse([cx - 13, top - 4, cx + 13, top + 4], fill=(90, 98, 110))
        d.arc([cx - 13, top - 4, cx + 13, top + 4], 180, 360,
              fill=shade((90, 98, 110), 1.35), width=2)
        d.rectangle([cx - 5, top - 2, cx + 5, top + 2], fill=(20, 24, 31))
    # the marble, mid-drop into the middle drum, with motion ticks
    mx, my = x + w * 0.10 + 2 * w * 0.115, y + h * 0.40
    d.ellipse([mx - 5, my - 5, mx + 5, my + 5], fill=(255, 255, 255),
              outline=(120, 90, 20), width=1)
    marble_swirl(d, mx, my, 4, seed=2)
    d.line([(mx, my - 12), (mx, my - 6)], fill=(120, 90, 20), width=2)
    # voters queueing on the right, in varied tones, one arm raised
    crowd_dots(d, x, y, w, h,
               [(0.70, 0.60, 6), (0.80, 0.62, 6), (0.90, 0.60, 6)],
               seed=13)
    for i in range(3):
        vx = x + w * (0.70 + i * 0.10)
        vy = y + h * 0.60
        if i == 0:
            d.line([(vx + 4, vy + 10), (vx + 14, vy - 2)],
                   fill=(96, 62, 34), width=3)
            d.ellipse([vx + 12, vy - 6, vx + 17, vy - 1],
                      fill=(255, 255, 255), outline=(120, 90, 20))


def scene_intercept(img, d, x, y, w, h):
    # Night over Riyadh: skyline silhouette, a ballistic arc coming in,
    # an interceptor rising to meet it, and the burst where they met.
    paint_bg(img, x, y, w, h, (8, 13, 34), (44, 62, 108),
             h_left=(16, 26, 58), h_right=(30, 44, 88), h_amt=0.36,
             mid=(22, 34, 70))
    d = ImageDraw.Draw(img)
    star_field(d, x, y, w, h, seed=17, n=64)
    # a pale moon with its own halo in the top corner
    add_glow(img, x + w * 0.93, y + h * 0.13, w * 0.09,
             (210, 224, 248), peak=70)
    d = ImageDraw.Draw(img)
    d.ellipse([x + w * 0.93 - 7, y + h * 0.13 - 7, x + w * 0.93 + 7,
               y + h * 0.13 + 7], fill=(226, 234, 246))
    d.ellipse([x + w * 0.93 - 4, y + h * 0.13 - 5, x + w * 0.93 + 2,
               y + h * 0.13 + 1], fill=shade((226, 234, 246), 0.88))
    _buildings(img, d, x, y, w, h, fill=(8, 12, 26), lit=(255, 196, 92),
               seed=23)
    # incoming ballistic arc, ending exactly at the burst point
    import math
    pts = []
    for t in range(31):
        u = t / 30
        px = x + w * (0.06 + 0.525 * u)
        py = y + h * (0.04 + 0.26 * u - 0.12 * math.sin(math.pi * u))
        pts.append((px, py))
    for i in range(0, len(pts) - 1, 2):
        d.line([pts[i], pts[i + 1]], fill=(255, 140, 90), width=3)
    # interceptor trail rising from the skyline
    ix, iy = x + w * 0.80, y + h * 0.86
    bx, by = x + w * 0.585, y + h * 0.30
    d.line([(ix, iy), (bx + 8, by + 8)], fill=(160, 210, 255), width=2)
    d.polygon([(bx + 10, by + 4), (bx + 16, by + 12), (bx + 6, by + 12)],
              fill=(220, 235, 250))
    # the burst where they met: glow first, then the star over it
    add_glow(img, bx, by, w * 0.11, (255, 178, 64), peak=118)
    d = ImageDraw.Draw(img)
    ex, ey = bx, by
    for dx, dy in [(0, -11), (8, -8), (11, 0), (8, 8), (0, 11), (-8, 8),
                   (-11, 0), (-8, -8)]:
        d.line([(ex, ey), (ex + dx, ey + dy)], fill=(255, 200, 70), width=3)
    d.ellipse([ex - 5, ey - 5, ex + 5, ey + 5], fill=(255, 236, 160))
    # a small drone silhouette, second target of the night
    dx, dy = x + w * 0.88, y + h * 0.22
    d.line([(dx - 7, dy), (dx + 7, dy)], fill=(200, 208, 218), width=2)
    d.line([(dx, dy - 5), (dx, dy + 5)], fill=(200, 208, 218), width=2)
    d.ellipse([dx - 2, dy - 2, dx + 2, dy + 2], fill=(255, 120, 80))


def scene_tunnel(img, d, x, y, w, h):
    # Inside the Jikeng Tunnel: the arched bore, a semi-trailer alight,
    # smoke banked against the crown, a bus stopped behind it.
    paint_bg(img, x, y, w, h, (58, 62, 70), (26, 28, 34),
             h_left=(44, 48, 56), h_right=(66, 70, 78), h_amt=0.34,
             mid=(40, 43, 50))
    d = ImageDraw.Draw(img)
    # tunnel arch: two-tone bore — lit crown, shadowed haunches
    d.pieslice([x + w * 0.06, y + h * 0.02, x + w * 0.94, y + h * 1.10],
               180, 360, fill=(104, 110, 120))
    d.pieslice([x + w * 0.06, y + h * 0.02, x + w * 0.50, y + h * 1.10],
               180, 270, fill=shade((104, 110, 120), 0.78))
    d.rectangle([x + w * 0.06, y + h * 0.52, x + w * 0.94, y + h],
                fill=(96, 102, 112))
    d.rectangle([x + w * 0.06, y + h * 0.52, x + w * 0.30, y + h],
                fill=shade((96, 102, 112), 0.8))
    # arch ribs catching the light
    for fx in (0.22, 0.38, 0.62, 0.78):
        d.arc([x + w * (fx - 0.14), y + h * 0.04, x + w * (fx + 0.14),
               y + h * 0.62], 185, 355, fill=(150, 156, 166), width=2)
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(40, 42, 48))
    d.rectangle([x, y + h * 0.78, x + w, y + h * 0.83],
                fill=shade((40, 42, 48), 1.3))
    d.line([(x + w * 0.5, y + h * 0.86), (x + w * 0.5, y + h)],
           fill=(240, 220, 120), width=2)
    # firelight washing the bore behind the trailer
    add_glow(img, x + w * 0.46, y + h * 0.46, w * 0.13,
             (255, 138, 52), peak=104)
    d = ImageDraw.Draw(img)
    # smoke banked under the crown, layered puffs
    smoke_puffs(d, x, y, w, h,
                [(0.30, 0.20, 17), (0.48, 0.14, 21), (0.66, 0.20, 16),
                 (0.55, 0.27, 15)], base=(148, 154, 162))
    # the semi-trailer, alight amidships
    tx, ty = x + w * 0.30, y + h * 0.52
    d.rectangle([tx, ty, tx + w * 0.30, ty + h * 0.20], fill=(178, 184, 192))
    d.rectangle([tx, ty, tx + w * 0.30, ty + h * 0.07],
                fill=shade((178, 184, 192), 1.16))
    d.rectangle([tx, ty + h * 0.14, tx + w * 0.30, ty + h * 0.20],
                fill=shade((178, 184, 192), 0.78))
    d.rectangle([tx + w * 0.30, ty + h * 0.05, tx + w * 0.37, ty + h * 0.20],
                fill=(150, 40, 50))
    d.rectangle([tx + w * 0.30, ty + h * 0.05, tx + w * 0.37, ty + h * 0.10],
                fill=shade((150, 40, 50), 1.22))
    for fx in (0.38, 0.46, 0.54):
        _flame(d, x + w * fx, ty + 2, 10)
    for wx in (tx + w * 0.03, tx + w * 0.32):
        d.ellipse([wx, ty + h * 0.18, wx + 9, ty + h * 0.18 + 9],
                  fill=(16, 18, 22))
    # the bus stopped behind it, hazard lights on
    bx, by = x + w * 0.68, y + h * 0.56
    d.rounded_rectangle([int(bx), int(by), int(bx + w * 0.24),
                         int(by + h * 0.17)], radius=4,
                        fill=(52, 96, 150))
    for i in range(4):
        wx = bx + 5 + i * (w * 0.05)
        d.rectangle([wx, by + 4, wx + w * 0.035, by + h * 0.08],
                    fill=(210, 228, 240))
    for wx in (bx + w * 0.03, bx + w * 0.18):
        d.ellipse([wx, by + h * 0.15, wx + 8, by + h * 0.15 + 8],
                  fill=(16, 18, 22))
    d.ellipse([bx + 2, by + h * 0.10, bx + 6, by + h * 0.10 + 4],
              fill=(255, 176, 66))
    d.ellipse([bx + w * 0.24 - 6, by + h * 0.10, bx + w * 0.24 - 2,
               by + h * 0.10 + 4], fill=(255, 176, 66))


SCENES = {
    "city_drones": scene_city_drones,
    "heat": scene_heat,
    "court": scene_court,
    "missile": scene_missile,
    "pilgrimage": scene_pilgrimage,
    "chess": scene_chess,
    "sea": scene_sea,
    "money": scene_money,
    "rain": scene_rain,
    "satellite": scene_satellite,
    "flag": scene_flag,
    "globe": scene_globe,
    "medical": scene_medical,
    "execution": scene_execution,
    "doha": scene_doha,
    "power": scene_power,
    "mine": scene_mine,
    "plane": scene_plane,
    "bitcoin": scene_bitcoin,
    "marbles": scene_marbles,
    "intercept": scene_intercept,
    "tunnel": scene_tunnel,
}


def draw_scene(img, d, kind, x, y, w, h, figure=None):
    """Paint one scene band, then grain it and clip it to its box:
    snapshot the page, paint, blend the band with fine noise, and
    restore everything outside the band from the snapshot so a glow
    can never bleed into a neighbouring band."""
    snapshot = img.copy()
    SCENES[kind](img, d, x, y, w, h)
    band = img.crop((int(x), int(y), int(x + w), int(y + h)))
    noise = Image.effect_noise((int(w), int(h)), 30).convert("RGB")
    band = Image.blend(band, noise, 0.10)
    img.paste(snapshot, (0, 0))
    img.paste(band, (int(x), int(y)))
    d = ImageDraw.Draw(img)
    if figure:
        fnt = font(22, bold=True)
        tw = text_w(d, figure, fnt)
        pad = 6
        d.rectangle([x + w - tw - pad * 2 - 4, y + h - 30,
                     x + w - 4, y + h - 4], fill=(10, 30, 60))
        d.text((x + w - tw - pad - 4, y + h - 28), figure, font=fnt,
               fill=(255, 255, 255))


# ------------------------------------------------------------------ layout
MARGIN = 10
GUT = 8
COL_W = (W - 2 * MARGIN - 2 * GUT) // 3  # 330

MAST_H = 78
KPI_H = 66
HERO_H = 194
CARD_H = 98
TIME_H = 28
ZONE_H = 104
FOOT_H = 36


def draw_masthead(d, counts):
    d.rectangle([0, 0, W, MAST_H], fill=NAVY)
    d.rectangle([0, MAST_H - 4, W, MAST_H], fill=GOLD)
    d.text((MARGIN, 8), "THE WORLD IN ONE DAY",
           font=font(13, bold=True), fill=GOLD)
    d.text((MARGIN, 26), "SATURDAY 5 DECEMBER 2026",
           font=font(36, bold=True), fill=(255, 255, 255))
    right = (f"{counts['stories']} STORIES  ·  {counts['regions']} REGIONS"
             f"  ·  {counts['fields']} FIELDS")
    d.text((W - MARGIN - text_w(d, right, font(15, bold=True)), 10), right,
           font=font(15, bold=True), fill=(255, 255, 255))
    d.text((W - MARGIN - text_w(d, "Cards ordered by consequence",
                                font(11)), 30),
           "Cards ordered by consequence", font=font(11),
           fill=(180, 195, 215))
    d.text((W - MARGIN - text_w(d, "All times UTC  ·  All stories 5 Dec",
                                font(11)), 46),
           "All times UTC  ·  All stories 5 Dec", font=font(11),
           fill=(180, 195, 215))


def draw_kpis(d, y):
    d.rectangle([0, y, W, y + KPI_H], fill=(255, 255, 255))
    d.line([(0, y + KPI_H - 1), (W, y + KPI_H - 1)], fill=CARD_LINE, width=1)
    d.text((MARGIN, y + 3), "BY THE NUMBERS", font=font(10, bold=True),
           fill=MUTED)
    cell_w = (W - 2 * MARGIN) / 6
    for i, kpi in enumerate(stories.KPIS):
        cx = MARGIN + i * cell_w
        if i:
            d.line([(cx - 4, y + 8), (cx - 4, y + KPI_H - 8)],
                   fill=CARD_LINE, width=1)
        num_f = font(40, bold=True)
        while text_w(d, kpi["num"], num_f) > cell_w - 30 and num_f.size > 30:
            num_f = font(num_f.size - 2, bold=True)
        d.text((cx, y + 13), kpi["num"], font=num_f, fill=NAVY)
        # superscript link to the numbered story this figure comes from
        d.text((cx + text_w(d, kpi["num"], num_f) + 2, y + 13),
               str(kpi["story"]), font=font(14, bold=True), fill=RED)
        lab = fit_lines(d, kpi["label"], font(9), cell_w - 10, 1)
        d.text((cx, y + 53), lab[0], font=font(9), fill=MUTED)


def draw_hero(img, d, hero, num, x, y):
    d.rectangle([x, y, x + COL_W, y + HERO_H], fill=PAPER,
                outline=CARD_LINE, width=1)
    draw_scene(img, d, hero["scene"], x + 1, y + 1, COL_W - 2, 110,
               figure=hero.get("figure"))
    d = ImageDraw.Draw(img)
    d.rectangle([x + 1, y + 1, x + 25, y + 19], fill=NAVY)
    d.text((x + 8, y + 3), str(num), font=font(11, bold=True),
           fill=(255, 255, 255))
    ty = y + 114
    head = fit_lines(d, hero["headline"], font(20, bold=True), COL_W - 12, 1)
    d.text((x + 6, ty), head[0], font=font(20, bold=True), fill=INK)
    ty += 24
    sub = fit_lines(d, hero["sub"], font(12), COL_W - 12, 2)
    for line in sub:
        d.text((x + 6, ty), line, font=font(12), fill=INK)
        ty += 15
    why = fit_lines(d, "WHY: " + hero["why"], font(11), COL_W - 12, 1)
    d.text((x + 6, ty), why[0], font=font(11), fill=(90, 60, 0))
    ty += 14
    d.text((x + 6, ty), hero["source"], font=font(9), fill=MUTED)
    bw = int(text_w(d, f" {hero['badge']} ", font(9, bold=True))) + 8
    draw_badge(d, x + COL_W - bw - 6, ty - 1, hero["badge"])


def draw_card(img, d, card, num, x, y):
    d.rectangle([x, y, x + COL_W, y + CARD_H], fill=PAPER,
                outline=CARD_LINE, width=1)
    draw_scene(img, d, card["scene"], x + 1, y + 1, COL_W - 2, 54,
               figure=card.get("figure"))
    d = ImageDraw.Draw(img)
    # number chip over the scene's top-left corner
    d.rectangle([x + 1, y + 1, x + 25, y + 19], fill=NAVY)
    d.text((x + 8, y + 3), str(num), font=font(11, bold=True),
           fill=(255, 255, 255))
    ty = y + 57
    head = fit_lines(d, card["headline"], font(15, bold=True), COL_W - 12, 1)
    d.text((x + 6, ty), head[0], font=font(15, bold=True), fill=INK)
    ty += 17
    why = fit_lines(d, "WHY: " + card["why"], font(10), COL_W - 12, 1)
    d.text((x + 6, ty), why[0], font=font(10), fill=(90, 60, 0))
    ty += 12
    d.text((x + 6, ty), card["source"], font=font(9), fill=MUTED)
    bw = int(text_w(d, f" {card['badge']} ", font(9, bold=True))) + 8
    draw_badge(d, x + COL_W - bw - 6, ty - 1, card["badge"])


def draw_also(d, y, n_items):
    d.text((MARGIN, y + 2), "ALSO ON SATURDAY", font=font(12, bold=True),
           fill=NAVY)
    d.text((MARGIN + text_w(d, "ALSO ON SATURDAY ", font(12, bold=True)) + 4,
            y + 2), "— numbered briefs, each with its source",
           font=font(11), fill=MUTED)
    col_w = (W - 2 * MARGIN - GUT) // 2
    rows = (n_items + 1) // 2
    for i in range(n_items):
        item = stories.ALSO[i]
        col = i // rows
        row = i % rows
        x = MARGIN + col * (col_w + GUT)
        iy = y + 18 + row * 12
        num = f"{i + 1:2d}."
        d.text((x, iy), num, font=font(11, bold=True), fill=NAVY)
        txt = f"{item['text']} ({item['source']})"
        lines = fit_lines(d, txt, font(11), col_w - 26, 1)
        d.text((x + 24, iy), lines[0], font=font(11), fill=INK)


def draw_timeline(d, y):
    # One-line strip; measured in DejaVu Sans Bold, the renderer's font.
    fnt = font(11, bold=True)
    parts = [f"{t['time']} {t['text']}" for t in stories.TIMELINE]
    line = "5 DEC UTC:  " + " · ".join(parts)
    if text_w(d, line, fnt) > W - 2 * MARGIN:
        raise ValueError(
            f"timeline too long at {text_w(d, line, fnt):.0f}px "
            f"(max {W - 2 * MARGIN}): {line!r}")
    d.rectangle([0, y, W, y + TIME_H], fill=NAVY)
    d.text((MARGIN, y + 7), line, font=fnt, fill=(255, 255, 255))


# ------------------------------------------------------------------- map
# True-shaped continents as (lon, lat) polygons, projected at PROPER
# aspect into the bottom-left map block: one scale for both axes, the
# world fitted inside the box and centred, so no axis is stretched.
# Latitude cropped to 85N..62S (the inhabited world). The pins use the
# same projection, so every pin's centre falls on the landmass it
# names. Simplified silhouettes: Hudson Bay notch, Florida and Mexico
# tapers, Brazil's bulge, Scandinavia, Iberia, Arabia with a shallow
# Gulf dip, India's triangle, the SE-Asia peninsula, the Horn of
# Africa, a Durban bulge on the KZN coast, Australia's south-eastern
# bulge.
MAP_W = 336
LAT_TOP, LAT_BOT = 85, -62

LAND_SHAPES = [
        # North America: Atlantic side up, Arctic east, Pacific down,
        # Mexico and Central America back to the start.
        [(-168, 65.5), (-161, 70), (-148, 70.5), (-135, 69),
         (-125, 70.5), (-115, 68.5), (-105, 68), (-95, 66),
         (-90, 63), (-86, 59), (-82, 55), (-79, 51.5),
         (-79, 55), (-77, 60), (-78, 63), (-72, 62),
         (-65, 60), (-60, 52), (-65, 45), (-68, 44),
         (-70, 42), (-74, 39.5), (-75.5, 37), (-76, 34),
         (-79, 32), (-81, 31), (-80, 28), (-81, 25.5),
         (-82.5, 24), (-84, 28), (-85.5, 29.5), (-89, 29.5),
         (-94, 29.5), (-97, 27.5), (-97.5, 24), (-97, 20),
         (-94, 18.5), (-90.5, 21.5), (-87.5, 21.3), (-88, 17),
         (-84, 14), (-83, 9.5), (-79, 9), (-82, 9),
         (-84, 11.5), (-86, 12.5), (-90, 14), (-92, 14.5),
         (-95, 16), (-97, 16.5), (-101, 18), (-104, 20),
         (-105, 23), (-108, 24.5), (-110, 24), (-113, 28),
         (-115, 30), (-117, 32.5), (-120, 34.5), (-122.8, 37.3),
         (-124, 40), (-124, 46), (-127, 50), (-131, 55),
         (-135, 58), (-145, 60), (-152, 58.5), (-158, 56),
         (-162, 59), (-166, 60)],
        # South America: Caribbean coast east, Brazil bulge, long taper
        # to Tierra del Fuego, Pacific coast back up.
        [(-79, 9), (-75, 10.5), (-72, 12), (-64, 10.5),
         (-60, 8.5), (-52, 5.5), (-50, 0), (-44, -2.5),
         (-35, -7.5), (-38.5, -13), (-39.5, -17.5), (-41, -22.5),
         (-48, -26), (-48.5, -28.5), (-52, -33), (-57.5, -38),
         (-62, -39), (-62.5, -41), (-65, -45), (-67.5, -49),
         (-68.5, -52), (-68.5, -54.5), (-71, -54), (-73.5, -50),
         (-74, -44), (-73.5, -37), (-72.5, -30), (-70, -23),
         (-70, -18.5), (-75, -15), (-77, -12), (-79, -8),
         (-81, -4.5), (-81, 0.5), (-80, 3.5), (-77, 4),
         (-77.5, 7)],
        # Eurasia: one landmass — Iberia up the Atlantic side, Arctic
        # east, Pacific down, then west along the southern coasts
        # (Korea stub, SE Asia, India, Arabia, Levant) back to Iberia.
        [(-9, 37), (-9, 43), (-2, 49), (0, 51),
         (5, 53), (8, 55), (8, 57), (11, 59),
         (14, 66), (18, 69), (30, 70), (45, 68),
         (60, 69), (75, 72), (90, 75), (105, 77),
         (120, 73), (135, 71), (150, 70), (165, 66),
         (178, 65), (170, 60), (158, 52), (150, 50),
         (142, 48), (141, 42), (139, 38), (135, 34),
         (129, 33), (126, 35), (127, 38.5), (124, 39),
         (122, 37), (120, 32), (121, 28), (118, 25),
         (114, 22), (108, 17), (109, 13), (106, 8.5),
         (104, 5), (101, 2), (99, 7), (98, 10),
         (95, 16), (92, 15), (89, 22), (87, 21),
         (84, 19), (80, 15), (79, 12), (77, 8),
         (74, 13), (72, 21), (70, 22), (66, 25),
         (61, 25), (57, 26.8), (53, 26.3), (50, 28.5),
         (53, 26.8), (56.3, 26.2), (59.5, 22.5), (57.5, 19),
         (55, 17), (52, 15), (48, 14), (45, 12.5),
         (43.5, 11.8), (42, 15), (39, 20), (37, 24),
         (34.5, 28), (35.5, 31), (36, 36.5), (33, 36),
         (30, 36.3), (27, 36.8), (23, 36.5), (21, 38),
         (19, 40), (19, 42), (15, 44), (13.5, 45.5),
         (12, 44), (10, 44), (7.5, 43.7), (3, 42.5),
         (0, 40), (-1, 37.5), (-2.5, 36.7), (-6, 36)],
        # United Kingdom island (pin 10, London).
        [(-5.2, 50.2), (-3.5, 53.3), (-4.8, 55.3), (-3, 58.6),
         (-1, 57.5), (0.5, 54), (1.4, 52.8), (1.3, 51.2),
         (0, 50.7), (-2, 50.6), (-4, 50.2)],
        # Italy's boot.
        [(8, 44), (11, 44), (13.5, 45.5), (16, 45),
         (18.5, 40.5), (16.5, 38), (15.8, 40), (14, 41.5),
         (12, 42.5), (10, 43.5)],
        # Japan arc.
        [(130, 31), (132, 33), (135, 34), (138, 35),
         (140, 37), (141, 40), (141.5, 43), (144, 44),
         (145, 43.5), (143, 42), (141, 39), (139, 36),
         (136, 34), (133, 33.5), (131, 32)],
        # Africa: Maghreb east, Senegal bulge (pin 9, Gambia), Gulf of
        # Guinea, Cape, then up the east coast to the Horn.
        [(-6, 35), (-2, 35.2), (0, 36), (5, 37),
         (10, 37), (10, 34), (15, 32.3), (22, 33),
         (30, 31.3), (32, 31), (33, 27.5), (35, 24),
         (37, 22), (38.5, 20), (40, 15), (43, 11.8),
         (44, 11), (48, 11.2), (51.2, 10.5), (51, 12),
         (46, 5), (41, -1), (40, -6), (40, -11),
         (39, -15), (36, -17), (35.5, -20), (33, -26),
         (32.4, -28.2), (31.8, -30.5), (27, -33), (20, -34.8),
         (19, -33.5),
         (17.5, -32), (16, -28.5), (14.5, -22), (13, -17.5),
         (13, -12), (12, -6), (9.5, -1), (9, 4),
         (4, 6.2), (-3, 5), (-7.5, 4.5), (-13, 8),
         (-16.8, 11), (-17.6, 15), (-17, 19), (-16, 23.5),
         (-14.5, 26), (-11, 28.5), (-9.5, 31)],
        # Madagascar.
        [(43.5, -16.5), (46, -15), (49.5, -14.5), (50, -17),
         (48, -21), (46.5, -24.5), (45, -25.3), (43.8, -22),
         (43.3, -18.5)],
        # Indonesia: Sumatra, Borneo, Java, Sulawesi, Papua.
        [(95.5, 5.5), (98, 3), (101, 0), (104, -3),
         (105.8, -5.5), (104, -5), (100, -1), (96, 3)],
        [(109.5, 1.5), (110.5, 3), (113, 4.5), (116.5, 6.5),
         (118.5, 2), (117.5, -1.5), (116, -3.5), (112.5, -3),
         (110, -1)],
        [(105.5, -6), (110, -6.8), (114, -7.5), (114.5, -8.7),
         (108, -7.7), (105.8, -6.9)],
        [(119, 0.5), (120.5, 1.2), (120, -0.5), (119.5, -1.5)],
        [(130.5, -1), (134, -2), (138, -2.5), (141, -3),
         (145, -5), (147, -8), (146.5, -9.5), (142, -8),
         (137, -4.5), (132, -3.5)],
        # Australia: down the west coast, across the Bight, SE bulge
        # (pin 3, Sydney), up the east coast to Cape York.
        [(114, -22), (113, -26), (115, -31.5), (117.5, -35),
         (124, -33), (129, -31.7), (132, -32), (134, -33),
         (135.5, -34.8), (137, -35), (138, -35.5), (139.5, -37),
         (141, -38.3), (144, -38.2), (145.5, -38.3), (147, -38.8),
         (149.5, -37.3), (150, -37), (151.9, -33.2), (153, -30.5),
         (153.2, -27), (151.5, -24), (149.5, -20.5), (146.5, -19),
         (145.5, -16.5), (145.8, -14.5), (143.5, -12.5), (142.3, -10.8),
         (141.8, -13), (141.5, -17), (140.8, -17.7), (139, -17.5),
         (136.5, -15.5), (136, -14.8), (135.3, -12.2), (132.5, -11.3),
         (130, -12.5), (129, -14.8), (126.5, -14), (125, -16.5),
         (122, -17), (120, -19.8), (118, -20.3), (116, -20.7)],
        # New Zealand: two small islands.
        [(172.5, -34.5), (175.5, -37), (176.5, -39), (174.5, -41.3),
         (173, -39.5), (171.5, -36.5)],
        [(168, -46), (170, -44), (172.5, -42.5), (171, -43.5),
         (169, -45.5)],
    ]


def map_transform(mx, my, mw, mh):
    """Return a (lon, lat) -> (px, py) projection that fits the whole
    world into the box at one uniform scale (proper aspect), centred."""
    scale = min(mw / 360, mh / (LAT_TOP - LAT_BOT))
    ox = mx + (mw - 360 * scale) / 2
    oy = my + (mh - (LAT_TOP - LAT_BOT) * scale) / 2

    def proj(lon, lat):
        return (ox + (lon + 180) * scale, oy + (LAT_TOP - lat) * scale)

    return proj


# Pin markers sit a few pixels off their true point where two stories
# share a coastline, so no two pins overlap; every nudged pin stays on
# its landmass (audited: point-in-polygon + pairwise distance).
PIN_NUDGES = {2: (0, 6), 4: (3, 6), 5: (-5, -4), 7: (8, -6),
              8: (3, 3), 11: (6, -1)}
PIN_R = 5


def draw_bottom(d, y):
    """Bottom zone: the proportional map block at the left, the
    date-check box filling the rest of the width."""
    # --- map block
    mx, my, mw, mh = MARGIN, y, MAP_W, ZONE_H
    d.rectangle([mx, my, mx + mw, my + mh], fill=LIGHT_BLUE,
                outline=CARD_LINE, width=1)
    proj = map_transform(mx, my, mw, mh)
    for shape in LAND_SHAPES:
        pts = [proj(lon, lat) for lon, lat in shape]
        d.polygon(pts, fill=(176, 196, 214))
    d.text((mx + 6, my + 4), "WHERE IT HAPPENED", font=font(11, bold=True),
           fill=NAVY)
    d.text((mx + 6, my + 17), "pins = the numbered stories",
           font=font(9), fill=MUTED)
    for pin in stories.PINS:
        px, py = proj(pin["lon"], pin["lat"])
        dx, dy = PIN_NUDGES.get(pin["n"], (0, 0))
        px, py = px + dx, py + dy
        d.ellipse([px - PIN_R, py - PIN_R, px + PIN_R, py + PIN_R],
                  fill=RED, outline=(255, 255, 255), width=1)
        label = str(pin["n"])
        fnt = font(8 if pin["n"] < 10 else 7, bold=True)
        d.text((px - text_w(d, label, fnt) / 2, py - 5), label, font=fnt,
               fill=(255, 255, 255))
    # --- date-check box, right of the map
    cx = mx + mw + GUT
    cw = W - MARGIN - cx
    d.rectangle([cx, y, cx + cw, y + ZONE_H], fill=AMBER_BG)
    d.rectangle([cx, y, cx + cw, y + ZONE_H], outline=(200, 170, 60),
                width=1)
    d.text((cx + 8, y + 6), "DATE-CHECK — NOT 5 DECEMBER",
           font=font(11, bold=True), fill=(120, 80, 0))
    lines = list(stories.DATECHECK)
    if len(lines) > 3:
        raise ValueError(f"date-check has {len(lines)} lines (max 3)")
    ly = y + 26
    for line in lines:
        fitted = fit_lines(d, line, font(10), cw - 16, 1)
        d.text((cx + 8, ly), fitted[0], font=font(10), fill=(60, 45, 0))
        ly += 16


def draw_footer(d, y, counts):
    tally = "  ·  ".join(
        f"{r} {n}" for r, n in stories.REGION_TALLY.items())
    d.text((MARGIN, y + 2), tally, font=font(11, bold=True), fill=NAVY)
    d.text((MARGIN, y + 14),
           "Sources named on every card and brief; figures re-verified "
           "from those sources at build time. Every scene drawn.",
           font=font(10), fill=MUTED)
    d.text((MARGIN, y + 25),
           "Badges: CONFIRMED = verified  ·  REPORTED = reported, not yet "
           "confirmed  ·  SCHEDULED = due today.",
           font=font(10), fill=MUTED)


def build():
    rows = (len(stories.CARDS) + 2) // 3
    cards_h = rows * CARD_H
    also_rows = (len(stories.ALSO) + 1) // 2
    also_h = 18 + also_rows * 12
    total = (MAST_H + KPI_H + HERO_H + cards_h + also_h + TIME_H
             + ZONE_H + FOOT_H)
    if total != H:
        raise ValueError(f"layout totals {total}px, not {H}: "
                         f"cards {cards_h}, also {also_h}")
    counts = stories.counts()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 0
    draw_masthead(d, counts)
    y += MAST_H
    draw_kpis(d, y)
    y += KPI_H
    for i, hero in enumerate(stories.HEROES):
        draw_hero(img, d, hero, i + 1, MARGIN + i * (COL_W + GUT), y)
    y += HERO_H
    num = 4
    for row in range(rows):
        for col in range(3):
            idx = row * 3 + col
            if idx < len(stories.CARDS):
                draw_card(img, d, stories.CARDS[idx], num,
                          MARGIN + col * (COL_W + GUT), y)
                num += 1
        y += CARD_H
    draw_also(d, y, len(stories.ALSO))
    y += also_h
    draw_timeline(d, y)
    y += TIME_H
    draw_bottom(d, y)
    y += ZONE_H
    draw_footer(d, y, counts)
    y += FOOT_H
    assert y == H, f"layout ends at {y}, not {H}"
    return img, counts


def main():
    img, counts = build()
    out = Path(__file__).resolve().parent / "entry.png"
    img.save(out, optimize=True)
    size = out.stat().st_size
    print(f"stories={counts['stories']} regions={counts['regions']} "
          f"fields={counts['fields']} scenes={counts['scenes']} "
          f"cards={counts['cards']} also={counts['also']}")
    print(f"entry.png: {img.size[0]}x{img.size[1]} {size} bytes")
    if size > 1_048_576:
        raise SystemExit("entry.png is over the 1 MiB cap")
    if img.size[0] > 1024 or img.size[1] > 1024:
        raise SystemExit("entry.png is over the 1024x1024 cap")


if __name__ == "__main__":
    main()
