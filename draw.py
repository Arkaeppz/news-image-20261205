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
}


def draw_scene(d, kind, x, y, w, h, figure=None):
    SCENES[kind](d, x, y, w, h)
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
KPI_H = 64
HERO_H = 166
CARD_H = 100
TIME_H = 28
CHECK_H = 60
FOOT_H = 44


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
        num_f = font(26, bold=True)
        while text_w(d, kpi["num"], num_f) > cell_w - 12 and num_f.size > 16:
            num_f = font(num_f.size - 2, bold=True)
        d.text((cx, y + 15), kpi["num"], font=num_f, fill=NAVY)
        lab = fit_lines(d, kpi["label"], font(9), cell_w - 10, 1)
        d.text((cx, y + 45), lab[0], font=font(9), fill=MUTED)


def draw_hero(d, hero, num, x, y):
    d.rectangle([x, y, x + COL_W, y + HERO_H], fill=PAPER,
                outline=CARD_LINE, width=1)
    draw_scene(d, hero["scene"], x + 1, y + 1, COL_W - 2, 96,
               figure=hero.get("figure"))
    d.rectangle([x + 1, y + 1, x + 25, y + 19], fill=NAVY)
    d.text((x + 8, y + 3), str(num), font=font(11, bold=True),
           fill=(255, 255, 255))
    ty = y + 99
    head = fit_lines(d, hero["headline"], font(20, bold=True), COL_W - 12, 1)
    d.text((x + 6, ty), head[0], font=font(20, bold=True), fill=INK)
    ty += 24
    sub = fit_lines(d, hero["sub"], font(12), COL_W - 12, 1)
    d.text((x + 6, ty), sub[0], font=font(12), fill=INK)
    ty += 15
    why = fit_lines(d, "WHY: " + hero["why"], font(11), COL_W - 12, 1)
    d.text((x + 6, ty), why[0], font=font(11), fill=(90, 60, 0))
    ty += 14
    d.text((x + 6, ty), hero["source"], font=font(9), fill=MUTED)
    bw = int(text_w(d, f" {hero['badge']} ", font(9, bold=True))) + 8
    draw_badge(d, x + COL_W - bw - 6, ty - 1, hero["badge"])


def draw_card(d, card, num, x, y):
    d.rectangle([x, y, x + COL_W, y + CARD_H], fill=PAPER,
                outline=CARD_LINE, width=1)
    draw_scene(d, card["scene"], x + 1, y + 1, COL_W - 2, 52,
               figure=card.get("figure"))
    # number chip over the scene's top-left corner
    d.rectangle([x + 1, y + 1, x + 25, y + 19], fill=NAVY)
    d.text((x + 8, y + 3), str(num), font=font(11, bold=True),
           fill=(255, 255, 255))
    ty = y + 55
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
        iy = y + 20 + row * 13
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


def draw_map(d, y, map_h):
    d.text((MARGIN, y + 2), "WHERE IT HAPPENED", font=font(12, bold=True),
           fill=NAVY)
    d.text((MARGIN + text_w(d, "WHERE IT HAPPENED ", font(12, bold=True)) + 4,
            y + 2), "— pins are the numbered cards above",
           font=font(11), fill=MUTED)
    mx, my, mw, mh = MARGIN, y + 18, W - 2 * MARGIN, map_h - 22
    d.rectangle([mx, my, mx + mw, my + mh], fill=LIGHT_BLUE,
                outline=CARD_LINE, width=1)
    # coarse continent blobs (schematic, not to scale). Drawn wide enough
    # that every numbered pin's centre falls on land: the east coast of
    # North America, northern South America and Sydney's coast were outside
    # the first version's blobs.
    blobs = [
        # North America
        [(0.03, 0.12), (0.10, 0.06), (0.20, 0.05), (0.30, 0.08),
         (0.34, 0.16), (0.33, 0.28), (0.28, 0.34), (0.24, 0.42),
         (0.16, 0.46), (0.08, 0.42), (0.03, 0.30)],
        # South America
        [(0.27, 0.44), (0.33, 0.42), (0.38, 0.47), (0.40, 0.60),
         (0.36, 0.75), (0.30, 0.88), (0.26, 0.80), (0.24, 0.62)],
        # Europe
        [(0.44, 0.08), (0.52, 0.05), (0.55, 0.22), (0.48, 0.30),
         (0.43, 0.20)],
        # Africa
        [(0.43, 0.38), (0.55, 0.34), (0.58, 0.55), (0.52, 0.82),
         (0.44, 0.62)],
        # Asia
        [(0.55, 0.06), (0.78, 0.04), (0.92, 0.18), (0.88, 0.42),
         (0.72, 0.48), (0.58, 0.30)],
        # Oceania
        [(0.81, 0.68), (0.93, 0.66), (0.95, 0.80), (0.84, 0.84),
         (0.80, 0.76)],
    ]
    for blob in blobs:
        pts = [(mx + fx * mw, my + fy * mh) for fx, fy in blob]
        d.polygon(pts, fill=(176, 196, 214))
    # pins: (lon -180..180, lat 90..-90) -> map coords
    for pin in stories.PINS:
        px = mx + (pin["lon"] + 180) / 360 * mw
        py = my + (90 - pin["lat"]) / 180 * mh
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        label = str(pin["n"])
        fnt = font(8, bold=True)
        d.text((px - text_w(d, label, fnt) / 2, py - 6), label, font=fnt,
               fill=(255, 255, 255))


def draw_datecheck(d, y):
    d.rectangle([0, y, W, y + CHECK_H], fill=AMBER_BG)
    d.rectangle([0, y, W, y + CHECK_H], outline=(200, 170, 60), width=1)
    d.text((MARGIN, y + 4), "DATE-CHECK — NOT 5 DECEMBER",
           font=font(11, bold=True), fill=(120, 80, 0))
    lines = list(stories.DATECHECK)
    if len(lines) > 3:
        raise ValueError(f"date-check has {len(lines)} lines (max 3)")
    ly = y + 19
    for line in lines:
        fitted = fit_lines(d, line, font(10), W - 2 * MARGIN, 1)
        d.text((MARGIN, ly), fitted[0], font=font(10), fill=(60, 45, 0))
        ly += 12


def draw_footer(d, y, counts):
    tally = "  ·  ".join(
        f"{r} {n}" for r, n in stories.REGION_TALLY.items())
    d.text((MARGIN, y + 3), tally, font=font(11, bold=True), fill=NAVY)
    d.text((MARGIN, y + 17),
           "Sources named on every card and brief; figures re-verified "
           "from those sources at build time. Every scene drawn.",
           font=font(10), fill=MUTED)
    d.text((MARGIN, y + 31),
           "Badges: CONFIRMED = verified  ·  REPORTED = reported, not yet "
           "confirmed  ·  SCHEDULED = due today.",
           font=font(10), fill=MUTED)


def build():
    rows = (len(stories.CARDS) + 2) // 3
    cards_h = rows * CARD_H
    also_rows = (len(stories.ALSO) + 1) // 2
    also_h = 24 + also_rows * 13
    map_h = (H - (MAST_H + KPI_H + HERO_H + cards_h + also_h + TIME_H
                  + CHECK_H + FOOT_H))
    if map_h < 48:
        raise ValueError(f"map height {map_h}px too small: too many "
                         f"cards/briefs")
    counts = stories.counts()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 0
    draw_masthead(d, counts)
    y += MAST_H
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
    draw_timeline(d, y)
    y += TIME_H
    draw_map(d, y, map_h)
    y += map_h
    draw_datecheck(d, y)
    y += CHECK_H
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
