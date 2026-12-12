#!/usr/bin/env python3
"""One image: the fridge at 3 a.m.

A pure-stdlib PNG painter (no dependencies, so it runs anywhere).
The story in one frame: the milk carton stands guard with a
flashlight on the top shelf, the leftovers hold a secret meeting
around a cheese wedge on the middle shelf, and the cake on the
bottom shelf pretends the missing slice was never touched --
while a trail of crumbs leads straight to the pickle jar.
Bold shapes and big eyes so the joke reads at thumbnail size.
Revised: added the crumb trail to the pickle jar and the wall
clock at 3 a.m. so the story reads without any words.
"""

import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            px[i:i + 3] = bytes(color)


def circle(cx, cy, r, color):
    for y in range(cy - r, cy + r + 1):
        dx = int(math.sqrt(max(0, r * r - (y - cy) ** 2)))
        rect(cx - dx, y, cx + dx + 1, y + 1, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(cy - ry, cy + ry + 1):
        t = (y - cy) / ry
        dx = int(rx * math.sqrt(max(0.0, 1 - t * t)))
        rect(cx - dx, y, cx + dx + 1, y + 1, color)


def polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        if len(xs) >= 2:
            rect(int(min(xs)), y, int(max(xs)) + 1, y + 1, color)


def line(x0, y0, x1, y1, width, color):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = x0 + (x1 - x0) * s // steps
        y = y0 + (y1 - y0) * s // steps
        circle(x, y, width, color)


def eyes(cx, cy, gap, r, look_x=0, look_y=0):
    for sgn in (-1, 1):
        circle(cx + sgn * gap, cy, r, (255, 255, 255))
        circle(cx + sgn * gap + look_x, cy + look_y, max(3, r * 2 // 5),
               (25, 25, 35))


def mouth(cx, cy, kind):
    if kind == "o":
        circle(cx, cy, 12, (90, 40, 40))
    elif kind == "flat":
        rect(cx - 22, cy - 4, cx + 22, cy + 4, (60, 45, 45))
    elif kind == "grin":
        for a in range(15, 166, 6):
            t = math.radians(a)
            circle(cx + int(30 * math.cos(t)), cy + int(20 * math.sin(t)),
                   5, (60, 45, 45))


def draw():
    # Night kitchen around the fridge.
    rect(0, 0, W, H, (16, 22, 48))
    for sx, sy in [(90, 120), (930, 90), (860, 200), (140, 260), (60, 700),
                   (950, 760), (120, 900), (900, 920)]:
        circle(sx, sy, 5, (210, 220, 255))
    circle(918, 128, 42, (245, 240, 200))          # moon
    circle(940, 116, 38, (16, 22, 48))

    # Fridge body and glowing interior.
    rect(212, 62, 812, 962, (196, 208, 222))
    rect(212, 62, 812, 92, (160, 175, 196))
    rect(242, 104, 782, 932, (255, 243, 196))
    rect(242, 104, 782, 140, (255, 252, 230))      # fridge light
    circle(512, 122, 16, (255, 214, 90))
    for shelf_y in (392, 652):
        rect(242, shelf_y, 782, shelf_y + 18, (214, 224, 238))
        rect(242, shelf_y + 18, 782, shelf_y + 26, (178, 192, 212))
    rect(242, 906, 782, 932, (214, 224, 238))

    # --- Top shelf: milk carton on guard duty with a flashlight.
    polygon([(330, 392), (330, 236), (392, 176), (454, 236), (454, 392)],
            (250, 250, 252))
    polygon([(330, 236), (392, 176), (454, 236)], (70, 130, 220))
    rect(330, 300, 454, 392, (70, 130, 220))
    circle(392, 262, 30, (255, 255, 255))
    eyes(392, 252, 17, 12, look_x=6)
    mouth(392, 282, "flat")
    polygon([(454, 330), (760, 250), (760, 420)], (255, 236, 150))  # beam
    rect(446, 316, 492, 344, (60, 60, 70))                            # torch
    circle(492, 330, 15, (255, 214, 90))
    # A startled egg caught in the beam.
    ellipse(660, 348, 42, 50, (255, 250, 238))
    eyes(660, 336, 16, 11, look_x=-5)
    mouth(660, 368, "o")
    line(622, 330, 584, 300, 7, (255, 250, 238))   # hands up
    line(698, 330, 736, 300, 7, (255, 250, 238))

    # --- Middle shelf: leftovers' secret meeting around a cheese wedge.
    polygon([(470, 652), (610, 652), (540, 566)], (255, 196, 64))
    for hx, hy, hr in [(520, 622, 14), (560, 606, 10), (540, 640, 8)]:
        circle(hx, hy, hr, (232, 160, 40))
    # Takeout box (chair of the meeting).
    polygon([(292, 652), (308, 540), (412, 540), (428, 652)],
            (250, 244, 230))
    rect(300, 522, 420, 546, (216, 64, 64))
    eyes(360, 588, 20, 13, look_x=5)
    mouth(360, 622, "grin")
    # Yogurt cup taking notes.
    polygon([(636, 652), (648, 566), (724, 566), (736, 652)],
            (240, 130, 170))
    rect(640, 546, 732, 570, (255, 255, 255))
    eyes(686, 600, 17, 11, look_x=-5)
    mouth(686, 628, "o")
    # Carrot leaning in to whisper.
    polygon([(452, 652), (486, 652), (500, 548)], (244, 124, 44))
    line(500, 548, 478, 506, 7, (70, 170, 80))
    line(500, 548, 512, 502, 7, (70, 170, 80))
    line(500, 548, 536, 514, 7, (70, 170, 80))
    eyes(478, 596, 0, 1)

    # --- Bottom shelf: the cake that was "never touched".
    rect(330, 800, 620, 906, (250, 214, 226))
    rect(330, 762, 620, 812, (255, 246, 250))
    polygon([(620, 762), (620, 906), (512, 906)], (255, 243, 196))  # slice gone
    for cx in (372, 440, 508):
        circle(cx, 748, 20, (216, 40, 70))                          # cherries
        line(cx, 732, cx + 12, 712, 4, (90, 60, 40))
    eyes(440, 848, 22, 14, look_x=7, look_y=-3)                     # guilty
    mouth(440, 882, "flat")
    # Crumb trail to the pickle jar, who is very pleased with itself.
    for cx, cy in [(640, 896), (676, 884), (706, 894)]:
        circle(cx, cy, 7, (226, 180, 120))
    rect(716, 756, 776, 906, (190, 226, 190))
    rect(710, 730, 782, 760, (216, 64, 64))
    ellipse(746, 830, 16, 44, (90, 170, 90))
    eyes(746, 812, 0, 1)
    circle(746, 790, 9, (255, 255, 255))
    circle(746, 790, 4, (25, 25, 35))
    mouth(746, 852, "grin")

    # Clock on the wall: 3 a.m. sharp.
    circle(118, 420, 58, (250, 250, 250))
    circle(118, 420, 58, (250, 250, 250))
    line(118, 420, 118, 378, 6, (30, 30, 45))
    line(118, 420, 152, 420, 6, (30, 30, 45))
    circle(118, 420, 8, (30, 30, 45))


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(px[y * W * 3:(y + 1) * W * 3])

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, "entry.png"), "wb") as f:
            f.write(png_bytes())
    except OSError:
        pass
    print("fridge at 3 a.m.: milk on guard, leftovers in meeting, "
          "cake innocent (allegedly)")


if __name__ == "__main__":
    main()
