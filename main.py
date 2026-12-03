#!/usr/bin/env python3
"""THE THURSDAY GLOBE -- one-page newspaper summing up Thursday 3 Dec 2026.

Draws a 1024x1024 PNG with a hand-written 5x7 bitmap font and a hand-written
PNG encoder. Python 3.13 standard library only, no network, deterministic:
two runs write byte-identical files.
"""
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 232)
INK = (26, 26, 26)
RED = (163, 22, 33)
BLUE = (31, 78, 121)
GREY = (120, 116, 104)
GOLD = (176, 141, 42)
GREEN = (46, 110, 63)
SKY = (126, 178, 209)

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 characters; '#' is ink, '.' is empty.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", ".#.#."],
    "X": ["#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".....", ".##..", ".#..."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    ";": [".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    '"': [".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "/": ["....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."],
    "%": ["#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "=": [".....", ".....", "#####", ".....", "#####", ".....", "....."],
    "*": [".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."],
    "#": [".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."],
    "@": [".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "<": ["...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."],
    ">": [".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."],
    "_": [".....", ".....", ".....", ".....", ".....", ".....", "#####"],
}


def clean_text(s):
    """Uppercase and map anything outside the font to a safe character."""
    out = []
    for ch in s.upper():
        if ch in FONT:
            out.append(ch)
        elif ch in ("\u2019", "\u2018"):
            out.append("'")
        elif ch in ("\u2013", "\u2014"):
            out.append("-")
        elif ch == "\u00bd":
            out.append("1/2")
        else:
            out.append(" ")
    return "".join(out)


def text_width(s, scale):
    s = clean_text(s)
    if not s:
        return 0
    return len(s) * 6 * scale - scale


def wrap_text(s, scale, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w pixels."""
    s = clean_text(s)
    words = s.split(" ")
    lines = []
    cur = ""
    for w in words:
        trial = w if not cur else cur + " " + w
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    # Split any over-long single word character by character.
    fixed = []
    for ln in lines:
        while text_width(ln, scale) > max_w and len(ln) > 1:
            cut = max_w // (6 * scale)
            fixed.append(ln[:cut])
            ln = ln[cut:]
        fixed.append(ln)
    return fixed


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self):
        self.px = bytearray(PAPER * W * H)

    def set(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, length, c, thick=1):
        self.rect(x, y, length, thick, c)

    def vline(self, x, y, length, c, thick=1):
        self.rect(x, y, thick, length, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, c)
                else:
                    if r * r - 2 * r <= d <= r * r:
                        self.set(xx, yy, c)

    def triangle(self, x0, y0, x1, y1, x2, y2, c):
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        if ay == cy:
            return
        for y in range(ay, cy + 1):
            t1 = (y - ay) / (cy - ay) if cy != ay else 0
            xa = ax + (cx - ax) * t1
            if y < by:
                t2 = (y - ay) / (by - ay) if by != ay else 0
                xb = ax + (bx - ax) * t2
            else:
                t2 = (y - by) / (cy - by) if cy != by else 0
                xb = bx + (cx - bx) * t2
            lo, hi = sorted([int(round(xa)), int(round(xb))])
            for x in range(lo, hi + 1):
                self.set(x, y, c)

    def text(self, x, y, s, scale, c):
        s = clean_text(s)
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "#":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_center(self, y, s, scale, c):
        w = text_width(s, scale)
        self.text((W - w) // 2, y, s, scale, c)

    def para(self, x, y, s, scale, c, max_w, max_lines=None, step=None):
        """Draw wrapped text; returns the y just below the last line."""
        if step is None:
            step = 8 * scale
        lines = wrap_text(s, scale, max_w)
        if max_lines is not None:
            lines = lines[:max_lines]
        for i, ln in enumerate(lines):
            self.text(x, y + i * step, ln, scale, c)
        return y + len(lines) * step


# ---------------------------------------------------------------- pictograms
def draw_boat(cv, x, y, w, h):
    """Pirogue on waves under a sun."""
    cv.circle(x + w - 40, y + 26, 18, GOLD)
    # sail
    cv.triangle(x + 130, y + 30, x + 130, y + 120, x + 205, y + 120, INK)
    cv.triangle(x + 138, y + 45, x + 138, y + 120, x + 80, y + 120, RED)
    # mast
    cv.vline(x + 133, y + 28, 96, INK, 3)
    # hull
    cv.triangle(x + 30, y + 122, x + 250, y + 122, x + 225, y + 152, INK)
    cv.triangle(x + 55, y + 122, x + 225, y + 122, x + 205, y + 152, BLUE)
    # people
    for px in (95, 130, 165, 200):
        cv.circle(px, y + 112, 6, PAPER)
        cv.circle(px, y + 112, 6, INK, fill=False)
    # waves
    for wy, off in ((y + 168, 0), (y + 184, 30), (y + 200, 10)):
        for wx in range(x + off, x + w - 20, 44):
            cv.line(wx, wy, wx + 12, wy - 6, BLUE)
            cv.line(wx + 12, wy - 6, wx + 24, wy, BLUE)
    cv.text(x + 8, y + h - 16, "OFF MAURITANIA", 1, GREY)


def draw_embassy(cv, x, y, w, h):
    """Government building with a starburst above it."""
    cx = x + w // 2
    for sx, sy, ex, ey in ((-22, -10, -38, -22), (-8, -14, -11, -30),
                           (5, -14, 10, -30), (20, -10, 36, -22),
                           (0, -15, 0, -32), (-24, 2, -42, 6),
                           (24, 2, 42, 6)):
        cv.line(cx + sx, y + 34 + sy, cx + ex, y + 34 + ey, RED)
    cv.circle(cx, y + 34, 4, RED)
    cv.rect(x + 14, y + 36, w - 28, 3, INK)
    cv.triangle(x + 14, y + 36, x + w - 14, y + 36, cx, y + 20, INK)
    for col in range(4):
        cv.vline(x + 22 + col * 18, y + 39, 14, INK, 3)
    cv.rect(x + 10, y + 53, w - 20, 4, INK)
    cv.rect(x + 6, y + 57, w - 12, 3, INK)


def draw_capitol(cv, x, y, w, h):
    """Capitol dome on columns."""
    cx = x + w // 2
    cv.circle(cx, y + 24, 14, INK)
    cv.rect(cx - 14, y + 24, 28, 6, PAPER)
    cv.rect(cx - 2, y + 6, 4, 6, INK)
    cv.rect(x + 12, y + 30, w - 24, 3, INK)
    for col in range(4):
        cv.vline(x + 20 + col * 18, y + 33, 16, INK, 3)
    cv.rect(x + 10, y + 49, w - 20, 4, INK)
    cv.rect(x + 6, y + 53, w - 12, 3, INK)


def draw_budget(cv, x, y, w, h):
    """A dollar coin with a star."""
    cx = x + w // 2
    cy = y + 32
    cv.circle(cx, cy, 22, GOLD)
    cv.circle(cx, cy, 22, INK, fill=False)
    cv.text(cx - 10, cy - 12, "$", 3, INK)
    cv.circle(x + 14, y + 10, 3, RED)
    cv.circle(x + w - 14, y + 12, 3, RED)


def draw_houses(cv, x, y, w, h):
    """Two houses, one crossed out."""
    for hx in (x + 8, x + 52):
        cv.rect(hx, y + 28, 34, 28, INK)
        cv.triangle(hx - 3, y + 28, hx + 37, y + 28, hx + 17, y + 12, RED)
        cv.rect(hx + 13, y + 40, 8, 16, PAPER)
    cv.line(x + 52, y + 10, x + 92, y + 58, RED)
    cv.line(x + 92, y + 10, x + 52, y + 58, RED)


def draw_train(cv, x, y, w, h):
    """Locomotive and cars on rails."""
    cv.rect(x + 8, y + 16, 30, 22, RED)
    cv.rect(x + 42, y + 20, 24, 18, INK)
    cv.rect(x + 70, y + 20, 24, 18, BLUE)
    cv.rect(x + 12, y + 21, 8, 7, PAPER)
    cv.rect(x + 48, y + 24, 6, 5, PAPER)
    cv.rect(x + 76, y + 24, 6, 5, PAPER)
    for wx in (18, 34, 54, 66, 82, 92):
        cv.circle(x + wx, y + 44, 4, INK)
    cv.hline(x + 4, y + 50, w - 8, INK, 2)
    cv.hline(x + 4, y + 56, w - 8, INK, 2)


def draw_chess(cv, x, y, w, h):
    """A small board with a king on it."""
    bx, by = x + 6, y + 8
    cell = 10
    for r in range(4):
        for cidx in range(4):
            if (r + cidx) % 2 == 0:
                cv.rect(bx + cidx * cell, by + r * cell, cell, cell, INK)
            else:
                cv.rect(bx + cidx * cell, by + r * cell, cell, cell, PAPER)
    # outline
    cv.hline(bx, by, 40, INK, 1)
    cv.hline(bx, by + 40, 40, INK, 1)
    cv.vline(bx, by, 40, INK, 1)
    cv.vline(bx + 40, by, 40, INK, 1)
    # king piece standing on the board's right side
    kx = x + 62
    cv.circle(kx, y + 22, 9, GOLD)
    cv.circle(kx, y + 22, 9, INK, fill=False)
    cv.line(kx - 4, y + 18, kx + 4, y + 18, INK)
    cv.line(kx, y + 14, kx, y + 22, INK)
    cv.rect(kx - 8, y + 32, 16, 14, GOLD)


def draw_chip(cv, x, y, w, h):
    """An AI chip."""
    cx = x + w // 2
    cv.rect(cx - 20, y + 12, 40, 40, INK)
    cv.rect(cx - 13, y + 19, 26, 26, PAPER)
    cv.text(cx - 12, y + 24, "AI", 2, INK)
    for i in range(4):
        px = cx - 15 + i * 10
        cv.vline(px, y + 5, 7, INK, 2)
        cv.vline(px, y + 52, 7, INK, 2)
        py = y + 18 + i * 10
        cv.hline(cx - 27, py, 7, INK, 2)
        cv.hline(cx + 20, py, 7, INK, 2)


def draw_rocket(cv, x, y, w, h):
    """A rocket lifting off past stars, with a sprout below."""
    cx = x + 34
    cv.circle(x + 78, y + 10, 2, GOLD)
    cv.circle(x + 88, y + 22, 2, GOLD)
    cv.circle(x + 70, y + 30, 2, GOLD)
    cv.triangle(cx - 9, y + 12, cx + 9, y + 12, cx, y + 2, RED)
    cv.rect(cx - 9, y + 12, 18, 26, INK)
    cv.triangle(cx - 9, y + 26, cx - 18, y + 40, cx - 9, y + 38, RED)
    cv.triangle(cx + 9, y + 26, cx + 18, y + 40, cx + 9, y + 38, RED)
    cv.triangle(cx - 5, y + 38, cx + 5, y + 38, cx, y + 54, GOLD)
    cv.circle(cx, y + 22, 4, PAPER)
    # sprout
    sx = x + 76
    cv.vline(sx, y + 46, 12, GREEN, 2)
    cv.line(sx, y + 46, sx - 8, y + 40, GREEN)
    cv.line(sx, y + 46, sx + 8, y + 40, GREEN)


# ---------------------------------------------------------------- stories
LEAD = {
    "kicker": "LEAD STORY - WEST AFRICA",
    "headline": "100+ FEARED DEAD AS SPAIN-BOUND BOAT RUNS OUT OF FOOD AND WATER",
    "deck": ("A pirogue from Bargny, Senegal, reaches Mauritania with 176 aboard "
             "after food and water run out six days into the voyage. The IOM says "
             "more than 100 are feared dead; a local official puts the missing at "
             "224, a figure not yet confirmed. Senegal's police ask TikTok to "
             "remove videos promoting the crossing."),
}

STORIES_LEFT = [
    {
        "kicker": "UKRAINE - KYIV",
        "headline": "EMBASSY HIT AS 24 DIE ACROSS UKRAINE",
        "deck": ("Russian strikes kill 24 and injure 90+. A drone hits the "
                 "German embassy."),
        "pic": draw_embassy,
    },
    {
        "kicker": "USA - CONGRESS",
        "headline": "EPSTEIN FILES BILL GOES TO TRUMP",
        "deck": ("Senate passes the files bill unanimously. A judge approves "
                 "a $35m payout."),
        "pic": draw_capitol,
    },
    {
        "kicker": "USA - DEFENCE",
        "headline": "TRUMP SEEKS $1.5 TRILLION FOR DEFENCE",
        "deck": ("Trump urges Congress to pass the 2027 budget, saying it "
                 "'cannot be cut'."),
        "pic": draw_budget,
    },
    {
        "kicker": "WEST BANK",
        "headline": "ISRAEL RAZES SIX SETTLER OUTPOSTS",
        "deck": ("Israel demolishes six settler outposts in the West Bank, a "
                 "rare enforcement move."),
        "pic": draw_houses,
    },
]

STORIES_RIGHT = [
    {
        "kicker": "CHINA - NORTH KOREA",
        "headline": "KIM GETS RED-CARPET WELCOME IN CHINA",
        "deck": ("Xi gives Kim a 21-gun salute in Beijing, his first state "
                 "visit in 40 years."),
        "pic": draw_train,
    },
    {
        "kicker": "CHESS - GENEVA",
        "headline": "SINDAROV STILL LEADS GUKESH 4.5-2.5",
        "deck": ("Game 7 ends in a 48-move draw; Sindarov survives with "
                 "seconds to spare."),
        "pic": draw_chess,
    },
    {
        "kicker": "TECH - WASHINGTON",
        "headline": "NVIDIA CHIEF FACES CONGRESS ON AI CHIPS",
        "deck": ("Huang is quizzed on AI chips reaching China. Germany plans "
                 "a $7bn space package."),
        "pic": draw_chip,
    },
    {
        "kicker": "SPACE",
        "headline": "NASA GROWS FRUIT IN A ROOM LIKE THE ISS",
        "deck": ("Strawberries grow in a chamber copying the ISS. SpaceX "
                 "targets a 15th flight."),
        "pic": draw_rocket,
    },
]

IN_BRIEF = [
    "SOUTH AFRICA: 122 bodies are found in Cape Town as police investigate a funeral-home fraud case.",
    "3 DECEMBER IS THE INTERNATIONAL DAY OF PERSONS WITH DISABILITIES.",
    "BRITAIN: PARLIAMENT BANS SMART GLASSES. CULTURE: SPOTIFY WRAPPED IS OUT. MOTORS: FORD RECALLS 700,000+ CARS.",
]


# ---------------------------------------------------------------- layout
def draw_story(cv, x, y, w, story):
    cv.text(x, y, story["kicker"], 2, RED)
    pic_w = 96
    cv.para(x, y + 18, story["headline"], 3, INK, w - pic_w - 12,
            max_lines=2, step=23)
    story["pic"](cv, x + w - pic_w, y + 14, pic_w, 66)
    cv.para(x, y + 82, story["deck"], 2, INK, w, max_lines=2, step=15)


def build():
    cv = Canvas()
    # top rule
    cv.hline(28, 14, W - 56, INK, 3)
    # masthead
    cv.text_center(28, "THE THURSDAY GLOBE", 6, INK)
    cv.text_center(82, "THURSDAY 3 DECEMBER 2026", 3, RED)
    cv.text_center(110, "ONE DAY. ONE PAGE. THE WHOLE WORLD.", 2, INK)
    cv.hline(28, 130, W - 56, INK, 3)
    cv.hline(28, 136, W - 56, INK, 1)

    # lead story
    cv.text(28, 150, LEAD["kicker"], 2, RED)
    cv.para(28, 172, LEAD["headline"], 4, INK, 660, max_lines=3, step=32)
    cv.para(28, 276, LEAD["deck"], 2, INK, 640, max_lines=6, step=16)
    draw_boat(cv, 700, 152, 296, 226)
    cv.hline(28, 402, W - 56, INK, 2)

    # two columns of stories
    col_w = 472
    slot = 114
    gap = 6
    y0 = 414
    for i, story in enumerate(STORIES_LEFT):
        draw_story(cv, 28, y0 + i * (slot + gap), col_w, story)
        if i < 3:
            cv.hline(28, y0 + i * (slot + gap) + slot - 2, col_w, GREY, 1)
    for i, story in enumerate(STORIES_RIGHT):
        draw_story(cv, 524, y0 + i * (slot + gap), col_w, story)
        if i < 3:
            cv.hline(524, y0 + i * (slot + gap) + slot - 2, col_w, GREY, 1)

    # in brief band
    by = 898
    cv.hline(28, by, W - 56, INK, 2)
    cv.text(28, by + 10, "IN BRIEF", 2, RED)
    yy = by + 28
    for item in IN_BRIEF:
        yy = cv.para(28, yy, item, 2, INK, W - 56, step=15)
    cv.hline(28, 994, W - 56, INK, 3)
    return cv


# ---------------------------------------------------------------- png
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def png_bytes(cv):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += cv.px[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n"
    data += chunk(b"IHDR", ihdr)
    data += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    data += chunk(b"IEND", b"")
    return data


def main():
    cv = build()
    data = png_bytes(cv)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (path, len(data)))


if __name__ == "__main__":
    main()
