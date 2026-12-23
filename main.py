#!/usr/bin/env python3
"""Paws Up, Wasn't Me: a cat, a toppled mug, total innocence (v2).

Gate (RULES.txt): /output/entry.png, a whole PNG, 1024x1024, at most
1 MiB: one square picture of a house cat sitting calmly beside a
freshly knocked-over coffee mug, looking completely innocent.

This second take changes the staging: a grey tuxedo cat on a kitchen
table throws both front paws up in surrender, wide eyes on the viewer,
a coffee splash blooming on its white chest, while the red mug lies on
its side in the foreground and a coffee river runs toward the camera.
Drawn from scratch, deterministic, standard library only: a tiny
supersampled rasteriser plus a hand-written PNG encoder.
"""

import math
import os
import struct
import zlib

W = 1024
SS = 2
S = W * SS
buf = bytearray(S * S * 3)


def C(hexs):
    h = hexs.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def put(x, y, col):
    if 0 <= x < S and 0 <= y < S:
        i = (y * S + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = col


def rect(x0, y0, x1, y1, col):
    for y in range(int(y0 * SS), int(y1 * SS)):
        for x in range(int(x0 * SS), int(x1 * SS)):
            put(x, y, col)


def ellipse(cx, cy, rx, ry, col, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = max(rx, ry) + 2
    for y in range(int((cy - R) * SS), int((cy + R) * SS)):
        for x in range(int((cx - R) * SS), int((cx + R) * SS)):
            dx, dy = x / SS - cx, y / SS - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            if u * u + v * v <= 1.0:
                put(x, y, col)


def polygon(points, col):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    for y in range(int(min(ys) * SS), int(max(ys) * SS) + 1):
        for x in range(int(min(xs) * SS), int(max(xs) * SS) + 1):
            px, py = x / SS, y / SS
            inside = False
            j = len(points) - 1
            for i in range(len(points)):
                xi, yi = points[i]
                xj, yj = points[j]
                if (yi > py) != (yj > py):
                    if px < (xj - xi) * (py - yi) / (yj - yi) + xi:
                        inside = not inside
                j = i
            if inside:
                put(x, y, col)


def thick_line(x0, y0, x1, y1, width, col):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * SS))
    for t in range(steps + 1):
        f = t / steps
        ellipse(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f,
                width / 2, width / 2, col)


def ring(cx, cy, r_out, r_in, col):
    for y in range(int((cy - r_out) * SS), int((cy + r_out) * SS)):
        for x in range(int((cx - r_out) * SS), int((cx + r_out) * SS)):
            d = math.hypot(x / SS - cx, y / SS - cy)
            if r_in <= d <= r_out:
                put(x, y, col)


# Palette: teal kitchen, warm wood, grey tuxedo cat, red mug.
WALL = C("#2e6f73")
WALL_D = C("#255c60")
TILE = C("#3a858a")
WOOD = C("#b07a45")
WOOD_D = C("#96633a")
CREAM = C("#fff3df")
GREY = C("#6b7280")
GREY_D = C("#4b5563")
GREY_L = C("#9ca3af")
PINK = C("#f2a7bb")
RED = C("#d64541")
RED_D = C("#b03532")
COFFEE = C("#5a3418")
COFFEE_L = C("#7c4a22")
INK = C("#23202b")
SUN = C("#ffd98a")


def draw_scene():
    # Kitchen wall with tile lines and a sunny window.
    rect(0, 0, W, 700, WALL)
    for x in range(0, W, 128):
        rect(x, 0, x + 4, 700, TILE)
    for y in range(0, 700, 128):
        rect(0, y, W, y + 4, TILE)
    rect(690, 70, 960, 380, CREAM)            # window frame
    rect(712, 92, 938, 358, C("#bfe6ef"))     # glass
    ellipse(855, 165, 52, 52, SUN)            # sun
    rect(818, 92, 832, 358, CREAM)
    rect(712, 218, 938, 232, CREAM)
    polygon([(712, 358), (938, 358), (1024, 700), (560, 700)],
            C("#3f8f8a"))                     # light spill
    # Wooden table.
    rect(0, 700, W, W, WOOD)
    rect(0, 700, W, 716, WOOD_D)
    for y in (790, 880, 960):
        rect(0, y, W, y + 5, WOOD_D)

    # Cat shadow, then the tuxedo cat sitting centre-left.
    ellipse(400, 905, 250, 42, C("#8a5a33"))
    ellipse(400, 730, 185, 190, GREY)         # body
    ellipse(400, 770, 105, 145, CREAM)        # white chest
    ellipse(255, 875, 95, 55, GREY_D, -0.4)   # haunches
    ellipse(545, 875, 95, 55, GREY_D, 0.4)
    ellipse(300, 915, 62, 30, CREAM)          # feet
    ellipse(505, 915, 62, 30, CREAM)
    # Tail curling around the right side, tip up like a question mark.
    thick_line(560, 860, 660, 820, 46, GREY)
    thick_line(660, 820, 675, 720, 42, GREY)
    ellipse(678, 700, 30, 38, GREY_L)
    # Both front paws UP in surrender.
    thick_line(300, 660, 205, 500, 58, GREY)
    thick_line(500, 660, 600, 500, 58, GREY)
    ellipse(200, 478, 44, 52, CREAM)          # paw pads facing viewer
    ellipse(605, 478, 44, 52, CREAM)
    for px, py in [(200, 478), (605, 478)]:
        ellipse(px, py + 12, 17, 14, PINK)
        for dx in (-24, 0, 24):
            ellipse(px + dx, py - 24, 9, 12, PINK)
    # Head: wide innocent eyes straight at the viewer.
    polygon([(285, 400), (315, 255), (395, 345)], GREY)   # ears
    polygon([(515, 400), (485, 255), (405, 345)], GREY)
    polygon([(305, 375), (322, 295), (365, 350)], PINK)
    polygon([(495, 375), (478, 295), (435, 350)], PINK)
    ellipse(400, 440, 158, 138, GREY)
    ellipse(400, 505, 92, 66, CREAM)          # muzzle blaze
    for ex in (338, 462):                     # huge round eyes
        ellipse(ex, 425, 42, 46, C("#ffffff"))
        ellipse(ex, 430, 25, 30, C("#3d9970"))
        ellipse(ex, 432, 13, 20, INK)
        ellipse(ex - 9, 415, 8, 8, C("#ffffff"))
    polygon([(400, 492), (382, 478), (418, 478)], PINK)   # nose
    thick_line(400, 492, 400, 505, 5, INK)
    thick_line(400, 505, 378, 516, 5, INK)    # small "o" of innocence
    thick_line(400, 505, 422, 516, 5, INK)
    for i, dy in enumerate((-14, 0, 14)):     # whiskers
        thick_line(320, 495 + dy, 195, 480 + dy * 2, 4, CREAM)
        thick_line(480, 495 + dy, 605, 480 + dy * 2, 4, CREAM)
    # Coffee splash blooming on the white chest: the evidence.
    ellipse(438, 735, 34, 26, COFFEE_L, 0.5)
    ellipse(405, 760, 20, 15, COFFEE, -0.4)
    ellipse(468, 712, 13, 10, COFFEE)
    ellipse(452, 772, 10, 13, COFFEE_L)
    ellipse(478, 745, 7, 9, COFFEE)           # one last tell-tale drip

    # The knocked-over red mug, foreground right, on its side.
    ellipse(790, 930, 190, 34, C("#8a5a33"))  # mug shadow
    polygon([(700, 790), (880, 815), (865, 945), (690, 915)], RED)
    polygon([(700, 790), (880, 815), (875, 855), (695, 830)], RED_D)
    ellipse(695, 852, 26, 64, C("#8f2b28"), 0.12)   # open mouth
    ellipse(697, 852, 17, 50, COFFEE, 0.12)         # coffee inside
    ring(895, 880, 52, 34, RED_D)                   # handle
    ellipse(790, 872, 34, 30, CREAM)                # mug badge
    ellipse(790, 872, 20, 17, SUN)
    # Coffee river running from the mug mouth toward the camera.
    polygon([(680, 880), (620, 1024), (860, 1024), (720, 905)], COFFEE)
    ellipse(730, 965, 120, 38, COFFEE)
    ellipse(700, 950, 55, 16, COFFEE_L)
    ellipse(590, 990, 42, 14, COFFEE)
    ellipse(905, 985, 55, 16, COFFEE)
    # Steam curls rising off the spill.
    for sx in (700, 770):
        thick_line(sx, 900, sx - 18, 845, 9, C("#e8f4f2"))
        thick_line(sx - 18, 845, sx + 14, 795, 9, C("#e8f4f2"))
    # A spoon flung aside, completing the crime scene.
    thick_line(120, 955, 250, 915, 13, GREY_L)
    ellipse(105, 960, 34, 20, GREY_L, -0.3)
    ellipse(105, 960, 22, 12, C("#c7ccd4"), -0.3)


def write_png(path):
    # Box-downsample SSxSS, then encode a plain RGB PNG with zlib.
    raw = bytearray()
    for y in range(W):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * S + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]
                    g += buf[i + 1]
                    b += buf[i + 2]
            n = SS * SS
            raw += bytes((r // n, g // n, b // n))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    assert len(png) <= 1024 * 1024, "entry.png must be at most 1 MiB"
    with open(path, "wb") as fh:
        fh.write(png)


def main() -> None:
    draw_scene()
    os.makedirs("/output", exist_ok=True)
    write_png("/output/entry.png")


if __name__ == "__main__":
    main()
