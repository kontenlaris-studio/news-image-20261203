#!/usr/bin/env python3
"""News Image — 3 December 2026. Pure stdlib (struct/zlib) PNG renderer.

Story: Kim Jong Un's first state visit to Beijing — the first by a
North Korean leader since Kim Il-sung in 1982. He arrived on 1 December
aboard his armored train after a ~20-hour journey from Pyongyang, was
greeted by Xi Jinping with full honors at the Great Hall of the People,
and the visit runs until Thursday 3 December. Sources: CNN, WSJ,
Le Monde (2 Dec 2026).

One 1024x1024 PNG, drawn entirely in code: a software RGB canvas,
a built-in 5x7 pixel font, and a hand-rolled PNG encoder. No network,
no external assets, deterministic bytes.
"""

import binascii
import hashlib
import math
import os
import random
import struct
import zlib

W, H = 1024, 1024
OUT = "/output/entry.png"

NAVY = (10, 27, 51)
NAVY_DARK = (6, 18, 36)
RED = (168, 18, 32)
RED_DARK = (128, 12, 24)
GOLD = (232, 184, 75)
CREAM = (244, 238, 222)
GREEN = (28, 84, 58)
GREEN_DARK = (18, 58, 40)
STEEL = (150, 158, 168)
GREY = (150, 158, 168)

# 5x7 pixel font: '#' = on, '.' = off. Only the glyphs this poster needs.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        x0 = max(0, x0); y0 = max(0, y0)
        x1 = min(self.w, x1); y1 = min(self.h, y1)
        row = bytes(c) * (x1 - x0)
        for y in range(y0, y1):
            i = (y * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x0, x1, y, c, thick=1):
        self.rect(x0, y, x1, y + thick, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(cy - ry, cy + ry + 1):
            t = (y - cy) / ry
            if abs(t) > 1:
                continue
            dx = int(rx * math.sqrt(1 - t * t))
            self.rect(cx - dx, y, cx + dx + 1, y + 1, c)

    def polygon(self, pts, c):
        # Scanline fill for a simple polygon.
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if y0 == y1:
                    continue
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.rect(int(xs[j]), y, int(xs[j + 1]) + 1, y + 1, c)

    def star(self, cx, cy, r, c):
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * 0.42
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        self.polygon([(int(x), int(y)) for x, y in pts], c)

    def text(self, s, cx, y, scale, c):
        adv = 6 * scale
        total = len(s) * adv - scale
        x = cx - total // 2
        for ch in s:
            g = FONT.get(ch, FONT[" "])
            for r, row in enumerate(g):
                for col, bit in enumerate(row):
                    if bit == "1":
                        self.rect(x + col * scale, y + r * scale,
                                  x + (col + 1) * scale,
                                  y + (r + 1) * scale, c)
            x += adv

    def text_left(self, s, x, y, scale, c):
        for ch in s:
            g = FONT.get(ch, FONT[" "])
            for r, row in enumerate(g):
                for col, bit in enumerate(row):
                    if bit == "1":
                        self.rect(x + col * scale, y + r * scale,
                                  x + (col + 1) * scale,
                                  y + (r + 1) * scale, c)
            x += 6 * scale


def png_bytes(cv):
    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data +
                struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF))
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = b"".join(
        b"\x00" + bytes(cv.px[y * cv.w * 3:(y + 1) * cv.w * 3])
        for y in range(cv.h))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def render():
    cv = Canvas(W, H, NAVY)
    # Sky gradient (navy, darkening upward).
    top, bottom = (13, 34, 66), (38, 62, 102)
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        cv.hline(0, W, y, c)
    # Stars (fixed seed: deterministic).
    rng = random.Random(20261203)
    for _ in range(90):
        x = rng.randint(8, W - 8)
        y = rng.randint(226, 420)
        r = rng.choice([1, 1, 2])
        cv.ellipse(x, y, r, r, (255, 244, 200))
    # Moon.
    cv.ellipse(908, 272, 40, 40, (238, 214, 150))
    cv.ellipse(928, 288, 8, 8, (214, 186, 120))
    cv.ellipse(900, 260, 12, 12, (214, 186, 120))

    # Headline band.
    cv.rect(0, 0, W, 212, RED)
    cv.rect(0, 212, W, 218, GOLD)
    cv.rect(0, 6, W, 10, GOLD)
    cv.text("KIM ROLLS INTO", W // 2, 22, 11, CREAM)
    cv.text("BEIJING", W // 2, 104, 15, CREAM)

    # Great Hall: colonnaded block with pediment.
    cv.rect(90, 470, 934, 600, (226, 214, 186))
    cv.polygon([(412, 470), (612, 470), (512, 420)], (238, 228, 204))
    cv.ellipse(512, 450, 14, 14, RED)
    cv.rect(84, 462, 940, 474, RED_DARK)
    for x in range(120, 920, 58):
        cv.rect(x, 486, x + 26, 600, (200, 186, 156))
        cv.rect(x - 3, 480, x + 29, 488, (176, 160, 128))
    cv.rect(478, 520, 546, 600, (120, 20, 28))  # door glow

    # Flags: China (left) and North Korea (right).
    def flag_pole(x, y_top, y_base, flag):
        cv.rect(x - 3, y_top, x + 3, y_base, (90, 82, 70))
        cv.ellipse(x, y_top, 6, 6, GOLD)
        flag(x + 6, y_top + 8)

    def flag_china(x, y):
        cv.rect(x, y, x + 92, y + 62, (222, 32, 40))
        cv.star(x + 20, y + 18, 12, GOLD)
        for sx, sy in [(52, 10), (64, 20), (64, 34), (52, 44)]:
            cv.star(x + sx, y + sy, 5, GOLD)

    def flag_nk(x, y):
        cv.rect(x, y, x + 92, y + 62, (255, 255, 255))
        cv.rect(x, y + 10, x + 92, y + 52, (222, 32, 40))
        cv.rect(x, y, x + 92, y + 10, (20, 60, 160))
        cv.rect(x, y + 52, x + 92, y + 62, (20, 60, 160))
        cv.ellipse(x + 32, y + 28, 10, 10, (255, 255, 255))
        cv.star(x + 32, y + 28, 9, RED)

    flag_pole(128, 330, 470, flag_china)
    flag_pole(896, 330, 470, flag_nk)

    # Red carpet from the hall door to the viewer.
    cv.polygon([(470, 600), (554, 600), (700, 800), (324, 800)], RED)
    cv.polygon([(486, 600), (538, 600), (640, 800), (384, 800)], RED_DARK)
    for t in (0.25, 0.5, 0.75):
        y = int(600 + (800 - 600) * t)
        half = (554 - 470) / 2 + ((700 - 324) / 2 - (554 - 470) / 2) * t
        cv.hline(int(512 - half), int(512 + half), y, GOLD, 3)

    # Armored train, side view, on rails.
    y0, y1 = 622, 726
    cv.rect(40, 742, 984, 748, STEEL)
    cv.rect(40, 762, 984, 768, STEEL)
    for x in range(48, 980, 34):
        cv.rect(x, 740, x + 14, 770, (70, 60, 50))
    for cx0, cx1 in [(120, 430), (440, 750)]:
        cv.rect(cx0, y0, cx1, y1, GREEN)
        cv.rect(cx0, y0, cx1, y0 + 14, GREEN_DARK)
        cv.rect(cx0, y1 - 10, cx1, y1, GREEN_DARK)
        cv.rect(cx0, y0 + 34, cx1, y0 + 42, GOLD)
        for wx in range(cx0 + 22, cx1 - 20, 56):
            cv.rect(wx, y0 + 52, wx + 38, y0 + 88, (255, 214, 130))
    cv.polygon([(750, y0), (830, y0 + 26), (830, y1), (750, y1)], GREEN_DARK)
    cv.ellipse(822, y0 + 82, 16, 16, (255, 236, 160))  # headlight
    cv.ellipse(822, y0 + 82, 10, 10, (255, 255, 220))
    cv.star(790, y0 + 52, 16, RED)
    for cx in [170, 260, 350, 500, 590, 680, 790]:
        cv.ellipse(cx, y1 + 14, 20, 20, (24, 24, 28))
        cv.ellipse(cx, y1 + 14, 8, 8, (90, 96, 104))

    # Bottom fact strip.
    cv.rect(0, 800, W, H, NAVY_DARK)
    cv.rect(0, 800, W, 806, GOLD)
    cv.text("FIRST STATE VISIT SINCE 1982", W // 2, 830, 4, CREAM)
    cv.text("20-HOUR ARMORED TRAIN FROM PYONGYANG", W // 2, 874, 4, GOLD)
    cv.text("XI'S RED CARPET AT THE GREAT HALL", W // 2, 918, 4, CREAM)
    cv.text_left("WORLD NEWS IN ONE IMAGE", 48, 966, 3, GREY)
    cv.text_left("3 DECEMBER 2026", 1024 - 48 - 16 * 18, 966, 3, GOLD)
    return cv


def main():
    os.makedirs("/output", exist_ok=True)
    data = png_bytes(render())
    with open(OUT, "wb") as f:
        f.write(data)
    print("wrote", OUT, len(data), "bytes",
          hashlib.sha256(data).hexdigest()[:16])


if __name__ == "__main__":
    main()
