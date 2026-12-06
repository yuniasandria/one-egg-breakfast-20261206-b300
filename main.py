#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast -- entry image generator.

Pure standard library only. Draws a single-egg breakfast plate
("One Egg, Three Acts"): a sunny-side egg, a golden omelette ribbon,
and yolk drizzle over toast, with roast tomato, mushrooms and herbs.
Writes a PNG image to the output directory from the environment.
"""

import math
import os
import struct
import zlib

W, H = 1200, 900


def clamp(v, lo=0, hi=255):
    return lo if v < lo else hi if v > hi else v


class Canvas:
    def __init__(self, w, h, base):
        self.w = w
        self.h = h
        self.px = bytearray(base * (w * h))

    def blend(self, x, y, color, alpha):
        if x < 0 or y < 0 or x >= self.w or y >= self.h:
            return
        i = (y * self.w + x) * 3
        a = alpha
        for c in range(3):
            self.px[i + c] = clamp(
                int(self.px[i + c] * (1.0 - a) + color[c] * a)
            )

    def rect(self, x0, y0, x1, y1, color, alpha=1.0):
        for y in range(max(0, y0), min(self.h, y1)):
            for x in range(max(0, x0), min(self.w, x1)):
                self.blend(x, y, color, alpha)

    def ellipse(self, cx, cy, rx, ry, color, alpha=1.0):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.blend(x, y, color, alpha)

    def circle(self, cx, cy, r, color, alpha=1.0):
        self.ellipse(cx, cy, r, r, color, alpha)

    def disc_gradient(self, cx, cy, r, inner, outer):
        for y in range(int(cy - r), int(cy + r) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                d = math.hypot(x - cx, y - cy) / r
                if d <= 1.0:
                    t = d
                    col = tuple(
                        int(inner[c] * (1 - t) + outer[c] * t) for c in range(3)
                    )
                    self.blend(x, y, col, 1.0)

    def line(self, x0, y0, x1, y1, color, width, alpha=1.0):
        steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for s in range(steps + 1):
            t = s / steps
            x = int(x0 + (x1 - x0) * t)
            y = int(y0 + (y1 - y0) * t)
            self.circle(x, y, width, color, alpha)

    def arc(self, cx, cy, r, a0, a1, color, width, alpha=1.0):
        steps = int(r * (a1 - a0)) + 1
        for s in range(steps + 1):
            a = a0 + (a1 - a0) * s / steps
            x = int(cx + r * math.cos(a))
            y = int(cy + r * math.sin(a))
            self.circle(x, y, width, color, alpha)


def draw(c):
    # Warm table background, vertical gradient.
    for y in range(H):
        t = y / H
        col = (
            int(122 + 40 * t),
            int(74 + 26 * t),
            int(44 + 18 * t),
        )
        c.rect(0, y, W, y + 1, col)
    # Soft light pool behind the plate.
    c.ellipse(600, 470, 560, 380, (238, 205, 150), 0.35)
    c.ellipse(600, 470, 470, 300, (244, 214, 160), 0.30)

    # Plate rim and plate.
    c.ellipse(600, 470, 470, 330, (196, 178, 140), 1.0)
    c.ellipse(600, 470, 440, 305, (250, 246, 236), 1.0)
    c.ellipse(600, 470, 428, 293, (238, 232, 220), 1.0)
    c.ellipse(600, 470, 440, 305, (255, 252, 244), 0.25)
    # Inner rim shadow for depth, warm highlight on the upper rim.
    c.arc(600, 470, 418, math.pi * 0.15, math.pi * 0.85, (120, 104, 80), 6, 0.35)
    c.arc(600, 470, 418, math.pi * 1.15, math.pi * 1.85, (255, 255, 250), 6, 0.4)

    # Toast slice (bottom right), golden crust.
    c.rect(690, 560, 1010, 800, (196, 138, 62), 1.0)
    c.rect(706, 574, 996, 786, (232, 178, 96), 1.0)
    c.rect(720, 588, 982, 772, (244, 198, 122), 1.0)
    # Toast crumb dots.
    for dx, dy, r in ((760, 640, 5), (830, 700, 4), (910, 640, 6),
                      (780, 730, 4), (950, 720, 5), (860, 620, 4)):
        c.circle(dx, dy, r, (214, 158, 80), 0.7)

    # Yolk drizzle over toast: glossy orange band.
    for s in range(0, 260, 4):
        x = 730 + s
        y = 610 + int(26 * math.sin(s / 44.0))
        c.circle(x, y, 15, (246, 164, 32), 0.95)
        c.circle(x, y - 4, 6, (255, 208, 90), 0.8)
    # Drizzle drip.
    c.circle(980, 640, 16, (246, 164, 32), 0.95)
    c.circle(980, 668, 9, (246, 164, 32), 0.9)

    # Act 1: sunny-side egg (top left of plate).
    c.ellipse(430, 330, 190, 130, (255, 252, 244), 1.0)
    c.ellipse(430, 330, 178, 118, (250, 246, 236), 1.0)
    c.ellipse(430, 330, 150, 96, (255, 255, 250), 1.0)
    c.disc_gradient(430, 330, 78, (255, 196, 60), (232, 138, 18))
    c.disc_gradient(418, 318, 46, (255, 214, 96), (246, 164, 32))
    c.circle(408, 306, 14, (255, 232, 150), 0.9)

    # Act 2: golden omelette ribbon (middle, wavy band).
    for s in range(0, 420, 3):
        x = 300 + s
        y = 520 + int(30 * math.sin(s / 70.0))
        c.circle(x, y, 34, (238, 178, 66), 0.95)
    for s in range(0, 420, 3):
        x = 300 + s
        y = 520 + int(30 * math.sin(s / 70.0))
        c.circle(x, y - 10, 18, (246, 200, 96), 0.8)
    # Ribbon folds.
    for s in (90, 210, 330):
        x = 300 + s
        y = 520 + int(30 * math.sin(s / 70.0))
        c.line(x - 18, y - 26, x + 18, y + 26, (214, 148, 40), 5, 0.7)

    # Roast tomato halves (top right).
    for cx, cy in ((830, 300), (930, 360)):
        c.circle(cx, cy, 52, (196, 52, 32), 1.0)
        c.circle(cx, cy, 42, (224, 84, 48), 1.0)
        c.circle(cx, cy, 26, (238, 120, 76), 0.9)
        c.circle(cx - 12, cy - 14, 10, (250, 160, 120), 0.8)

    # Mushrooms (bottom left).
    for cx, cy in ((330, 640), (420, 700)):
        c.ellipse(cx, cy, 62, 34, (150, 104, 66), 1.0)
        c.ellipse(cx, cy - 8, 62, 30, (182, 132, 88), 1.0)
        c.rect(cx - 14, cy + 8, cx + 14, cy + 44, (232, 214, 182), 1.0)
        c.ellipse(cx, cy - 8, 44, 18, (206, 158, 108), 0.7)

    # Herbs: fresh green sprigs scattered.
    herb = (74, 138, 66)
    for x0, y0, x1, y1 in (
        (560, 430, 600, 400), (600, 440, 640, 415), (560, 450, 590, 470),
        (700, 500, 740, 480), (880, 480, 920, 460), (520, 600, 560, 580),
        (940, 560, 980, 540), (380, 470, 420, 450),
    ):
        c.line(x0, y0, x1, y1, herb, 4, 0.95)
        c.circle(x1, y1, 6, (96, 164, 84), 0.9)
    # Chopped chives on the egg.
    for x, y in ((360, 280), (400, 380), (470, 300), (500, 360), (330, 350)):
        c.circle(x, y, 5, (90, 160, 80), 0.95)

    # Paprika dust on the omelette.
    for x, y in ((380, 520), (470, 545), (560, 520), (640, 545)):
        c.circle(x, y, 4, (178, 60, 30), 0.8)

    # Thin steam wisps above the plate.
    steam = (255, 255, 255)
    c.arc(430, 180, 60, math.pi * 1.05, math.pi * 1.95, steam, 7, 0.16)
    c.arc(640, 150, 70, math.pi * 1.05, math.pi * 1.95, steam, 7, 0.13)
    c.arc(850, 180, 55, math.pi * 1.05, math.pi * 1.95, steam, 7, 0.15)

    # Warm vignette corners.
    c.ellipse(60, 60, 260, 180, (60, 34, 20), 0.18)
    c.ellipse(1140, 840, 260, 180, (60, 34, 20), 0.18)


def png_bytes(c):
    raw = bytearray()
    for y in range(c.h):
        raw.append(0)
        raw.extend(c.px[y * c.w * 3:(y + 1) * c.w * 3])
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", comp)
        + chunk(b"IEND", b"")
    )


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("ENTRY_OUT") or "output"
    os.makedirs(out_dir, exist_ok=True)
    c = Canvas(W, H, (120, 72, 42))
    draw(c)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes(c))
    print("wrote", path)


if __name__ == "__main__":
    main()
