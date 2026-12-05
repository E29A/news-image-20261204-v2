#!/usr/bin/env python3
"""World in One Page - Friday 4 December 2026, illustrated second edition.

A dated broadsheet drawn with the Python standard library only: own
5x7 bitmap font, own raster canvas, own PNG encoder. No network, no
files read, deterministic bytes on every run. Writes entry.png to
$MAKEFUN_OUTPUT_DIR or /output.
"""
import os
import struct
import zlib

W = H = 1024

PAPER = (246, 238, 220)
INK = (18, 24, 40)
RED = (190, 16, 30)
TEAL = (0, 102, 108)
AMBER = (226, 138, 16)
SKY = (168, 202, 226)
NAVY = (14, 38, 70)
GREY = (86, 92, 104)
CREAM = (255, 250, 236)
GREEN = (42, 120, 66)
PURPLE = (88, 58, 132)
SAND = (238, 220, 180)
ROSE = (244, 214, 200)
MINT = (205, 230, 210)
LILAC = (222, 212, 240)

GLYPHS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["###..", "#..#.", "#...#", "#...#", "#...#", "#..#.", "###.."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": ["....."] * 7,
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    ";": [".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "%": ["##..#", "##.#.", "....#", "...#.", "..#..", ".#...", "#..##"],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
    "=": [".....", ".....", "#####", ".....", "#####", ".....", "....."],
    "<": ["...#.", "..#..", ".#...", "#....", ".#...", "..#..", "...#."],
    ">": [".#...", "..#..", "...#.", "....#", "...#.", "..#..", ".#..."],
    '"': [".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."],
    "*": [".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."],
    "#": [".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."],
    "@": [".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".###."],
}


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def frame(self, x, y, w, h, c, t=2):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=2):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = x0 + (x1 - x0) * s // steps
            y = y0 + (y1 - y0) * s // steps
            self.rect(x - t // 2, y - t // 2, t, t, c)

    def circle(self, cx, cy, r, c, fill=True, t=2):
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if fill and d2 <= r * r:
                    self.set(x, y, c)
                elif not fill and (r - t) ** 2 <= d2 <= r * r:
                    self.set(x, y, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            nodes = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if y0 == y1:
                    continue
                if min(y0, y1) <= y < max(y0, y1):
                    nodes.append(x0 + (y - y0) * (x1 - x0) // (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.rect(nodes[i], y, nodes[i + 1] - nodes[i] + 1, 1, c)

    def dots(self, x, y, w, h, c, step=9):
        for yy in range(y + 4, y + h - 2, step):
            off = (yy // step % 2) * (step // 2)
            for xx in range(x + 4 + off, x + w - 2, step):
                self.rect(xx, yy, 2, 2, c)

    def text(self, x, y, s, scale=2, c=INK, bold=False, spacing=1):
        cx = x
        for ch in s.upper():
            glyph = GLYPHS.get(ch, GLYPHS["?"])
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "#":
                        self.rect(cx + gx * scale, y + gy * scale,
                                  scale + (1 if bold else 0), scale, c)
            cx += (5 + spacing) * scale
        return cx - spacing * scale

    def text_w(self, s, scale=2, spacing=1):
        return len(s) * (5 + spacing) * scale - spacing * scale

    def wrap(self, s, max_chars):
        lines, cur = [], ""
        for word in s.upper().split():
            if cur and len(cur) + 1 + len(word) > max_chars:
                lines.append(cur)
                cur = word
            else:
                cur = (cur + " " + word).strip()
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, max_chars, scale=2, c=INK, leading=None,
             bold=False):
        lines = self.wrap(s, max_chars)
        leading = leading or (7 * scale + 4)
        for i, ln in enumerate(lines):
            self.text(x, y + i * leading, ln, scale, c, bold)
        return y + len(lines) * leading

    def png(self):
        raw = bytearray()
        stride = self.w * 3
        for y in range(self.h):
            raw.append(0)
            raw += self.px[y * stride:(y + 1) * stride]

        def chunk(tag, data):
            body = tag + data
            return (struct.pack(">I", len(data)) + body +
                    struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

        ihdr = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
                chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
                chunk(b"IEND", b""))


BRIEFS = [
    ("KHARKIV HIT", "Bus station bombed Wed: 6 dead"),
    ("OPERA LOSS", "Bassist Melnyk, 80, killed at opera"),
    ("GERMAN EMBASSY", "Damaged in Kyiv; Berlin protests"),
    ("ADP 76K", "Private payrolls +76k in Nov"),
    ("ISM 55.8", "Services index 9-month high"),
    ("CLAIMS 181K", "Jobless claims fell to 181k"),
    ("JOLTS 7.74M", "US job openings rose in Oct"),
    ("NVIDIA -1.3%", "Shares fell Thu, $1tn off high"),
    ("BRENT $91.4", "Oil down despite mine claims"),
    ("INDIA PARLIAMENT", "Upper house backs bigger house"),
    ("NEPAL FLOODS", "3,915 flood victims declared dead"),
    ("DENMARK-FRANCE", "Nuclear pact declaration signed"),
    ("SEOUL VERDICT", "Kim Keon Hee 5 years upheld"),
    ("EPSTEIN BILL", "Files bill to Trump, House 419-4"),
    ("BUFFETT DIES", "Warren Buffett died 1 Dec, 96"),
    ("SYRIA NAVY", "Navy chief killed in Saudi exercise"),
    ("ISRAEL TRACK", "Eisenkot backed to lead govt"),
    ("VENEZUELA", "Gonzalez back in Venezuela, reports"),
    ("ROME RALLY", "Strikers march in Rome Fri"),
    ("70K AT RISK", "70,000 air passengers affected"),
    ("PROTECTED BANDS", "Italy flights 07-10, 18-21 only"),
    ("FED 9 DEC", "Hike still seen despite jobs miss"),
    ("CHALLENGER CUTS", "75,321 job cuts announced"),
    ("S+P -1.5% FRI", "Nasdaq -2.4% as AI names slide"),
]


def kicker(cv, x, y, s, c=RED):
    cv.rect(x, y + 1, 10, 10, c)
    cv.text(x + 16, y, s, 2, c, bold=True)


def kyiv_scene(cv, x, y, w, h):
    for i in range(10):
        cv.rect(x, y + i * h // 10, w, h // 10 + 1,
                (118 + i * 11, 150 + i * 8, 188 + i * 5))
    cv.circle(x + w - 52, y + 34, 22, (250, 205, 90))
    cv.circle(x + w - 52, y + 34, 30, (250, 225, 150), fill=False, t=3)
    for cx, cy, r in [(x + 300, y + 36, 36), (x + 348, y + 24, 27),
                      (x + 258, y + 50, 25), (x + 390, y + 42, 21),
                      (x + 214, y + 62, 17)]:
        cv.circle(cx, cy, r, (62, 64, 74))
        cv.circle(cx - 9, cy - 9, r * 2 // 3, (92, 94, 104))
        cv.circle(cx + 7, cy - 14, r // 3, (126, 128, 138))
    base = y + h
    for bx, bw, bh in [(0, 68, 96), (72, 52, 132), (128, 60, 84),
                       (428, 56, 122), (488, 64, 92), (554, 42, 138)]:
        cv.rect(x + bx, base - bh, bw, bh, NAVY)
        cv.rect(x + bx, base - bh, bw, 5, (36, 70, 116))
        for wy in range(base - bh + 12, base - 12, 17):
            for wx in range(x + bx + 8, x + bx + bw - 8, 15):
                if (wx * 7 + wy * 13) % 5:
                    cv.rect(wx, wy, 7, 9, (250, 205, 110))
                else:
                    cv.rect(wx, wy, 7, 9, (70, 96, 132))
    cv.rect(x + 202, base - 76, 218, 76, (54, 60, 78))
    cv.poly([(x + 202, base - 76), (x + 284, base - 108),
             (x + 332, base - 84), (x + 420, base - 76)], (36, 40, 56))
    for wx in range(x + 216, x + 404, 25):
        cv.rect(wx, base - 60, 16, 23, (190, 220, 235))
        cv.line(wx, base - 60, wx + 16, base - 37, (120, 150, 170), 2)
    cv.rect(x + 252, base - 30, 118, 16, RED)
    cv.text(x + 262, base - 27, "MALL", 1, CREAM, bold=True)
    for fx, fh in [(248, 56), (296, 76), (344, 50), (382, 38)]:
        cv.poly([(x + fx, base - 62), (x + fx + 17, base - 62 - fh),
                 (x + fx + 34, base - 62)], (238, 104, 26))
        cv.poly([(x + fx + 8, base - 62),
                 (x + fx + 17, base - 62 - fh * 2 // 3),
                 (x + fx + 26, base - 62)], (252, 190, 60))
    dx, dy = x + 116, y + 32
    cv.line(dx - 22, dy - 13, dx + 22, dy + 13, INK, 4)
    cv.line(dx - 22, dy + 13, dx + 22, dy - 13, INK, 4)
    for px, py in [(dx - 22, dy - 13), (dx + 22, dy - 13),
                   (dx - 22, dy + 13), (dx + 22, dy + 13)]:
        cv.circle(px, py, 7, INK, fill=False, t=3)
    cv.rect(dx - 10, dy - 7, 20, 14, INK)
    cv.circle(dx, dy, 4, RED)
    cv.line(dx + 15, dy + 11, x + 292, base - 96, RED, 2)
    for i in range(7):
        cv.circle(x + 36 + i * 13, base - 16, 5,
                  RED if i % 2 else CREAM)
    cv.rect(x, base - 6, w, 6, (40, 44, 54))


def flags_scene(cv, x, y):
    cv.rect(x, y, 31, 44, GREEN)
    cv.rect(x + 31, y, 30, 44, CREAM)
    cv.rect(x + 61, y, 31, 44, RED)
    pass
    pass
    cv.rect(x + 44, y + 44, 4, 20, INK)
    nx = x + 112
    cv.rect(nx, y, 92, 44, CREAM)
    cv.rect(nx, y + 6, 92, 32, RED)
    cv.rect(nx, y + 12, 92, 20, CREAM)
    pass
    cv.text(nx + 18, y + 15, "24H", 2, RED, bold=True)
    cv.rect(nx + 44, y + 44, 4, 20, INK)
    ty = y + 68
    cv.rect(x - 8, ty, 224, 21, TEAL)
    cv.rect(x - 8, ty, 224, 5, (0, 76, 82))
    cv.rect(x + 200, ty + 4, 28, 17, NAVY)
    for wx in range(x + 2, x + 198, 24):
        cv.rect(wx, ty + 6, 15, 9, (210, 235, 245))
    for wx in range(x + 14, x + 220, 42):
        cv.circle(wx, ty + 25, 7, INK)
        cv.circle(wx, ty + 25, 3, GREY)
    cv.line(x - 12, ty + 33, x + 234, ty + 33, INK, 3)


def thermometer(cv, x, y):
    cv.rect(x + 14, y, 17, 62, CREAM)
    cv.frame(x + 14, y, 17, 62, INK, 2)
    cv.rect(x + 17, y + 12, 11, 50, RED)
    cv.circle(x + 22, y + 74, 18, RED)
    cv.circle(x + 22, y + 74, 18, INK, fill=False, t=2)
    cv.circle(x + 16, y + 68, 5, (250, 150, 130))
    for i, lab in enumerate(["2.05", "2.0", "1.5"]):
        ty = y + 10 + i * 23
        cv.line(x + 31, ty, x + 45, ty, INK, 2)
        cv.text(x + 49, ty - 6, lab, 1, INK, bold=True)


def clipper_scene(cv, x, y, w, h):
    cv.rect(x, y, w, h, (8, 16, 42))
    for i in range(90):
        sx = x + (i * 67) % w
        sy = y + (i * 37) % h
        cv.rect(sx, sy, 2, 2, CREAM if i % 3 else (170, 200, 240))
    ex, ey = x + 58, y + h // 2
    cv.circle(ex, ey, 30, (52, 120, 205))
    cv.circle(ex - 11, ey - 9, 12, GREEN)
    cv.circle(ex + 13, ey + 12, 10, GREEN)
    cv.circle(ex + 4, ey - 16, 7, (90, 170, 110))
    cv.circle(ex, ey, 34, (120, 180, 235), fill=False, t=2)
    for i in range(81):
        t = i / 80
        ox = int(ex + 32 + t * (w - 132))
        oy = int(ey - 46 * (1 - (2 * t - 1) ** 2))
        cv.rect(ox, oy, 3, 3, AMBER)
    sx, sy = x + w // 2, y + 20
    cv.rect(sx - 9, sy - 7, 18, 14, (220, 224, 232))
    cv.rect(sx - 50, sy - 5, 39, 10, (90, 140, 220))
    cv.rect(sx + 11, sy - 5, 39, 10, (90, 140, 220))
    for px in range(sx - 46, sx - 14, 8):
        cv.line(px, sy - 5, px, sy + 5, (50, 90, 160), 1)
    for px in range(sx + 15, sx + 47, 8):
        cv.line(px, sy - 5, px, sy + 5, (50, 90, 160), 1)
    cv.circle(sx, sy + 12, 4, AMBER)
    jx, jy = x + w - 40, y + h // 2 + 8
    cv.circle(jx, jy, 27, (216, 164, 110))
    cv.rect(jx - 27, jy - 7, 54, 8, (196, 120, 80))
    cv.rect(jx - 27, jy + 8, 54, 7, (240, 210, 170))
    cv.circle(jx + 9, jy + 1, 6, (210, 90, 60))


def world_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, (176, 212, 232))
    cv.dots(x, y, w, h, (150, 192, 220), 13)
    for gx in range(1, 6):
        cv.line(x + gx * w // 6, y, x + gx * w // 6, y + h,
                (150, 192, 220), 1)
    for gy in range(1, 4):
        cv.line(x, y + gy * h // 4, x + w, y + gy * h // 4,
                (150, 192, 220), 1)
    land = (104, 162, 104)
    dark = (78, 132, 84)
    blobs = [
        [(3, 20), (13, 7), (27, 6), (35, 14), (34, 24), (27, 34),
         (21, 42), (15, 35), (7, 31)],
        [(23, 45), (32, 44), (37, 56), (33, 78), (27, 88), (23, 64)],
        [(45, 18), (54, 9), (63, 13), (61, 24), (54, 29), (47, 27),
         (43, 21)],
        [(46, 33), (58, 30), (65, 40), (62, 60), (55, 74), (49, 56),
         (44, 43)],
        [(61, 13), (78, 7), (93, 14), (92, 29), (82, 35), (76, 48),
         (69, 36), (60, 25)],
        [(77, 59), (90, 56), (95, 67), (87, 76), (77, 69)],
    ]
    for blob in blobs:
        pts = [(x + px * w // 100, y + py * h // 100) for px, py in blob]
        cv.poly([(px + 3, py + 3) for px, py in pts], dark)
        cv.poly(pts, land)
    pins = [(57, 20, "KYIV", 8, -12), (82, 32, "BEIJING", -38, 8),
            (64, 40, "RIYADH", 8, 2), (87, 27, "SEOUL", 8, -4),
            (80, 54, "JAKARTA", 8, -4), (57, 48, "HORN", 8, -4),
            (60, 34, "GAZA", -30, -4), (56, 58, "KENYA", 8, -4),
            (28, 62, "ARGENTINA", 8, -4), (18, 26, "WASHINGTON", 8, -4),
            (44, 38, "MAURITANIA", -56, 6), (48, 17, "PARIS", -32, -4),
            (70, 44, "KUALA LUMPUR", -64, 8), (52, 24, "BERLIN", 8, -14)]
    for px, py, lab, dx, dy in pins:
        cx, cy = x + px * w // 100, y + py * h // 100
        cv.circle(cx, cy, 7, RED)
        cv.circle(cx, cy, 3, CREAM)
        cv.text(cx + dx, cy + dy, lab, 1, INK, bold=True)


def icon_strip(cv, x, y, w):
    labels = ["STRIKE", "OIL", "BITCOIN", "TRAINS", "TANKER", "JOBS"]
    cols = [ROSE, SAND, (250, 232, 190), MINT, SKY, LILAC]
    bw = w // 6
    for i, lab in enumerate(labels):
        bx = x + i * bw
        cv.rect(bx + 2, y, bw - 4, 52, cols[i])
        cv.frame(bx + 2, y, bw - 4, 52, INK, 2)
        cx, cy = bx + bw // 2, y + 20
        if i == 0:
            cv.poly([(cx - 26, cy + 12), (cx + 18, cy - 12),
                     (cx + 26, cy - 4), (cx - 14, cy + 14)], RED)
            cv.circle(cx + 24, cy - 10, 7, AMBER)
        elif i == 1:
            cv.line(cx - 18, cy + 14, cx, cy - 16, INK, 4)
            cv.line(cx + 18, cy + 14, cx, cy - 16, INK, 4)
            cv.line(cx - 12, cy + 2, cx + 12, cy + 2, INK, 3)
            cv.circle(cx, cy - 16, 6, AMBER)
        elif i == 2:
            pts = [(cx - 30, cy - 8), (cx - 12, cy - 14),
                   (cx + 2, cy + 2), (cx + 16, cy + 12),
                   (cx + 30, cy + 14)]
            for a, b in zip(pts, pts[1:]):
                cv.line(a[0], a[1], b[0], b[1], RED, 4)
            cv.circle(cx, cy, 15, AMBER, fill=False, t=3)
            cv.text(cx - 6, cy - 7, "B", 2, INK, bold=True)
        elif i == 3:
            for tx in (cx - 30, cx - 4, cx + 22):
                cv.poly([(tx, cy + 14), (tx + 13, cy - 12),
                         (tx + 26, cy + 14)], TEAL)
                cv.poly([(tx + 9, cy + 14), (tx + 13, cy + 2),
                         (tx + 17, cy + 14)], INK)
        elif i == 4:
            cv.poly([(cx - 34, cy + 6), (cx + 26, cy + 6),
                     (cx + 34, cy + 14), (cx - 24, cy + 14)], NAVY)
            cv.rect(cx - 20, cy - 8, 34, 14, RED)
            cv.rect(cx + 18, cy - 14, 10, 20, CREAM)
            cv.line(cx - 34, cy + 18, cx + 34, cy + 18, TEAL, 3)
        else:
            cv.rect(cx - 6, cy - 16, 12, 32, RED)
            cv.rect(cx - 16, cy - 6, 32, 12, RED)
            for px, py in [(cx - 26, cy - 12), (cx + 24, cy + 10),
                           (cx + 28, cy - 14)]:
                cv.circle(px, py, 4, PURPLE)
        cv.text(bx + (bw - cv.text_w(lab, 1)) // 2, y + 38, lab, 1,
                INK, bold=True)



def draw():
    cv = Canvas(W, H, PAPER)
    cv.dots(0, 0, W, H, (232, 220, 192), 17)
    cv.rect(0, 0, W, 10, RED)
    cv.text(16, 16, "FRIDAY", 3, RED, bold=True)
    t = "WORLD IN ONE PAGE"
    cv.text(1008 - cv.text_w(t, 3), 16, t, 3, NAVY, bold=True)
    cv.text(16, 40, "4 DECEMBER 2026", 7, INK, bold=True)
    cv.rect(668, 38, 340, 60, NAVY)
    cv.dots(668, 38, 340, 60, (30, 58, 96), 11)
    cv.text(684, 46, "38 STORIES - 14+ REGIONS", 2, CREAM, bold=True)
    cv.text(684, 68, "11 DRAWN SCENES - ONE DAY", 2, (250, 205, 110),
            bold=True)
    cv.rect(0, 104, W, 26, INK)
    cv.text(16, 110, "KYIV MOURNS + US JOBS SHOCK + ITALY STRIKES + HORMUZ MINES?", 2, CREAM, bold=True)

    kyiv_scene(cv, 16, 138, 596, 176)
    cv.frame(16, 138, 596, 176, INK, 3)
    cv.rect(16, 286, 596, 28, RED)
    cv.text(28, 293, "UKRAINE - DAY OF MOURNING", 2, CREAM, bold=True)
    cv.text(16, 322, "KYIV MOURNS: FLAGS HALF-MAST", 3, INK, bold=True)
    cv.para(16, 350, "Flags at half-mast Fri; 2-3 Dec attacks "
                     "killed 14 and wounded 88, prosecutors say.", 49, 2)
    cv.text(16, 400, "+ KHARKIV BUS STATION HIT; GERMAN EMBASSY DAMAGED",
            2, RED, bold=True)

    rx, rw = 628, 380
    cv.rect(rx, 138, rw, 192, MINT)
    cv.dots(rx, 138, rw, 192, (188, 218, 192), 12)
    cv.frame(rx, 138, rw, 192, TEAL, 3)
    kicker(cv, rx + 12, 148, "ITALY - GENERAL STRIKE", TEAL)
    cv.text(rx + 12, 168, "ITALY STRIKES 24H", 3, INK, bold=True)
    cv.para(rx + 12, 196, "Trains out to 21:00; flights hit.", 30, 2)
    flags_scene(cv, rx + 62, 222)

    cv.rect(16, 426, 596, 168, CREAM)
    cv.frame(16, 426, 596, 168, NAVY, 3)
    kicker(cv, 28, 434, "WHERE IT HAPPENED - 6 CONTINENTS", NAVY)
    world_map(cv, 28, 456, 572, 126)
    cv.frame(28, 456, 572, 126, INK, 2)

    cv.rect(rx, 338, rw, 124, ROSE)
    cv.dots(rx, 338, rw, 124, (232, 196, 182), 12)
    cv.frame(rx, 338, rw, 124, RED, 3)
    kicker(cv, rx + 12, 346, "USA - JOBS PRINT", RED)
    thermometer(cv, rx + 12, 368)
    cv.text(rx + 112, 364, "US JOBS SHOCK", 3, INK, bold=True)
    cv.text(rx + 112, 390, "PAYROLLS -6,000", 3, RED, bold=True)
    cv.text(rx + 112, 414, "VS +90K SEEN; JOBLESS 4%", 2, INK, bold=True)
    cv.text(rx + 112, 430, "SUPER EL NINO", 2, RED, bold=True)
    cv.text(rx + 112, 446, "STRONGEST SINCE 1950", 2, RED)

    cv.rect(rx, 470, rw, 124, LILAC)
    cv.frame(rx, 470, rw, 124, PURPLE, 3)
    kicker(cv, rx + 12, 478, "GULF - HORMUZ CLAIM", PURPLE)
    clipper_scene(cv, rx + 12, 498, rw - 24, 56)
    cv.text(rx + 12, 558, "HORMUZ MINES?", 2, INK, bold=True)
    cv.text(rx + 12, 576, "NO CONFIRMATION YET", 2, GREY)

    icon_strip(cv, 16, 602, 992)

    cv.rect(0, 662, W, 30, NAVY)
    cv.text(16, 669, "THE DAY IN BRIEF - 24 MORE STORIES", 2, CREAM,
            bold=True)
    cv.text(780, 669, "BITCOIN BELOW $50K", 2,
            (250, 205, 110), bold=True)
    cols = [16, 352, 688]
    for i, (head, body) in enumerate(BRIEFS):
        cx = cols[i % 3]
        cy = 700 + (i // 3) * 30
        if i % 2 == 0:
            cv.rect(cx - 6, cy - 3, 330, 28, (240, 230, 204))
        cv.rect(cx, cy + 2, 8, 8, RED if i % 2 == 0 else TEAL)
        cv.text(cx + 14, cy, head, 2, INK, bold=True)
        cv.text(cx + 14, cy + 16, body, 1, GREY, bold=True)

    cv.rect(0, 944, W, 80, NAVY)
    cv.dots(0, 944, W, 80, (30, 58, 96), 13)
    cv.text(16, 952, "DAY TIMELINE (UTC): ASIA OPEN > ITALY STRIKE > "
                     "PAYROLLS 13:30 > US CLOSE", 2, CREAM,
            bold=True)
    cv.text(16, 976, "+ HUANG GRILLED + KIM HOME + RBI +50BP + ASIA MIXED", 2, (250, 205, 110),
            bold=True)
    cv.text(16, 998, "SOURCES: REUTERS, BLS, RBI, ENAC, WMO - 4 DEC FINAL", 2,
            (170, 200, 230))
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = draw().png()
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
