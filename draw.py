#!/usr/bin/env python3
"""Draw the news-image-20261205 REBUILD (v2) front page, 1024x1024, from stories.json.

Written fresh in this coordinator session. Pillow only. Deterministic output.
Layout (all new vs v1): navy masthead + 6-number strip + UTC timeline + FULL-WIDTH
Kyiv-night hero + 2 illustrated leads + 10 illustrated small cards + real world map
+ 'Also on' list + DATE CHECK footer that explicitly drops the 4 Dec stories v1
used as its hero/lead (F-16 crash, Fujian tunnel fire).
"""
import json
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(HERE, "stories.json")))
W, H = 1024, 1024
FONT_DIR = os.path.join(HERE, "fonts")

PAPER = (246, 241, 227)
INK = (26, 26, 26)
NAVY = (14, 42, 71)
NAVY2 = (20, 54, 92)
GOLD = (201, 162, 39)
GOLD_LT = (232, 196, 90)
RED = (179, 38, 30)
RED_DK = (142, 31, 26)
CREAM_CARD = (255, 253, 246)
BORDER = (216, 208, 188)
GREY = (90, 88, 80)
TEAL = (14, 107, 92)
GREEN = (30, 123, 52)
BLUE = (29, 78, 158)
AMBER = (178, 106, 0)
PURPLE = (106, 63, 160)
MAP_LAND = (201, 205, 164)
MAP_SEA = (214, 228, 232)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def F_serif_b(s):
    return font("DejaVuSerif-Bold.ttf", s)


def F_serif(s):
    return font("DejaVuSerif.ttf", s)


def F_serif_i(s):
    # No DejaVuSerif-Italic on this VM — fall back to regular serif.
    return font("DejaVuSerif.ttf", s)


def F_sans(s):
    return font("DejaVuSans.ttf", s)


def F_sans_b(s):
    return font("DejaVuSans-Bold.ttf", s)


def wrap(d, text, fnt, maxw):
    """Greedy word wrap by pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text(d, xy, s, fnt, fill=INK, anchor=None):
    d.text(xy, s, font=fnt, fill=fill, anchor=anchor)


def badge(d, x, y, label, bg, fg=(255, 255, 255), size=10, pad_x=6, pad_y=3):
    """Status badge; returns width used."""
    fnt = F_sans_b(size)
    w = int(d.textlength(label, font=fnt)) + pad_x * 2
    h = size + pad_y * 2 + 2
    d.rounded_rectangle([x, y, x + w, y + h], radius=3, fill=bg)
    d.text((x + pad_x, y + pad_y + 1), label, font=fnt, fill=fg)
    return w


def badge_r(d, x_right, y, label, bg, fg=(255, 255, 255), size=10, pad_x=6, pad_y=3):
    """Badge right-aligned to x_right; returns width used."""
    fnt = F_sans_b(size)
    w = int(d.textlength(label, font=fnt)) + pad_x * 2
    h = size + pad_y * 2 + 2
    d.rounded_rectangle([x_right - w, y, x_right, y + h], radius=3, fill=bg)
    d.text((x_right - w + pad_x, y + pad_y + 1), label, font=fnt, fill=fg)
    return w


STATUS_BG = {"CONFIRMED": GREEN, "OFFICIAL": BLUE, "REPORTED": AMBER, "CLAIM": PURPLE}


def num_disc(d, cx, cy, n, r=11, fill=NAVY, fg=(255, 255, 255), size=11):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=(255, 255, 255), width=1)
    fnt = F_sans_b(size)
    tw = d.textlength(str(n), font=fnt)
    d.text((cx - tw / 2, cy - size / 2 - 1), str(n), font=fnt, fill=fg)


def vgrad(d, box, top, bottom, steps=24):
    """Vertical gradient bands inside box."""
    x0, y0, x1, y1 = box
    h = max(1, y1 - y0)
    for i in range(steps):
        t = i / (steps - 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        yy0 = y0 + int(h * i / steps)
        yy1 = y0 + int(h * (i + 1) / steps)
        d.rectangle([x0, yy0, x1, yy1], fill=c)


def stars(d, box, n=14, seed=7):
    import random
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    for _ in range(n):
        x = rnd.randint(x0 + 4, x1 - 4)
        y = rnd.randint(y0 + 3, y1 - 3)
        r = rnd.choice([1, 1, 2])
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 244, 200))


# ---------------------------------------------------------------- scenes
def scene_kyiv(d, box):
    """Night Kyiv: dark sky, lit skyline, incoming missile arcs with bursts,
    fire glow on the horizon, Kaniv dam + river below the band."""
    x0, y0, x1, y1 = box
    vgrad(d, box, (16, 28, 54), (52, 68, 110))
    stars(d, (x0, y0, x1, y0 + (y1 - y0) // 2), n=18, seed=11)
    # moon (left, clear of the top-right badge)
    d.ellipse([x0 + 62, y0 + 10, x0 + 88, y0 + 36], fill=(240, 222, 160))
    d.ellipse([x0 + 70, y0 + 18, x0 + 76, y0 + 24], fill=(214, 196, 134))
    d.ellipse([x0 + 78, y0 + 26, x0 + 82, y0 + 30], fill=(214, 196, 134))
    # fire glow on the horizon (behind the skyline)
    d.ellipse([x0 + 300, y0 + 48, x0 + 620, y0 + 118], fill=(255, 140, 60))
    d.ellipse([x0 + 340, y0 + 62, x0 + 580, y0 + 112], fill=(255, 180, 90))
    # incoming missile arcs: bend down toward the skyline, bright head + burst
    import math
    for (sx, sy, mx, my, ex, ey) in [
        (x0 + 80, y0 + 70, x0 + 180, y0 + 40, x0 + 280, y0 + 28),
        (x0 + 380, y0 + 80, x0 + 480, y0 + 45, x0 + 560, y0 + 30),
        (x0 + 660, y0 + 75, x0 + 760, y0 + 42, x0 + 840, y0 + 26),
    ]:
        d.line([sx, sy, mx, my, ex, ey], fill=(255, 150, 60), width=3)
        d.ellipse([ex - 5, ey - 5, ex + 5, ey + 5], fill=(255, 220, 130))
        for ang in range(0, 360, 45):
            bx2 = ex + int(11 * math.cos(math.radians(ang)))
            by2 = ey + int(11 * math.sin(math.radians(ang)))
            d.line([ex, ey, bx2, by2], fill=(255, 200, 100), width=2)
    # skyline silhouettes (blackout: few lit windows)
    base = y1 - 42
    import random
    rnd = random.Random(3)
    x = x0 + 8
    while x < x1 - 40:
        bw = rnd.randint(34, 66)
        bh = rnd.randint(34, 92)
        d.rectangle([x, base - bh, x + bw, base + 30], fill=(10, 18, 36))
        for wy in range(base - bh + 8, base - 6, 12):
            for wx in range(x + 6, x + bw - 6, 12):
                if rnd.random() < 0.35:
                    d.rectangle([wx, wy, wx + 4, wy + 6], fill=(255, 214, 110))
        x += bw + 6
    # onion dome + monument silhouette (agy idea: Kyiv landmarks)
    dx = x0 + 120
    d.rectangle([dx - 12, base - 52, dx + 12, base + 30], fill=(10, 18, 36))
    d.ellipse([dx - 16, base - 76, dx + 16, base - 44], fill=(232, 196, 90))
    d.polygon([(dx - 3, base - 92), (dx + 3, base - 92), (dx, base - 76)], fill=(232, 196, 90))
    mx = x0 + 190
    d.rectangle([mx - 3, base - 96, mx + 3, base + 30], fill=(10, 18, 36))
    d.ellipse([mx - 6, base - 106, mx + 6, base - 94], fill=(10, 18, 36))
    # dam + river
    d.rectangle([x0, base + 30, x1, y1], fill=(38, 62, 92))
    d.rectangle([x0, base + 22, x1, base + 32], fill=(24, 40, 64))
    for gx in range(x0 + 30, x1 - 20, 46):
        d.rectangle([gx, base + 24, gx + 8, base + 32], fill=(120, 140, 170))
    d.line([x0 + 40, base + 44, x1 - 60, base + 44], fill=(140, 180, 220), width=2)
    d.line([x0 + 120, base + 54, x1 - 140, base + 54], fill=(110, 150, 200), width=1)


def scene_mine(d, box):
    """Reko Diq: desert dusk, mine headframe, tents, trucks."""
    x0, y0, x1, y1 = box
    vgrad(d, box, (238, 178, 110), (196, 120, 70))
    d.ellipse([x1 - 62, y0 + 8, x1 - 26, y0 + 44], fill=(255, 226, 150))
    # dunes
    d.polygon([(x0, y1), (x0, y0 + 58), (x1 // 3, y0 + 40), (x1, y0 + 62), (x1, y1)], fill=(214, 150, 82))
    d.polygon([(x0, y1), (x0, y0 + 78), (x1 * 2 // 3, y0 + 62), (x1, y0 + 82), (x1, y1)], fill=(178, 118, 58))
    # headframe (A-frame tower, brown with cross-bracing, not a black "T")
    cx = x0 + (x1 - x0) // 2
    d.polygon([(cx - 26, y1 - 8), (cx - 8, y0 + 22), (cx + 8, y0 + 22), (cx + 26, y1 - 8)], fill=(96, 72, 46))
    d.rectangle([cx - 30, y0 + 18, cx + 30, y0 + 28], fill=(70, 52, 34))
    d.rectangle([cx - 28, y0 + 44, cx + 28, y0 + 50], fill=(70, 52, 34))
    d.line([cx - 26, y1 - 8, cx + 8, y0 + 22], fill=(60, 44, 28), width=2)
    d.line([cx + 26, y1 - 8, cx - 8, y0 + 22], fill=(60, 44, 28), width=2)
    d.line([cx - 20, y0 + 50, cx + 14, y0 + 28], fill=(60, 44, 28), width=1)
    d.line([cx + 20, y0 + 50, cx - 14, y0 + 28], fill=(60, 44, 28), width=1)
    # shed at the tower base
    d.rectangle([cx - 44, y1 - 24, cx - 26, y1 - 8], fill=(120, 92, 60))
    # tents
    for tx in (x0 + 26, x1 - 86):
        d.polygon([(tx, y1 - 14), (tx + 22, y1 - 34), (tx + 44, y1 - 14)], fill=(240, 230, 200))
        d.polygon([(tx + 20, y1 - 14), (tx + 22, y1 - 34), (tx + 24, y1 - 14)], fill=(120, 90, 60))
    # truck
    d.rectangle([x0 + 90, y1 - 26, x0 + 132, y1 - 12], fill=(90, 70, 40))
    d.rectangle([x0 + 122, y1 - 34, x0 + 140, y1 - 12], fill=(110, 86, 50))
    d.ellipse([x0 + 98, y1 - 12, x0 + 108, y1 - 2], fill=(30, 30, 30))
    d.ellipse([x0 + 126, y1 - 12, x0 + 136, y1 - 2], fill=(30, 30, 30))


def scene_court(d, box):
    """Fort Hood: courthouse columns at sunset + US flag."""
    x0, y0, x1, y1 = box
    vgrad(d, box, (240, 170, 110), (150, 90, 90))
    d.ellipse([x1 - 70, y0 + 10, x1 - 34, y0 + 46], fill=(255, 220, 140))
    # courthouse
    d.rectangle([x0 + 30, y0 + 42, x1 - 60, y1 - 8], fill=(232, 222, 200))
    d.polygon([(x0 + 22, y0 + 42), (x0 + (x1 - x0 - 30) // 2 + 15, y0 + 18), (x1 - 52, y0 + 42)], fill=(200, 186, 158))
    for i in range(5):
        cx = x0 + 52 + i * 30
        d.rectangle([cx, y0 + 48, cx + 12, y1 - 8], fill=(250, 244, 228))
        d.rectangle([cx - 2, y0 + 46, cx + 14, y0 + 50], fill=(180, 164, 134))
    d.rectangle([x0 + 30, y1 - 14, x1 - 60, y1 - 8], fill=(180, 164, 134))
    # flag pole + flag
    fx = x1 - 34
    d.rectangle([fx, y0 + 16, fx + 3, y1 - 8], fill=(60, 60, 60))
    d.rectangle([fx + 3, y0 + 18, fx + 30, y0 + 34], fill=(179, 38, 30))
    d.rectangle([fx + 3, y0 + 18, fx + 14, y0 + 26], fill=(20, 40, 90))
    for yy in (y0 + 28, y0 + 32):
        d.rectangle([fx + 3, yy, fx + 30, yy + 1], fill=(255, 255, 255))


def scene_gaza(d, box):
    """Gaza: rain over tent camp, grey sky, puddles."""
    x0, y0, x1, y1 = box
    vgrad(d, box, (140, 158, 170), (190, 200, 205))
    # rain streaks
    import random
    rnd = random.Random(5)
    for _ in range(26):
        rx = rnd.randint(x0 + 4, x1 - 4)
        ry = rnd.randint(y0 + 4, y1 - 30)
        d.line([rx, ry, rx - 3, ry + 9], fill=(110, 130, 145), width=1)
    # tents row
    for i, tx in enumerate(range(x0 + 10, x1 - 40, 46)):
        c = (235, 228, 205) if i % 2 == 0 else (210, 200, 175)
        d.polygon([(tx, y1 - 16), (tx + 20, y1 - 38), (tx + 40, y1 - 16)], fill=c)
        d.line([tx + 20, y1 - 38, tx + 20, y1 - 16], fill=(120, 110, 90), width=1)
    # puddles
    d.ellipse([x0 + 30, y1 - 12, x0 + 90, y1 - 4], fill=(120, 150, 175))
    d.ellipse([x1 - 100, y1 - 12, x1 - 40, y1 - 4], fill=(120, 150, 175))


def scene_sudan(d, box):
    """Sudan: desert village, huts, smoke column."""
    x0, y0, x1, y1 = box
    vgrad(d, box, (245, 205, 140), (220, 160, 95))
    d.ellipse([x0 + 18, y0 + 8, x0 + 52, y0 + 42], fill=(255, 230, 160))
    d.polygon([(x0, y1), (x0, y0 + 60), (x1, y0 + 70), (x1, y1)], fill=(205, 155, 85))
    # huts
    for hx in (x0 + 24, x0 + 96, x1 - 70):
        d.rectangle([hx, y1 - 30, hx + 30, y1 - 10], fill=(150, 110, 60))
        d.polygon([(hx - 3, y1 - 30), (hx + 15, y1 - 46), (hx + 33, y1 - 30)], fill=(120, 82, 40))
    # smoke column
    sx = x1 - 40
    for i, r in enumerate([7, 10, 13, 16]):
        d.ellipse([sx - r, y0 + 12 + i * 12, sx + r, y0 + 12 + i * 12 + 2 * r], fill=(90, 85, 80))
    d.polygon([(sx - 8, y1 - 40), (sx + 8, y1 - 40), (sx + 4, y0 + 44), (sx - 4, y0 + 44)], fill=(110, 105, 100))


def scene_missile(d, box):
    """Saudi intercept: night sky, rising interceptor trail, burst."""
    x0, y0, x1, y1 = box
    vgrad(d, box, (18, 32, 62), (70, 90, 130))
    stars(d, (x0, y0, x1, y0 + (y1 - y0) // 2), n=10, seed=21)
    # interceptor trail (curved via segments)
    pts = [(x0 + 30, y1 - 12), (x0 + 60, y1 - 40), (x0 + 95, y1 - 62), (x0 + 130, y1 - 78)]
    d.line(pts, fill=(255, 190, 90), width=3)
    d.ellipse([pts[-1][0] - 4, pts[-1][1] - 4, pts[-1][0] + 4, pts[-1][1] + 4], fill=(255, 230, 150))
    # burst top right
    bx, by = x1 - 44, y0 + 26
    for ang in range(0, 360, 45):
        import math
        ex = bx + int(16 * math.cos(math.radians(ang)))
        ey = by + int(16 * math.sin(math.radians(ang)))
        d.line([bx, by, ex, ey], fill=(255, 200, 100), width=2)
    d.ellipse([bx - 9, by - 9, bx + 9, by + 9], fill=(255, 220, 130))
    # ground + launcher
    d.rectangle([x0, y1 - 14, x1, y1], fill=(30, 40, 55))
    d.polygon([(x0 + 22, y1 - 14), (x0 + 30, y1 - 34), (x0 + 38, y1 - 14)], fill=(70, 80, 95))


def scene_tanker(d, box):
    """Hormuz: sea, tanker silhouette, fire + smoke, question mark buoy."""
    x0, y0, x1, y1 = box
    vgrad(d, box, (250, 190, 120), (220, 140, 80))
    d.ellipse([x1 - 58, y0 + 8, x1 - 24, y0 + 42], fill=(255, 226, 150))
    d.rectangle([x0, y0 + 52, x1, y1], fill=(42, 84, 118))
    for wy in range(y0 + 58, y1 - 4, 10):
        d.line([x0 + 8, wy, x1 - 8, wy], fill=(90, 140, 175), width=1)
    # tanker
    d.rectangle([x0 + 26, y0 + 44, x0 + 150, y0 + 62], fill=(40, 40, 44))
    d.rectangle([x0 + 120, y0 + 30, x0 + 140, y0 + 44], fill=(60, 60, 64))
    d.rectangle([x0 + 30, y0 + 62, x0 + 146, y0 + 68], fill=(24, 24, 28))
    # fire on deck: tall flame with bright core + one small smoke puff
    fx = x0 + 70
    d.polygon([(fx - 16, y0 + 44), (fx - 6, y0 + 12), (fx + 2, y0 + 30), (fx + 8, y0 + 16), (fx + 16, y0 + 44)], fill=(255, 120, 30))
    d.polygon([(fx - 8, y0 + 44), (fx - 2, y0 + 24), (fx + 8, y0 + 44)], fill=(255, 214, 90))
    d.ellipse([fx - 9, y0 + 2, fx + 11, y0 + 16], fill=(90, 88, 84))
    # orange reflection on the water under the fire
    d.line([fx - 14, y0 + 72, fx + 14, y0 + 72], fill=(255, 160, 60), width=3)
    d.line([fx - 8, y0 + 78, fx + 8, y0 + 78], fill=(255, 180, 90), width=2)


def scene_marbles(d, box):
    """Gambia: ballot box + marbles, voters queue."""
    x0, y0, x1, y1 = box
    vgrad(d, box, (250, 235, 200), (225, 200, 150))
    # ballot box
    d.rectangle([x0 + 46, y0 + 30, x0 + 130, y1 - 12], fill=(240, 235, 220))
    d.rectangle([x0 + 46, y0 + 30, x0 + 130, y0 + 42], fill=(30, 90, 60))
    d.rectangle([x0 + 80, y0 + 33, x0 + 96, y0 + 39], fill=(20, 20, 20))
    d.text((x0 + 62, y0 + 52), "VOTE", font=F_sans_b(13), fill=(30, 90, 60))
    # marbles falling in
    for (mx, my, col) in [(x0 + 84, y0 + 12, (179, 38, 30)), (x0 + 100, y0 + 20, (29, 78, 158)), (x0 + 70, y0 + 22, (201, 162, 39))]:
        d.ellipse([mx - 5, my - 5, mx + 5, my + 5], fill=col, outline=(255, 255, 255), width=1)
    # voters (simple figures)
    for i, vx in enumerate(range(x1 - 66, x1 - 6, 18)):
        c = [(179, 38, 30), (29, 78, 158), (30, 123, 52)][i % 3]
        d.ellipse([vx - 4, y0 + 46, vx + 4, y0 + 54], fill=(60, 45, 35))
        d.rectangle([vx - 5, y0 + 54, vx + 5, y1 - 12], fill=c)


def scene_convoy(d, box):
    """Venezuela: road, convoy cars, stones in air."""
    x0, y0, x1, y1 = box
    vgrad(d, box, (170, 200, 225), (220, 225, 230))
    # hills
    d.polygon([(x0, y1), (x0, y0 + 40), (x1 // 2, y0 + 22), (x1, y0 + 44), (x1, y1)], fill=(120, 160, 110))
    # road
    d.polygon([(x0, y1 - 8), (x0, y0 + 62), (x1, y0 + 62), (x1, y1 - 8)], fill=(70, 70, 74))
    d.line([x0 + 10, y0 + 78, x1 - 10, y0 + 78], fill=(255, 255, 255), width=2)
    # cars
    for cx, col in [(x0 + 26, (179, 38, 30)), (x0 + 84, (29, 78, 158))]:
        d.rectangle([cx, y0 + 58, cx + 44, y0 + 74], fill=col)
        d.rectangle([cx + 8, y0 + 48, cx + 34, y0 + 58], fill=col)
        d.ellipse([cx + 8, y0 + 74, cx + 16, y0 + 80], fill=(20, 20, 20))
        d.ellipse([cx + 30, y0 + 74, cx + 38, y0 + 80], fill=(20, 20, 20))
    # stones in air
    for (sx, sy) in [(x1 - 40, y0 + 20), (x1 - 58, y0 + 32), (x1 - 26, y0 + 38)]:
        d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(80, 80, 80))


def scene_asteroid(d, box):
    """Tianwen-2: black space, asteroid, probe with panels, stars."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(10, 12, 28))
    stars(d, box, n=22, seed=31)
    # asteroid (lumpy grey rock)
    ax, ay = x0 + 52, y0 + 44
    d.polygon([(ax - 34, ay - 6), (ax - 20, ay - 22), (ax + 6, ay - 26), (ax + 30, ay - 12), (ax + 34, ay + 10), (ax + 12, ay + 24), (ax - 16, ay + 22), (ax - 34, ay + 8)], fill=(150, 145, 135))
    d.ellipse([ax - 8, ay - 10, ax + 6, ay + 2], fill=(120, 115, 108))
    d.ellipse([ax + 12, ay + 6, ax + 22, ay + 14], fill=(120, 115, 108))
    # probe: body + panels + arm
    px, py = x1 - 62, y0 + 52
    d.rectangle([px - 12, py - 10, px + 12, py + 10], fill=(200, 200, 205))
    d.rectangle([px - 34, py - 6, px - 12, py + 6], fill=(40, 90, 180))
    d.rectangle([px + 12, py - 6, px + 34, py + 6], fill=(40, 90, 180))
    d.line([px - 12, py + 4, ax + 30, ay - 2], fill=(220, 220, 220), width=2)
    d.ellipse([ax + 26, ay - 6, ax + 34, ay + 2], fill=(255, 210, 90))


def scene_bus(d, box):
    """Uganda: road, bus + taxi colliding, dust."""
    x0, y0, x1, y1 = box
    vgrad(d, box, (245, 220, 170), (215, 180, 120))
    d.rectangle([x0, y0 + 56, x1, y1], fill=(120, 100, 70))
    d.line([x0, y0 + 70, x1, y0 + 70], fill=(240, 240, 240), width=2)
    # bus (yellow)
    d.rectangle([x0 + 16, y0 + 30, x0 + 92, y0 + 60], fill=(240, 200, 40))
    for wx in range(x0 + 22, x0 + 88, 14):
        d.rectangle([wx, y0 + 36, wx + 9, y0 + 46], fill=(180, 220, 240))
    d.ellipse([x0 + 24, y0 + 60, x0 + 32, y0 + 66], fill=(20, 20, 20))
    d.ellipse([x0 + 76, y0 + 60, x0 + 84, y0 + 66], fill=(20, 20, 20))
    # taxi (small, tilted)
    d.rectangle([x0 + 104, y0 + 44, x0 + 142, y0 + 62], fill=(40, 40, 40))
    d.rectangle([x0 + 112, y0 + 36, x0 + 132, y0 + 44], fill=(40, 40, 40))
    d.rectangle([x0 + 104, y0 + 52, x0 + 142, y0 + 56], fill=(240, 200, 40))
    # dust puffs
    for (dx, dy, r) in [(x0 + 98, y0 + 52, 7), (x0 + 148, y0 + 48, 9), (x0 + 90, y0 + 40, 5)]:
        d.ellipse([dx - r, dy - r, dx + r, dy + r], fill=(210, 190, 150))


def scene_football(d, box):
    """Chelsea 3-0: green pitch, goal, ball, scoreboard."""
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(46, 139, 68))
    for i in range(6):
        x = x0 + i * ((x1 - x0) // 6)
        if i % 2 == 0:
            d.rectangle([x, y0, x + (x1 - x0) // 6, y1], fill=(56, 152, 78))
    d.ellipse([x0 + (x1 - x0) // 2 - 22, y0 + (y1 - y0) // 2 - 22,
               x0 + (x1 - x0) // 2 + 22, y0 + (y1 - y0) // 2 + 22], outline=(255, 255, 255), width=2)
    d.line([x0 + (x1 - x0) // 2, y0, x0 + (x1 - x0) // 2, y1], fill=(255, 255, 255), width=2)
    # goal
    d.rectangle([x1 - 52, y0 + 18, x1 - 12, y0 + 44], outline=(255, 255, 255), width=3)
    # ball
    bx, by = x0 + 52, y0 + 52
    d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=(255, 255, 255), outline=(30, 30, 30), width=1)
    d.polygon([(bx - 3, by - 3), (bx + 3, by - 3), (bx, by + 3)], fill=(30, 30, 30))


def scene_f1(d, box):
    """Abu Dhabi F1: dusk track, race car, floodlights, checkered flag."""
    x0, y0, x1, y1 = box
    vgrad(d, box, (90, 60, 120), (240, 170, 110))
    d.ellipse([x1 - 56, y0 + 10, x1 - 26, y0 + 40], fill=(255, 220, 150))
    # floodlight poles
    for fx in (x0 + 20, x0 + 90, x1 - 30):
        d.rectangle([fx, y0 + 12, fx + 3, y0 + 44], fill=(40, 40, 44))
        d.rectangle([fx - 4, y0 + 8, fx + 7, y0 + 14], fill=(255, 240, 180))
    # track
    d.polygon([(x0, y1), (x0, y0 + 58), (x1, y0 + 50), (x1, y1)], fill=(52, 52, 58))
    d.line([x0, y0 + 66, x1, y0 + 60], fill=(255, 255, 255), width=1)
    # race car (red)
    cx, cy = x0 + 58, y0 + 62
    d.polygon([(cx - 26, cy + 8), (cx - 20, cy - 2), (cx + 4, cy - 4), (cx + 26, cy + 2), (cx + 26, cy + 8)], fill=(200, 30, 30))
    d.rectangle([cx - 8, cy - 8, cx + 8, cy - 2], fill=(160, 20, 20))
    d.ellipse([cx - 18, cy + 6, cx - 8, cy + 14], fill=(15, 15, 15))
    d.ellipse([cx + 12, cy + 6, cx + 22, cy + 14], fill=(15, 15, 15))
    # checkered flag
    fx = x1 - 24
    for r in range(3):
        for c in range(3):
            col = (20, 20, 20) if (r + c) % 2 == 0 else (255, 255, 255)
            d.rectangle([fx + c * 6, y0 + 14 + r * 6, fx + c * 6 + 6, y0 + 20 + r * 6], fill=col)


SCENES = {
    "kyiv_night": scene_kyiv, "mine_desert": scene_mine, "courthouse": scene_court,
    "gaza_rain": scene_gaza, "sudan_desert": scene_sudan, "missile_sky": scene_missile,
    "tanker_sea": scene_tanker, "marbles_vote": scene_marbles, "convoy_road": scene_convoy,
    "asteroid_space": scene_asteroid, "bus_road": scene_bus, "football": scene_football,
    "f1_track": scene_f1,
}


# ---------------------------------------------------------------- map
NA = [(-168,66),(-150,70),(-135,69),(-125,71),(-115,73),(-105,73),(-95,80),(-85,79),(-80,73),(-76,62),(-68,58),(-60,55),(-55,52),(-60,47),(-65,44),(-70,42),(-74,39),(-76,35),(-80,32),(-81,26),(-84,30),(-89,29),(-91,19),(-94,17),(-97,16),(-92,14),(-86,12),(-82,9),(-79,9),(-83,8),(-87,13),(-92,15),(-97,16),(-105,20),(-110,23),(-114,28),(-117,32),(-122,36),(-124,42),(-124,48),(-128,52),(-135,58),(-145,60),(-155,58),(-162,55),(-166,60),(-168,66)]
GL = [(-58,64),(-52,60),(-44,60),(-40,64),(-32,68),(-25,70),(-20,74),(-22,76),(-30,80),(-45,80),(-55,76),(-58,70),(-58,64)]
SA = [(-79,9),(-77,4),(-80,-3),(-81,-6),(-78,-10),(-74,-16),(-70,-20),(-70,-25),(-70,-32),(-72,-38),(-73,-45),(-74,-52),(-68,-55),(-66,-50),(-64,-42),(-60,-36),(-56,-33),(-50,-29),(-44,-24),(-38,-17),(-35,-9),(-35,-6),(-38,-4),(-42,-2),(-48,0),(-52,4),(-56,6),(-60,8),(-65,10),(-70,12),(-75,10),(-79,9)]
AF = [(-17,15),(-16,21),(-13,27),(-9,31),(-5,35),(0,36),(10,37),(11,34),(19,32),(25,32),(30,31),(32,31),(34,28),(37,22),(39,18),(42,12),(48,11),(51,11),(51,4),(47,-2),(42,-5),(40,-10),(38,-16),(35,-21),(32,-26),(28,-33),(20,-35),(17,-33),(15,-27),(13,-18),(12,-9),(9,-1),(9,4),(5,5),(-2,5),(-8,5),(-13,8),(-16,12),(-17,15)]
EU = [(-10,36),(-9,38),(-9,43),(-2,44),(-1,46),(-4,48),(-2,49),(1,51),(3,53),(7,54),(8,57),(10,59),(6,60),(5,62),(10,64),(12,66),(16,69),(21,70),(26,71),(30,70),(31,68),(28,66),(25,64),(22,61),(24,59),(28,58),(24,55),(21,54),(19,55),(18,56),(14,55),(12,54),(8,54),(6,53),(3,51),(0,50),(-2,49),(-5,48),(-9,44),(-10,39),(-10,36)]
AS = [(30,70),(40,68),(50,69),(60,69),(68,72),(75,72),(85,74),(95,76),(105,77),(115,76),(125,74),(135,72),(145,72),(155,70),(160,66),(162,60),(158,56),(155,59),(148,59),(142,53),(140,48),(136,44),(132,42),(128,38),(126,36),(122,32),(120,28),(116,24),(112,21),(108,18),(105,12),(103,8),(100,7),(98,10),(96,15),(93,20),(90,22),(87,21),(84,18),(81,14),(78,9),(76,11),(74,16),(72,20),(69,23),(66,25),(62,25),(58,26),(55,26),(52,28),(50,29),(48,30),(46,29),(43,28),(40,27),(38,24),(36,21),(35,18),(38,16),(42,13),(46,12),(50,12),(52,15),(55,17),(58,21),(59,23),(57,26),(55,26),(53,26),(51,28),(49,29),(47,30),(44,30),(41,31),(38,33),(36,36),(33,36),(30,36),(28,38),(26,39),(23,37),(22,37),(20,40),(19,42),(23,40),(26,39),(28,41),(30,45),(28,46),(25,45),(22,44),(20,44),(16,42),(14,44),(10,44),(7,44),(3,43),(0,40),(-2,37),(-6,36),(-9,37),(-9,43),(-5,44),(-2,46),(0,47),(3,49),(6,51),(8,54),(10,57),(12,58),(16,58),(19,55),(21,55),(24,56),(27,59),(30,62),(30,66),(30,70)]
AU = [(113,-22),(114,-30),(115,-33),(118,-35),(124,-33),(129,-32),(132,-32),(135,-35),(138,-35),(140,-38),(145,-38),(150,-37),(153,-32),(153,-27),(150,-23),(146,-19),(142,-15),(142,-11),(137,-12),(135,-12),(132,-11),(130,-13),(126,-14),(122,-17),(118,-20),(113,-22)]
JP = [(130,31),(133,34),(137,35),(140,38),(141,41),(143,43),(140,39),(137,36),(133,33),(130,31)]
NZ = [(167,-45),(170,-42),(174,-39),(176,-38),(173,-41),(169,-45)]


def draw_map(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=MAP_SEA)
    mw, mh = x1 - x0, y1 - y0

    def proj(lon, lat):
        x = x0 + (lon + 170) / 360.0 * mw
        y = y0 + (72 - lat) / 128.0 * mh
        return (x, y)

    for lon in range(-150, 181, 30):
        x = x0 + (lon + 170) / 360.0 * mw
        d.line([x, y0, x, y1], fill=(198, 214, 220), width=1)
    for lat in range(-45, 73, 30):
        y = y0 + (72 - lat) / 128.0 * mh
        d.line([x0, y, x1, y], fill=(198, 214, 220), width=1)
    for poly in (AS, NA, SA, AF, EU, GL, AU, JP, NZ):
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=MAP_LAND, outline=(140, 148, 110))
    # Indonesia dots
    for lon, lat in [(95, 4), (100, -1), (106, -6), (112, -7), (118, -4), (122, -1), (128, -3), (134, -4)]:
        x, y = proj(lon, lat)
        d.ellipse([x - 3, y - 2, x + 3, y + 2], fill=MAP_LAND, outline=(140, 148, 110))
    # pins (nudged apart so the Europe/Middle-East cluster stays readable)
    pts = []
    for lon, lat, n in DATA["pins"]:
        x, y = proj(lon, lat)
        pts.append([x, y, n])
    # simple repulsion: keep every pin >= 18px from the next (deterministic)
    for _ in range(30):
        moved = False
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                dx = pts[j][0] - pts[i][0]
                dy = pts[j][1] - pts[i][1]
                dist = (dx * dx + dy * dy) ** 0.5
                if dist < 18 and dist > 0:
                    push = (18 - dist) / 2
                    ux, uy = dx / dist, dy / dist
                    pts[i][0] -= ux * push
                    pts[i][1] -= uy * push
                    pts[j][0] += ux * push
                    pts[j][1] += uy * push
                    moved = True
        if not moved:
            break
    for x, y, n in pts:
        x = min(max(x, x0 + 9), x1 - 9)
        y = min(max(y, y0 + 9), y1 - 9)
        fill = RED if n in ("1", "2", "3") else NAVY
        num_disc(d, int(x), int(y), n, r=8 if n in ("1", "2", "3") else 6, fill=fill, size=8 if n in ("1", "2", "3") else 7)


# ---------------------------------------------------------------- layout
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 14  # margin
    RX = W - MX

    # ---- masthead ----
    d.rectangle([0, 0, W, 88], fill=NAVY)
    d.rectangle([0, 88, W, 91], fill=GOLD)
    text(d, (MX, 7), "THE WORLD IN ONE DAY  ·  EVERY STORY HAPPENED OR WAS FIRST REPORTED ON SAT 5 DEC 2026  ·  TIMES UTC",
         F_sans_b(10), fill=GOLD_LT)
    text(d, (MX, 24), "Saturday ", F_serif_b(40), fill=(255, 255, 255))
    w1 = d.textlength("Saturday ", font=F_serif_b(40))
    text(d, (MX + w1, 24), "5 December", F_serif_b(40), fill=GOLD_LT)
    w2 = d.textlength("5 December", font=F_serif_b(40))
    text(d, (MX + w1 + w2, 24), " 2026", F_serif_b(40), fill=(255, 255, 255))
    # right box
    bx0, bx1 = 812, RX
    d.rectangle([bx0, 8, bx1, 80], outline=GOLD, width=2)
    text(d, ((bx0 + bx1) / 2, 12), "35 STORIES", F_sans_b(19), fill=GOLD_LT, anchor="ma")
    text(d, ((bx0 + bx1) / 2, 36), "6 CONTINENTS + SPACE", F_sans_b(11), fill=(255, 255, 255), anchor="ma")
    text(d, ((bx0 + bx1) / 2, 54), "ALL DATED 5 DEC", F_sans_b(10), fill=(200, 210, 225), anchor="ma")
    text(d, (MX, 70), DATA["subtitle"], F_sans(12), fill=(215, 222, 232))

    # ---- numbers strip ----
    y0, y1 = 94, 138
    text(d, (MX, y0 - 2), "SATURDAY", F_sans_b(9), fill=GREY)
    text(d, (MX, y0 + 9), "IN NUMBERS", F_sans_b(9), fill=GREY)
    cells_x0 = 96
    cw = (RX - cells_x0) / 6
    num_cols = [RED, NAVY, TEAL, RED, NAVY, TEAL]
    for i, item in enumerate(DATA["numbers"]):
        cx = cells_x0 + i * cw
        if i:
            d.line([cx, y0 + 2, cx, y1 - 2], fill=BORDER, width=1)
        text(d, (cx + 8, y0), item["n"], F_sans_b(24), fill=num_cols[i])
        lines = wrap(d, item["label"], F_sans(9), cw - 16)
        yy = y0 + 25
        for ln in lines[:2]:
            text(d, (cx + 8, yy), ln, F_sans(9), fill=INK)
            yy += 11
    d.line([MX, y1 + 2, RX, y1 + 2], fill=BORDER, width=1)

    # ---- UTC timeline ----
    ty = 160
    text(d, (MX, ty - 4), "THE DAY IN UTC", F_sans_b(10), fill=NAVY)
    tl_x0, tl_x1 = 118, RX
    d.line([tl_x0, ty + 2, tl_x1, ty + 2], fill=NAVY, width=2)
    tl = DATA["timeline"]
    for i, pin in enumerate(tl):
        px = tl_x0 + (i + 0.5) * (tl_x1 - tl_x0) / len(tl)
        d.ellipse([px - 4, ty - 2, px + 4, ty + 6], fill=RED, outline=(255, 255, 255), width=1)
        text(d, (px, ty - 16), pin["t"], F_sans_b(10), fill=RED, anchor="ma")
        lines = wrap(d, pin["label"], F_sans(8), (tl_x1 - tl_x0) / len(tl) - 8)
        yy = ty + 9
        for ln in lines[:2]:
            text(d, (px, yy), ln, F_sans(8), fill=GREY, anchor="ma")
            yy += 9

    # ---- hero (full width) ----
    hy0, hy1 = 192, 372
    d.rectangle([MX, hy0, RX, hy1], fill=CREAM_CARD, outline=BORDER, width=1)
    scene_kyiv(d, (MX + 1, hy0 + 1, RX - 1, hy1 - 1))
    # bottom overlay band
    band_y0 = hy1 - 86
    d.rectangle([MX + 1, band_y0, RX - 1, hy1 - 1], fill=(10, 24, 44))
    d.rectangle([MX + 1, band_y0, RX - 1, band_y0 + 2], fill=GOLD)
    hero = DATA["hero"]
    num_disc(d, MX + 22, band_y0 - 14, hero["num"], r=12, fill=RED, size=12)
    badge_r(d, RX - 10, hy0 + 10, hero["badge"], RED, size=11)
    text(d, (MX + 12, band_y0 + 8), hero["tag"] + "  ·  ", F_sans_b(11), fill=GOLD_LT)
    tw = d.textlength(hero["tag"] + "  ·  ", font=F_sans_b(11))
    text(d, (MX + 12 + tw, band_y0 + 8), hero["headline"], F_serif_b(21), fill=(255, 255, 255))
    text(d, (MX + 12, band_y0 + 36), hero["body"], F_sans(11), fill=(225, 230, 238))
    text(d, (MX + 12, band_y0 + 54), "Why it matters  ", F_serif_i(11), fill=GOLD_LT)
    tw2 = d.textlength("Why it matters  ", font=F_serif_i(11))
    text(d, (MX + 12 + tw2, band_y0 + 54), hero["why"], F_sans(11), fill=(225, 230, 238))
    sw = d.textlength(hero["source"], font=F_sans(10))
    text(d, (RX - 12 - sw, band_y0 + 70), hero["source"], F_sans(10), fill=(180, 190, 205))
    badge(d, RX - 12 - sw - 78, band_y0 + 68, hero["status"], STATUS_BG[hero["status"]], size=9)

    # ---- two leads ----
    ly0, ly1 = 378, 552
    lw = (RX - MX - 8) // 2
    for i, lead in enumerate(DATA["leads"]):
        x0 = MX + i * (lw + 8)
        x1 = x0 + lw
        d.rectangle([x0, ly0, x1, ly1], fill=CREAM_CARD, outline=BORDER, width=1)
        SCENES[{"mine_desert": "mine_desert", "courthouse": "courthouse"}["mine_desert" if i == 0 else "courthouse"]](d, (x0 + 1, ly0 + 1, x1 - 1, ly0 + 80))
        num_disc(d, x0 + 20, ly0 + 20, lead["num"], r=12, fill=RED, size=12)
        bw = badge_r(d, x1 - 10, ly0 + 10, lead["badge"], RED, size=10)
        badge_r(d, x1 - 10 - bw - 6, ly0 + 10, lead["status"], STATUS_BG[lead["status"]], size=9)
        yy = ly0 + 86
        text(d, (x0 + 10, yy), lead["tag"], F_sans_b(10), fill=RED)
        yy += 13
        for ln in wrap(d, lead["headline"], F_serif_b(15), lw - 20)[:2]:
            text(d, (x0 + 10, yy), ln, F_serif_b(15), fill=INK)
            yy += 17
        for ln in wrap(d, lead["body"], F_sans(9), lw - 20)[:2]:
            text(d, (x0 + 10, yy), ln, F_sans(9), fill=(60, 58, 52))
            yy += 11
        why = "Why it matters " + lead["why"]
        wlines = wrap(d, why, F_sans(9), lw - 20)[:1]
        for ln in wlines:
            text(d, (x0 + 10, yy + 1), ln, F_sans(9), fill=GREY)
        # source shares the why line's baseline (right-aligned) — the old
        # bottom line collided with the why line by ~4px (opencode finding)
        sw = d.textlength(lead["source"], font=F_sans(8))
        text(d, (x1 - 10 - sw, yy + 1), lead["source"], F_sans(8), fill=GREY)

    # ---- 10 small cards ----
    cards = DATA["cards"]
    card_w = (RX - MX - 4 * 8) // 5
    for row in range(2):
        cy0 = 558 + row * 158
        cy1 = cy0 + 152
        for col in range(5):
            c = cards[row * 5 + col]
            x0 = MX + col * (card_w + 8)
            x1 = x0 + card_w
            d.rectangle([x0, cy0, x1, cy1], fill=CREAM_CARD, outline=BORDER, width=1)
            SCENES[c["scene"]](d, (x0 + 1, cy0 + 1, x1 - 1, cy0 + 76))
            num_disc(d, x0 + 16, cy0 + 16, c["num"], r=10, fill=NAVY, size=10)
            badge_r(d, x1 - 8, cy0 + 8, c["badge"], RED, size=8)
            yy = cy0 + 81
            text(d, (x0 + 8, yy), c["tag"], F_sans_b(8), fill=RED)
            yy += 11
            for ln in wrap(d, c["headline"], F_serif_b(12), card_w - 16)[:2]:
                text(d, (x0 + 8, yy), ln, F_serif_b(12), fill=INK)
                yy += 14
            for ln in wrap(d, c["body"], F_sans(9), card_w - 16)[:2]:
                text(d, (x0 + 8, yy), ln, F_sans(9), fill=(60, 58, 52))
                yy += 11
            badge_r(d, x1 - 8, cy1 - 14, c["status"], STATUS_BG[c["status"]], size=7)
            text(d, (x0 + 8, cy1 - 13), c["source"], F_sans(8), fill=GREY)

    # ---- map + also on ----
    my0, my1 = 874, 980
    map_x1 = 480
    d.rectangle([MX, my0, map_x1, my1], fill=CREAM_CARD, outline=BORDER, width=1)
    text(d, (MX + 8, my0 + 5), "WHERE IT HAPPENED", F_sans_b(11), fill=RED)
    text(d, (MX + 8, my0 + 18), "pins = story numbers · red = lead", F_sans(9), fill=GREY)
    draw_map(d, (MX + 6, my0 + 30, map_x1 - 6, my1 - 6))
    text(d, (map_x1 - 112, my1 - 13), "10 OFF EARTH · 2016 HO3", F_sans_b(8), fill=NAVY)
    ax0 = map_x1 + 8
    d.rectangle([ax0, my0, RX, my1], fill=NAVY, outline=BORDER, width=1)
    text(d, (ax0 + 10, my0 + 5), "ALSO ON SATURDAY 5 DECEMBER — 22 MORE", F_sans_b(10), fill=GOLD_LT)
    also = DATA["also"]
    col_w = (RX - ax0 - 20) // 2
    for i, (n, place, title, src) in enumerate(also):
        col = i // 11
        r = i % 11
        x = ax0 + 10 + col * col_w
        y = my0 + 18 + r * 8
        f_n = F_sans_b(7)
        f_p = F_sans_b(7)
        f_t = F_sans(7)
        f_s = F_sans(7)
        text(d, (x, y), n, f_n, fill=GOLD_LT)
        text(d, (x + 14, y), place, f_p, fill=(255, 255, 255))
        pw = d.textlength(place, font=f_p)
        sw = d.textlength(src, font=f_s)
        src_x = x + col_w - 8 - sw  # source right-aligned to the column edge
        # truncate the title until it fits before the source, with a gap
        avail = src_x - 4 - (x + 14 + pw)
        t = " " + title
        while d.textlength(t, font=f_t) > avail and len(t) > 4:
            t = t[:-2] + "…"
        text(d, (x + 14 + pw, y), t, f_t, fill=(210, 216, 226))
        text(d, (src_x, y), src, f_s, fill=(150, 160, 175))

    # ---- date check footer ----
    fy0, fy1 = 986, 1008
    d.rectangle([MX, fy0, RX, fy1], fill=(252, 235, 232), outline=RED, width=1)
    label = "DATE CHECK · NOT 5 DEC:  "
    # shrink the font until the whole line fits inside the frame
    for fsize in (9, 8):
        fnt_l = F_sans_b(fsize)
        fnt_t = F_sans(fsize)
        tw = d.textlength(label, font=fnt_l)
        if tw + d.textlength(DATA["datecheck"], font=fnt_t) <= (RX - 12) - (MX + 8):
            break
    text(d, (MX + 8, fy0 + 5), label, fnt_l, fill=RED)
    text(d, (MX + 8 + tw, fy0 + 5), DATA["datecheck"], fnt_t, fill=INK)
    # ---- legend ----
    ly = 1013
    legend = "CONFIRMED 2+ outlets   ·   OFFICIAL gov't / army   ·   REPORTED one outlet   ·   CLAIM unverified"
    text(d, (MX, ly), legend, F_sans_b(8), fill=GREY)
    note = "A record, not a forecast — compiled 6 Dec from 5 Dec reports · Drawings are original, made in code"
    nw = d.textlength(note, font=F_sans(8))
    text(d, (RX - nw, ly), note, F_sans(8), fill=GREY)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "JPEG", quality=90)
    print("saved", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
