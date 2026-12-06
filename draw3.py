#!/usr/bin/env python3
"""Draw the "World in One Day" front page for Saturday 5 December 2026.

Revision build for make.fun contest news-image-20261205. The page copies
the winning format of the current board leaders: a navy masthead, a
numbers strip, a UTC timeline, thirteen numbered illustrated cards, a
pinned world map, a sourced "also on Saturday" list and a date-check
footer that names the stories deliberately left out.

Everything is drawn with Pillow primitives in flat icon style. The page
is rendered at twice size and downscaled for smooth edges. There is no
randomness and no clock anywhere in this file, so two runs produce a
byte-identical entry.png.

    python3 draw3.py            -> writes entry.png next to this file
"""

from __future__ import annotations

import os

from PIL import Image, ImageDraw, ImageFont

S = 2  # supersampling factor; the page is designed at 1024x1024
W = H = 1024

FONT_DIR = "/usr/share/fonts/truetype/liberation"
DEJAVU_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF = os.path.join(DEJAVU_DIR, "DejaVuSerif.ttf")
SERIF_B = os.path.join(DEJAVU_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "LiberationSans-Regular.ttf")
SANS_B = os.path.join(FONT_DIR, "LiberationSans-Bold.ttf")
SANS_I = os.path.join(FONT_DIR, "LiberationSans-Italic.ttf")

_cache: dict = {}


def F(path: str, size: float) -> ImageFont.FreeTypeFont:
    key = (path, size)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(path, int(round(size * S)))
    return _cache[key]


# ---------------------------------------------------------------- palette
NAVY = (13, 38, 66)
NAVY2 = (20, 55, 92)
NAVY3 = (30, 72, 116)
GOLD = (233, 178, 78)
GOLD_D = (196, 138, 44)
CREAM = (247, 243, 233)
PAPER = (255, 253, 247)
INK = (28, 31, 36)
GREY = (96, 102, 110)
FAINT = (196, 188, 168)
RED = (176, 32, 42)
STEEL = (198, 214, 230)

CHIP_COLORS = {
    "CONFIRMED": (21, 122, 54),
    "OFFICIAL": (28, 88, 165),
    "REPORTED": (198, 122, 14),
    "CLAIM": (110, 52, 158),
}


class C:
    """Canvas wrapper: every coordinate is given in 1x page units."""

    def __init__(self, img: Image.Image):
        self.img = img
        self.d = ImageDraw.Draw(img)

    def rect(self, x, y, w, h, fill=None, outline=None, width=1):
        box = [x * S, y * S, (x + w) * S - 1, (y + h) * S - 1]
        self.d.rectangle(box, fill=fill, outline=outline,
                         width=max(1, int(width * S)) if outline else 1)

    def rrect(self, x, y, w, h, r, fill=None, outline=None, width=1):
        box = [x * S, y * S, (x + w) * S - 1, (y + h) * S - 1]
        self.d.rounded_rectangle(box, radius=r * S, fill=fill,
                                 outline=outline,
                                 width=max(1, int(width * S)) if outline else 1)

    def circ(self, cx, cy, r, fill=None, outline=None, width=1):
        box = [(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S]
        self.d.ellipse(box, fill=fill, outline=outline,
                       width=max(1, int(width * S)) if outline else 1)

    def ellipse(self, x, y, w, h, fill=None, outline=None, width=1):
        box = [x * S, y * S, (x + w) * S - 1, (y + h) * S - 1]
        self.d.ellipse(box, fill=fill, outline=outline,
                       width=max(1, int(width * S)) if outline else 1)

    def poly(self, pts, fill=None, outline=None, width=1):
        p = [(x * S, y * S) for x, y in pts]
        self.d.polygon(p, fill=fill, outline=outline)
        if outline and width > 1:
            self.d.line(p + [p[0]], fill=outline, width=int(width * S))

    def line(self, pts, fill, width=1):
        p = [(x * S, y * S) for x, y in pts]
        self.d.line(p, fill=fill, width=max(1, int(width * S)), joint="curve")

    def arc(self, x, y, w, h, a0, a1, fill, width=1):
        box = [x * S, y * S, (x + w) * S - 1, (y + h) * S - 1]
        self.d.arc(box, a0, a1, fill=fill, width=max(1, int(width * S)))

    def txt(self, x, y, s, font, fill, anchor="la"):
        self.d.text((x * S, y * S), s, font=font, fill=fill, anchor=anchor)

    def tw(self, s, font) -> float:
        return self.d.textlength(s, font=font) / S

    def tracked(self, x, y, s, font, fill, track=1.6, anchor="la"):
        """Draw text with extra letter spacing; returns the end x."""
        widths = [self.tw(ch, font) for ch in s]
        total = sum(widths) + track * max(0, len(s) - 1)
        if anchor == "ra":
            x = x - total
        elif anchor == "ma":
            x = x - total / 2
        cx = x
        for ch, wch in zip(s, widths):
            self.d.text((cx * S, y * S), ch, font=font, fill=fill, anchor="la")
            cx += wch + track
        return cx - track


def wrap(c: C, text: str, font, maxw: float) -> list:
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        trial = wd if not cur else cur + " " + wd
        if c.tw(trial, font) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def chip(c: C, right_x, y, label):
    f = F(SANS_B, 8.5)
    w = c.tw(label, f) + 11
    col = CHIP_COLORS[label]
    c.rrect(right_x - w, y, w, 14.5, 3, fill=col)
    c.txt(right_x - w / 2, y + 2.6, label, f, (255, 255, 255), anchor="ma")
    return w


# ---------------------------------------------------------------- masthead
def masthead(c: C):
    c.rect(0, 0, W, 110, fill=NAVY)
    c.rect(0, 106, W, 4, fill=GOLD)
    f_small = F(SANS_B, 12.5)
    c.tracked(12, 9, "THE WORLD IN ONE DAY", f_small, GOLD, track=2.2)
    f_note = F(SANS, 9.5)
    note = "EVERY STORY HAPPENED OR WAS FIRST REPORTED ON SAT 5 DEC 2026"
    c.tracked(820, 10, note, f_note, STEEL, track=0.6, anchor="ra")
    # the date, in three colours
    f_date = F(SERIF_B, 49)
    x = 12
    for word, col in (("Saturday ", (255, 255, 255)),
                      ("5 December", GOLD),
                      (" 2026", (255, 255, 255))):
        c.txt(x, 27, word, f_date, col)
        x += c.tw(word, f_date)
    # badge
    bx, by, bw, bh = 838, 14, 176, 82
    c.rrect(bx, by, bw, bh, 5, outline=GOLD, width=1.6)
    c.txt(bx + bw / 2, by + 3, "30", F(SERIF_B, 33), GOLD, anchor="ma")
    c.tracked(bx + bw / 2, by + 47, "STORIES · 6 CONTINENTS",
              F(SANS_B, 10), (255, 255, 255), track=0.4, anchor="ma")
    c.tracked(bx + bw / 2, by + 63, "ALL FROM 5 DEC 2026",
              F(SANS_B, 10), GOLD, track=0.4, anchor="ma")
    # strap line of the four lead headlines
    strap = ("Russian strikes kill 12 in Ukraine · Reko Diq siege ends, "
             "8 hostages dead · Fort Hood gunman executed · Gambia votes")
    c.txt(12, 88, strap, F(SANS, 13), STEEL)


NUMBERS = [
    ("12", "killed in Russian strikes on Ukraine"),
    ("8", "hostages dead at Reko Diq mine siege"),
    ("1961", "last US military execution before Hasan"),
    ("5", "tankers Iran says exploded in the Gulf"),
    ("123", "Russian drones launched overnight"),
    ("7", "candidates on The Gambia's ballot"),
]


def numbers_strip(c: C):
    y = 110
    c.rect(0, y, W, 48, fill=PAPER)
    c.rect(0, y + 47, W, 1, fill=FAINT)
    c.txt(12, y + 8, "SATURDAY IN", F(SANS_B, 12), RED)
    c.txt(12, y + 24, "NUMBERS", F(SANS_B, 12), RED)
    f_num = F(SERIF_B, 25)
    f_lab = F(SANS, 9.5)
    cell_w = (W - 118 - 10) / 6
    for i, (num, label) in enumerate(NUMBERS):
        x = 118 + i * cell_w
        if i:
            c.line([(x - 7, y + 8), (x - 7, y + 40)], FAINT, 1)
        c.txt(x, y + 9, num, f_num, NAVY)
        nx = x + c.tw(num, f_num) + 6
        lines = wrap(c, label, f_lab, 118 + (i + 1) * cell_w - nx - 4)
        for j, ln in enumerate(lines[:3]):
            c.txt(nx, y + 8 + j * 11.5, ln, f_lab, INK)


TIMELINE = [
    ("00:29", "Saudis say Houthi missile downed", 0.020),
    ("08:00", "Gambia polls open", 0.333),
    ("12:30", "Chelsea v Liverpool", 0.521),
    ("14:00", "Hadjar on pole", 0.583),
    ("17:00", "Gambia polls close", 0.708),
    ("19:17", "Hasan executed", 0.803),
]


def timeline(c: C):
    y = 158
    c.rect(0, y, W, 56, fill=CREAM)
    c.rect(0, y + 55, W, 1, fill=FAINT)
    c.txt(12, y + 15, "THE DAY", F(SANS_B, 12), NAVY)
    c.txt(12, y + 31, "IN UTC", F(SANS_B, 12), NAVY)
    x0, x1 = 156, 1006
    mid = y + 28
    c.line([(x0, mid), (x1, mid)], (170, 160, 138), 1.6)
    f_time = F(SANS_B, 10.5)
    f_cap = F(SANS, 9.5)
    above_end = x0  # right edge of the previous above-line label
    for i, (tm, cap, frac) in enumerate(TIMELINE):
        x = x0 + frac * (x1 - x0)
        c.circ(x, mid, 4.2, fill=GOLD, outline=NAVY, width=1.2)
        if i % 2 == 0:
            # one line above the rule: bold time + caption, clear of the dot,
            # clamped so neighbouring above-labels never collide
            w_lab = c.tw(tm, f_time) + 6 + c.tw(cap, f_cap)
            lx = min(max(x - w_lab / 2, above_end + 6), x1 - w_lab)
            lx = max(lx, x0)
            c.line([(x, mid - 5), (x, mid - 12)], (170, 160, 138), 1.1)
            c.txt(lx, mid - 23, tm, f_time, NAVY)
            c.txt(lx + c.tw(tm, f_time) + 6, mid - 22.4, cap, f_cap, GREY)
            above_end = lx + w_lab
        else:
            # time, then caption, both fully inside the band
            c.line([(x, mid + 5), (x, mid + 7)], (170, 160, 138), 1.1)
            c.txt(x, mid + 6, tm, f_time, NAVY, anchor="ma")
            c.txt(x, mid + 18, cap, f_cap, GREY, anchor="ma")


# ---------------------------------------------------------------- scenes
def scene_canvas(w, h, bg):
    img = Image.new("RGB", (int(w * S), int(h * S)), bg)
    return img, C(img)


def sc_ukraine(w, h):
    img, c = scene_canvas(w, h, (15, 24, 52))
    # moon (kept clear of the kicker tag)
    c.circ(w - 98, 13, 6.5, fill=(238, 232, 200))
    # distant blocks, with varied lit windows
    for bx, bw, bh in ((6, 34, 34), (46, 26, 44), (78, 38, 28), (150, 30, 40),
                       (188, 40, 30)):
        c.rect(bx, h - bh, bw, bh, fill=(9, 13, 28))
        for r in range(3):
            for col in range(3):
                if (r * 3 + col + bx) % 3 != 0:
                    c.rect(bx + 5 + col * 9, h - bh + 6 + r * 10, 4, 5,
                           fill=(240, 196, 92))
                elif (r + col) % 2 == 0:
                    c.rect(bx + 5 + col * 9, h - bh + 6 + r * 10, 4, 5,
                           fill=(52, 62, 84))
    # smoke plumes drifting up behind the skyline
    for sx, sy, ss in ((58, 26, 1.0), (196, 20, 0.8)):
        for i in range(4):
            c.ellipse(sx + i * 7 * ss - 8 * ss, sy - i * 8 * ss,
                      17 * ss, 10 * ss, fill=(104, 108, 122))
            c.ellipse(sx + i * 7 * ss - 5 * ss, sy - i * 8 * ss - 2 * ss,
                      11 * ss, 7 * ss, fill=(140, 144, 156))
    # explosion glow behind the pylon
    c.ellipse(96, 6, 66, 40, fill=(120, 52, 26))
    c.ellipse(108, 12, 42, 26, fill=(214, 110, 40))
    c.ellipse(118, 17, 22, 15, fill=(246, 178, 80))
    # power pylon
    px = 128
    dark = (6, 9, 20)
    c.line([(px - 15, h), (px, 14), (px + 15, h)], dark, 2.6)
    c.line([(px - 10, h - 22), (px + 10, h - 22)], dark, 1.6)
    c.line([(px - 7, h - 40), (px + 7, h - 40)], dark, 1.6)
    c.line([(px - 22, 24), (px + 22, 24)], dark, 2)
    c.line([(px - 17, 33), (px + 17, 33)], dark, 1.6)
    c.line([(px - 15, h), (px + 7, h - 40)], dark, 1)
    c.line([(px + 15, h), (px - 7, h - 40)], dark, 1)
    # drones
    for dx, dy in ((36, 14), (66, 24)):
        c.line([(dx - 7, dy), (dx + 7, dy)], (200, 60, 50), 2)
        c.line([(dx, dy - 4), (dx, dy + 4)], (200, 60, 50), 2)
        c.circ(dx, dy, 2.2, fill=(255, 120, 90))
    c.rect(0, h - 4, w, 4, fill=(5, 7, 15))
    return img


def sc_reko(w, h):
    img, c = scene_canvas(w, h, (243, 216, 158))
    c.circ(w - 128, 13, 8.5, fill=(246, 190, 80))
    c.rect(0, h - 16, w, 16, fill=(206, 164, 104))
    c.line([(0, h - 16), (w, h - 16)], (170, 128, 74), 1.4)
    # headframe
    cx, top, base = w / 2 - 20, 8, h - 14
    dark = (74, 52, 34)
    c.line([(cx - 26, base), (cx, top), (cx + 26, base)], dark, 3)
    c.line([(cx - 17, base - (base - top) * 0.38),
            (cx + 17, base - (base - top) * 0.38)], dark, 2)
    c.line([(cx - 10, base - (base - top) * 0.68),
            (cx + 10, base - (base - top) * 0.68)], dark, 2)
    c.line([(cx - 26, base), (cx + 10, base - (base - top) * 0.68)], dark, 1.2)
    c.line([(cx + 26, base), (cx - 10, base - (base - top) * 0.68)], dark, 1.2)
    c.circ(cx, top + 5, 5.5, outline=dark, width=2.2)
    c.line([(cx, top + 10), (cx, base - 16)], dark, 1.4)
    c.rect(cx - 6, base - 16, 12, 9, fill=(120, 84, 50))
    # camp buildings, with lit windows and doors
    for bx, bw, bh in ((14, 34, 13), (w - 58, 40, 15), (w - 96, 26, 10)):
        c.rect(bx, base - bh + 2, bw, bh, fill=(148, 108, 66))
        c.rect(bx - 2, base - bh, bw + 4, 4, fill=(110, 78, 44))
        for wi in range(int(bw // 11)):
            c.rect(bx + 4 + wi * 11, base - bh + 6, 5, 5,
                   fill=(246, 214, 130))
        c.rect(bx + bw - 9, base - 6, 5, 8, fill=(96, 68, 40))
    # spoil heap
    c.poly([(cx + 44, base + 2), (cx + 66, base - 14), (cx + 90, base + 2)],
           fill=(186, 142, 88))
    # haul track curving away from the shaft, and a fence line in front
    c.line([(cx + 8, base + 1), (cx + 52, base + 3), (cx + 104, base + 2)],
           (176, 134, 82), 1.6)
    c.line([(cx + 8, base + 4), (cx + 52, base + 6), (cx + 104, base + 5)],
           (176, 134, 82), 1.2)
    fence = (96, 70, 44)
    for fx in range(4, int(w) - 2, 15):
        c.line([(fx, h - 9), (fx, h - 2)], fence, 1.3)
    c.line([(2, h - 7.6), (w - 2, h - 7.6)], fence, 0.8)
    c.line([(2, h - 4.6), (w - 2, h - 4.6)], fence, 0.8)
    return img


def sc_gaza(w, h):
    img, c = scene_canvas(w, h, (116, 130, 144))
    # rain
    for i in range(26):
        rx = (i * 37) % int(w)
        ry = (i * 23) % int(h - 30)
        c.line([(rx, ry), (rx - 3, ry + 7)], (196, 210, 220), 1)

    def tent(x, y, tw, th, col, edge):
        # A-frame tent: sloped sides, a dark door triangle, a ridge pole
        # poking out at the apex and guy-lines running to ground pegs —
        # the details that make it read as a tent, not a mountain.
        apex = (x + tw / 2, y - th)
        c.poly([(x, y), apex, (x + tw, y)], fill=col, outline=edge, width=1)
        # guy-lines from the apex to pegs beyond each eave
        c.line([(apex[0], apex[1] + 1), (x - 5, y)], edge, 0.8)
        c.line([(apex[0], apex[1] + 1), (x + tw + 5, y)], edge, 0.8)
        c.line([(x - 6.4, y - 1.4), (x - 3.6, y + 1.4)], edge, 1.1)
        c.line([(x + tw + 3.6, y - 1.4), (x + tw + 6.4, y + 1.4)], edge, 1.1)
        # ridge pole tip + door
        c.line([(apex[0], apex[1] - 2.6), (apex[0], apex[1] + 1.6)], edge, 1.3)
        c.poly([(apex[0] - tw * 0.13, y), (apex[0], y - th * 0.52),
                (apex[0] + tw * 0.13, y)], fill=(44, 52, 62))
        c.line([(apex[0], y - th * 0.52), (apex[0], y)], (30, 36, 44), 0.8)

    base = h - 14
    # back row, smaller and dimmer
    for i, x in enumerate(range(22, int(w) - 34, 42)):
        tent(x, base - 12, 27, 14,
             (196, 204, 210) if i % 2 else (150, 168, 188), (96, 108, 122))
    # front row
    for i, x in enumerate(range(2, int(w) - 44, 46)):
        tent(x, base, 40, 22,
             (232, 233, 228) if i % 2 else (172, 190, 206), (70, 82, 96))
    # flood water lapping at the tent bases, with reflections
    c.rect(0, h - 13, w, 13, fill=(74, 108, 138))
    for i, x in enumerate(range(2, int(w) - 44, 46)):
        cx = x + 20
        c.line([(cx - 7, h - 8.6), (cx + 7, h - 8.6)], (168, 196, 214), 1.1)
        c.line([(cx - 4, h - 4.6), (cx + 4, h - 4.6)], (150, 180, 200), 1)
    for i in range(7):
        x = 8 + i * (w - 20) / 6
        c.line([(x, h - 6.6), (x + 13, h - 6.6)], (140, 172, 194), 0.9)
    return img


def sc_forthood(w, h):
    img, c = scene_canvas(w, h, (196, 219, 238))
    # flag pole and flag
    px = 16
    c.line([(px, 4), (px, h - 4)], (90, 90, 96), 2.4)
    fw, fh = 62, 36
    fx, fy = px + 2, 6
    stripe = fh / 7
    for i in range(7):
        col = (178, 34, 52) if i % 2 == 0 else (246, 246, 244)
        c.rect(fx, fy + i * stripe, fw, stripe + 0.6, fill=col)
    c.rect(fx, fy, fw * 0.44, stripe * 4, fill=(38, 54, 120))
    for r in range(3):
        for col_i in range(4):
            c.circ(fx + 4.5 + col_i * 6.4, fy + 4 + r * 6.4, 1.1,
                   fill=(255, 255, 255))
    c.line([(fx, fy), (fx + fw, fy)], (120, 120, 126), 0.8)
    # two crossed rifles (silhouettes)
    dark = (30, 30, 34)
    cx, cy = w - 62, h / 2 + 4
    for ang in (-1, 1):
        dx = ang * 26
        c.line([(cx - dx, cy + 20), (cx + dx, cy - 20)], dark, 3.4)
        c.line([(cx + dx, cy - 20), (cx + dx * 1.22, cy - 24)], dark, 2)
        c.poly([(cx - dx, cy + 20), (cx - dx + ang * 4, cy + 12),
                (cx - dx + ang * 9, cy + 18), (cx - dx + ang * 5, cy + 23)],
               fill=dark)
    c.rect(0, h - 5, w, 5, fill=(104, 128, 96))
    return img


def sc_gambia(w, h):
    img, c = scene_canvas(w, h, (240, 234, 210))
    # ballot box
    bx, by, bw, bh = w / 2 - 30, h - 34, 60, 30
    c.rect(bx, by, bw, bh, fill=(52, 110, 66))
    c.rect(bx - 3, by - 5, bw + 6, 8, fill=(38, 84, 50))
    c.rect(w / 2 - 13, by - 4, 26, 3, fill=(16, 30, 20))
    c.txt(w / 2, by + 9, "VOTE", F(SANS_B, 9), (255, 255, 255), anchor="ma")
    # marbles: falling + a counted row
    cols = [(196, 40, 44), (44, 92, 178), (240, 190, 40), (240, 240, 240),
            (120, 60, 150)]
    for i, col in enumerate(cols):
        c.circ(w / 2 - 22 + i * 11, 10 + (i % 2) * 6, 4.6, fill=col,
               outline=(90, 84, 70), width=0.8)
    for i, col in enumerate(cols + cols[:2]):
        c.circ(w / 2 - 33 + i * 11, h - 44, 4.2, fill=col,
               outline=(90, 84, 70), width=0.8)
    # drum at the side
    c.ellipse(w - 52, h - 30, 38, 12, fill=(150, 96, 54))
    c.rect(w - 52, h - 36, 38, 8, fill=(170, 112, 64))
    return img


def sc_houthi(w, h):
    img, c = scene_canvas(w, h, (246, 198, 148))
    import math
    # coastline: a sandy landmass filling the left, its shore curving
    # down to the sea at bottom-right
    coast = [(0, 0), (w * 0.46, 0), (w * 0.44, 10), (w * 0.40, 20),
             (w * 0.36, 30), (w * 0.33, h - 18), (w * 0.30, h - 10),
             (0, h - 10)]
    c.poly(coast, fill=(228, 186, 128))
    c.line(coast[2:], (178, 138, 84), 1.4)
    # sea
    c.rect(0, h - 16, w, 16, fill=(38, 84, 124))
    c.poly([(w * 0.30, h - 10), (w * 0.33, h - 18), (w, h - 18), (w, h - 10)],
           fill=(38, 84, 124))
    for i in range(6):
        x = w * 0.36 + i * (w * 0.6) / 5
        c.line([(x, h - 7), (x + 12, h - 7)], (120, 168, 198), 1.1)
    # port on the coast shelf: quay, warehouses, two cranes, a berthed ship
    dark = (70, 54, 48)
    gy = h - 18
    c.rect(2, gy - 3, w * 0.31, 4, fill=dark)
    c.rect(6, gy - 10, 20, 7, fill=(150, 104, 70))
    c.rect(30, gy - 8, 14, 5, fill=(164, 116, 78))
    for gx in (8, w * 0.31 - 16):
        c.line([(gx, gy - 3), (gx, 12)], dark, 2.4)
        c.line([(gx, 12), (gx + 15, 12)], dark, 2.4)
        c.line([(gx + 15, 12), (gx + 15, 18)], dark, 1.2)
    c.poly([(w * 0.335, gy + 1), (w * 0.44, gy + 1), (w * 0.425, gy + 6),
            (w * 0.345, gy + 6)], fill=(40, 44, 52))
    c.rect(w * 0.36, gy - 4, 12, 5, fill=(196, 200, 204))
    # missile arc: a dotted smoke trail climbing from the coast,
    # over the sea, to the intercept burst
    x0, y0 = w * 0.335, gy - 2
    bx, by = w * 0.55, 27
    for i in range(9):
        t = i / 8
        ax = x0 + (bx - x0) * t
        ay = y0 + (by - y0) * t - math.sin(t * math.pi) * 13
        c.circ(ax, ay, 2.9 - i * 0.22, fill=(216, 210, 202))
    mx, my = bx - 7, by + 5
    c.line([(mx - 7, my + 7), (mx + 5, my - 5)], (240, 240, 238), 3.2)
    c.poly([(mx + 5, my - 5), (mx + 11, my - 6), (mx + 6, my)],
           fill=(200, 60, 40))
    # intercept burst, kept clear of the kicker tag at top-right
    for a in range(0, 360, 45):
        x2 = bx + 8.5 * math.cos(math.radians(a))
        y2 = by + 8.5 * math.sin(math.radians(a))
        c.line([(bx, by), (x2, y2)], (232, 140, 30), 1.8)
    c.circ(bx, by, 3.2, fill=(250, 200, 80))
    return img


def sc_iran(w, h):
    img, c = scene_canvas(w, h, (198, 216, 226))
    c.rect(0, h - 18, w, 18, fill=(34, 82, 122))
    for i in range(6):
        x = 8 + i * (w - 18) / 5
        c.line([(x, h - 9), (x + 13, h - 9)], (118, 166, 196), 1.1)
    # tanker
    gy = h - 20
    hull = (26, 28, 34)
    c.poly([(14, gy - 12), (w - 30, gy - 12), (w - 44, gy), (26, gy)],
           fill=hull)
    c.rect(14, gy - 15, w - 44, 3.4, fill=(168, 44, 40))
    c.rect(30, gy - 24, 44, 9, fill=(226, 226, 222))
    c.rect(w - 78, gy - 30, 16, 18, fill=(236, 236, 232))
    c.rect(w - 74, gy - 34, 8, 5, fill=(90, 90, 94))
    for i in range(4):
        c.circ(88 + i * 22, gy - 17, 2.4, fill=(120, 124, 128))
    # smoke and flame amidships (kept clear of the kicker tag)
    c.ellipse(86, 3, 46, 15, fill=(128, 130, 134))
    c.ellipse(95, 7, 28, 11, fill=(158, 158, 160))
    c.poly([(100, gy - 26), (106, gy - 36), (112, gy - 26)], fill=(232, 120, 36))
    c.poly([(103, gy - 26), (106, gy - 31), (109, gy - 26)], fill=(248, 186, 70))
    return img


SCENES = {
    1: sc_ukraine, 2: sc_reko, 3: sc_gaza, 4: sc_forthood,
    5: sc_gambia, 6: sc_houthi, 7: sc_iran,
}


def sc_doha(w, h):
    img, c = scene_canvas(w, h, (16, 44, 66))
    # stage screen
    c.rect(w / 2 - 52, 6, 104, 26, fill=(214, 228, 238))
    c.txt(w / 2, 12, "DOHA FORUM", F(SANS_B, 9), NAVY, anchor="ma")
    c.txt(w / 2, 22, "GLOBAL TRUST", F(SANS, 6.5), NAVY3, anchor="ma")
    # podium figures
    for fx in (w / 2 - 26, w / 2, w / 2 + 26):
        c.circ(fx, 40, 3.4, fill=(240, 220, 180))
        c.rect(fx - 4, 43, 8, 7, fill=(210, 200, 180))
    # audience rows
    for r in range(2):
        for i in range(11):
            x = 12 + i * (w - 24) / 10 + (r % 2) * 5
            y = h - 16 + r * 8
            c.circ(x, y, 3, fill=(120, 150, 178))
            c.arc(x - 4, y + 1, 8, 7, 180, 360, (120, 150, 178), 1.6)
    return img


def sc_machado(w, h):
    img, c = scene_canvas(w, h, (206, 224, 234))
    c.rect(0, h - 14, w, 14, fill=(120, 124, 130))
    c.line([(0, h - 14), (w, h - 14)], (240, 240, 240), 1)
    # car
    cx, cy = w / 2 - 34, h - 34
    body = (24, 52, 96)
    c.rrect(cx, cy, 74, 15, 5, fill=body)
    c.poly([(cx + 12, cy), (cx + 22, cy - 10), (cx + 50, cy - 10),
            (cx + 60, cy)], fill=body)
    c.rect(cx + 24, cy - 8.4, 10, 7, fill=(168, 204, 228))
    c.rect(cx + 37, cy - 8.4, 10, 7, fill=(168, 204, 228))
    c.circ(cx + 15, cy + 15, 6.4, fill=(20, 20, 24))
    c.circ(cx + 15, cy + 15, 2.8, fill=(150, 154, 160))
    c.circ(cx + 58, cy + 15, 6.4, fill=(20, 20, 24))
    c.circ(cx + 58, cy + 15, 2.8, fill=(150, 154, 160))
    # motion lines
    for i, yy in enumerate((cy + 1, cy + 7, cy + 12)):
        c.line([(cx - 26 + i * 4, yy), (cx - 8, yy)], (140, 160, 180), 1.6)
    # stones on arcs
    import math
    for (sx, sy) in ((w - 42, 8), (w - 24, 16), (w - 58, 18)):
        c.poly([(sx, sy), (sx + 5, sy + 2), (sx + 4, sy + 6), (sx - 1, sy + 4)],
               fill=(110, 104, 96))
        for t in (0.35, 0.6, 0.85):
            ax = sx + (cx + 60 - sx) * t
            ay = sy + (cy - sy) * t - math.sin(t * 3.14) * 8
            c.circ(ax, ay, 0.9, fill=(150, 160, 170))
    return img


def sc_greek(w, h):
    img, c = scene_canvas(w, h, (210, 224, 236))
    # parliament-style building, with a window grid on its wall
    bx, bw = 12, 92
    by = h - 26
    c.poly([(bx, by - 26), (bx + bw / 2, by - 38), (bx + bw, by - 26)],
           fill=(240, 238, 230))
    c.rect(bx, by - 26, bw, 4, fill=(226, 222, 210))
    c.rect(bx + 3, by - 22, bw - 6, 18, fill=(232, 228, 214))
    for r in range(2):
        for col_i in range(4):
            wx = bx + 15.5 + col_i * 17
            wy = by - 20 + r * 9
            c.rect(wx, wy, 8, 6, fill=(176, 198, 216),
                   outline=(198, 192, 172), width=0.7)
    for i in range(5):
        x = bx + 8 + i * 17
        c.rect(x, by - 22, 6, 18, fill=(244, 242, 234))
    c.rect(bx, by - 4, bw, 4, fill=(226, 222, 210))
    c.rect(0, h - 6, w, 6, fill=(150, 160, 140))
    # monitor in front, showing a service chart that falls off a cliff
    mx, my, mw, mh = w - 74, 12, 62, 40
    c.rect(mx, my, mw, mh, fill=(18, 22, 30))
    ax0, ay0, ax1, ay1 = mx + 7, my + 6, mx + mw - 6, my + mh - 7
    c.line([(ax0, ay0), (ax0, ay1), (ax1, ay1)], (110, 120, 132), 0.9)
    chart = [(ax0 + 2, ay1 - 8), (ax0 + 11, ay1 - 12), (ax0 + 19, ay1 - 10),
             (ax0 + 27, ay1 - 16), (ax0 + 34, ay1 - 14)]
    c.line(chart, (64, 200, 120), 1.8)
    drop = [chart[-1], (ax0 + 40, ay1 - 4), (ax0 + 46, ay1 - 2)]
    c.line(drop, (224, 60, 60), 1.8)
    for px, py in chart[::2] + [drop[-1]]:
        c.circ(px, py, 1.5, fill=(240, 240, 240))
    # two glitch-sliced rows left at the top of the screen
    for i, col in enumerate(((240, 200, 80), (90, 160, 230))):
        yy = my + 2.6 + i * 3.4
        c.rect(mx + 5 + (i * 3), yy, 16 - i * 4, 1.8, fill=col)
    c.line([(w - 43, my + mh), (w - 43, my + mh + 5)], (60, 60, 66), 2.4)
    c.line([(w - 56, my + mh + 5), (w - 30, my + mh + 5)], (60, 60, 66), 2.4)
    # warning triangle
    tx, ty = mx - 16, my + 2
    c.poly([(tx + 8, ty), (tx + 16, ty + 14), (tx, ty + 14)], fill=(246, 190, 60),
           outline=(120, 90, 20), width=1)
    c.txt(tx + 8, ty + 3.4, "!", F(SANS_B, 10), (90, 66, 10), anchor="ma")
    return img


def sc_chelsea(w, h):
    img, c = scene_canvas(w, h, (44, 138, 62))
    for i in range(6):
        if i % 2:
            c.rect(i * w / 6, 0, w / 6 + 1, h, fill=(52, 150, 70))
    c.rect(5, 5, w - 10, h - 10, outline=(255, 255, 255), width=1.4)
    c.line([(w / 2, 5), (w / 2, h - 5)], (255, 255, 255), 1.4)
    c.circ(w / 2, h / 2, 11, outline=(255, 255, 255), width=1.4)
    # ball
    c.circ(30, h - 20, 6.4, fill=(250, 250, 250))
    c.circ(30, h - 20, 2, fill=(30, 30, 30))
    c.circ(26.4, h - 23.4, 1.3, fill=(30, 30, 30))
    c.circ(33.6, h - 16.8, 1.3, fill=(30, 30, 30))
    # goal net at the right edge (the score lives in the kicker tag only)
    gx, gy, gw, gh = w - 32, h / 2 - 13, 26, 27
    c.rect(gx, gy, gw, gh, outline=(255, 255, 255), width=1.6)
    for i in range(1, 4):
        c.line([(gx + i * gw / 4, gy), (gx + i * gw / 4, gy + gh)],
               (215, 232, 215), 0.7)
    for i in range(1, 3):
        c.line([(gx, gy + i * gh / 3), (gx + gw, gy + i * gh / 3)],
               (215, 232, 215), 0.7)
    return img


def sc_f1(w, h):
    img, c = scene_canvas(w, h, (198, 220, 236))
    # track + kerb
    c.rect(0, h - 15, w, 15, fill=(96, 98, 104))
    for i in range(8):
        c.rect(i * w / 8, h - 15, w / 16, 4,
               fill=(214, 48, 48) if i % 2 == 0 else (244, 244, 244))
    c.line([(0, h - 11), (w, h - 11)], (230, 230, 230), 0.8)
    # grandstand hints
    for i in range(5):
        c.rect(8 + i * 22, 8, 16, 8, fill=(170, 188, 204))
    # F1 car (side view)
    y = h - 24
    red = (206, 32, 44)
    dark = (22, 22, 26)
    c.poly([(18, y), (30, y - 7), (58, y - 8), (86, y - 6), (112, y),
            (112, y + 4), (18, y + 4)], fill=red)          # body
    c.rect(8, y - 4, 16, 4, fill=dark)                      # front wing
    c.rect(104, y - 13, 6, 10, fill=dark)                   # rear wing post
    c.rect(98, y - 15, 20, 4, fill=dark)                    # rear wing
    c.arc(52, y - 13, 26, 12, 180, 360, dark, 2.6)          # halo/airbox
    c.rect(60, y - 12, 10, 5, fill=dark)
    c.circ(30, y + 5, 7.4, fill=dark)
    c.circ(30, y + 5, 3, fill=(120, 124, 130))
    c.circ(98, y + 5, 7.4, fill=dark)
    c.circ(98, y + 5, 3, fill=(120, 124, 130))
    return img


def sc_sydney(w, h):
    img, c = scene_canvas(w, h, (250, 196, 110))
    import math
    # sun with rays
    sx, sy, sr = 40, 30, 17
    for a in range(0, 360, 30):
        x1 = sx + (sr + 3) * math.cos(math.radians(a))
        y1 = sy + (sr + 3) * math.sin(math.radians(a))
        x2 = sx + (sr + 10) * math.cos(math.radians(a))
        y2 = sy + (sr + 10) * math.sin(math.radians(a))
        c.line([(x1, y1), (x2, y2)], (238, 140, 40), 2.4)
    c.circ(sx, sy, sr, fill=(250, 176, 52))
    c.circ(sx, sy, sr - 5, fill=(252, 196, 84))
    # heat shimmer lines
    for i, x in enumerate((86, 104, 122)):
        pts = [(x + 3 * math.sin((yy / 9) + i), yy) for yy in range(10, 44, 4)]
        c.line(pts, (240, 150, 60), 1.6)
    # thermometer, right edge; the 40°C label sits clear of it
    tx = w - 30
    c.rrect(tx, 6, 12, 38, 6, fill=(252, 250, 244), outline=(150, 90, 40),
            width=1.2)
    c.rrect(tx + 2.2, 12, 7.6, 32, 4, fill=(216, 44, 36))
    c.circ(tx + 6, 50, 8, fill=(216, 44, 36))
    c.circ(tx + 6, 50, 4.6, fill=(232, 84, 66))
    for i in range(4):
        yy = 11 + i * 9
        c.line([(tx - 6, yy), (tx - 1, yy)], (150, 90, 40), 1.2)
    c.txt(tx - 10, h - 24, "40°C", F(SERIF_B, 17), (150, 52, 20), anchor="ra")
    # dry ground + scrub
    c.rect(0, h - 8, w, 8, fill=(196, 130, 62))
    for gx in (14, 66, 150):
        c.line([(gx, h - 8), (gx - 3, h - 15)], (120, 96, 40), 1.4)
        c.line([(gx, h - 8), (gx + 3, h - 16)], (120, 96, 40), 1.4)
    return img


SCENES.update({
    8: sc_doha, 9: sc_machado, 10: sc_greek, 11: sc_chelsea,
    12: sc_f1, 13: sc_sydney,
})

# ---------------------------------------------------------------- card data
# (num, kicker, kicker colour, region, headline, summary, why, source, chip)
CARDS = [
    (1, "12 KILLED", (176, 32, 42), "UKRAINE · WAR",
     "Russian strikes kill at least 12; power cut all day",
     "123 drones and 25 cruise missiles overnight; deaths in Kyiv and at "
     "Kaniv, where a dam is hit.",
     "Grid strikes leave millions facing winter blackouts.",
     "5 Dec · Reuters · Al Jazeera", "CONFIRMED"),
    (2, "8 HOSTAGES DEAD", (140, 22, 30), "PAKISTAN · SECURITY",
     "Reko Diq mine siege ends: 8 hostages dead",
     "Troops end Baloch militants' raid on the Barrick-run gold-copper "
     "camp; 7 gunmen killed.",
     "One of the world's largest untapped copper-gold deposits.",
     "5 Dec · AP · BBC", "CONFIRMED"),
    (3, "12 CAMPS FLOODED", (52, 84, 120), "GAZA · HUMANITARIAN",
     "Winter storms flood Gaza tent camps",
     "Rain swamps 12 displacement camps; 1.4 million still in tents. "
     "WHO warns of meningitis.",
     "Disease threatens camps holding 1.4 million people.",
     "5 Dec · WHO · AP", "REPORTED"),
    (4, "1ST SINCE 1961", NAVY, "UNITED STATES · JUSTICE",
     "Fort Hood gunman executed by firing squad",
     "Nidal Hasan killed 13 at the Texas base in 2009; first US military "
     "execution since 1961.",
     None, "5 Dec · AP · BBC", "CONFIRMED"),
    (5, "MARBLE VOTE", (30, 110, 60), "THE GAMBIA · ELECTION",
     "Gambia votes as Barrow seeks third term",
     "Marbles in drums; 7 candidates incl. UDP's Darboe. Results due Sunday.",
     None, "5 Dec · IEC · AP", "CONFIRMED"),
    (6, "INTERCEPTED", (14, 116, 124), "SAUDI ARABIA · YEMEN",
     "Saudis say Houthi missile downed over Riyadh",
     "Saudi-led coalition says it downed a ballistic missile and a drone.",
     None, "5 Dec · Reuters · Al Jazeera", "REPORTED"),
    (7, "IRAN CLAIM", (110, 52, 158), "IRAN · GULF",
     "IRGC says 5 tankers exploded in the Gulf",
     "Navy claims blasts hit ships in illicit fuel transfers; no "
     "independent confirmation.",
     None, "5 Dec · IRGC · AP", "CLAIM"),
    (8, "24TH FORUM", NAVY, "QATAR · DIPLOMACY",
     "Doha Forum opens with UN's Guterres",
     "Two-day forum on 'global trust' draws leaders and World Bank "
     "chief Ajay Banga.",
     None, "5 Dec · QNA · Doha Forum", "OFFICIAL"),
    (9, "LEADER UNHURT", (178, 92, 20), "VENEZUELA · POLITICS",
     "Stones thrown at Machado's convoy",
     "Opposition leader unhurt on her way to a rally in Guanare.",
     None, "5 Dec · Reuters · AFP", "CONFIRMED"),
    (10, "PORTAL DOWN", (60, 60, 66), "GREECE · CYBER",
     "Cyber-attack takes Greek tax portal offline",
     "Government tax website down for about three hours on Saturday.",
     None, "5 Dec · BBC", "REPORTED"),
    (11, "CHE 3–0 LIV", (20, 70, 160), "ENGLAND · FOOTBALL",
     "Chelsea beat 10-man Liverpool 3–0",
     "Premier League rout at Stamford Bridge after a red card.",
     None, "5 Dec · Sky · Guardian", "CONFIRMED"),
    (12, "MAIDEN POLE", (176, 32, 42), "UAE · FORMULA 1",
     "Hadjar takes first F1 pole in Abu Dhabi",
     "Red Bull's Isack Hadjar beats Antonelli and Russell for "
     "Sunday's finale.",
     None, "5 Dec · F1 · Reuters", "CONFIRMED"),
    (13, "NEAR 40°C", (216, 110, 20), "AUSTRALIA · WEATHER",
     "Fire bans as Sydney nears 40°C",
     "Hot north-westerlies bring extreme fire danger to NSW.",
     None, "5 Dec · BoM · NSW RFS", "OFFICIAL"),
]


def draw_card(c: C, card, x, y, w, h, scene_h, big):
    (num, kicker, kcol, region, headline, summary, why, source, chipname) = card
    c.rect(x, y, w, h, fill=PAPER, outline=FAINT, width=1)
    scene = SCENES[num](w, scene_h)
    c.img.paste(scene, (int(x * S), int(y * S)))
    # number badge + kicker tag on the scene
    c.circ(x + 13, y + 13, 10.5, fill=NAVY, outline=(255, 255, 255), width=1.4)
    c.txt(x + 13, y + 13 - (5.6 if num < 10 else 5.2),
          str(num), F(SANS_B, 11 if num < 10 else 10), (255, 255, 255),
          anchor="ma")
    f_kick = F(SANS_B, 9)
    kw = c.tw(kicker, f_kick) + 10
    c.rrect(x + w - kw - 5, y + 5, kw, 15, 2.5, fill=kcol)
    c.txt(x + w - kw / 2 - 5, y + 7.6, kicker, f_kick, (255, 255, 255),
          anchor="ma")
    # body
    bx = x + 8
    bw = w - 16
    by = y + scene_h + 6
    c.tracked(bx, by, region, F(SANS_B, 11 if big else 9.5), RED, track=0.5)
    by += 15 if big else 13
    f_head = F(SERIF_B, 18.5 if big else 13.2)
    lh_head = 21.5 if big else 15.4
    for ln in wrap(c, headline, f_head, bw)[:3]:
        c.txt(bx, by, ln, f_head, INK)
        by += lh_head
    by += 2
    f_sum = F(SANS, 12.6 if big else 10.8)
    lh_sum = 14.8 if big else 12.4
    for ln in wrap(c, summary, f_sum, bw)[:4]:
        c.txt(bx, by, ln, f_sum, (52, 56, 62))
        by += lh_sum
    if why:
        by += 3
        c.tracked(bx, by, "WHY IT MATTERS", F(SANS_B, 8.5), NAVY, track=0.8)
        by += 11.5
        for ln in wrap(c, why, F(SANS_I, 11.5), bw)[:2]:
            c.txt(bx, by, ln, F(SANS_I, 11.5), (52, 56, 62))
            by += 13.5
    # source + chip pinned to the bottom
    sy = y + h - 19
    c.line([(bx, sy - 4), (x + w - 8, sy - 4)], (228, 222, 206), 0.8)
    c.txt(bx, sy, source, F(SANS, 9.8 if big else 9), GREY)
    chip(c, x + w - 8, sy - 1.5, chipname)


# ---------------------------------------------------------------- world map
LAND = (233, 221, 182)
LAND_LINE = (178, 158, 108)
SEA = (172, 201, 220)

# Continents as simplified (lon, lat) coastline polygons — recognisable
# silhouettes, projected with fx = (lon+180)/360, fy = (75-lat)/138.
CONTINENTS = [
    # North America (with Hudson Bay notch, Florida and Yucatan bumps)
    [(-168, 66), (-155, 71), (-140, 70), (-128, 70), (-115, 72),
     (-100, 78), (-90, 78), (-84, 76), (-84, 71), (-90, 68), (-95, 64),
     (-97, 60), (-90, 62), (-84, 60), (-80, 58), (-76, 55), (-70, 51),
     (-65, 46), (-68, 44), (-71, 41), (-74, 39), (-76, 36), (-79, 33),
     (-81, 30), (-80, 26), (-82, 24), (-85, 28), (-89, 29), (-94, 29),
     (-97, 27), (-97, 23), (-95, 19), (-92, 15), (-95, 16), (-99, 18),
     (-104, 22), (-108, 23), (-112, 28), (-115, 31), (-119, 34),
     (-123, 38), (-124, 45), (-126, 49), (-132, 54), (-140, 59),
     (-152, 59), (-162, 60)],
    # Central America isthmus
    [(-92, 15), (-88, 14), (-84, 12), (-80, 10), (-77, 8), (-78, 7),
     (-82, 9), (-86, 11), (-90, 13), (-94, 14)],
    # South America
    [(-77, 8), (-75, 11), (-70, 12), (-64, 11), (-59, 9), (-54, 6),
     (-51, 4), (-50, 1), (-44, -2), (-38, -5), (-35, -8), (-37, -12),
     (-39, -15), (-40, -21), (-46, -24), (-50, -29), (-53, -33),
     (-57, -36), (-62, -39), (-63, -42), (-65, -46), (-67, -50),
     (-68, -53), (-70, -54), (-72, -52), (-73, -47), (-73, -40),
     (-72, -33), (-71, -27), (-70, -20), (-73, -16), (-76, -14),
     (-79, -8), (-81, -5), (-80, -1), (-78, 2), (-77, 5)],
    # Europe (Scandinavia traced up the Norwegian coast)
    [(-9, 37), (-9, 43), (-2, 44), (-1, 47), (-5, 48), (-1, 50),
     (2, 51), (5, 53), (8, 55), (8, 57), (5, 58), (6, 60), (10, 59),
     (12, 61), (15, 64), (19, 65), (23, 66), (28, 68), (34, 70),
     (43, 68), (47, 65), (41, 62), (34, 60), (30, 59), (26, 59),
     (23, 57), (21, 55), (19, 54), (15, 54), (12, 52), (14, 50),
     (16, 47), (20, 46), (24, 46), (28, 44), (27, 42), (24, 41),
     (23, 39), (22, 37), (20, 39), (19, 41), (16, 42), (14, 44),
     (11, 44), (8, 44), (5, 43), (3, 42), (0, 39), (-2, 37)],
    # Britain
    [(-5, 50), (-3, 52), (-4, 54), (-6, 56), (-5, 58), (-3, 58),
     (-1, 56), (-1, 53), (-2, 51), (-4, 50)],
    # Italy
    [(8, 44), (10, 44), (12, 42), (14, 41), (16, 40), (18, 40),
     (17, 38), (16, 37), (15, 39), (13, 40), (11, 42), (9, 44)],
    # Africa (with the Horn)
    [(-6, 35), (0, 36), (6, 37), (10, 37), (11, 34), (19, 32),
     (27, 31), (32, 30), (34, 28), (36, 25), (38, 22), (40, 19),
     (42, 16), (43, 13), (47, 11), (51, 11), (48, 9), (46, 4),
     (42, -1), (40, -7), (39, -13), (40, -19), (38, -24), (36, -27),
     (34, -29), (31, -30), (27, -33), (20, -35), (18, -34), (16, -29),
     (14, -23), (13, -16), (12, -11), (13, -6), (10, -1), (9, 3),
     (5, 4), (0, 6), (-6, 5), (-10, 7), (-13, 8), (-16, 12),
     (-17, 15), (-16, 20), (-15, 25), (-13, 29), (-10, 31)],
    # Madagascar
    [(44, -16), (47, -14), (50, -17), (49, -21), (46, -25), (44, -22),
     (43, -18)],
    # Asia (Arabia, the Indian triangle and the SE-Asian peninsula traced)
    [(30, 36), (36, 36), (40, 37), (44, 38), (48, 39), (50, 42),
     (48, 45), (46, 48), (43, 50), (40, 52), (38, 54), (39, 57),
     (42, 59), (47, 61), (55, 63), (65, 65), (75, 66), (85, 66),
     (95, 66), (105, 66), (115, 66), (125, 67), (135, 66), (145, 66),
     (155, 65), (165, 65), (175, 66), (179, 65), (179, 62), (172, 61),
     (165, 60), (160, 57), (157, 52), (156, 50), (152, 46), (148, 43),
     (144, 41), (141, 39), (140, 36), (137, 35), (133, 34), (129, 33),
     (126, 34), (123, 31), (121, 29), (119, 26), (115, 23), (110, 21),
     (107, 19), (106, 15), (104, 9), (102, 8), (100, 10), (98, 14),
     (96, 16), (93, 16), (91, 22), (89, 22), (87, 21), (85, 19),
     (82, 16), (80, 14), (78, 9), (76, 11), (74, 15), (72, 19),
     (69, 22), (66, 25), (62, 25), (58, 26), (59, 23), (58, 20),
     (55, 17), (52, 15), (48, 14), (45, 12), (43, 13), (42, 16),
     (40, 20), (38, 23), (36, 27), (34, 29), (35, 31), (36, 34)],
    # Australia (with Cape York)
    [(114, -22), (113, -26), (114, -31), (115, -34), (118, -35),
     (123, -34), (129, -32), (132, -32), (134, -33), (136, -35),
     (138, -36), (139, -37), (141, -38), (145, -38), (147, -38),
     (149, -37), (150, -36), (153, -31), (153, -26), (151, -24),
     (149, -20), (146, -19), (144, -16), (142, -11), (141, -13),
     (141, -16), (140, -18), (138, -17), (136, -15), (135, -12),
     (133, -11), (130, -12), (127, -13), (124, -16), (121, -19),
     (117, -20)],
]

PINS = {  # num: (lon, lat) of the story's true location
    1: (31.5, 50.4),    # Kyiv, Ukraine
    2: (62.5, 29.0),    # Reko Diq, Pakistan
    3: (34.3, 31.4),    # Gaza
    4: (-97.8, 31.1),   # Fort Hood, Texas
    5: (-16.5, 13.4),   # The Gambia
    6: (46.7, 24.6),    # Riyadh, Saudi Arabia
    7: (56.5, 26.5),    # Strait of Hormuz / the Gulf
    8: (51.5, 25.3),    # Doha, Qatar
    9: (-69.7, 9.0),    # Guanare, Venezuela
    10: (23.7, 38.0),   # Athens, Greece
    11: (-0.2, 51.5),   # London, England
    12: (54.4, 24.4),   # Abu Dhabi, UAE
    13: (151.2, -33.9),  # Sydney, Australia
}

# Badge offsets (page px) for pins whose true spots cluster — the badge
# sits at the end of a short leader line from a dot on the true location.
PIN_OFFSETS = {
    2: (13, -12), 3: (-19, 14), 6: (-6, -16), 7: (19, 6),
    8: (-15, 13), 10: (-17, 5), 12: (7, 15),
}


def _ll(lon, lat):
    return (lon + 180) / 360, (75 - lat) / 138


def world_map(c: C, x, y, w, h):
    c.rect(x, y, w, h, fill=PAPER, outline=FAINT, width=1)
    c.tracked(x + 9, y + 5, "WHERE IT HAPPENED — PINS 1–13 · 6 CONTINENTS",
              F(SANS_B, 10.5), NAVY, track=0.5)
    mx, my, mw, mh = x + 7, y + 22, w - 14, h - 29
    c.rect(mx, my, mw, mh, fill=SEA)
    for poly in CONTINENTS:
        pts = []
        for lon, lat in poly:
            fx, fy = _ll(lon, lat)
            pts.append((mx + fx * mw, my + fy * mh))
        c.poly(pts, fill=LAND, outline=LAND_LINE, width=0.8)
    # Japan + Indonesia + New Zealand specks
    for lon, lat, ew, eh in ((139, 37.5, 4.6, 9.5), (105, -1, 7, 3.2),
                             (112, -2, 7.5, 3.2), (119, -2, 7, 3.2),
                             (126, -1, 6.5, 3.2), (172, -42, 3.4, 6)):
        fx, fy = _ll(lon, lat)
        c.ellipse(mx + fx * mw - ew / 2, my + fy * mh - eh / 2, ew, eh,
                  fill=LAND, outline=LAND_LINE, width=0.6)
    f_pin = F(SANS_B, 8)
    # leader dots + lines first, so badges sit on top
    spots = {}
    for num in range(1, 14):
        lon, lat = PINS[num]
        fx, fy = _ll(lon, lat)
        px, py = mx + fx * mw, my + fy * mh
        ox, oy = PIN_OFFSETS.get(num, (0, 0))
        spots[num] = (px + ox, py + oy)
        if ox or oy:
            c.line([(px, py), (px + ox, py + oy)], NAVY, 0.9)
            c.circ(px, py, 2.3, fill=GOLD, outline=NAVY, width=0.8)
    for num in range(1, 14):
        px, py = spots[num]
        c.circ(px, py, 7.2, fill=NAVY, outline=GOLD, width=1.2)
        c.txt(px, py - 4.4, str(num), f_pin, (255, 255, 255), anchor="ma")


# ---------------------------------------------------------------- also list
ALSO = [
    (14, "UKRAINE", "Kaniv dam damaged", "Reuters"),
    (15, "UKRAINE", "Zaporizhzhia plant on diesel", "IAEA"),
    (16, "MIGRANTS", "Boat capsizes off Mauritania", "AFP"),
    (17, "US · NBA", "NBA Cup quarter-finals played", "NBA"),
    (18, "US", "Mangione asks 25-year maximum", "BBC"),
    (19, "US", "Marilyn Barrett dies at 48", "LA Times"),
    (20, "ITALY", "Pro-Palestine march in Rome", "Al Jazeera"),
    (21, "SERBIA", "Students: halt arms to Israel", "AJ"),
    (22, "BRAZIL", "Court may cut Bolsonaro term", "AJ"),
    (23, "GAZA", "Rain floods Deir al-Balah camps", "AP"),
    (24, "UK", "MI6: 600,000+ Russians killed", "BBC"),
    (25, "LEBANON", "Qassem's indefinite campaign", "BBC"),
    (26, "ISRAEL", "Eisenkot's 6 Dec deadline", "Haaretz"),
    (27, "IRAN", "Araghchi urges negotiated deal", "Doha"),
    (28, "CHESS", "Sindarov–Gukesh match goes on", "FIDE"),
    (29, "MARKETS", "Bitcoin falls to $42,000", "CoinDesk"),
    (30, "CHINA", "Tianwen-2 samples an asteroid", "CNSA"),
]


def also_panel(c: C, x, y, w, h):
    c.rect(x, y, w, h, fill=NAVY)
    c.tracked(x + 10, y + 6, "ALSO ON SATURDAY 5 DECEMBER — 17 MORE",
              F(SANS_B, 11.5), GOLD, track=0.6)
    c.txt(x + w - 10, y + 6, "ALL DATED 5 DEC", F(SANS_B, 9.5), STEEL,
          anchor="ra")
    f_num = F(SANS_B, 9.8)
    f_reg = F(SANS_B, 9.8)
    f_txt = F(SANS, 9.8)
    f_src = F(SANS, 8.4)
    col_w = (w - 22) / 2
    for idx, (num, region, text, src) in enumerate(ALSO):
        col = 0 if idx < 9 else 1
        row = idx if idx < 9 else idx - 9
        ix = x + 9 + col * (col_w + 4)
        iy = y + 25 + row * 12.3
        c.txt(ix, iy, str(num), f_num, GOLD)
        rx = ix + 16
        c.txt(rx, iy, region, f_reg, (255, 255, 255))
        tx = rx + c.tw(region, f_reg) + 5
        avail = ix + col_w - tx - c.tw(src, f_src) - 8
        shown = text
        while shown and c.tw(shown, f_txt) > avail:
            shown = shown[:-2].rstrip() if len(shown) > 4 else shown[:-1]
            if shown and not shown.endswith("…"):
                shown += "…"
        c.txt(tx, iy, shown, f_txt, (226, 232, 240))
        c.txt(ix + col_w, iy + 1.2, src, f_src, (168, 186, 206), anchor="ra")


# ---------------------------------------------------------------- footer
def footer(c: C):
    y = 976
    c.rect(0, y, W, 48, fill=NAVY)
    c.rect(0, y, W, 3, fill=GOLD)
    f_b = F(SANS_B, 10.5)
    f_n = F(SANS, 10.5)
    head = "DATE CHECK — LEFT OUT, NOT 5 DEC:  "
    c.txt(12, y + 9, head, f_b, GOLD)
    rest = ("US F-16 down over Hormuz (4 Dec) · Fujian tunnel truck fire "
            "(4 Dec) · Sarov nuclear-site blast (4 Dec) · Havana leaflet "
            "plane (4 Dec)")
    c.txt(12 + c.tw(head, f_b), y + 9, rest, f_n, (240, 242, 246))
    # status legend
    lx = 12
    ly = y + 29
    for label, expl in (("CONFIRMED", "2+ outlets"), ("OFFICIAL", "gov/agency"),
                        ("REPORTED", "single source"), ("CLAIM", "unverified")):
        c.rrect(lx, ly, 9, 9, 2, fill=CHIP_COLORS[label])
        c.txt(lx + 12.5, ly - 0.6, label, F(SANS_B, 9.5), (255, 255, 255))
        lx += 12.5 + c.tw(label, F(SANS_B, 9.5)) + 4
        c.txt(lx, ly - 0.6, expl, F(SANS, 9.5), STEEL)
        lx += c.tw(expl, F(SANS, 9.5)) + 16
    c.txt(W - 12, ly - 0.6, "A record, not a forecast · Compiled 6 Dec 2026",
          F(SANS, 9.5), STEEL, anchor="ra")


# ---------------------------------------------------------------- build
def build() -> Image.Image:
    img = Image.new("RGB", (W * S, H * S), CREAM)
    c = C(img)
    masthead(c)
    numbers_strip(c)
    timeline(c)
    row_a_y, row_a_h = 214, 234
    for i in range(3):
        draw_card(c, CARDS[i], 10 + i * 338, row_a_y, 328, row_a_h, 90, True)
    row_b_y = row_a_y + row_a_h + 6
    for i in range(5):
        draw_card(c, CARDS[3 + i], 10 + i * 202, row_b_y, 194, 186, 58, False)
    row_c_y = row_b_y + 186 + 6
    for i in range(5):
        draw_card(c, CARDS[8 + i], 10 + i * 202, row_c_y, 194, 186, 58, False)
    bot_y = row_c_y + 186 + 6
    world_map(c, 10, bot_y, 496, 976 - bot_y - 6)
    also_panel(c, 514, bot_y, 500, 976 - bot_y - 6)
    footer(c)
    return img.resize((W, H), Image.LANCZOS)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "entry.png")
    img = build()
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    if size > 1_048_576:  # flat art palettises cleanly; keeps the gate happy
        img.convert("RGB").quantize(colors=256, method=Image.MEDIANCUT,
                                    dither=Image.Dither.NONE).save(
                                        out, optimize=True)
        size = os.path.getsize(out)
    print(f"wrote {out}: {size} bytes, {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()

