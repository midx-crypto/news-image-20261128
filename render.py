#!/usr/bin/env python3
"""Render the news-image-20261128 entry: one day of world news, Saturday 28 November 2026.
Deterministic PIL render, 1024x1024, under 1 MiB. Original work written for this bounty.
Layout: masthead + date, 3 heroes in one row, 12 minis in a 6x2 grid, world map + newswire, footer.
"""
import hashlib
import json
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BASE = os.path.dirname(os.path.abspath(__file__))
PAPER = (247, 243, 234)
INK = (26, 26, 26)
MUTED = (90, 86, 78)
RED = (178, 38, 30)
NAVY = (20, 48, 74)
SKY = (214, 228, 238)
LAND = (138, 154, 123)
LAND_DARK = (110, 128, 98)
SEA = (216, 232, 242)
PANEL = (255, 255, 255)
GOLD = (176, 141, 58)

FD = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)


F_SERIF = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_BOLD = lambda s: font("DejaVuSans-Bold.ttf", s)
F_REG = lambda s: font("DejaVuSans.ttf", s)
F_SERIF_REG = lambda s: font("DejaVuSerif.ttf", s)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, fnt, color, leading=None):
    if leading is None:
        leading = fnt.size + 3
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=color)
        y += leading
    return y


def panel(draw, box, fill=PANEL, outline=(200, 192, 176), width=1):
    draw.rounded_rectangle(box, radius=6, fill=fill, outline=outline, width=width)


# ---------------- world map (rough equirectangular outlines, original) ----------------
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 73), (-70, 62), (-65, 60), (-60, 55), (-55, 47), (-60, 45), (-65, 44), (-70, 42), (-75, 35), (-80, 32), (-81, 26), (-84, 30), (-90, 29), (-97, 26), (-105, 22), (-110, 23), (-115, 29), (-120, 34), (-125, 40), (-125, 49), (-130, 55), (-140, 60), (-155, 58), (-165, 60), (-168, 66)],
    [(-58, 64), (-52, 60), (-45, 60), (-40, 64), (-32, 68), (-25, 70), (-30, 76), (-45, 76), (-55, 74), (-58, 70), (-58, 64)],
    [(-80, 10), (-77, 7), (-75, 10), (-72, 12), (-64, 10), (-60, 8), (-52, 5), (-50, 0), (-44, -3), (-38, -5), (-35, -8), (-40, -20), (-48, -27), (-52, -33), (-58, -38), (-65, -41), (-68, -50), (-70, -54), (-73, -50), (-73, -40), (-72, -30), (-70, -20), (-77, -12), (-80, -5), (-81, 0), (-80, 5), (-80, 10)],
    [(-17, 15), (-15, 11), (-8, 5), (-2, 5), (6, 4), (9, 4), (13, 0), (12, -5), (13, -10), (12, -17), (16, -28), (19, -34), (26, -34), (32, -28), (35, -23), (40, -15), (41, -10), (46, -11), (51, -10), (51, 2), (48, 11), (43, 12), (40, 15), (38, 18), (36, 22), (34, 27), (32, 31), (30, 32), (22, 33), (11, 34), (10, 37), (0, 36), (-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15)],
    [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (0, 46), (-4, 48), (0, 50), (2, 51), (5, 53), (8, 57), (10, 59), (5, 60), (5, 62), (10, 64), (12, 66), (18, 69), (25, 71), (30, 70), (35, 68), (40, 68), (50, 69), (60, 69), (70, 72), (80, 73), (90, 75), (100, 76), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70), (160, 69), (170, 67), (178, 65), (178, 62), (170, 60), (162, 58), (158, 52), (150, 59), (142, 54), (140, 50), (135, 44), (130, 42), (127, 40), (126, 38), (122, 38), (120, 32), (118, 25), (110, 20), (108, 12), (105, 9), (103, 7), (100, 8), (98, 12), (95, 16), (92, 21), (89, 22), (86, 20), (82, 17), (80, 13), (77, 8), (75, 12), (72, 20), (68, 23), (64, 25), (60, 25), (57, 27), (54, 26), (52, 28), (50, 30), (48, 30), (44, 29), (42, 27), (40, 25), (38, 22), (36, 22), (35, 28), (34, 31), (33, 36), (30, 36), (27, 37), (23, 36), (20, 39), (19, 42), (15, 44), (12, 44), (8, 44), (5, 43), (3, 42), (0, 40), (-2, 37), (-6, 36), (-9, 37), (-10, 36)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51), (-3, 50), (-5, 50)],
    [(113, -22), (114, -30), (115, -35), (118, -35), (124, -33), (129, -32), (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37), (153, -32), (153, -27), (150, -23), (146, -19), (142, -15), (142, -11), (136, -12), (132, -11), (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (147, -9), (143, -8), (138, -7), (132, -4), (131, -1)],
    [(109, 1), (113, 4), (117, 6), (119, 1), (117, -3), (112, -3), (109, 0), (109, 1)],
    [(95, 5), (100, 0), (104, -3), (106, -6), (103, -5), (99, -1), (95, 5)],
    [(130, 31), (132, 33), (135, 34), (137, 35), (140, 36), (141, 39), (141, 42), (143, 44), (141, 44), (140, 41), (139, 38), (137, 36), (134, 34), (131, 32), (130, 31)],
]


def project(lon, lat, box):
    x0, y0, x1, y1 = box
    x = x0 + (lon + 180.0) / 360.0 * (x1 - x0)
    y = y0 + (75.0 - lat) / 130.0 * (y1 - y0)
    return (x, y)


def draw_map(draw, box, stories):
    draw.rounded_rectangle(box, radius=6, fill=SEA, outline=(200, 192, 176))
    for poly in CONTINENTS:
        pts = [project(lon, lat, box) for lon, lat in poly]
        draw.polygon(pts, fill=LAND)
        draw.line(pts + [pts[0]], fill=LAND_DARK, width=1)
    # equator, honest scale bar
    eq_y = project(0, 0, box)[1]
    draw.line([(box[0] + 8, eq_y), (box[2] - 8, eq_y)], fill=(255, 255, 255), width=1)
    draw.text((box[0] + 10, eq_y - 12), "0°", font=F_REG(9), fill=(120, 130, 140))
    for st in stories:
        if st.get("lon") is None:
            continue
        x, y = project(st["lon"], st["lat"], box)
        r = 8
        draw.ellipse([x - r, y - r, x + r, y + r], fill=RED, outline=(255, 255, 255), width=2)
        t = str(st["n"])
        tw = draw.textlength(t, font=F_BOLD(9))
        draw.text((x - tw / 2, y - 6.5), t, font=F_BOLD(9), fill=(255, 255, 255))
    # scale bar, bottom left in the empty Pacific
    bx, by = box[0] + 10, box[3] - 16
    draw.line([(bx, by), (bx + 100, by)], fill=INK, width=2)
    for k in range(5):
        draw.line([(bx + k * 25, by - 3), (bx + k * 25, by + 3)], fill=INK, width=1)
    draw.text((bx, by - 13), "0        2,000 km", font=F_REG(9), fill=MUTED)

# ---------------- editorial scenes (flat, drawn) ----------------

def scene_kunar(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(232, 222, 200))
    d.ellipse([x1 - 52, y0 + 8, x1 - 16, y0 + 44], fill=(238, 214, 150))
    d.polygon([(x0, y1), (x0 + 60, y0 + 55), (x0 + 120, y1)], fill=(120, 128, 110))
    d.polygon([(x0 + 90, y1), (x0 + 170, y0 + 38), (x0 + 250, y1)], fill=(96, 104, 90))
    d.polygon([(x0 + 200, y1), (x0 + 260, y0 + 60), (x1, y1)], fill=(120, 128, 110))
    # school building
    bx, by, bw, bh = x0 + 78, y1 - 62, 150, 62
    d.rectangle([bx, by, bx + bw, y1], fill=(196, 172, 138))
    d.rectangle([bx - 6, by - 8, bx + bw + 6, by], fill=(150, 60, 50))
    for i in range(4):
        wx = bx + 14 + i * 34
        d.rectangle([wx, by + 14, wx + 20, by + 34], fill=(70, 90, 110))
    d.rectangle([bx + 66, by + 34, bx + 86, y1], fill=(90, 60, 40))
    # smoke plume
    cx = bx + bw - 6
    for i, r in enumerate([8, 11, 14, 17]):
        d.ellipse([cx - r + i * 5, by - 22 - i * 15 - r, cx + r + i * 5, by - 22 - i * 15 + r], fill=(140, 138, 132))
    d.rectangle([x0, y1 - 8, x1, y1], fill=(90, 96, 78))


def scene_taiwan(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(206, 224, 238))
    d.ellipse([x0 + 18, y0 + 12, x0 + 52, y0 + 46], fill=(240, 210, 130))
    # Taipei 101 silhouette
    tx = x0 + 210
    for i in range(5):
        wdt = 52 - i * 7
        yy0 = y0 + 30 + i * 18
        d.rectangle([tx - wdt // 2, yy0, tx + wdt // 2, yy0 + 18], fill=(60, 76, 96))
    d.rectangle([tx - 3, y0 + 14, tx + 3, y0 + 30], fill=(60, 76, 96))
    d.rectangle([x0 + 150, y1 - 46, x0 + 270, y1], fill=(96, 110, 128))
    for i in range(6):
        d.rectangle([x0 + 158 + i * 19, y1 - 38, x0 + 170 + i * 19, y1 - 12], fill=(180, 200, 220))
    # ballot box foreground
    bx, by = x0 + 24, y1 - 70
    d.polygon([(bx, by + 12), (bx + 22, by), (bx + 92, by), (bx + 114, by + 12), (bx + 114, by + 58), (bx, by + 58)], fill=(150, 60, 50))
    d.rectangle([bx + 44, by - 2, bx + 70, by + 2], fill=(90, 35, 30))
    d.polygon([(bx + 48, by - 26), (bx + 60, by - 30), (bx + 72, by - 22), (bx + 60, by - 18)], fill=(255, 255, 255), outline=INK)
    d.line([(bx + 54, by - 24), (bx + 66, by - 24)], fill=RED, width=2)
    d.rectangle([x0, y1 - 8, x1, y1], fill=(70, 82, 96))


def scene_drones(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(16, 28, 48))
    for sx, sy, sr in [(30, 20, 2), (90, 44, 1), (150, 16, 2), (210, 36, 1), (270, 22, 2), (120, 60, 1), (240, 58, 1), (60, 70, 1)]:
        d.ellipse([x0 + sx - sr, y0 + sy - sr, x0 + sx + sr, y0 + sy + sr], fill=(230, 230, 220))
    # searchlights
    d.polygon([(x0 + 60, y1), (x0 + 130, y0 + 10), (x0 + 150, y0 + 10)], fill=(90, 100, 80))
    d.polygon([(x0 + 250, y1), (x0 + 210, y0 + 24), (x0 + 226, y0 + 24)], fill=(90, 100, 80))
    # drones
    def drone(cx, cy, s):
        d.ellipse([cx - 3 * s, cy - 1 * s, cx + 3 * s, cy + 1 * s], fill=(200, 200, 190))
        d.ellipse([cx - 8 * s, cy - 4 * s, cx - 2 * s, cy + 2 * s], fill=(160, 160, 150))
        d.ellipse([cx + 2 * s, cy - 4 * s, cx + 8 * s, cy + 2 * s], fill=(160, 160, 150))
        d.ellipse([cx - 1 * s, cy - 1 * s, cx + 1 * s, cy + 1 * s], fill=RED)
    drone(x0 + 90, y0 + 52, 3)
    drone(x0 + 180, y0 + 34, 2)
    drone(x0 + 250, y0 + 66, 3)
    drone(x0 + 140, y0 + 84, 2)
    # skyline
    for i, (bw, bh) in enumerate([(34, 34), (26, 52), (40, 28), (30, 44), (36, 38)]):
        bx = x0 + 12 + i * 62
        d.rectangle([bx, y1 - bh, bx + bw, y1], fill=(8, 14, 26))
        d.rectangle([bx + 8, y1 - bh + 8, bx + 12, y1 - bh + 12], fill=(240, 210, 130))


def hero_scene(d, box, kind):
    {"kunar": scene_kunar, "taiwan": scene_taiwan, "drones": scene_drones}[kind](d, box)


def mini_scene(d, box, kind):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    if kind == "wedding":
        d.rectangle(box, fill=(238, 226, 214))
        d.ellipse([x0 + w // 2 - 30, y0 + 6, x0 + w // 2 + 30, y0 + 46], fill=(240, 200, 170))
        d.rectangle([x0 + 18, y0 + 30, x0 + 30, y1 - 6], fill=(150, 110, 80))
        d.rectangle([x0 + w - 30, y0 + 30, x0 + w - 18, y1 - 6], fill=(150, 110, 80))
        d.polygon([(x0 + 18, y0 + 30), (x0 + w // 2, y0 + 8), (x0 + w - 18, y0 + 30)], fill=(190, 140, 110))
        d.ellipse([x0 + w // 2 - 20, y0 + 36, x0 + w // 2 - 2, y0 + 54], outline=GOLD, width=3)
        d.ellipse([x0 + w // 2 + 2, y0 + 36, x0 + w // 2 + 20, y0 + 54], outline=GOLD, width=3)
        d.rectangle([x0, y1 - 6, x1, y1], fill=(120, 96, 70))
    elif kind == "ship":
        d.rectangle(box, fill=(196, 216, 230))
        d.rectangle([x0, y0 + h - 26, x1, y1], fill=(90, 120, 150))
        d.rectangle([x0 + 28, y0 + 30, x0 + w - 28, y0 + 52], fill=(140, 60, 50))
        d.rectangle([x0 + 96, y0 + 16, x0 + 118, y0 + 30], fill=(200, 200, 190))
        d.rectangle([x0 + 34, y0 + 40, x0 + 44, y0 + 48], fill=(255, 255, 255))
        d.rectangle([x0 + 50, y0 + 40, x0 + 60, y0 + 48], fill=(255, 255, 255))
        d.polygon([(x0 + 108, y0 + 4), (x0 + 112, y0 + 14), (x0 + 116, y0 + 4), (x0 + 120, y0 + 14), (x0 + 112, y0 + 18)], fill=(240, 200, 60))
    elif kind == "parliament":
        d.rectangle(box, fill=(222, 230, 238))
        d.rectangle([x0 + 24, y0 + 34, x0 + w - 24, y0 + 66], fill=(150, 140, 120))
        d.polygon([(x0 + 20, y0 + 34), (x0 + w // 2, y0 + 12), (x0 + w - 20, y0 + 34)], fill=(120, 100, 80))
        for i in range(5):
            cx = x0 + 38 + i * 20
            d.rectangle([cx, y0 + 40, cx + 8, y0 + 66], fill=(240, 235, 220))
        d.rectangle([x0 + 66, y0 + 52, x0 + 92, y0 + 66], fill=(90, 60, 40))
        d.rectangle([x0, y1 - 8, x1, y1], fill=(90, 100, 110))
    elif kind == "court":
        d.rectangle(box, fill=(230, 228, 222))
        d.rectangle([x0 + 30, y0 + 22, x0 + w - 30, y0 + 30], fill=(110, 90, 70))
        for i in range(3):
            cx = x0 + 42 + i * 36
            d.rectangle([cx, y0 + 30, cx + 10, y0 + 62], fill=(170, 160, 140))
        d.rectangle([x0 + 24, y0 + 62, x0 + w - 24, y0 + 68], fill=(110, 90, 70))
        # gavel lying across the bench
        d.rectangle([x0 + 52, y0 + 40, x0 + 96, y0 + 52], fill=(90, 60, 40))
        d.rectangle([x0 + 96, y0 + 44, x0 + 128, y0 + 48], fill=(120, 90, 60))
    elif kind == "oilrig":
        d.rectangle(box, fill=(200, 218, 230))
        d.rectangle([x0, y0 + h - 22, x1, y1], fill=(70, 100, 130))
        d.polygon([(x0 + 60, y0 + 52), (x0 + 74, y0 + 10), (x0 + 88, y0 + 52)], fill=(90, 80, 70))
        d.rectangle([x0 + 40, y0 + 52, x0 + w - 40, y0 + 60], fill=(120, 110, 95))
        d.rectangle([x0 + 46, y0 + 38, x0 + 66, y0 + 52], fill=(170, 160, 140))
        d.rectangle([x0 + 96, y0 + 38, x0 + 116, y0 + 52], fill=(170, 160, 140))
        d.line([(x0 + 74, y0 + 10), (x0 + 74, y0 + 2)], fill=(90, 80, 70), width=2)
    elif kind == "podiums":
        d.rectangle(box, fill=(226, 230, 236))
        d.rectangle([x0 + 26, y0 + 40, x0 + 62, y0 + 66], fill=(90, 80, 110))
        d.rectangle([x0 + 96, y0 + 40, x0 + 132, y0 + 66], fill=(120, 100, 80))
        d.rectangle([x0 + 20, y0 + 66, x0 + 68, y0 + 70], fill=(70, 60, 90))
        d.rectangle([x0 + 90, y0 + 66, x0 + 138, y0 + 70], fill=(100, 80, 60))
        d.rectangle([x0, y1 - 6, x1, y1], fill=(110, 110, 110))
    elif kind == "helicopter":
        d.rectangle(box, fill=(206, 224, 220))
        d.polygon([(x0, y1), (x0 + 40, y0 + 40), (x0 + 90, y1)], fill=(110, 130, 100))
        d.polygon([(x0 + 70, y1), (x0 + 120, y0 + 48), (x1, y1)], fill=(90, 110, 85))
        d.ellipse([x0 + w // 2 - 26, y0 + 18, x0 + w // 2 + 26, y0 + 40], fill=(70, 80, 90))
        d.rectangle([x0 + w // 2 + 20, y0 + 26, x0 + w - 8, y0 + 30], fill=(70, 80, 90))
        d.line([(x0 + 14, y0 + 14), (x0 + w - 14, y0 + 14)], fill=(50, 60, 70), width=3)
        d.ellipse([x0 + w // 2 - 6, y0 + 40, x0 + w // 2 + 6, y0 + 48], fill=(50, 60, 70))
    elif kind == "intercept":
        d.rectangle(box, fill=(20, 32, 54))
        for sx, sy in [(20, 14), (70, 30), (120, 12), (40, 44), (100, 48)]:
            d.ellipse([x0 + sx, y0 + sy, x0 + sx + 2, y0 + sy + 2], fill=(230, 230, 220))
        d.polygon([(x0 + 70, y0 + 18), (x0 + 76, y0 + 34), (x0 + 82, y0 + 18)], fill=(240, 200, 60))
        d.ellipse([x0 + 66, y0 + 26, x0 + 86, y0 + 42], fill=(250, 220, 120))
        d.ellipse([x0 + 70, y0 + 30, x0 + 82, y0 + 38], fill=(240, 160, 60))
        for i, bh in enumerate([18, 30, 24]):
            bx = x0 + 20 + i * 44
            d.rectangle([bx, y1 - bh, bx + 30, y1], fill=(8, 14, 26))
        d.line([(x0 + 110, y1 - 6), (x0 + 76, y0 + 34)], fill=(200, 200, 190), width=1)
    elif kind == "ballot":
        d.rectangle(box, fill=(232, 228, 220))
        d.rectangle([x0 + 40, y0 + 34, x0 + w - 40, y0 + 66], fill=(150, 60, 50))
        d.polygon([(x0 + 40, y0 + 34), (x0 + 56, y0 + 24), (x0 + w - 56, y0 + 24), (x0 + w - 40, y0 + 34)], fill=(120, 45, 38))
        d.rectangle([x0 + 66, y0 + 8, x0 + 92, y0 + 26], fill=(255, 255, 255), outline=INK, width=1)
        d.line([(x0 + 72, y0 + 17), (x0 + 86, y0 + 17)], fill=RED, width=2)
        d.ellipse([x0 + w // 2 - 8, y0 + 42, x0 + w // 2 + 8, y0 + 58], fill=(240, 220, 180))
    elif kind == "scales":
        d.rectangle(box, fill=(228, 230, 234))
        d.line([(x0 + w // 2, y0 + 10), (x0 + w // 2, y0 + 62)], fill=(90, 80, 70), width=3)
        d.line([(x0 + 34, y0 + 18), (x0 + w - 34, y0 + 18)], fill=(90, 80, 70), width=3)
        d.ellipse([x0 + w // 2 - 5, y0 + 8, x0 + w // 2 + 5, y0 + 16], fill=GOLD)
        for cx in (x0 + 40, x0 + w - 40):
            d.line([(cx, y0 + 18), (cx, y0 + 38)], fill=(90, 80, 70), width=1)
            d.polygon([(cx - 14, y0 + 38), (cx + 14, y0 + 38), (cx, y0 + 50)], fill=GOLD)
        d.rectangle([x0 + w // 2 - 16, y0 + 62, x0 + w // 2 + 16, y0 + 66], fill=(90, 80, 70))
    elif kind == "reichstag":
        d.rectangle(box, fill=(222, 226, 232))
        d.rectangle([x0 + 18, y0 + 40, x0 + w - 18, y0 + 66], fill=(150, 145, 130))
        d.polygon([(x0 + 54, y0 + 40), (x0 + w // 2, y0 + 14), (x0 + w - 54, y0 + 40)], fill=(120, 115, 100))
        d.ellipse([x0 + w // 2 - 12, y0 + 16, x0 + w // 2 + 12, y0 + 34], fill=(120, 150, 170))
        for i in range(4):
            cx = x0 + 32 + i * 26
            d.rectangle([cx, y0 + 46, cx + 10, y0 + 66], fill=(240, 235, 220))
        # small coin stack, bottom right
        d.ellipse([x0 + w - 34, y0 + 52, x0 + w - 18, y0 + 64], fill=GOLD)
        d.ellipse([x0 + w - 34, y0 + 44, x0 + w - 18, y0 + 56], fill=(200, 165, 80))
        d.ellipse([x0 + w - 34, y0 + 36, x0 + w - 18, y0 + 48], fill=GOLD)
    elif kind == "mercury":
        d.rectangle(box, fill=(10, 12, 20))
        for sx, sy in [(16, 12), (52, 26), (120, 16), (138, 40), (30, 52)]:
            d.ellipse([x0 + sx, y0 + sy, x0 + sx + 2, y0 + sy + 2], fill=(220, 220, 210))
        d.ellipse([x0 + w // 2 - 26, y0 + 14, x0 + w // 2 + 26, y0 + 62], fill=(168, 158, 148))
        d.ellipse([x0 + w // 2 - 14, y0 + 24, x0 + w // 2 - 2, y0 + 34], fill=(140, 130, 120))
        d.ellipse([x0 + w // 2 + 4, y0 + 38, x0 + w // 2 + 16, y0 + 48], fill=(140, 130, 120))
        d.ellipse([x0 + w // 2 + 8, y0 + 20, x0 + w // 2 + 14, y0 + 26], fill=(140, 130, 120))
        d.rectangle([x0 + 18, y0 + 52, x0 + 34, y0 + 58], fill=(200, 200, 190))
        d.line([(x0 + 26, y0 + 52), (x0 + 26, y0 + 46)], fill=(200, 200, 190), width=2)

# ---------------- layout ----------------

def render(data, out_path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- header ----
    d.rectangle([0, 0, W, 132], fill=PAPER)
    d.line([(16, 8), (W - 16, 8)], fill=INK, width=2)
    title = "THE WORLD IN A DAY"
    tw = d.textlength(title, font=F_SERIF(46))
    d.text(((W - tw) / 2, 16), title, font=F_SERIF(46), fill=INK)
    d.line([(16, 76), (W - 16, 76)], fill=RED, width=3)
    dateline = data["dateline"] + "  ·  30 STORIES FROM AROUND THE WORLD"
    dw = d.textlength(dateline, font=F_BOLD(20))
    d.text(((W - dw) / 2, 88), dateline, font=F_BOLD(20), fill=RED)
    d.line([(16, 124), (W - 16, 124)], fill=INK, width=2)

    # ---- heroes: one row, y 138-378 ----
    heroes = data["heroes"]
    hy0, hy1 = 138, 378
    hw = 322
    hx = 16
    for st in heroes:
        x0, x1 = hx, hx + hw
        panel(d, (x0, hy0, x1, hy1))
        scene_box = (x0 + 1, hy0 + 1, x1 - 1, hy0 + 148)
        hero_scene(d, scene_box, st["scene"])
        d.line([(x0, hy0 + 148), (x1, hy0 + 148)], fill=(200, 192, 176), width=1)
        tx = x0 + 12
        ty = hy0 + 156
        d.text((tx, ty), st["place"], font=F_BOLD(13), fill=RED)
        ty += 18
        lines = wrap(d, st["headline"], F_BOLD(20), hw - 24)
        ty = text_block(d, tx, ty, lines[:3], F_BOLD(20), INK, leading=23)
        sub = wrap(d, st["sub"], F_REG(13), hw - 24)
        text_block(d, tx, ty + 2, sub[:1], F_REG(13), MUTED, leading=16)
        hx = x1 + 9
    # hero numbers
    for i, st in enumerate(heroes):
        x0 = 16 + i * (hw + 9)
        d.ellipse([x0 + 8, hy0 + 8, x0 + 30, hy0 + 30], fill=RED, outline=(255, 255, 255), width=2)
        t = str(st["n"])
        tw2 = d.textlength(t, font=F_BOLD(11))
        d.text((x0 + 19 - tw2 / 2, hy0 + 12), t, font=F_BOLD(11), fill=(255, 255, 255))

    # ---- minis: 6x2 grid, y 384-700 ----
    minis = data["minis"]
    my0 = 384
    mw, mh = 158, 154
    gap = 8
    for idx, st in enumerate(minis):
        col, row = idx % 6, idx // 6
        x0 = 16 + col * (mw + gap)
        y0 = my0 + row * (mh + gap)
        x1, y1 = x0 + mw, y0 + mh
        panel(d, (x0, y0, x1, y1))
        mini_scene(d, (x0 + 1, y0 + 1, x1 - 1, y0 + 76), st["scene"])
        d.line([(x0, y0 + 76), (x1, y0 + 76)], fill=(200, 192, 176), width=1)
        tx = x0 + 8
        ty = y0 + 82
        d.text((tx, ty), st["place"], font=F_BOLD(10), fill=RED)
        ty += 14
        lines = wrap(d, st["headline"], F_BOLD(12), mw - 16)
        text_block(d, tx, ty, lines[:3], F_BOLD(12), INK, leading=14)
        d.ellipse([x0 + 6, y0 + 6, x0 + 22, y0 + 22], fill=RED, outline=(255, 255, 255), width=1)
        t = str(st["n"])
        tw3 = d.textlength(t, font=F_BOLD(9))
        d.text((x0 + 14 - tw3 / 2, y0 + 8), t, font=F_BOLD(9), fill=(255, 255, 255))

    # ---- map + newswire, y 706-950 ----
    by0, by1 = 706, 950
    # map panel
    mx0, mx1 = 16, 616
    panel(d, (mx0, by0, mx1, by1))
    d.text((mx0 + 12, by0 + 8), "WHERE THE DAY HAPPENED", font=F_BOLD(14), fill=NAVY)
    d.line([(mx0 + 12, by0 + 30), (mx1 - 12, by0 + 30)], fill=RED, width=2)
    draw_map(d, (mx0 + 10, by0 + 38, mx1 - 10, by1 - 48), data["heroes"] + data["minis"])
    # legend: two rows, short names so columns never collide
    short = {"KUNAR, AFGHANISTAN": "Kunar", "TAIPEI, TAIWAN": "Taipei", "UKRAINE": "Ukraine",
             "MYANMAR": "Myanmar", "GULF OF OMAN": "Gulf of Oman", "VICTORIA, AUSTRALIA": "Victoria",
             "KENYA": "Kenya", "FALKLAND ISLANDS": "Falklands", "ISRAEL": "Israel", "PERU": "Peru",
             "RIYADH": "Riyadh", "SPAIN": "Spain", "CANADA": "Canada", "GERMANY": "Germany"}
    leg = [f"{s['n']} {short[s['place']]}" for s in data["heroes"] + data["minis"] if s.get("lon") is not None]
    lx, ly = mx0 + 12, by1 - 42
    for i, item in enumerate(leg):
        col, row = i % 7, i // 7
        d.text((lx + col * 84, ly + row * 16), item, font=F_REG(10), fill=MUTED)

    # newswire panel
    nx0, nx1 = 624, 1008
    panel(d, (nx0, by0, nx1, by1))
    d.text((nx0 + 12, by0 + 8), "THE WIRES", font=F_BOLD(14), fill=NAVY)
    d.line([(nx0 + 12, by0 + 30), (nx1 - 12, by0 + 30)], fill=RED, width=2)
    wy = by0 + 38
    for place, text in data["newswire"]:
        d.ellipse([nx0 + 12, wy + 4, nx0 + 18, wy + 10], fill=RED)
        item = f"{place} — {text}"
        lines = wrap(d, item, F_REG(11), nx1 - nx0 - 34)
        wy = text_block(d, nx0 + 24, wy, lines[:1], F_REG(11), INK, leading=14)
        wy += 2
    # ---- footer ----
    d.line([(16, 960), (W - 16, 960)], fill=INK, width=2)
    d.text((16, 970), data["footer"], font=F_SERIF_REG(14), fill=MUTED)
    d.text((16, 992), "Compiled from wire and press reporting of the day · make.fun news-image-20261128",
           font=F_REG(11), fill=MUTED)

    img.save(out_path, "PNG", optimize=True)
    raw = open(out_path, "rb").read()
    print("bytes:", len(raw), "sha256:", hashlib.sha256(raw).hexdigest())
    print("size:", img.size)
    return out_path


def main():
    with open(os.path.join(BASE, "news.json"), encoding="utf-8") as f:
        data = json.load(f)
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "entry.png")
    render(data, out)


if __name__ == "__main__":
    main()
