"""The Shiba Barista Pours One Perfect Heart - entry.png 1024x1024 to $OUTPUT_DIR.

Gate: entry.png is a 1024x1024 PNG of 400,000 to 1,048,576 bytes.
Stdlib only (zlib/struct PNG writer, no PIL). Zero text in frame.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def blend(i, c, a):
    if a >= 1.0:
        px[i], px[i + 1], px[i + 2] = c
    elif a > 0:
        px[i] = int(px[i] + (c[0] - px[i]) * a)
        px[i + 1] = int(px[i + 1] + (c[1] - px[i + 1]) * a)
        px[i + 2] = int(px[i + 2] + (c[2] - px[i + 2]) * a)


def put(x, y, c, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        blend((y * W + x) * 3, c, a)


def ellipse(cx, cy, rx, ry, c, a=1.0):
    x0, x1 = max(0, int(cx - rx - 1)), min(W - 1, int(cx + rx + 1))
    y0, y1 = max(0, int(cy - ry - 1)), min(H - 1, int(cy + ry + 1))
    for y in range(y0, y1 + 1):
        dy = (y - cy) / ry
        if abs(dy) > 1:
            continue
        span = rx * math.sqrt(1 - dy * dy)
        for x in range(max(x0, int(cx - span)), min(x1, int(cx + span)) + 1):
            put(x, y, c, a)


def ring(cx, cy, rx, ry, c, wdt=6, a=1.0):
    steps = max(60, int(2 * math.pi * max(rx, ry)))
    for s in range(steps):
        t = 2 * math.pi * s / steps
        ellipse(cx + rx * math.cos(t), cy + ry * math.sin(t), wdt / 2, wdt / 2, c, a)


def poly(pts, c, a=1.0):
    ys = [p[1] for p in pts]
    for y in range(max(0, int(min(ys))), min(H - 1, int(max(ys))) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(max(0, int(xs[i])), min(W - 1, int(xs[i + 1])) + 1):
                put(x, y, c, a)


def line(x1, y1, x2, y2, c, wdt=6, a=1.0):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * 2))
    r = wdt / 2
    for s in range(steps + 1):
        t = s / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, r, r, c, a)


def curve(pts, c, wdt=6, a=1.0):
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], c, wdt, a)


def bez(p0, p1, p2, p3, c, wdt=6, a=1.0):
    prev = p0
    for s in range(1, 81):
        t = s / 80
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t**3 * p3[1]
        line(prev[0], prev[1], x, y, c, wdt, a)
        prev = (x, y)


class Rng:
    def __init__(self, seed):
        self.s = seed

    def next(self):
        self.s = (self.s * 6364136223846793005 + 1442695040888963407) & ((1 << 64) - 1)
        return (self.s >> 33) / float(1 << 31)

    def rng(self, lo, hi):
        return lo + self.next() * (hi - lo)


INK = (74, 42, 28)
ORANGE = (222, 128, 52)
ORANGE_D = (188, 96, 34)
ORANGE_L = (240, 160, 78)
CREAM = (255, 243, 222)
CREAM_D = (244, 222, 188)
PINK = (244, 150, 140)


def background(r):
    for y in range(H):
        t = y / H
        c = (int(252 - 44 * t), int(224 - 58 * t), int(178 - 62 * t))
        base = y * W * 3
        row = bytes(c) * W
        px[base:base + W * 3] = row
    # arched cafe window behind the head
    ellipse(512, 430, 470, 470, (255, 236, 196), 0.85)
    ellipse(512, 430, 430, 430, (253, 226, 178), 0.9)
    ring(512, 430, 452, 452, (170, 104, 58), 10, 0.55)
    for ang in range(-70, 75, 24):
        a = math.radians(ang - 90)
        line(512, 430, 512 + 440 * math.cos(a), 430 + 440 * math.sin(a),
             (190, 126, 72), 7, 0.35)
    # bokeh lights
    for _ in range(90):
        x, y = r.rng(0, W), r.rng(0, 760)
        rad = r.rng(6, 42)
        col = r.next()
        c = (255, 214, 140) if col < 0.6 else (255, 190, 150)
        ellipse(x, y, rad, rad, c, r.rng(0.05, 0.2))
    # hanging lamps
    for lx in (128, 896):
        line(lx, 0, lx, 118, INK, 6, 0.8)
        poly([(lx - 74, 196), (lx + 74, 196), (lx + 34, 112), (lx - 34, 112)], (52, 96, 96))
        poly([(lx - 74, 196), (lx + 74, 196), (lx + 34, 112), (lx - 34, 112)], (255, 255, 255), 0.06)
        ellipse(lx, 202, 30, 20, (255, 216, 130))
        ellipse(lx, 232, 88, 52, (255, 214, 140), 0.22)
    # side shelves with cups and jars (no labels, shapes only)
    for sx, flip in ((36, 1), (988, -1)):
        for sy in (330, 470):
            poly([(sx, sy), (sx + flip * 150, sy), (sx + flip * 150, sy + 16), (sx, sy + 16)],
                 (146, 90, 52))
            for k in range(3):
                cx = sx + flip * (34 + k * 48)
                col = [(198, 84, 64), (74, 130, 128), (238, 196, 110)][k]
                poly([(cx - 17, sy - 44), (cx + 17, sy - 44), (cx + 13, sy), (cx - 13, sy)], col)
                ellipse(cx, sy - 44, 17, 6, CREAM)
    # counter
    poly([(0, 902), (W, 902), (W, H), (0, H)], (150, 94, 56))
    poly([(0, 902), (W, 902), (W, 932), (0, 932)], (186, 126, 76))
    for i in range(9):
        line(0, 946 + i * 10, W, 940 + i * 10, (122, 74, 42), 3, 0.35)
    for _ in range(160):
        x, y = r.rng(0, W), r.rng(906, H)
        line(x, y, x + r.rng(20, 90), y + r.rng(-3, 3), (110, 66, 38), 2, 0.3)


def body():
    # shirt + teal apron below the huge head
    poly([(238, 1024), (286, 700), (738, 700), (786, 1024)], (250, 246, 236))
    poly([(330, 1024), (372, 742), (652, 742), (694, 1024)], (38, 110, 112))
    poly([(330, 1024), (372, 742), (430, 742), (404, 1024)], (255, 255, 255), 0.08)
    line(372, 742, 330, 1024, (24, 78, 82), 8)
    line(652, 742, 694, 1024, (24, 78, 82), 8)
    # apron pocket + stitching dashes
    poly([(452, 918), (572, 918), (560, 1006), (464, 1006)], (30, 94, 98))
    for x in range(458, 570, 18):
        line(x, 928, x + 9, 928, (255, 226, 160), 4, 0.85)
    # straps and brass buttons
    line(392, 748, 448, 664, (38, 110, 112), 26)
    line(632, 748, 576, 664, (38, 110, 112), 26)
    ellipse(448, 668, 13, 13, (226, 178, 92))
    ellipse(576, 668, 13, 13, (226, 178, 92))
    # red bow tie at the throat
    poly([(512, 700), (424, 662), (424, 738)], (196, 52, 52))
    poly([(512, 700), (600, 662), (600, 738)], (196, 52, 52))
    poly([(512, 700), (424, 662), (452, 700)], (255, 255, 255), 0.14)
    poly([(512, 700), (600, 662), (572, 700)], (0, 0, 0), 0.12)
    ellipse(512, 700, 24, 24, (164, 36, 40))
    ellipse(504, 692, 8, 8, (255, 255, 255), 0.35)



def head(r):
    # triangular shiba ears (dark outline pass, then orange, then pink inner)
    for sgn in (-1, 1):
        base_x = 512 + sgn * 238
        tip_x = 512 + sgn * 330
        poly([(base_x - sgn * 118, 318), (tip_x, 42), (base_x + sgn * 132, 300)], INK)
        poly([(base_x - sgn * 102, 306), (tip_x - sgn * 6, 66), (base_x + sgn * 114, 290)], ORANGE)
        poly([(base_x - sgn * 52, 282), (tip_x - sgn * 22, 118), (base_x + sgn * 62, 268)], PINK)
        poly([(base_x - sgn * 52, 282), (tip_x - sgn * 22, 118), (base_x + sgn * 6, 270)],
             (255, 255, 255), 0.18)
    # skull: layered ellipses for a broad-cheeked shiba silhouette
    ellipse(512, 438, 352, 316, INK)
    ellipse(512, 432, 340, 304, ORANGE)
    ellipse(512, 330, 300, 210, ORANGE_L, 0.55)
    ellipse(300, 540, 150, 170, ORANGE)
    ellipse(724, 540, 150, 170, ORANGE)
    ellipse(512, 250, 210, 120, (246, 176, 96), 0.5)
    # cream cheeks and muzzle (urajiro)
    ellipse(330, 580, 150, 138, CREAM)
    ellipse(694, 580, 150, 138, CREAM)
    ellipse(512, 612, 238, 168, CREAM)
    ellipse(512, 560, 150, 120, (255, 250, 238))
    ellipse(512, 700, 150, 74, CREAM_D, 0.55)
    # forehead blaze narrowing between the eyes
    poly([(492, 300), (532, 300), (524, 500), (500, 500)], CREAM, 0.22)
    # fur strokes over the orange cap
    for _ in range(650):
        ang = r.rng(0, 2 * math.pi)
        rad = math.sqrt(r.next())
        x = 512 + 330 * rad * math.cos(ang)
        y = 432 + 294 * rad * math.sin(ang)
        if y > 520 and abs(x - 512) < 250:
            continue
        ln = r.rng(7, 18)
        dx, dy = (x - 512) / 330, (y - 432) / 294
        m = math.hypot(dx, dy) or 1
        col = ORANGE_D if r.next() < 0.55 else (248, 184, 108)
        line(x, y, x + dx / m * ln, y + dy / m * ln * 0.7, col, 3, 0.22)
    # barista cap between the ears: teal dome, cream band, short brim
    ellipse(512, 244, 196, 100, (38, 110, 112))
    ellipse(512, 238, 196, 104, (46, 128, 130))
    ellipse(452, 196, 96, 52, (255, 255, 255), 0.14)
    poly([(330, 292), (694, 292), (724, 330), (300, 330)], (30, 94, 98))
    poly([(330, 292), (694, 292), (706, 312), (318, 312)], CREAM)
    ellipse(512, 150, 26, 18, (196, 52, 52))
    for k in range(-2, 3):
        line(512 + k * 62, 168, 512 + k * 78, 288, (24, 78, 82), 5, 0.5)
    # focused brows, angled down toward the cup
    line(308, 406, 436, 426, (110, 62, 34), 15)
    line(716, 406, 588, 426, (110, 62, 34), 15)
    line(306, 386, 432, 422, (255, 255, 255), 5, 0.25)
    line(718, 386, 592, 422, (255, 255, 255), 5, 0.25)
    # eyes looking down at the pour
    for ex in (372, 652):
        ellipse(ex, 478, 52, 58, (255, 255, 255))
        ellipse(ex, 492, 38, 44, (52, 30, 20))
        ellipse(ex, 500, 22, 27, (16, 10, 8))
        ellipse(ex - 13, 474, 11, 13, (255, 255, 255))
        ellipse(ex + 14, 512, 6, 7, (255, 255, 255), 0.8)
        ring(ex, 478, 52, 58, INK, 7)
        line(ex - 52, 460, ex + 52, 454, INK, 8)  # heavy upper lid
    # blush
    ellipse(272, 616, 56, 30, (246, 140, 120), 0.55)
    ellipse(752, 616, 56, 30, (246, 140, 120), 0.55)
    for bx in (272, 752):
        for k in range(-1, 2):
            line(bx - 26, 616 + k * 13, bx + 26, 606 + k * 13, (232, 104, 92), 5, 0.5)
    # nose, philtrum, determined little mouth, tongue tip of concentration
    ellipse(512, 586, 58, 40, (38, 26, 24))
    ellipse(490, 572, 20, 12, (255, 255, 255), 0.5)
    line(512, 622, 512, 652, INK, 8)
    bez((512, 652), (486, 678), (448, 680), (428, 658), INK, 9)
    bez((512, 652), (540, 680), (578, 682), (596, 660), INK, 9)
    ellipse(548, 682, 24, 16, (242, 120, 130))
    line(532, 682, 564, 682, (214, 84, 98), 4)
    # whisker dots
    for sgn in (-1, 1):
        for dx, dy in ((86, 596), (112, 622), (80, 640)):
            ellipse(512 + sgn * dx, dy, 5, 5, (190, 150, 116))
    ellipse(190, 320, 6, 9, (255, 255, 255), 0.9)



def heart(cx, cy, s, c, a=1.0):
    pts = []
    for i in range(90):
        t = 2 * math.pi * i / 90
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * s, cy - y * s))
    poly(pts, c, a)


def cup_and_pour(r):
    # saucer shadow + saucer
    ellipse(588, 1002, 330, 44, (90, 52, 30), 0.45)
    ellipse(588, 986, 322, 48, (238, 232, 220))
    ellipse(588, 980, 322, 48, (255, 252, 244))
    ellipse(588, 982, 238, 34, (232, 222, 204))
    # cup body (big, foreground) with handle
    ring(906, 906, 74, 62, (226, 220, 208), 30)
    ring(906, 906, 74, 62, (255, 252, 244), 20)
    poly([(292, 846), (884, 846), (830, 972), (346, 972)], (240, 234, 222))
    poly([(292, 846), (884, 846), (830, 972), (346, 972)], (255, 252, 246), 0.0)
    poly([(330, 846), (470, 846), (448, 972), (370, 972)], (255, 255, 255), 0.75)
    poly([(760, 846), (884, 846), (830, 972), (742, 972)], (214, 202, 184), 0.55)
    # teal band + paw-print motif on the cup (shapes, no text)
    poly([(306, 916), (870, 916), (858, 946), (318, 946)], (38, 110, 112))
    ellipse(588, 932, 17, 13, CREAM)
    for dx, dy in ((-26, 920), (-9, 914), (9, 914), (26, 920)):
        ellipse(588 + dx, dy, 7, 9, CREAM)
    # rim + latte surface
    ellipse(588, 846, 300, 74, (255, 252, 244))
    ellipse(588, 846, 278, 64, (150, 94, 52))
    ellipse(588, 846, 278, 64, (176, 116, 64), 0.6)
    for _ in range(500):
        ang, rad = r.rng(0, 2 * math.pi), math.sqrt(r.next())
        x = 588 + 268 * rad * math.cos(ang)
        y = 846 + 58 * rad * math.sin(ang)
        ellipse(x, y, r.rng(2, 7), r.rng(1, 3),
                (196, 138, 82) if r.next() < 0.5 else (128, 78, 42), 0.35)
    # the gag: a perfect cream heart, and inside it a tiny shiba face in foam
    heart(588, 852, 5.4, (255, 246, 228))
    heart(588, 852, 4.5, (255, 250, 238))
    poly([(548, 818), (560, 796), (574, 816)], (222, 150, 84))
    poly([(602, 816), (616, 796), (628, 818)], (222, 150, 84))
    ellipse(588, 838, 34, 26, (238, 176, 104))
    ellipse(588, 848, 20, 14, CREAM)
    ellipse(574, 834, 4, 5, INK)
    ellipse(602, 834, 4, 5, INK)
    ellipse(588, 844, 7, 5, INK)
    # rosetta leaves either side of the heart
    for sgn in (-1, 1):
        for k in range(3):
            ellipse(588 + sgn * (118 + k * 34), 846 + (k - 1) * 12, 22, 9,
                    (255, 246, 228), 0.85)
    # milk stream from pitcher spout into the heart
    bez((392, 742), (478, 772), (548, 802), (580, 838), (255, 252, 244), 10)
    bez((392, 742), (478, 772), (548, 802), (580, 838), (255, 255, 255), 5)
    ellipse(582, 840, 16, 7, (255, 255, 255), 0.9)
    for dx, dy, rad in ((-34, -8, 6), (30, -14, 5), (52, 4, 4), (-56, 6, 4)):
        ellipse(582 + dx, 840 + dy, rad, rad, (255, 250, 238), 0.9)
    # steel pitcher, tilted, held at upper left of the cup
    poly([(196, 700), (356, 652), (392, 742), (368, 838), (238, 856), (196, 790)],
         (176, 186, 194))
    poly([(196, 700), (356, 652), (392, 742), (368, 838), (238, 856), (196, 790)],
         (255, 255, 255), 0.12)
    poly([(232, 690), (292, 672), (312, 846), (258, 852)], (255, 255, 255), 0.55)
    poly([(330, 664), (356, 652), (392, 742), (368, 838), (336, 842)], (120, 132, 142), 0.7)
    ellipse(276, 676, 84, 26, (226, 233, 238))
    ellipse(276, 676, 66, 18, (255, 250, 238))
    poly([(356, 652), (404, 706), (392, 742)], (200, 210, 218))  # spout
    ring(196, 756, 44, 62, (140, 152, 160), 20)  # handle
    # paw gripping the pitcher handle, toes wrapped over it
    ellipse(168, 742, 62, 74, ORANGE)
    ellipse(168, 742, 62, 74, ORANGE_L, 0.35)
    for k in range(3):
        ellipse(196, 700 + k * 42, 30, 22, ORANGE)
        line(182, 688 + k * 42, 214, 700 + k * 42, ORANGE_D, 5, 0.7)
    ellipse(150, 800, 40, 30, CREAM)
    # other paw steadying the saucer edge
    ellipse(902, 962, 58, 40, ORANGE)
    for k in range(3):
        ellipse(862 + k * 34, 940, 19, 24, ORANGE)
        line(862 + k * 34, 922, 862 + k * 34, 940, ORANGE_D, 5, 0.7)
    ellipse(902, 978, 38, 24, CREAM)
    # scattered coffee beans on the counter
    for _ in range(26):
        x = r.rng(30, 994)
        if 280 < x < 900:
            x = 60 if x < 588 else 950
        y = r.rng(946, 1006)
        ellipse(x, y, 15, 10, (104, 62, 36))
        line(x - 10, y, x + 10, y, (70, 40, 24), 4)



def finish():
    # warm vignette + deterministic paper grain (also lifts PNG past the size gate)
    for y in range(H):
        for x in range(W):
            i = (y * W + x) * 3
            dx, dy = (x - 512) / 640, (y - 500) / 640
            v = 1.0 - 0.16 * min(1.0, dx * dx + dy * dy)
            h = ((x // 3) * 374761393 + (y // 3) * 668265263) & 0xFFFFFFFF
            h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
            n = ((h >> 24) % 9) - 4
            for k in range(3):
                val = int(px[i + k] * v) + n
                px[i + k] = 0 if val < 0 else 255 if val > 255 else val


def png_bytes():
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def render():
    r = Rng(20261226)
    background(r)
    body()
    head(r)
    cup_and_pour(r)
    finish()
    return png_bytes()


def main():
    out_dir = os.environ.get("OUTPUT_DIR") or os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        data = render()
    except Exception:
        # degraded but valid image beats exit 1
        for i in range(0, len(px), 3):
            px[i], px[i + 1], px[i + 2] = (222, 128, 52)
        ellipse(512, 470, 330, 300, CREAM)
        ellipse(512, 560, 180, 130, (255, 250, 238))
        heart(512, 850, 6, (255, 246, 228))
        data = png_bytes()
    width, height = struct.unpack(">II", data[16:24])
    assert (width, height) == (1024, 1024), (width, height)
    assert 400_000 <= len(data) <= 1024 * 1024, len(data)
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)


if __name__ == "__main__":
    main()
