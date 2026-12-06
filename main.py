#!/usr/bin/env python3
"""THE MONDAY GLOBE - front page for Monday 7 December 2026.

A pure-stdlib program (no third-party imports, no network, no clock, no
randomness) that draws one newspaper front page - 1024x1024 PNG - summing
up the world news of Monday 7 December 2026 and writes it to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Every story on the page was verified against live web reporting on
7 December 2026 and carries its source and date on the page.

Usage: python3 main.py [layout] [outpath]
  layout: v1 (default), v2, v3 - alternative front-page layouts.
  outpath: optional explicit output file (overrides MAKEFUN_OUTPUT_DIR).
"""

import binascii
import math
import os
import struct
import sys
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (17, 17, 17)
RED = (176, 42, 30)
BLUE = (31, 58, 95)
GREY = (96, 90, 80)
LIGHT = (233, 226, 211)
GOLD = (176, 141, 58)
SKY = (214, 226, 232)
DUSK = (232, 205, 170)

# ---------------------------------------------------------------- font
# 5x7 bitmap font, authored for this page. '#' = ink, '.' = empty.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".###."),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#...", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".####", "#...#", "#...#", ".####", "....#", ".###."),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "..##.", "...#.", "...#.", "#..#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", "####.", "#...#", "#...#", "####.", "#....", "#...."),
    "q": (".....", ".####", "#...#", "#...#", ".####", "....#", "...##"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#...#", ".###."),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", "#...#", "#...#", "#...#", ".####", "....#", ".###."),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", "..#..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", "..#..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "...#.", "..#..", ".#...", "#...."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.#.#", "#..##"),
    "$": ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    "&": (".###.", "#...#", "#.#..", "..#..", "#.#.#", "#...#", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."),
    "~": (".....", ".....", ".##.#", "#.#.#", ".....", ".....", "....."),
    "<": ("...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."),
    ">": (".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
}

# Normalise lookalike punctuation to glyphs we ship.
ALIASES = {
    "\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"',
    "\u2013": "-", "\u2014": "-", "\u00b7": ".", "\u2022": ".",
    "\u00d7": "x", "\u00a3": "#",
}


def glyph(ch):
    ch = ALIASES.get(ch, ch)
    return FONT.get(ch, FONT["?"])


def text_width(text, scale):
    return len(text) * 6 * scale - scale


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w=W, h=H):
        self.w = w
        self.h = h
        self.px = bytearray(PAPER * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def fill_rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, color, thick=1):
        self.fill_rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.fill_rect(x, y, thick, h, color)

    def line(self, x0, y0, x1, y1, color, thick=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.fill_rect(x0 - thick // 2, y0 - thick // 2, thick, thick, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def fill_circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            dx = int((r * r - (yy - cy) * (yy - cy)) ** 0.5) if abs(yy - cy) <= r else 0
            self.fill_rect(cx - dx, yy, 2 * dx + 1, 1, color)

    def fill_poly(self, pts, color):
        # Even-odd scanline fill.
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.fill_rect(int(xs[j]), y, max(1, int(xs[j + 1]) - int(xs[j])), 1, color)

    def fill_triangle(self, a, b, c, color):
        self.fill_poly([a, b, c], color)

    def border(self, x, y, w, h, color, thick=1):
        self.hline(x, y, w, color, thick)
        self.hline(x, y + h - thick, w, color, thick)
        self.vline(x, y, h, color, thick)
        self.vline(x + w - thick, y, h, color, thick)


# ---------------------------------------------------------------- text
def draw_text(c, x, y, text, scale, color, bold=False):
    """Draw text at top-left (x, y); glyphs are 5x7 scaled by `scale`."""
    cx = x
    for ch in text:
        g = glyph(ch)
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == "#":
                    c.fill_rect(cx + col * scale, y + r * scale, scale, scale, color)
                    if bold:
                        c.fill_rect(cx + col * scale + 1, y + r * scale, scale, scale, color)
        cx += 6 * scale
    return cx - x - scale


def draw_text_centered(c, cx, y, text, scale, color, bold=False):
    w = text_width(text, scale)
    draw_text(c, cx - w // 2, y, text, scale, color, bold)
    return w


def wrap(text, scale, max_width):
    """Greedy word wrap; returns a list of lines that fit max_width."""
    words = text.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_block(c, x, y, lines, scale, color, leading=None, bold=False):
    lh = leading if leading is not None else 7 * scale + 3
    for i, line in enumerate(lines):
        draw_text(c, x, y + i * lh, line, scale, color, bold)
    return y + len(lines) * lh

# ---------------------------------------------------------------- png
def png_bytes(c):
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = c.w * 3
    for y in range(c.h):
        raw.append(0)
        raw += c.px[y * stride:(y + 1) * stride]
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        + chunk(b"IEND", b"")
    )


# ---------------------------------------------------------------- stories
# All facts verified against live web reporting on 7 December 2026.
LEAD = {
    "kicker": "LEAD  |  PAKISTAN",
    "headline": "2,000KG BOMB HITS GOLD MINE",
    "body": ("A car bomb with 2,000kg of explosives hit Barrick's Reko Diq "
             "mine in Balochistan. Three foreigners were killed; 23 hostages "
             "were taken, 19 freed."),
    "source": "Source: Reuters  |  7 December 2026",
}

STORIES = [
    {
        "kicker": "MIDDLE EAST  |  GAZA",
        "headline": "HAMAS MILITARY CHIEF KILLED",
        "body": ("A pre-dawn strike on a Gaza City flat killed Hamas military "
                 "chief Nafiz Subaih, 52."),
        "source": "Source: NPR  |  7 December 2026",
        "scene": "gaza",
    },
    {
        "kicker": "AFRICA  |  THE GAMBIA",
        "headline": "BARROW WINS THIRD TERM",
        "body": ("Adama Barrow won a third term with 309,774 votes, 39.25%, "
                 "ahead of Ousainou Darboe on 34.5%."),
        "source": "Source: Reuters  |  7 December 2026",
        "scene": "gambia",
    },
    {
        "kicker": "BRITAIN  |  DOHA",
        "headline": "MI6 CHIEF WARNS OF AI PERIL",
        "body": ("MI6 chief Blaise Metreweli warned AI poses 'potentially "
                 "catastrophic risks' at the Doha Forum."),
        "source": "Source: Reuters  |  7 December 2026",
        "scene": "ai",
    },
    {
        "kicker": "ASIA  |  SRI LANKA",
        "headline": "120 HELD IN SCAM RAID",
        "body": ("Police arrested 120 foreigners in a Colombo cyber-scam raid "
                 "after a tip-off from Chinese officials."),
        "source": "Source: AFP  |  7 December 2026",
        "scene": "scam",
    },
    {
        "kicker": "AUSTRALIA  |  SYDNEY",
        "headline": "ARREST AT BONDI BEFORE VIGIL",
        "body": ("Police arrested a 32-year-old man at Bondi Beach hours before "
                 "a vigil for the 16 killed in 2025."),
        "source": "Source: AFP  |  7 December 2026",
        "scene": "bondi",
    },
    {
        "kicker": "SPORT  |  FOOTBALL",
        "headline": "CANADA WIN WOMEN'S CROWN",
        "body": ("Canada beat Jamaica 3-1 to win a third CONCACAF women's "
                 "championship title."),
        "source": "Source: CONCACAF  |  7 December 2026",
        "scene": "sport",
    },
]


# ---------------------------------------------------------------- scenes
def scene_mine(c, x, y, w, h):
    """Reko Diq: desert mountains, mine headframe, blast burst."""
    c.fill_rect(x, y, w, h, (222, 205, 178))
    c.fill_circle(x + int(w * 0.80), y + int(h * 0.22), 16, (240, 214, 150))
    c.fill_poly([(x, y + h), (x + int(w * 0.30), y + int(h * 0.35)),
                 (x + int(w * 0.55), y + h)], (176, 150, 118))
    c.fill_poly([(x + int(w * 0.35), y + h), (x + int(w * 0.62), y + int(h * 0.42)),
                 (x + int(w * 0.95), y + h)], (150, 122, 92))
    # headframe tower
    bx, by = x + int(w * 0.30), y + int(h * 0.52)
    c.line(bx, by, bx + 26, by - 62, (60, 48, 38), 4)
    c.line(bx + 52, by, bx + 26, by - 62, (60, 48, 38), 4)
    c.line(bx, by, bx + 52, by, (60, 48, 38), 3)
    c.line(bx + 8, by - 18, bx + 44, by - 18, (60, 48, 38), 3)
    c.line(bx + 14, by - 40, bx + 38, by - 40, (60, 48, 38), 3)
    # blast burst
    cx, cy = x + int(w * 0.68), y + int(h * 0.52)
    for r, col in ((34, (214, 96, 32)), (24, (232, 138, 44)), (14, (246, 196, 80))):
        c.fill_circle(cx, cy, r, col)
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        c.line(cx, cy, cx + int(44 * math.cos(a)), cy + int(44 * math.sin(a)),
               (214, 96, 32), 3)
    c.fill_rect(x, y + h - 12, w, 12, (120, 96, 70))
    c.fill_rect(x + int(w * 0.12), y + h - 26, 34, 14, (60, 48, 38))
    c.fill_circle(x + int(w * 0.16), y + h - 10, 5, INK)
    c.fill_circle(x + int(w * 0.24), y + h - 10, 5, INK)


def scene_gaza(c, x, y, w, h):
    """Gaza City at dawn: skyline, smoke plume, crescent moon."""
    c.fill_rect(x, y, w, h, DUSK)
    c.fill_circle(x + w - 14, y + 12, 9, (250, 238, 200))
    c.fill_circle(x + w - 11, y + 9, 8, DUSK)
    for i, (bx, bw, bh) in enumerate([(0, 16, 34), (18, 12, 48), (32, 18, 30),
                                      (52, 14, 42)]):
        c.fill_rect(x + bx, y + h - bh, bw, bh, (70, 60, 54))
        for wy in range(y + h - bh + 4, y + h - 4, 9):
            c.fill_rect(x + bx + 3, wy, 3, 4, (250, 214, 130))
    sx = x + 40
    for r, yy in ((7, 26), (9, 20), (6, 13)):
        c.fill_circle(sx, y + yy, r, (150, 142, 132))
    c.fill_rect(x, y + h - 6, w, 6, (52, 44, 40))


def scene_gambia(c, x, y, w, h):
    """Ballot box with a tick, over green-gold-red bands."""
    c.fill_rect(x, y, w, h, PAPER)
    band = h // 3
    c.fill_rect(x, y, w, band, (0, 122, 61))
    c.fill_rect(x, y + band, w, band, (252, 209, 22))
    c.fill_rect(x, y + 2 * band, w, h - 2 * band, (206, 17, 38))
    cx, cy = x + w // 2, y + h // 2
    c.fill_rect(cx - 16, cy - 8, 32, 20, (247, 242, 231))
    c.fill_rect(cx - 16, cy - 8, 32, 4, (60, 48, 38))
    c.fill_rect(cx - 6, cy - 12, 12, 4, (60, 48, 38))
    c.line(cx - 10, cy + 2, cx - 3, cy + 9, (0, 122, 61), 3)
    c.line(cx - 3, cy + 9, cx + 12, cy - 8, (0, 122, 61), 3)


def scene_ai(c, x, y, w, h):
    """A chip with circuit traces and nodes."""
    c.fill_rect(x, y, w, h, (24, 38, 62))
    cx, cy = x + w // 2, y + h // 2
    for dx in (-1, 0, 1):
        c.line(cx + dx * 10, y + 4, cx + dx * 10, cy - 12, (90, 140, 190), 2)
        c.line(cx + dx * 10, cy + 12, cx + dx * 10, y + h - 4, (90, 140, 190), 2)
    for dy in (-1, 0, 1):
        c.line(x + 4, cy + dy * 10, cx - 12, cy + dy * 10, (90, 140, 190), 2)
        c.line(cx + 12, cy + dy * 10, x + w - 4, cy + dy * 10, (90, 140, 190), 2)
    c.fill_rect(cx - 12, cy - 12, 24, 24, (70, 120, 180))
    c.border(cx - 12, cy - 12, 24, 24, (160, 200, 235), 2)
    c.fill_rect(cx - 4, cy - 4, 8, 8, (250, 238, 200))
    for px, py in [(x + 8, y + 8), (x + w - 8, y + 8), (x + 8, y + h - 8),
                   (x + w - 8, y + h - 8)]:
        c.fill_circle(px, py, 3, (250, 214, 130))


def scene_scam(c, x, y, w, h):
    """Laptop with a warning triangle."""
    c.fill_rect(x, y, w, h, (226, 232, 238))
    cx, cy = x + w // 2, y + h // 2
    c.fill_rect(cx - 18, cy - 12, 36, 22, (31, 58, 95))
    c.fill_rect(cx - 14, cy - 9, 28, 16, (214, 226, 232))
    c.fill_rect(cx - 22, cy + 10, 44, 4, (31, 58, 95))
    c.fill_triangle((cx, cy - 7), (cx - 8, cy + 6), (cx + 8, cy + 6), (232, 164, 32))
    c.fill_rect(cx - 1, cy - 4, 2, 6, INK)
    c.fill_rect(cx - 1, cy + 3, 2, 2, INK)


def scene_bondi(c, x, y, w, h):
    """Beach waves, sun, and a remembrance candle."""
    c.fill_rect(x, y, w, h, (214, 232, 240))
    c.fill_circle(x + w - 12, y + 10, 9, (246, 196, 80))
    for k in range(3):
        yy = y + 16 + k * 12
        for xx in range(x + 4, x + w - 4, 12):
            c.fill_circle(xx, yy, 4, (70, 130, 170))
    cx, cy = x + w // 2, y + h - 14
    c.fill_rect(cx - 4, cy - 8, 8, 10, (247, 242, 231))
    c.fill_triangle((cx, cy - 16), (cx - 4, cy - 8), (cx + 4, cy - 8), (246, 170, 40))
    c.fill_rect(x, y + h - 4, w, 4, (232, 205, 170))


def scene_sport(c, x, y, w, h):
    """Football and a small trophy."""
    c.fill_rect(x, y, w, h, (34, 96, 54))
    cx, cy = x + 16, y + h // 2
    c.fill_circle(cx, cy, 13, (247, 242, 231))
    c.fill_poly([(cx, cy - 5), (cx + 5, cy - 1), (cx + 3, cy + 5),
                 (cx - 3, cy + 5), (cx - 5, cy - 1)], INK)
    c.line(cx, cy - 13, cx, cy - 5, INK, 1)
    c.line(cx + 12, cy - 4, cx + 5, cy - 1, INK, 1)
    c.line(cx + 8, cy + 11, cx + 3, cy + 5, INK, 1)
    c.line(cx - 8, cy + 11, cx - 3, cy + 5, INK, 1)
    c.line(cx - 12, cy - 4, cx - 5, cy - 1, INK, 1)
    tx = x + w - 18
    c.fill_rect(tx - 6, y + 10, 12, 12, (246, 196, 80))
    c.fill_rect(tx - 8, y + 8, 16, 4, (246, 196, 80))
    c.fill_rect(tx - 2, y + 22, 4, 8, (246, 196, 80))
    c.fill_rect(tx - 7, y + 30, 14, 3, (246, 196, 80))


SCENES = {
    "mine": scene_mine,
    "gaza": scene_gaza,
    "gambia": scene_gambia,
    "ai": scene_ai,
    "scam": scene_scam,
    "bondi": scene_bondi,
    "sport": scene_sport,
}

# ---------------------------------------------------------------- layout
MARGIN = 28
CW = W - 2 * MARGIN  # 968


def masthead(c, name_scale=7):
    c.fill_rect(0, 0, W, H, PAPER)
    draw_text_centered(c, W // 2, 18, "THE MONDAY GLOBE", name_scale, INK, bold=True)
    draw_text_centered(c, W // 2, 76, "MONDAY, 7 DECEMBER 2026  -  WORLD NEWS IN ONE PAGE",
                       2, GREY)
    c.hline(MARGIN, 100, CW, INK, 4)
    c.hline(MARGIN, 108, CW, INK, 1)


def footer(c):
    draw_text_centered(c, W // 2, 992,
                       "All stories sourced and dated Monday 7 December 2026",
                       2, GREY)


def lead_block(c, x, y, w, h, art_left=False):
    art_w, gap = 384, 16
    if art_left:
        ax, tx = x, x + art_w + gap
    else:
        ax, tx = x + w - art_w, x
    tw = w - art_w - gap
    SCENES["mine"](c, ax, y, art_w, h)
    c.border(ax, y, art_w, h, INK, 2)
    yy = y + 4
    draw_text(c, tx, yy, LEAD["kicker"], 2, RED, bold=True)
    yy += 20
    lines = wrap(LEAD["headline"], 5, tw)
    yy = draw_block(c, tx, yy, lines, 5, INK, leading=38, bold=True)
    yy += 6
    lines = wrap(LEAD["body"], 3, tw)
    yy = draw_block(c, tx, yy, lines, 3, INK, leading=24)
    yy += 8
    draw_text(c, tx, yy, LEAD["source"], 2, GREY)


def story_card(c, x, y, w, h, s, icon=True):
    iy = y + 2
    text_w = w - 64 if icon else w
    if icon:
        SCENES[s["scene"]](c, x + w - 56, y + 2, 56, 56)
        c.border(x + w - 56, y + 2, 56, 56, INK, 1)
    draw_text(c, x, iy, s["kicker"], 2, RED, bold=True)
    iy += 20
    lines = wrap(s["headline"], 3, text_w)
    iy = draw_block(c, x, iy, lines, 3, INK, leading=23, bold=True)
    iy += 4
    lines = wrap(s["body"], 3, w)
    iy = draw_block(c, x, iy, lines, 3, INK, leading=22)
    draw_text(c, x, iy + 4, s["source"], 2, GREY)


def render_v1():
    """Lead on top, 2 columns x 3 rows of story cards."""
    c = Canvas()
    masthead(c)
    lead_block(c, MARGIN, 122, CW, 250)
    c.hline(MARGIN, 388, CW, INK, 2)
    col_w, row_h, gap_x, gap_y = 474, 186, 20, 10
    for i, s in enumerate(STORIES):
        col, row = i % 2, i // 2
        x = MARGIN + col * (col_w + gap_x)
        y = 404 + row * (row_h + gap_y)
        story_card(c, x, y, col_w, row_h, s)
        if col == 0:
            c.vline(x + col_w + gap_x // 2, y, row_h, LIGHT, 1)
    footer(c)
    return c


def render_v2():
    """Lead on top, 3 columns x 2 rows, illustration band on each card."""
    c = Canvas()
    masthead(c)
    lead_block(c, MARGIN, 122, CW, 250)
    c.hline(MARGIN, 388, CW, INK, 2)
    col_w, row_h, gap_x, gap_y = 312, 282, 16, 12
    for i, s in enumerate(STORIES):
        col, row = i % 3, i // 3
        x = MARGIN + col * (col_w + gap_x)
        y = 404 + row * (row_h + gap_y)
        SCENES[s["scene"]](c, x, y, col_w, 76)
        c.border(x, y, col_w, 76, INK, 1)
        yy = y + 86
        draw_text(c, x, yy, s["kicker"], 2, RED, bold=True)
        yy += 20
        lines = wrap(s["headline"], 3, col_w)
        yy = draw_block(c, x, yy, lines, 3, INK, leading=24, bold=True)
        yy += 4
        lines = wrap(s["body"], 2, col_w)
        yy = draw_block(c, x, yy, lines, 2, INK, leading=17)
        draw_block(c, x, y + row_h - 34, wrap(s["source"], 2, col_w), 2, GREY,
                   leading=15)
    footer(c)
    return c


def render_v3():
    """Lead art on the left, 2 columns x 3 rows of story cards."""
    c = Canvas()
    masthead(c)
    lead_block(c, MARGIN, 122, CW, 250, art_left=True)
    c.hline(MARGIN, 388, CW, INK, 2)
    col_w, row_h, gap_x, gap_y = 474, 186, 20, 10
    for i, s in enumerate(STORIES):
        col, row = i % 2, i // 2
        x = MARGIN + col * (col_w + gap_x)
        y = 404 + row * (row_h + gap_y)
        story_card(c, x, y, col_w, row_h, s)
    footer(c)
    return c


LAYOUTS = {"v1": render_v1, "v2": render_v2, "v3": render_v3}


def main(argv):
    layout = argv[1] if len(argv) > 1 else "v1"
    if layout not in LAYOUTS:
        raise SystemExit("unknown layout: %s (v1, v2, v3)" % layout)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    outpath = argv[2] if len(argv) > 2 else os.path.join(outdir, "entry.png")
    os.makedirs(os.path.dirname(outpath) or ".", exist_ok=True)
    data = png_bytes(LAYOUTS[layout]())
    with open(outpath, "wb") as f:
        f.write(data)
    return outpath


if __name__ == "__main__":
    print(main(sys.argv))
