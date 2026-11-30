#!/usr/bin/env python3
"""front-page-29-nov-2026

Draws a newspaper front-page poster summing up the world news of
Sunday 29 November 2026 as a single 1024x1024 PNG.

Python 3.13, standard library only, no network. Deterministic: two runs
produce byte-identical output.

Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- colours
PAPER = (250, 243, 228)      # cream newsprint
PANEL = (255, 252, 246)      # panel paper
NAVY = (22, 32, 64)          # masthead / ink
RED = (178, 34, 34)          # banner / kickers / tags
GREY = (110, 108, 102)       # footer
INK = (30, 30, 30)           # body text
WHITE = (255, 255, 255)
BLACK = (12, 12, 18)
YELLOW = (255, 210, 0)
ORANGE = (255, 140, 0)
FLAME = (220, 30, 30)
GREEN = (46, 139, 70)
GREEN_MD = (70, 170, 95)
BLUE = (31, 78, 121)
SKY = (214, 226, 238)
GOLD = (212, 175, 55)

# ------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits ("1" = ink). Covers A-Z, 0-9 and
# . , : ; ! ? ' " - ( ) / & % + = * $ # _ and a bullet.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00001", "00010", "00100", "01000", "10000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    '\u2022': ("00000", "00000", "01110", "01110", "01110", "00000", "00000"),
}

# ------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                self.px[i], self.px[i + 1], self.px[i + 2] = c
                i += 3

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, c)
                else:
                    if abs(d2 - r * r) <= r:
                        self.set(xx, yy, c)

    def ellipse(self, cx, cy, rx, ry, c, fill=True):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                v = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
                if fill:
                    if v <= 1.0:
                        self.set(xx, yy, c)
                else:
                    if abs(v - 1.0) <= 0.12:
                        self.set(xx, yy, c)

    def poly(self, pts, c):
        # scanline fill of a simple polygon
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                    self.set(x, y, c)

    def frame(self, x, y, w, h, c, t=2):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, c, align="left"):
    s = s.upper()
    if align == "center":
        x -= text_w(s, scale) // 2
    elif align == "right":
        x -= text_w(s, scale)
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == '1':
                    cv.rect(cx + col * scale, y + r * scale, scale, scale, c)
        cx += 6 * scale
    return y + 7 * scale


def wrap(s, scale, max_w):
    """Word-wrap to lines fitting max_w pixels at scale."""
    words = s.upper().split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, s, scale, c, max_w, lh=None):
    lh = lh or (7 * scale + 4)
    for line in wrap(s, scale, max_w):
        draw_text(cv, x, y, line, scale, c)
        y += lh
    return y

# ------------------------------------------------------------- icons
def icon_ballot(cv, x, y, s):
    # ballot box with a paper slip and a check
    bx, by, bw, bh = x, y + 18 * s, 44 * s, 30 * s
    cv.rect(bx, by, bw, bh, NAVY)
    cv.rect(bx + 3 * s, by + 3 * s, bw - 6 * s, bh - 6 * s, WHITE)
    cv.rect(bx + 12 * s, by + 8 * s, 20 * s, 4 * s, NAVY)  # slot
    # paper slip rising from the slot, dipping into the box
    cv.rect(bx + 16 * s, y, 12 * s, 22 * s, PAPER)
    cv.frame(bx + 16 * s, y, 12 * s, 22 * s, INK, 1)
    cv.line(bx + 18 * s, y + 8 * s, bx + 21 * s, y + 11 * s, RED, 2)
    cv.line(bx + 21 * s, y + 11 * s, bx + 27 * s, y + 3 * s, RED, 2)
    # red and yellow stripes (Spain) on the box front
    cv.rect(bx + 3 * s, by + 16 * s, bw - 6 * s, 3 * s, RED)
    cv.rect(bx + 3 * s, by + 22 * s, bw - 6 * s, 3 * s, YELLOW)


def icon_parliament(cv, x, y, s):
    # classical building with a crack through the pediment
    cv.poly([(x, y + 12 * s), (x + 24 * s, y), (x + 48 * s, y + 12 * s)], NAVY)
    cv.rect(x + 2 * s, y + 12 * s, 44 * s, 4 * s, NAVY)
    for i in range(4):
        cv.rect(x + (4 + i * 11) * s, y + 16 * s, 4 * s, 22 * s, NAVY)
    cv.rect(x, y + 38 * s, 48 * s, 5 * s, NAVY)
    # crack
    cv.line(x + 24 * s, y + 2 * s, x + 20 * s, y + 12 * s, RED, 2)
    cv.line(x + 20 * s, y + 12 * s, x + 26 * s, y + 20 * s, RED, 2)
    cv.line(x + 26 * s, y + 20 * s, x + 22 * s, y + 30 * s, RED, 2)


def icon_derrick(cv, x, y, s):
    # oil derrick with flame + a small drone
    cv.line(x + 6 * s, y + 40 * s, x + 18 * s, y + 4 * s, INK, 2)
    cv.line(x + 30 * s, y + 40 * s, x + 18 * s, y + 4 * s, INK, 2)
    cv.line(x + 10 * s, y + 30 * s, x + 26 * s, y + 30 * s, INK, 2)
    cv.line(x + 13 * s, y + 20 * s, x + 23 * s, y + 20 * s, INK, 2)
    cv.line(x + 16 * s, y + 12 * s, x + 20 * s, y + 12 * s, INK, 2)
    cv.rect(x + 2 * s, y + 40 * s, 32 * s, 3 * s, INK)
    # flame
    cv.poly([(x + 18 * s, y - 2 * s), (x + 13 * s, y + 8 * s),
             (x + 23 * s, y + 8 * s)], FLAME)
    # drone top-right
    dx, dy = x + 38 * s, y + 6 * s
    cv.rect(dx, dy, 10 * s, 4 * s, BLACK)
    cv.line(dx - 4 * s, dy - 2 * s, dx + 14 * s, dy - 2 * s, BLACK, 1)
    cv.circle(dx + 1 * s, dy - 2 * s, 2 * s, BLACK)
    cv.circle(dx + 9 * s, dy - 2 * s, 2 * s, BLACK)


def icon_atom(cv, x, y, s):
    cx, cy = x + 24 * s, y + 22 * s
    cv.circle(cx, cy, 5 * s, RED, fill=True)
    for ang in (0, 60, 120):
        a = math.radians(ang)
        ca, sa = math.cos(a), math.sin(a)
        for t in range(0, 360, 4):
            th = math.radians(t)
            ex, ey = 20 * s * math.cos(th), 9 * s * math.sin(th)
            px = int(cx + ex * ca - ey * sa)
            py = int(cy + ex * sa + ey * ca)
            cv.set(px, py, BLUE)
            cv.set(px + 1, py, BLUE)
    cv.circle(cx, cy, 20 * s, BLUE, fill=False)


def icon_court(cv, x, y, s):
    # courthouse + scales of justice
    cv.poly([(x, y + 10 * s), (x + 20 * s, y), (x + 40 * s, y + 10 * s)], NAVY)
    cv.rect(x + 2 * s, y + 10 * s, 36 * s, 3 * s, NAVY)
    for i in range(3):
        cv.rect(x + (4 + i * 13) * s, y + 13 * s, 4 * s, 18 * s, NAVY)
    cv.rect(x, y + 31 * s, 40 * s, 4 * s, NAVY)
    # scales
    sx = x + 44 * s
    cv.vline(sx + 4 * s, y + 6 * s, 26 * s, GOLD, 2)
    cv.hline(sx - 2 * s, y + 10 * s, 13 * s, GOLD, 2)
    cv.line(sx - 2 * s, y + 10 * s, sx - 5 * s, y + 20 * s, GOLD, 1)
    cv.line(sx + 11 * s, y + 10 * s, sx + 14 * s, y + 20 * s, GOLD, 1)
    cv.poly([(sx - 8 * s, y + 20 * s), (sx - 2 * s, y + 20 * s),
             (sx - 5 * s, y + 25 * s)], GOLD)
    cv.poly([(sx + 8 * s, y + 20 * s), (sx + 14 * s, y + 20 * s),
             (sx + 11 * s, y + 25 * s)], GOLD)


def icon_globe_check(cv, x, y, s):
    cx, cy = x + 20 * s, y + 20 * s
    cv.circle(cx, cy, 18 * s, BLUE, fill=True)
    cv.circle(cx, cy, 18 * s, WHITE, fill=False)
    cv.ellipse(cx, cy, 18 * s, 7 * s, WHITE, fill=False)
    cv.ellipse(cx, cy, 7 * s, 18 * s, WHITE, fill=False)
    cv.hline(cx - 18 * s, cy, 36 * s, WHITE, 1)
    # down-trend arrow
    cv.line(x + 40 * s, y + 6 * s, x + 50 * s, y + 16 * s, GREEN, 3)
    cv.line(x + 50 * s, y + 16 * s, x + 58 * s, y + 10 * s, GREEN, 3)
    cv.line(x + 58 * s, y + 10 * s, x + 66 * s, y + 20 * s, GREEN, 3)
    cv.line(x + 66 * s, y + 20 * s, x + 62 * s, y + 20 * s, GREEN, 3)
    cv.line(x + 66 * s, y + 20 * s, x + 66 * s, y + 16 * s, GREEN, 3)
    # check mark
    cv.line(x + 8 * s, y + 34 * s, x + 14 * s, y + 40 * s, GREEN, 3)
    cv.line(x + 14 * s, y + 40 * s, x + 26 * s, y + 26 * s, GREEN, 3)


# ------------------------------------------------------------- PNG encoder
def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# ------------------------------------------------------------- layout
def draw():
    cv = Canvas(W, H, PAPER)
    cv.frame(8, 8, W - 16, H - 16, NAVY, 3)
    cv.frame(14, 14, W - 28, H - 28, NAVY, 1)

    # ---- masthead
    draw_text(cv, 512, 34, "THE SUNDAY GLOBE", 6, NAVY, align="center")
    cv.hline(48, 118, W - 96, NAVY, 2)
    draw_text(cv, 512, 128, "WORLD NEWS IN ONE PAGE", 2, GREY,
              align="center")

    # ---- red date banner
    cv.rect(24, 158, W - 48, 52, RED)
    draw_text(cv, 512, 172, "SUNDAY 29 NOVEMBER 2026", 4, WHITE,
              align="center")

    # ---- lead story: SPAIN
    ly = 226
    cv.rect(24, ly, 976, 216, PANEL)
    cv.frame(24, ly, 976, 216, NAVY, 1)
    draw_text(cv, 44, ly + 14, "SPAIN  \u2022  SNAP ELECTION", 2, RED)
    draw_text(cv, 44, ly + 44, "RIGHT NEARS", 3, NAVY)
    draw_text(cv, 44, ly + 72, "MAJORITY", 3, NAVY)
    draw_para(cv, 44, ly + 112,
              "The right and far-right Vox close on a majority "
              "in Sunday's snap vote. Housing costs top voters' "
              "concerns as Spain picks a new parliament.",
              2, INK, 560)
    icon_ballot(cv, 700, ly + 52, 3)

    # ---- middle band: three stories
    my = 458
    cols = [
        (24, "ISRAEL", "UNITY TALKS COLLAPSE",
         "Eisenkot ends unity talks with caretaker PM Netanyahu, "
         "who offers to step aside first.",
         icon_parliament),
        (352, "UKRAINE", "OIL SITES HIT AS 162 DRONES FLY",
         "Kyiv hits three Russian oil sites. Russia fires 162 "
         "drones; Kyiv says it downed 101 of 140.",
         icon_derrick),
        (680, "TAIWAN", "VOTERS SCRAP NUCLEAR-FREE RULE",
         "In local elections, voters choose to end the "
         "nuclear-free homeland policy.",
         icon_atom),
    ]
    for x, kicker, head, body, icon in cols:
        cv.rect(x, my, 320, 280, PANEL)
        cv.frame(x, my, 320, 280, NAVY, 1)
        icon(cv, x + 110, my + 16, 2)
        draw_text(cv, x + 16, my + 128, kicker, 2, RED)
        y = my + 156
        for line in wrap(head, 2, 288):
            draw_text(cv, x + 16, y, line, 2, NAVY)
            y += 18
        draw_para(cv, x + 16, y + 6, body, 2, INK, 288)

    # ---- row 3: two stories
    ry = 754
    for x, kicker, head, body, icon in [
        (24, "THE HAGUE", "DUTERTE TRIAL OPENS",
         "The ICC trial of Rodrigo Duterte opens in The Hague.",
         icon_court),
        (524, "HEALTH", "MEASLES DEATHS: RECORD LOW",
         "Measles deaths fall to the lowest level ever recorded, "
         "the WHO says.",
         icon_globe_check),
    ]:
        cv.rect(x, ry, 476, 118, PANEL)
        cv.frame(x, ry, 476, 118, NAVY, 1)
        icon(cv, x + 330, ry + 18, 2)
        draw_text(cv, x + 16, ry + 14, kicker, 2, RED)
        draw_text(cv, x + 16, ry + 42, head, 2, NAVY)
        draw_para(cv, x + 16, ry + 64, body, 2, INK, 300, lh=15)

    # ---- ticker: also today (5 lines, first labelled)
    ty = 888
    cv.rect(24, ty, 976, 112, NAVY)
    lab = "ALSO TODAY:"
    draw_text(cv, 44, ty + 10, lab, 2, YELLOW)
    draw_text(cv, 44 + text_w(lab + " ", 2), ty + 10,
              "PAKISTAN TROOPS TO SAUDI ARABIA \u2022 LA HIT BY 5.0 QUAKE",
              2, WHITE)
    lines = [
        "FRANCE SLIPS INTO RECESSION \u2022 AMAZON STRIKE IN 20 COUNTRIES",
        "NORSE ATLANTIC FILES CHAPTER 11 \u2022 1,000 MIGRANTS RESCUED OFF CRETE",
        "LIBERTADORES FINAL: PALMEIRAS V ESTUDIANTES \u2022 14 KILLED IN SUDAN",
        "11 COAL MINERS KIDNAPPED AND KILLED IN BALOCHISTAN, PAKISTAN",
    ]
    y = ty + 28
    for line in lines:
        draw_text(cv, 44, y, line, 2, WHITE)
        y += 18

    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = draw()
    data = png_bytes(cv)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
