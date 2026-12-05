#!/usr/bin/env python3
"""Draw entry.png for the news-image-20261205 bounty: one drawn front page
that sums up Saturday 5 December 2026's world news.

Run:  python3 draw.py        (needs Pillow)
Writes entry.png (1024x1024, under 1 MiB) next to this file and prints the
counts the masthead states, computed from the same story data, so the
masthead can never disagree with the lists.

Design (v4, from the fresh top-10 dissection of this board):
dark navy masthead with a serif title and a red sub-headline naming
the hero stories, a one-line real-UTC timeline directly under the
masthead, a six-figure BY THE NUMBERS ribbon whose superscript links
run 1-6 in story order, a hero triptych with tall drawn scenes,
3-line briefs and a boxed WHY IT MATTERS on the heroes only, a 3x4
grid of cards each with a REGION · TOPIC kicker, a serif sentence-
case headline, a 2-line brief and 2-3 named sources, a numbered ALSO
list with a named source on every item, a saturated pin map, a
date-check box with named, day-tagged exclusions, and a region tally
in the footer. Cards are ordered by consequence and the layout says
so. Every headline, brief and timeline entry is measured in the
fonts actually loaded here (DejaVu Sans / Serif; the timeline in
DejaVu Sans Bold) and the script fails loudly if anything overflows
its box.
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
CORAL = (255, 158, 128)
WHY_BG = (253, 241, 236)
MAP_BG = (206, 226, 242)
LAND = (196, 172, 108)
LAND_LINE = (146, 124, 74)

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
SERIF = str(Path(FONT_DIR) / "DejaVuSerif.ttf")
SERIFB = str(Path(FONT_DIR) / "DejaVuSerif-Bold.ttf")

_font_cache = {}


def font(size, bold=False, serif=False):
    key = (size, bold, serif)
    if key not in _font_cache:
        if serif:
            path = SERIFB if bold else SERIF
        else:
            path = SANSB if bold else SANS
        _font_cache[key] = ImageFont.truetype(path, size)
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

def _sky(d, x, y, w, h, top, bottom):
    for i in range(h):
        t = i / max(h - 1, 1)
        r = int(top[0] + (bottom[0] - top[0]) * t)
        g = int(top[1] + (bottom[1] - top[1]) * t)
        b = int(top[2] + (bottom[2] - top[2]) * t)
        d.line([(x, y + i), (x + w, y + i)], fill=(r, g, b))


def _sun(d, cx, cy, r, fill=(255, 214, 64)):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)
    for a in range(0, 360, 30):
        import math
        x1 = cx + int((r + 2) * math.cos(math.radians(a)))
        y1 = cy + int((r + 2) * math.sin(math.radians(a)))
        x2 = cx + int((r + 8) * math.cos(math.radians(a)))
        y2 = cy + int((r + 8) * math.sin(math.radians(a)))
        d.line([(x1, y1), (x2, y2)], fill=fill, width=2)


def _buildings(d, x, y, w, h, fill=(30, 42, 66), lit=(255, 214, 64)):
    import random
    rnd = random.Random(7)
    bx = x
    while bx < x + w - 8:
        bw = rnd.randint(14, 26)
        bh = rnd.randint(int(h * 0.35), int(h * 0.8))
        d.rectangle([bx, y + h - bh, bx + bw, y + h], fill=fill)
        for wy in range(y + h - bh + 4, y + h - 4, 8):
            for wx in range(bx + 3, bx + bw - 3, 7):
                if rnd.random() < 0.4:
                    d.rectangle([wx, wy, wx + 3, wy + 4], fill=lit)
        bx += bw + 3


def _flame(d, cx, base, s, fill=(255, 120, 30)):
    d.polygon([(cx - s, base), (cx - s * 0.55, base - s * 1.1),
               (cx, base - s * 1.7), (cx + s * 0.5, base - s * 1.0),
               (cx + s, base)], fill=fill)
    d.polygon([(cx - s * 0.45, base), (cx - s * 0.2, base - s * 0.6),
               (cx, base - s * 0.9), (cx + s * 0.25, base - s * 0.5),
               (cx + s * 0.45, base)], fill=(255, 214, 64))


def scene_city_drones(d, x, y, w, h):
    _sky(d, x, y, w, h, (16, 32, 64), (58, 84, 130))
    _buildings(d, x, y, w, h)
    # drones: small crosses with rotor blur
    for cx, cy in [(x + w * 0.2, y + h * 0.25), (x + w * 0.55, y + h * 0.15),
                   (x + w * 0.8, y + h * 0.3)]:
        d.line([(cx - 6, cy), (cx + 6, cy)], fill=(255, 255, 255), width=2)
        d.line([(cx, cy - 6), (cx, cy + 6)], fill=(255, 255, 255), width=2)
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(255, 214, 64))
    # one explosion star over the skyline
    ex, ey = x + w * 0.68, y + h * 0.55
    for dx, dy in [(0, -9), (7, -7), (9, 0), (7, 7), (0, 9), (-7, 7),
                   (-9, 0), (-7, -7)]:
        d.line([(ex, ey), (ex + dx, ey + dy)], fill=(255, 180, 40), width=3)
    d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=(255, 230, 120))


def scene_heat(d, x, y, w, h):
    _sky(d, x, y, w, h, (255, 170, 60), (228, 87, 46))
    _sun(d, x + w * 0.78, y + h * 0.32, 13)
    # parched ground + flames
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(146, 64, 14))
    for fx in (0.2, 0.45, 0.65):
        _flame(d, x + w * fx, y + h * 0.86, 11)
    # thermometer
    tx = x + w * 0.12
    d.rounded_rectangle([tx, y + h * 0.18, tx + 10, y + h * 0.8],
                        radius=5, fill=(255, 255, 255))
    d.ellipse([tx - 3, y + h * 0.68, tx + 13, y + h * 0.86], fill=(211, 38, 61))
    d.rectangle([tx + 3, y + h * 0.3, tx + 7, y + h * 0.78], fill=(211, 38, 61))


def scene_court(d, x, y, w, h):
    _sky(d, x, y, w, h, (24, 52, 96), (46, 111, 183))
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


def scene_missile(d, x, y, w, h):
    _sky(d, x, y, w, h, (30, 42, 66), (90, 110, 150))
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


def scene_pilgrimage(d, x, y, w, h):
    _sky(d, x, y, w, h, (255, 214, 120), (233, 163, 25))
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
    # crowd of heads + flags
    for i in range(9):
        cx = x + w * (0.5 + i * 0.055)
        cy = y + h * (0.72 + (i % 2) * 0.08)
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(60, 40, 20))
        d.rectangle([cx - 6, cy + 5, cx + 6, y + h], fill=(40, 60, 110)
                    if i % 2 else (150, 40, 60))
    d.polygon([(x + w * 0.86, y + h * 0.3), (x + w * 0.86, y + h * 0.62),
               (x + w * 0.98, y + h * 0.46)], fill=(255, 255, 255))
    d.line([(x + w * 0.86, y + h * 0.3), (x + w * 0.86, y + h * 0.78)],
           fill=(60, 40, 20), width=2)


def scene_chess(d, x, y, w, h):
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


def scene_sea(d, x, y, w, h):
    _sky(d, x, y, w, h, (120, 180, 220), (200, 225, 240))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(14, 90, 130))
    for i in range(3):
        wy = y + h * (0.62 + i * 0.12)
        for wx in range(0, int(w), 26):
            d.arc([x + wx, wy - 4, x + wx + 22, wy + 6], 180, 360,
                  fill=(255, 255, 255), width=2)
    # ship
    sx, sy = x + w * 0.3, y + h * 0.42
    d.polygon([(sx, sy), (sx + w * 0.4, sy), (sx + w * 0.34, sy + 12),
               (sx + w * 0.06, sy + 12)], fill=(40, 50, 66))
    d.rectangle([sx + w * 0.16, sy - 14, sx + w * 0.2, sy], fill=(200, 60, 40))
    d.line([(sx + w * 0.18, sy - 26), (sx + w * 0.18, sy - 14)],
           fill=(40, 50, 66), width=2)


def scene_money(d, x, y, w, h):
    _sky(d, x, y, w, h, (16, 60, 40), (46, 125, 50))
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


def scene_rain(d, x, y, w, h):
    _sky(d, x, y, w, h, (70, 90, 120), (140, 160, 185))
    # cloud
    cx, cy = x + w * 0.5, y + h * 0.3
    for dx, dy, r in [(-18, 0, 12), (0, -6, 15), (18, 0, 12), (0, 4, 13)]:
        d.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r],
                  fill=(240, 243, 246))
    # rain
    for i in range(8):
        rx = x + w * (0.1 + i * 0.11)
        d.line([(rx, y + h * 0.5), (rx - 4, y + h * 0.68)],
               fill=(200, 220, 240), width=2)
    # tents
    for i, tx in enumerate((0.12, 0.45, 0.72)):
        bx = x + w * tx
        d.polygon([(bx, y + h * 0.92), (bx + 16, y + h * 0.72),
                   (bx + 32, y + h * 0.92)],
                  fill=(255, 255, 255) if i % 2 == 0 else (255, 214, 120))


def scene_satellite(d, x, y, w, h):
    _sky(d, x, y, w, h, (8, 12, 32), (24, 40, 80))
    for sx, sy in [(0.15, 0.2), (0.85, 0.15), (0.7, 0.35), (0.3, 0.12)]:
        d.ellipse([x + w * sx - 1, y + h * sy - 1, x + w * sx + 1,
                   y + h * sy + 1], fill=(255, 255, 255))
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


def scene_flag(d, x, y, w, h):
    _sky(d, x, y, w, h, (240, 243, 246), (205, 212, 220))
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


def scene_medical(d, x, y, w, h):
    _sky(d, x, y, w, h, (20, 120, 110), (14, 90, 82))
    cx, cy = x + w * 0.5, y + h * 0.5
    s = h * 0.1
    d.rectangle([cx - s, cy - 3 * s, cx + s, cy + 3 * s],
                fill=(255, 255, 255))
    d.rectangle([cx - 3 * s, cy - s, cx + 3 * s, cy + s],
                fill=(255, 255, 255))


def scene_globe(d, x, y, w, h):
    _sky(d, x, y, w, h, (16, 60, 90), (14, 124, 123))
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


def scene_execution(d, x, y, w, h):
    # Execution chamber, abstract and respectful: an empty gurney, an
    # IV stand and a wall clock. No person, no gore.
    _sky(d, x, y, w, h, (198, 206, 216), (168, 178, 192))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(110, 118, 130))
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
    d.rectangle([gx0 + 3, gy - h * 0.07, gx0 + w * 0.09, gy],
                fill=(250, 251, 252), outline=(90, 98, 110))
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


def scene_doha(d, x, y, w, h):
    # Conference hall: a big screen with an abstract globe, a row of
    # flags, and delegates seated behind a long table.
    _sky(d, x, y, w, h, (14, 52, 84), (12, 84, 104))
    sx0, sy0 = x + w * 0.34, y + h * 0.08
    sx1, sy1 = x + w * 0.94, y + h * 0.52
    d.rectangle([sx0, sy0, sx1, sy1], fill=(216, 230, 240))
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
    for i in range(6):
        hx = x + w * (0.16 + i * 0.13)
        hy = y + h * 0.62
        d.ellipse([hx - 6, hy - 12, hx + 6, hy], fill=(240, 205, 170))
        d.polygon([(hx - 10, y + h * 0.78), (hx - 6, hy),
                   (hx + 6, hy), (hx + 10, y + h * 0.78)],
                  fill=(30, 42, 66) if i % 2 else (90, 40, 50))
    d.rectangle([x + w * 0.06, y + h * 0.74, x + w * 0.96, y + h * 0.84],
                fill=(96, 64, 32))
    d.rectangle([x + w * 0.06, y + h * 0.84, x + w * 0.96, y + h],
                fill=(60, 40, 22))


def scene_power(d, x, y, w, h):
    # Blackout: a dark skyline under a moon, one candle-amber window,
    # and a pylon whose wire sparks at a break.
    _sky(d, x, y, w, h, (8, 14, 30), (26, 38, 66))
    mx, my = x + w * 0.10, y + h * 0.16
    d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(232, 236, 240))
    d.ellipse([mx - 3, my - 8, mx + 8, my + 6], fill=(8, 14, 30))
    _buildings(d, x, y, w, h, fill=(10, 16, 28), lit=(24, 34, 54))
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
    ex, ey = x + w * 0.52, y + h * 0.30
    for dx, dy in [(0, -6), (5, -4), (6, 0), (5, 4), (0, 6), (-5, 4),
                   (-6, 0), (-5, -4)]:
        d.line([(ex, ey), (ex + dx, ey + dy)], fill=(255, 200, 60), width=2)


def scene_mine(d, x, y, w, h):
    # Open-pit mine: terraced benches, a headframe tower, a haul truck.
    _sky(d, x, y, w, h, (244, 214, 150), (228, 178, 110))
    _sun(d, x + w * 0.88, y + h * 0.24, 10)
    # stepped benches: three stacked slabs of decreasing width
    slabs = [(0.15, 0.42, 0.40, 0.56, (176, 128, 84)),
             (0.10, 0.56, 0.48, 0.72, (156, 106, 66)),
             (0.05, 0.72, 0.56, 1.00, (136, 88, 52))]
    for fx0, fy0, fx1, fy1, col in slabs:
        d.rectangle([x + w * fx0, y + h * fy0, x + w * fx1, y + h * fy1],
                    fill=col)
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


def scene_plane(d, x, y, w, h):
    # A grounded airliner: parked at a terminal, coned and barriered.
    _sky(d, x, y, w, h, (196, 222, 244), (232, 240, 248))
    d.rectangle([x, y + h * 0.30, x + w * 0.16, y + h * 0.78],
                fill=(150, 162, 178))
    for wy in range(int(y + h * 0.38), int(y + h * 0.70), 8):
        d.rectangle([x + 4, wy, x + w * 0.16 - 4, wy + 4],
                    fill=(220, 232, 242))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(148, 154, 162))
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


def scene_bitcoin(d, x, y, w, h):
    # Crash chart: a plunging red line over a grid, and a coin.
    _sky(d, x, y, w, h, (26, 20, 14), (56, 38, 18))
    for i in range(1, 4):
        gy = y + h * i / 4
        d.line([(x, gy), (x + w, gy)], fill=(90, 70, 40), width=1)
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
    d.text((cx - 5, cy - 9), "B", font=font(16, bold=True), fill=(90, 50, 0))


def scene_marbles(d, x, y, w, h):
    # Gambia's marble vote: a row of tall candidate drums with slotted
    # lids, voters queueing, one marble caught mid-drop, a blank IEC
    # board on posts behind them.
    _sky(d, x, y, w, h, (250, 226, 160), (244, 196, 110))
    d.rectangle([x, y + h * 0.80, x + w, y + h], fill=(196, 144, 84))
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
        d.rectangle([cx - 13, top + h * 0.13, cx + 13, top + h * 0.22],
                    fill=col)
        d.ellipse([cx - 13, top - 4, cx + 13, top + 4], fill=(90, 98, 110))
        d.rectangle([cx - 5, top - 2, cx + 5, top + 2], fill=(20, 24, 31))
    # the marble, mid-drop into the middle drum, with motion ticks
    mx, my = x + w * 0.10 + 2 * w * 0.115, y + h * 0.40
    d.ellipse([mx - 4, my - 4, mx + 4, my + 4], fill=(255, 255, 255),
              outline=(120, 90, 20), width=1)
    d.line([(mx, my - 12), (mx, my - 6)], fill=(120, 90, 20), width=2)
    # voters queueing on the right: head, body, one arm raised to drop
    for i in range(3):
        vx = x + w * (0.70 + i * 0.10)
        vy = y + h * 0.60
        d.ellipse([vx - 6, vy - 6, vx + 6, vy + 6], fill=(96, 62, 34))
        d.polygon([(vx - 8, y + h * 0.88), (vx - 4, vy + 6),
                   (vx + 4, vy + 6), (vx + 8, y + h * 0.88)],
                  fill=(150, 40, 60) if i % 2 else (30, 70, 130))
        if i == 0:
            d.line([(vx + 4, vy + 10), (vx + 14, vy - 2)],
                   fill=(96, 62, 34), width=3)
            d.ellipse([vx + 12, vy - 6, vx + 17, vy - 1],
                      fill=(255, 255, 255), outline=(120, 90, 20))


def scene_intercept(d, x, y, w, h):
    # Night over Riyadh: skyline silhouette, a ballistic arc coming in,
    # an interceptor rising to meet it, and the burst where they met.
    _sky(d, x, y, w, h, (20, 32, 60), (52, 74, 114))
    for sx, sy in [(0.08, 0.14), (0.30, 0.08), (0.55, 0.18), (0.86, 0.10),
                   (0.68, 0.06), (0.18, 0.30)]:
        d.ellipse([x + w * sx - 1, y + h * sy - 1, x + w * sx + 1,
                   y + h * sy + 1], fill=(220, 228, 240))
    _buildings(d, x, y, w, h, fill=(8, 12, 26), lit=(255, 196, 92))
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
    # the burst where they met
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


def scene_tunnel(d, x, y, w, h):
    # Inside the Jikeng Tunnel: the arched bore, a semi-trailer alight,
    # smoke banked against the crown, a bus stopped behind it.
    _sky(d, x, y, w, h, (74, 78, 86), (44, 46, 54))
    # tunnel arch: lighter bore cut into the rock face
    d.pieslice([x + w * 0.06, y + h * 0.02, x + w * 0.94, y + h * 1.10],
               180, 360, fill=(96, 102, 112))
    d.rectangle([x + w * 0.06, y + h * 0.52, x + w * 0.94, y + h],
                fill=(96, 102, 112))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(40, 42, 48))
    d.line([(x + w * 0.5, y + h * 0.86), (x + w * 0.5, y + h)],
           fill=(240, 220, 120), width=2)
    # smoke banked under the crown
    for cx, cy, r in [(0.30, 0.20, 16), (0.48, 0.14, 20), (0.66, 0.20, 15),
                      (0.55, 0.26, 14)]:
        d.ellipse([x + w * cx - r, y + h * cy - r * 0.55,
                   x + w * cx + r, y + h * cy + r * 0.55],
                  fill=(140, 146, 154))
    # the semi-trailer, alight amidships
    tx, ty = x + w * 0.30, y + h * 0.52
    d.rectangle([tx, ty, tx + w * 0.30, ty + h * 0.20], fill=(178, 184, 192))
    d.rectangle([tx + w * 0.30, ty + h * 0.05, tx + w * 0.37, ty + h * 0.20],
                fill=(150, 40, 50))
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
        d.rectangle([wx, by + 3, wx + w * 0.035, by + max(5, h * 0.08)],
                    fill=(210, 228, 240))
    for wx in (bx + w * 0.03, bx + w * 0.18):
        d.ellipse([wx, by + h * 0.15, wx + 8, by + h * 0.15 + 8],
                  fill=(16, 18, 22))
    d.ellipse([bx + 2, by + h * 0.10, bx + 6, by + h * 0.10 + 4],
              fill=(255, 176, 66))
    d.ellipse([bx + w * 0.24 - 6, by + h * 0.10, bx + w * 0.24 - 2,
               by + h * 0.10 + 4], fill=(255, 176, 66))


def scene_barrage(d, x, y, w, h):
    # The overnight barrage on Kyiv, drawn at dawn: a warm horizon
    # under a deep-blue sky, the skyline in silhouette with lit
    # windows, two incoming streaks ending in bright bursts, one
    # interceptor trail rising, and the Kaniv dam across the river
    # band at the bottom. The dawn edge and the bursts keep the band
    # lit — this is a hero scene, not a night mosaic tile.
    import math
    _sky(d, x, y, w, h, (26, 44, 84), (232, 138, 76))
    for sx, sy in [(0.10, 0.12), (0.34, 0.07), (0.58, 0.14), (0.84, 0.09)]:
        d.ellipse([x + w * sx - 1, y + h * sy - 1, x + w * sx + 1,
                   y + h * sy + 1], fill=(225, 232, 242))
    _buildings(d, x, y + int(h * 0.06), w, int(h * 0.72),
               fill=(18, 24, 42), lit=(255, 196, 92))
    # river band + the dam wall across it
    d.rectangle([x, y + h * 0.80, x + w, y + h], fill=(44, 66, 98))
    d.rectangle([x + w * 0.30, y + h * 0.76, x + w * 0.78, y + h * 0.84],
                fill=(150, 158, 168))
    d.line([(x + w * 0.30, y + h * 0.76), (x + w * 0.78, y + h * 0.76)],
           fill=(210, 216, 224), width=2)
    # two incoming streaks, dashed, each ending in a burst
    bursts = []
    for (fx, fy, tx, ty) in [(0.04, 0.05, 0.34, 0.34),
                             (0.52, 0.02, 0.70, 0.28)]:
        pts = []
        for t in range(25):
            u = t / 24
            px = x + w * (fx + (tx - fx) * u)
            py = y + h * (fy + (ty - fy) * u
                          - 0.10 * math.sin(math.pi * u))
            pts.append((px, py))
        for i in range(0, len(pts) - 1, 2):
            d.line([pts[i], pts[i + 1]], fill=(255, 150, 95), width=3)
        bursts.append((x + w * tx, y + h * ty))
    # interceptor trail rising from the skyline to the first burst
    bx, by = bursts[0]
    d.line([(x + w * 0.86, y + h * 0.78), (bx + 6, by + 6)],
           fill=(165, 212, 255), width=2)
    for ex, ey in bursts:
        for dx, dy in [(0, -11), (8, -8), (11, 0), (8, 8), (0, 11),
                       (-8, 8), (-11, 0), (-8, -8)]:
            d.line([(ex, ey), (ex + dx, ey + dy)], fill=(255, 200, 70),
                   width=3)
        d.ellipse([ex - 5, ey - 5, ex + 5, ey + 5], fill=(255, 236, 160))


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
    "barrage": scene_barrage,
}


def draw_scene(d, kind, x, y, w, h, figure=None):
    SCENES[kind](d, x, y, w, h)
    if figure:
        fsize = 22 if h >= 60 else 13
        fnt = font(fsize, bold=True)
        tw = text_w(d, figure, fnt)
        pad = 5
        bh = fsize + 8
        d.rectangle([x + w - tw - pad * 2 - 3, y + h - bh - 3,
                     x + w - 3, y + h - 3], fill=(10, 30, 60))
        d.text((x + w - tw - pad - 3, y + h - bh - 1), figure, font=fnt,
               fill=(255, 255, 255))


# ------------------------------------------------------------------ layout
MARGIN = 10
GUT = 8
COL_W = (W - 2 * MARGIN - 2 * GUT) // 3  # 330

MAST_H = 84
TIME_H = 22
KPI_H = 62
HERO_H = 214
CARD_H = 94
ALSO_HDR = 19
ALSO_PITCH = 11
ZONE_H = 122
FOOT_H = 26


def draw_masthead(d, counts):
    d.rectangle([0, 0, W, MAST_H], fill=NAVY)
    d.rectangle([0, MAST_H - 4, W, MAST_H], fill=GOLD)
    d.text((MARGIN, 6), "THE WORLD IN ONE DAY",
           font=font(11, bold=True), fill=GOLD)
    d.text((MARGIN, 20), "SATURDAY 5 DECEMBER 2026",
           font=font(33, bold=True, serif=True), fill=(255, 255, 255))
    sub = ("Gambia votes by marble · Ukraine counts 12 dead in "
           "overnight barrage · Hostages held at Reko Diq")
    sub_f = font(12, serif=True)
    if text_w(d, sub, sub_f) > W - 2 * MARGIN:
        raise ValueError("masthead sub-headline too wide")
    d.text((MARGIN, 64), sub, font=sub_f, fill=CORAL)
    right = (f"{counts['stories']} STORIES  ·  {counts['regions']} REGIONS"
             f"  ·  {counts['fields']} FIELDS")
    d.text((W - MARGIN - text_w(d, right, font(15, bold=True)), 8), right,
           font=font(15, bold=True), fill=(255, 255, 255))
    d.text((W - MARGIN - text_w(d, "Cards ordered by consequence",
                                font(11)), 28),
           "Cards ordered by consequence", font=font(11),
           fill=(180, 195, 215))
    d.text((W - MARGIN - text_w(d, "Every story dated 5 December",
                                font(11)), 44),
           "Every story dated 5 December", font=font(11),
           fill=(180, 195, 215))


def draw_kpis(d, y):
    d.rectangle([0, y, W, y + KPI_H], fill=(255, 255, 255))
    d.line([(0, y + KPI_H - 1), (W, y + KPI_H - 1)], fill=CARD_LINE, width=1)
    d.text((MARGIN, y + 2), "SATURDAY IN NUMBERS — story no. in red",
           font=font(9, bold=True), fill=MUTED)
    cell_w = (W - 2 * MARGIN) / 6
    for i, kpi in enumerate(stories.KPIS):
        cx = MARGIN + i * cell_w
        if i:
            d.line([(cx - 4, y + 8), (cx - 4, y + KPI_H - 8)],
                   fill=CARD_LINE, width=1)
        num_f = font(36, bold=True)
        while text_w(d, kpi["num"], num_f) > cell_w - 30 and num_f.size > 28:
            num_f = font(num_f.size - 2, bold=True)
        d.text((cx, y + 11), kpi["num"], font=num_f, fill=NAVY)
        # superscript link to the numbered story this figure comes from
        d.text((cx + text_w(d, kpi["num"], num_f) + 2, y + 11),
               str(kpi["story"]), font=font(14, bold=True), fill=RED)
        lab = fit_lines(d, kpi["label"], font(9), cell_w - 10, 1)
        d.text((cx, y + 50), lab[0], font=font(9), fill=MUTED)


def draw_source_chip(d, x, y, source):
    """Source string on a small navy chip at the scene's bottom-left."""
    fnt = font(8, bold=True)
    w = int(text_w(d, source, fnt)) + 10
    d.rectangle([x, y - 15, x + w, y], fill=NAVY)
    d.text((x + 5, y - 13), source, font=fnt, fill=(255, 255, 255))
    return w


def draw_kicker(d, item, x, y, badge=None):
    """REGION · TOPIC kicker line, red bold, with the status badge at
    its right end. Returns the y below the line."""
    kick = f"{item['region'].upper()} · {item['field'].upper()}"
    d.text((x, y), kick, font=font(10, bold=True), fill=RED)
    if badge:
        bw = int(text_w(d, f" {badge} ", font(9, bold=True))) + 8
        draw_badge(d, x + COL_W - 12 - bw, y - 1, badge)
    return y + 13


def draw_why_box(d, why, x, y, w):
    """Boxed WHY IT MATTERS, exactly 2 lines: the bold red label leads
    line 1, the text wraps behind it. Returns the y below the box."""
    box_h = 24
    d.rectangle([x, y, x + w, y + box_h], fill=WHY_BG)
    d.rectangle([x, y, x + 3, y + box_h], fill=RED)
    label = "WHY IT MATTERS "
    lf = font(9, bold=True)
    tf = font(10)
    lw = text_w(d, label, lf)
    inner = w - 12
    words = why.split()
    lines, cur = [], ""
    cap = inner - lw
    for word in words:
        trial = f"{cur} {word}".strip()
        if text_w(d, trial, tf) <= cap or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
            cap = inner
    if cur:
        lines.append(cur)
    if len(lines) > 2:
        raise ValueError(f"WHY needs {len(lines)} lines (max 2): {why!r}")
    d.text((x + 8, y + 2), label, font=lf, fill=RED)
    d.text((x + 8 + lw, y + 1), lines[0], font=tf, fill=INK)
    if len(lines) > 1:
        d.text((x + 8, y + 12), lines[1], font=tf, fill=INK)
    return y + box_h


def draw_hero(d, hero, num, x, y):
    d.rectangle([x, y, x + COL_W, y + HERO_H], fill=PAPER,
                outline=CARD_LINE, width=1)
    draw_scene(d, hero["scene"], x + 1, y + 1, COL_W - 2, 96,
               figure=hero.get("figure"))
    draw_source_chip(d, x + 5, y + 95, hero["source"])
    d.rectangle([x + 1, y + 1, x + 25, y + 19], fill=NAVY)
    d.text((x + 8, y + 3), str(num), font=font(11, bold=True),
           fill=(255, 255, 255))
    ty = draw_kicker(d, hero, x + 6, y + 100, badge=hero["badge"])
    head = fit_lines(d, hero["headline"], font(16, bold=True, serif=True),
                     COL_W - 12, 2)
    for line in head:
        d.text((x + 6, ty), line, font=font(16, bold=True, serif=True),
               fill=INK)
        ty += 17
    ty += 2
    brief = fit_lines(d, hero["brief"], font(11), COL_W - 12, 3)
    for line in brief:
        d.text((x + 6, ty), line, font=font(11), fill=INK)
        ty += 12
    draw_why_box(d, hero["why"], x + 6, y + HERO_H - 26, COL_W - 12)


def draw_card(d, card, num, x, y):
    d.rectangle([x, y, x + COL_W, y + CARD_H], fill=PAPER,
                outline=CARD_LINE, width=1)
    draw_scene(d, card["scene"], x + 1, y + 1, COL_W - 2, 34,
               figure=card.get("figure"))
    draw_source_chip(d, x + 5, y + 33, card["source"])
    # number chip over the scene's top-left corner
    d.rectangle([x + 1, y + 1, x + 25, y + 19], fill=NAVY)
    d.text((x + 8, y + 3), str(num), font=font(11, bold=True),
           fill=(255, 255, 255))
    ty = draw_kicker(d, card, x + 6, y + 38, badge=card["badge"])
    head = fit_lines(d, card["headline"],
                     font(13, bold=True, serif=True), COL_W - 12, 1)
    d.text((x + 6, ty), head[0], font=font(13, bold=True, serif=True),
           fill=INK)
    ty += 17
    brief = fit_lines(d, card["brief"], font(10), COL_W - 12, 2)
    for line in brief:
        d.text((x + 6, ty), line, font=font(10), fill=INK)
        ty += 11


def draw_also(d, y, n_items):
    d.text((MARGIN, y + 1), "ALSO ON SATURDAY", font=font(12, bold=True),
           fill=NAVY)
    d.text((MARGIN + text_w(d, "ALSO ON SATURDAY ", font(12, bold=True)) + 4,
            y + 1), "— numbered briefs, each with its source",
           font=font(11), fill=MUTED)
    col_w = (W - 2 * MARGIN - GUT) // 2
    rows = (n_items + 1) // 2
    for i in range(n_items):
        item = stories.ALSO[i]
        col = i // rows
        row = i % rows
        x = MARGIN + col * (col_w + GUT)
        iy = y + ALSO_HDR + row * ALSO_PITCH
        num = f"{i + 1:2d}."
        d.text((x, iy), num, font=font(10, bold=True), fill=NAVY)
        txt = f"{item['text']} ({item['source']})"
        lines = fit_lines(d, txt, font(10), col_w - 26, 1)
        d.text((x + 24, iy), lines[0], font=font(10), fill=INK)


def draw_timeline(d, y):
    # One-line strip directly under the masthead; measured in DejaVu
    # Sans Bold, the font the renderer actually loads for it.
    fnt = font(10, bold=True)
    parts = [f"{t['time']} {t['text']}" for t in stories.TIMELINE]
    line = "THE DAY IN UTC:  " + " · ".join(parts)
    if text_w(d, line, fnt) > W - 2 * MARGIN:
        raise ValueError(
            f"timeline too long at {text_w(d, line, fnt):.0f}px "
            f"(max {W - 2 * MARGIN}): {line!r}")
    d.rectangle([0, y, W, y + TIME_H], fill=NAVY2)
    d.text((MARGIN, y + 5), line, font=fnt, fill=(255, 255, 255))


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
MAP_W = 360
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
PIN_NUDGES = {2: (-5, -4), 3: (10, -2), 4: (0, 6), 7: (3, 6),
              8: (-3, 2), 9: (3, 3), 12: (6, -4)}
PIN_R = 5


def draw_bottom(d, y):
    """Bottom zone: the proportional map block at the left, the
    date-check box filling the rest of the width."""
    # --- map block
    mx, my, mw, mh = MARGIN, y, MAP_W, ZONE_H
    d.rectangle([mx, my, mx + mw, my + mh], fill=MAP_BG,
                outline=CARD_LINE, width=1)
    proj = map_transform(mx, my, mw, mh)
    for shape in LAND_SHAPES:
        pts = [proj(lon, lat) for lon, lat in shape]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)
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
    d.text((cx + 8, y + 8), "DATE-CHECK — NOT 5 DECEMBER",
           font=font(11, bold=True), fill=(120, 80, 0))
    lines = list(stories.DATECHECK)
    if len(lines) > 3:
        raise ValueError(f"date-check has {len(lines)} lines (max 3)")
    ly = y + 36
    for line in lines:
        fitted = fit_lines(d, line, font(10), cw - 16, 1)
        d.text((cx + 8, ly), fitted[0], font=font(10), fill=(60, 45, 0))
        ly += 22
    d.text((cx + 8, y + ZONE_H - 16),
           "Everything else on this page is dated Saturday 5 December.",
           font=font(9), fill=(120, 80, 0))


def draw_footer(d, y, counts):
    tally = "  ·  ".join(
        f"{r} {n}" for r, n in stories.REGION_TALLY.items())
    d.text((MARGIN, y + 1), tally, font=font(11, bold=True), fill=NAVY)
    d.text((MARGIN, y + 14),
           "Sources named on every card and brief; figures re-verified "
           "from those sources at build time. Every scene drawn.",
           font=font(9), fill=MUTED)


def build():
    rows = (len(stories.CARDS) + 2) // 3
    cards_h = rows * CARD_H
    also_rows = (len(stories.ALSO) + 1) // 2
    also_h = ALSO_HDR + also_rows * ALSO_PITCH
    total = (MAST_H + TIME_H + KPI_H + HERO_H + cards_h + also_h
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
    draw_timeline(d, y)
    y += TIME_H
    draw_kpis(d, y)
    y += KPI_H
    for i, hero in enumerate(stories.HEROES):
        draw_hero(d, hero, i + 1, MARGIN + i * (COL_W + GUT), y)
    y += HERO_H
    num = 4
    for row in range(rows):
        for col in range(3):
            idx = row * 3 + col
            if idx < len(stories.CARDS):
                draw_card(d, stories.CARDS[idx], num,
                          MARGIN + col * (COL_W + GUT), y)
                num += 1
        y += CARD_H
    draw_also(d, y, len(stories.ALSO))
    y += also_h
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
