#!/usr/bin/env python3
"""One Image: A Friendly Robot Trying to Bake Bread.

Draws a single 1024x1024 family-friendly picture entirely in code:
a tiny, earnest kitchen robot dusted in flour, proudly presenting a
hilariously lopsided loaf of sourdough bread that is bigger than it is.

Standard library only. Shapes are ellipses, polygons, thick lines and
Bezier strokes on an RGB canvas rendered at 2x and box-downsampled for
smooth edges; the PNG is written by a hand-rolled encoder (zlib+struct).
No photo, no vendored image, no Pillow, no text in the picture.
"""

import math
import os
import random
import struct
import zlib

SIZE = 1024
S = 2  # supersampling factor
W = SIZE * S
H = SIZE * S
canvas = bytearray(W * H * 3)

# palette
INK = (74, 48, 38)
WALL_TOP = (250, 236, 205)
WALL_BOT = (243, 214, 168)
TILE = (238, 205, 155)
WINDOW = (178, 222, 235)
SUN = (255, 205, 84)
HILL = (140, 199, 143)
COUNTER_TOP = (196, 138, 84)
COUNTER = (156, 102, 60)
COUNTER_DARK = (124, 78, 45)
TEAL = (64, 165, 164)
TEAL_DARK = (38, 116, 120)
TEAL_LIGHT = (139, 216, 208)
FACE = (255, 243, 222)
CHEEK = (255, 166, 158)
ORANGE = (244, 141, 64)
RED = (219, 76, 74)
APRON = (255, 251, 240)
APRON_SHADE = (238, 226, 205)
CRUST = (190, 108, 42)
CRUST_LIGHT = (226, 152, 66)
CRUST_PALE = (244, 188, 106)
SCORE = (252, 231, 190)
FLOUR = (255, 253, 247)
FLOUR_SHADE = (232, 222, 205)
BOARD = (146, 96, 58)
BOARD_TOP = (182, 128, 80)
STEAM = (196, 216, 224)
SPARK = (255, 196, 64)
PINK = (244, 130, 160)


def span(y, x0, x1, color):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(x0))
    x1 = min(W - 1, int(x1))
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    canvas[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, color):
    for y in range(int(y0 * S), int(y1 * S) + 1):
        span(y, x0 * S, x1 * S, color)


def ellipse(cx, cy, rx, ry, color):
    cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        dx = rx * math.sqrt(1 - t * t)
        span(y, cx - dx, cx + dx, color)


def rrect(x0, y0, x1, y1, r, color):
    for yy in range(int(y0 * S), int(y1 * S) + 1):
        y = yy / S
        inset = 0
        if y < y0 + r:
            d = (y0 + r) - y
            inset = r - math.sqrt(max(0.0, r * r - d * d))
        elif y > y1 - r:
            d = y - (y1 - r)
            inset = r - math.sqrt(max(0.0, r * r - d * d))
        span(yy, (x0 + inset) * S, (x1 - inset) * S, color)


def poly(points, color):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            span(yy, xs[i] * S, xs[i + 1] * S, color)


def thick_line(p, q, width, color):
    dist = math.hypot(q[0] - p[0], q[1] - p[1])
    steps = max(1, int(dist / 3))
    for i in range(steps + 1):
        t = i / steps
        ellipse(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t,
                width / 2, width / 2, color)


def stroke(points, width, color, close=False):
    pts = list(points) + ([points[0]] if close else [])
    for a, b in zip(pts, pts[1:]):
        thick_line(a, b, width, color)


def bezier(p0, p1, p2, p3, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((
            u ** 3 * p0[0] + 3 * u * u * t * p1[0]
            + 3 * u * t * t * p2[0] + t ** 3 * p3[0],
            u ** 3 * p0[1] + 3 * u * u * t * p1[1]
            + 3 * u * t * t * p2[1] + t ** 3 * p3[1],
        ))
    return out


def curve(p0, p1, p2, p3, width, color):
    stroke(bezier(p0, p1, p2, p3), width, color)


def outlined_ellipse(cx, cy, rx, ry, fill, width=7, outline=INK):
    ellipse(cx, cy, rx + width / 2, ry + width / 2, outline)
    ellipse(cx, cy, rx, ry, fill)


def sparkle(cx, cy, r, color=SPARK):
    poly([(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
          (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
          (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
          (cx - r * 0.28, cy - r * 0.28)], color)


def heart(cx, cy, r, color=PINK):
    ellipse(cx - r * 0.52, cy - r * 0.25, r * 0.58, r * 0.58, color)
    ellipse(cx + r * 0.52, cy - r * 0.25, r * 0.58, r * 0.58, color)
    poly([(cx - r * 1.02, cy - r * 0.05), (cx + r * 1.02, cy - r * 0.05),
          (cx, cy + r * 1.25)], color)


def puff(cx, cy, r):
    for dx, dy, rr in ((-0.8, 0.25, 0.62), (0, -0.25, 0.85), (0.8, 0.25, 0.62),
                       (-0.35, 0.45, 0.6), (0.4, 0.45, 0.6)):
        ellipse(cx + dx * r, cy + dy * r, rr * r + 4, rr * r * 0.8 + 4, FLOUR_SHADE)
    for dx, dy, rr in ((-0.8, 0.25, 0.62), (0, -0.25, 0.85), (0.8, 0.25, 0.62),
                       (-0.35, 0.45, 0.6), (0.4, 0.45, 0.6)):
        ellipse(cx + dx * r, cy + dy * r, rr * r, rr * r * 0.8, FLOUR)


def background():
    for yy in range(H):
        t = yy / H
        color = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                      for i in range(3))
        span(yy, 0, W - 1, color)
    # faint kitchen tiles
    for x in range(64, SIZE, 128):
        rect(x, 0, x + 3, 792, TILE)
    for y in range(96, 792, 128):
        rect(0, y, SIZE, y + 3, TILE)
    # arched window, upper left
    rrect(56, 84, 252, 330, 92, INK)
    rrect(66, 94, 242, 320, 84, WINDOW)
    ellipse(196, 150, 34, 34, SUN)
    poly([(86, 312), (86, 292), (112, 268), (150, 286), (186, 268),
          (226, 294), (226, 312)], HILL)
    poly([(150, 312), (194, 284), (226, 300), (226, 312)],
         (116, 184, 126))
    rect(148, 94, 158, 320, INK)
    rect(66, 212, 242, 222, INK)
    # bunting across the top right
    curve((560, 18), (700, 78), (860, 78), (1010, 14), 5, INK)
    flags = [RED, SPARK, TEAL, PINK, ORANGE]
    for i, fx in enumerate(range(610, 990, 76)):
        fy = 44 + int(26 * math.sin((fx - 560) / 450 * math.pi))
        poly([(fx, fy), (fx + 44, fy - 4), (fx + 22, fy + 48)], flags[i % 5])
    # counter
    poly([(0, 792), (SIZE, 792), (SIZE, SIZE), (0, SIZE)], COUNTER)
    poly([(0, 792), (SIZE, 792), (SIZE, 842), (0, 842)], COUNTER_TOP)
    rect(0, 842, SIZE, 854, COUNTER_DARK)
    for x in range(90, SIZE, 170):
        rect(x, 866, x + 5, SIZE, COUNTER_DARK)
    ellipse(512, 806, 470, 26, (210, 156, 102))


def flour_scatter(rng):
    # flour piles and footprints on the counter
    for cx, cy, rx in ((150, 826, 74), (520, 838, 96), (880, 824, 80)):
        ellipse(cx, cy, rx, 17, FLOUR_SHADE)
        ellipse(cx, cy - 5, rx * 0.86, 15, FLOUR)
    for cx, cy in ((430, 818), (492, 830)):
        ellipse(cx, cy, 15, 7, FLOUR)
        for toe in (-11, 0, 11):
            ellipse(cx + toe, cy - 10, 4, 4, FLOUR)


def robot(rng):
    # legs and shoes, standing proudly on the counter
    thick_line((262, 706), (252, 776), 30, INK)
    thick_line((262, 706), (252, 776), 20, TEAL_DARK)
    thick_line((342, 706), (356, 776), 30, INK)
    thick_line((342, 706), (356, 776), 20, TEAL_DARK)
    outlined_ellipse(240, 788, 46, 20, RED)
    outlined_ellipse(368, 788, 46, 20, RED)
    ellipse(226, 780, 20, 6, FLOUR)
    ellipse(354, 780, 20, 6, FLOUR)
    # waving left arm (behind body), thumb up
    thick_line((228, 566), (146, 486), 40, INK)
    thick_line((228, 566), (146, 486), 29, TEAL)
    outlined_ellipse(138, 472, 30, 32, TEAL_LIGHT)
    thick_line((126, 452), (112, 416), 24, INK)
    thick_line((126, 452), (112, 416), 15, TEAL_LIGHT)
    stroke([(120, 462), (150, 458)], 5, TEAL_DARK)
    # body
    rrect(208, 498, 396, 730, 58, INK)
    rrect(216, 506, 388, 722, 52, TEAL)
    ellipse(258, 560, 34, 72, TEAL_LIGHT)
    # apron
    poly([(252, 532), (352, 532), (372, 714), (232, 714)], INK)
    poly([(258, 540), (346, 540), (364, 706), (240, 706)], APRON)
    poly([(258, 540), (346, 540), (350, 596), (254, 596)], APRON_SHADE)
    thick_line((262, 536), (246, 500), 13, RED)
    thick_line((342, 536), (358, 500), 13, RED)
    heart(302, 566, 17, RED)
    # pocket with a wheat sprig
    rrect(272, 638, 334, 694, 12, APRON_SHADE)
    stroke([(303, 688), (303, 652)], 5, ORANGE)
    for dy in (0, 12, 24):
        thick_line((303, 660 + dy), (288, 648 + dy), 6, ORANGE)
        thick_line((303, 660 + dy), (318, 648 + dy), 6, ORANGE)
    # flour handprint smudged on the apron
    ellipse(262, 624, 17, 20, FLOUR_SHADE)
    for dx, dy in ((-16, -22), (-6, -28), (5, -28), (15, -20)):
        ellipse(262 + dx, 624 + dy, 6, 10, FLOUR_SHADE)
    # neck and red scarf
    rect(282, 478, 322, 512, TEAL_DARK)
    poly([(252, 500), (352, 500), (302, 548)], INK)
    poly([(260, 502), (344, 502), (302, 540)], RED)
    # ear dials
    outlined_ellipse(188, 402, 27, 34, ORANGE)
    outlined_ellipse(416, 402, 27, 34, ORANGE)
    ellipse(188, 402, 11, 15, SUN)
    ellipse(416, 402, 11, 15, SUN)
    # head
    rrect(192, 292, 412, 492, 66, INK)
    rrect(200, 300, 404, 484, 60, TEAL)
    rrect(222, 322, 382, 466, 48, FACE)
    ellipse(248, 356, 26, 52, (255, 250, 236))
    # flour dusted over one side of the head
    ellipse(382, 330, 30, 20, FLOUR)
    ellipse(398, 362, 18, 26, FLOUR)
    ellipse(356, 316, 22, 12, FLOUR)
    for _ in range(26):
        ellipse(rng.uniform(330, 402), rng.uniform(304, 386),
                rng.uniform(2, 6), rng.uniform(2, 5), FLOUR)
    # eyes, gazing up at the loaf
    for cx in (272, 340):
        outlined_ellipse(cx, 392, 27, 34, (255, 255, 255), width=5)
        ellipse(cx + 9, 382, 14, 18, (43, 36, 48))
        ellipse(cx + 14, 374, 5, 6, (255, 255, 255))
    curve((244, 348), (262, 334), (288, 334), (300, 346), 8, INK)
    curve((316, 344), (334, 330), (360, 332), (370, 344), 8, INK)
    ellipse(306, 414, 9, 7, ORANGE)
    # open, delighted smile
    poly([(276, 436), (336, 436), (322, 462), (306, 468), (290, 462)],
         (122, 52, 52))
    ellipse(306, 458, 17, 8, PINK)
    curve((272, 434), (292, 464), (322, 464), (340, 432), 7, INK)
    ellipse(240, 438, 22, 13, CHEEK)
    ellipse(372, 438, 22, 13, CHEEK)
    ellipse(374, 424, 13, 8, FLOUR)  # flour smudge on the cheek
    # tilted chef hat
    for cx, cy, rx, ry in ((238, 262, 56, 48), (306, 228, 68, 58),
                           (372, 258, 54, 46), (272, 282, 52, 36),
                           (340, 282, 52, 36)):
        ellipse(cx + 5, cy + 6, rx, ry, INK)
    for cx, cy, rx, ry in ((238, 262, 56, 48), (306, 228, 68, 58),
                           (372, 258, 54, 46), (272, 282, 52, 36),
                           (340, 282, 52, 36)):
        ellipse(cx, cy, rx, ry, FLOUR)
    ellipse(282, 216, 34, 24, (255, 255, 255))
    poly([(222, 292), (392, 276), (396, 318), (226, 334)], INK)
    poly([(230, 296), (386, 281), (389, 310), (233, 325)], APRON)
    ellipse(368, 292, 20, 10, FLOUR_SHADE)
    # presenting arms reaching to the board (drawn before the loaf)
    thick_line((382, 566), (516, 592), 42, INK)
    thick_line((382, 566), (516, 592), 30, TEAL)
    thick_line((376, 626), (498, 628), 42, INK)
    thick_line((376, 626), (498, 628), 30, TEAL_DARK)
    for _ in range(18):  # flour speckles on the arms
        t = rng.random()
        ellipse(390 + 120 * t, 566 + 24 * t + rng.uniform(-12, 12),
                rng.uniform(2, 6), rng.uniform(2, 5), FLOUR)


def loaf(rng):
    # wooden board the robot is holding up
    ellipse(676, 600, 282, 44, INK)
    ellipse(676, 594, 276, 40, BOARD)
    ellipse(676, 588, 262, 34, BOARD_TOP)
    curve((452, 588), (580, 612), (780, 612), (902, 586), 5, BOARD)
    # the hilariously lopsided loaf: tall proud dome on the left,
    # sagging droopy lobe melting down on the right
    outline = []
    outline += bezier((470, 574), (428, 470), (438, 352), (540, 268))
    outline += bezier((540, 268), (606, 206), (700, 220), (766, 306))
    outline += bezier((766, 306), (862, 372), (958, 470), (930, 556))
    outline += bezier((930, 556), (914, 600), (820, 588), (726, 582))
    outline += bezier((726, 582), (620, 590), (520, 592), (470, 574))
    poly(outline, INK)
    inner = [(676 + (x - 676) * 0.965, 420 + (y - 420) * 0.955 - 4)
             for x, y in outline]
    poly(inner, CRUST)
    inner2 = [(660 + (x - 660) * 0.90, 408 + (y - 408) * 0.88 - 6)
              for x, y in outline]
    poly(inner2, CRUST_LIGHT)
    # golden dome highlight and a bubble bump that got away
    ellipse(588, 318, 118, 66, CRUST_PALE)
    outlined_ellipse(806, 318, 44, 38, CRUST_LIGHT)
    ellipse(792, 302, 20, 14, CRUST_PALE)
    curve((772, 330), (796, 344), (826, 342), (844, 326), 6, CRUST)
    # droopy lobe shading and a sleepy crack
    ellipse(862, 486, 52, 62, CRUST)
    ellipse(846, 462, 34, 44, CRUST_LIGHT)
    curve((812, 430), (848, 452), (856, 492), (838, 524), 7, CRUST)
    # sourdough scoring slashes, opening pale
    for p0, p1, p2, p3 in (
            ((512, 392), (566, 330), (626, 300), (686, 296)),
            ((528, 452), (592, 392), (656, 362), (720, 360)),
            ((566, 512), (632, 458), (696, 432), (756, 434))):
        curve((p0[0], p0[1] + 9), (p1[0], p1[1] + 9),
              (p2[0], p2[1] + 9), (p3[0], p3[1] + 9), 17, CRUST)
        curve(p0, p1, p2, p3, 15, SCORE)
    # flour dusting across the top
    ellipse(560, 282, 56, 15, FLOUR)
    ellipse(656, 262, 44, 12, FLOUR)
    ellipse(498, 332, 26, 13, FLOUR)
    for _ in range(90):
        x = rng.uniform(462, 880)
        y = rng.uniform(238, 430)
        if ((x - 664) / 236) ** 2 + ((y - 400) / 176) ** 2 < 0.92:
            ellipse(x, y, rng.uniform(2, 7), rng.uniform(2, 5), FLOUR)
    # a tiny victory flag planted in the dome, because of course
    thick_line((618, 252), (618, 168), 9, INK)
    thick_line((618, 252), (618, 168), 5, BOARD)
    poly([(618, 168), (682, 184), (618, 204)], INK)
    poly([(622, 174), (670, 185), (622, 198)], RED)
    ellipse(618, 164, 9, 9, SPARK)
    # hands gripping the board edge, in front
    outlined_ellipse(522, 600, 30, 26, TEAL_LIGHT)
    outlined_ellipse(500, 634, 28, 24, TEAL_LIGHT)
    stroke([(506, 590), (532, 588)], 5, TEAL_DARK)
    stroke([(486, 626), (510, 624)], 5, TEAL_DARK)
    ellipse(516, 588, 14, 8, FLOUR)


def foreground(rng):
    # steam curls and a proud little heart above the loaf
    for cx, top in ((560, 196), (676, 172), (786, 200)):
        curve((cx, top + 44), (cx - 30, top + 26), (cx + 30, top + 16),
              (cx - 6, top - 16), 13, STEAM)
    heart(676, 128, 26)
    sparkle(452, 210, 30)
    sparkle(934, 300, 26)
    sparkle(140, 372, 22)
    sparkle(958, 640, 20)
    sparkle(420, 128, 18)
    # flour puffs escaping at the board ends
    puff(408, 648, 40)
    puff(946, 626, 38)
    puff(664, 652, 32)
    # flour sack, bottom right (no lettering, just a wheat sprig)
    poly([(856, 716), (956, 716), (972, 832), (840, 832)], INK)
    poly([(864, 724), (948, 724), (962, 824), (850, 824)], (232, 205, 164))
    poly([(856, 716), (956, 716), (950, 748), (862, 748)], (206, 172, 124))
    ellipse(906, 714, 56, 18, FLOUR)
    stroke([(906, 812), (906, 764)], 6, ORANGE)
    for dy in (0, 14, 28):
        thick_line((906, 776 + dy), (886, 762 + dy), 7, ORANGE)
        thick_line((906, 776 + dy), (926, 762 + dy), 7, ORANGE)
    # rolling pin resting on the counter
    thick_line((548, 902), (788, 902), 46, INK)
    thick_line((548, 902), (788, 902), 36, (222, 178, 124))
    thick_line((500, 902), (548, 902), 22, INK)
    thick_line((500, 902), (548, 902), 14, BOARD)
    thick_line((788, 902), (836, 902), 22, INK)
    thick_line((788, 902), (836, 902), 14, BOARD)
    ellipse(640, 892, 66, 10, FLOUR)
    # stray flour dots in the air
    for _ in range(70):
        ellipse(rng.uniform(90, 960), rng.uniform(150, 760),
                rng.uniform(2, 5), rng.uniform(2, 4), FLOUR)


def downsample():
    out = bytearray(SIZE * SIZE * 3)
    for y in range(SIZE):
        r0 = (2 * y) * W * 3
        r1 = (2 * y + 1) * W * 3
        o = y * SIZE * 3
        for x in range(SIZE):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            j = o + 3 * x
            out[j] = (canvas[i0] + canvas[i0 + 3] + canvas[i1] + canvas[i1 + 3]) >> 2
            out[j + 1] = (canvas[i0 + 1] + canvas[i0 + 4]
                          + canvas[i1 + 1] + canvas[i1 + 4]) >> 2
            out[j + 2] = (canvas[i0 + 2] + canvas[i0 + 5]
                          + canvas[i1 + 2] + canvas[i1 + 5]) >> 2
    return out


def write_png(path, rgb):
    raw = bytearray()
    stride = SIZE * 3
    for y in range(SIZE):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    rng = random.Random(20261220)
    background()
    flour_scatter(rng)
    robot(rng)
    loaf(rng)
    foreground(rng)
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, "entry.png")
        write_png(path, downsample())
    except OSError:
        path = os.path.join(os.getcwd(), "entry.png")
        write_png(path, downsample())
    print(path)


if __name__ == "__main__":
    main()
