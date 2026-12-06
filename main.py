#!/usr/bin/env python3
"""THE GLOBAL WIRE - one-page newspaper image of Sunday 6 December 2026.

Stdlib only. Draws a 1024x1024 PNG with its own PNG encoder and an
embedded 5x7 bitmap font (scaled 2x/3x/4x). No network, no files read,
no timestamps: two runs produce byte-identical output.

Writes entry.png to $MAKEFUN_OUTPUT_DIR (else $OUT, else /output).

Stories (all reported 6 December 2026, sources named on the image):
  Lead  - Militants storm Barrick's Reko Diq mine, Pakistan; 8 hostages
          killed; Barrick suspends all operations. (Reuters, Xinhua)
  Gaza  - Israel says Hamas armed-wing chief Nafez Sbeih killed in an
          overnight strike on Gaza City. (Reuters)
  Gulf  - Saudi air defences intercept four Houthi drones, three bound
          for Riyadh; coalition strikes launchers in Sanaa, Dhamar.
          (Arab News)
  Asia  - Truck tyre fire in Fujian's Jikeng tunnel kills 26 bus
          passengers; 10 hurt. (Xinhua)
  Africa- Heavy fighting erupts in Baidoa, Somalia; hospital caught in
          the clashes, at least eight wounded. (Reuters)
  Wire  - US investigates its downed F-16 near the Strait of Hormuz as
          possible friendly fire. (CNN)
"""

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font, drawn fresh for this entry. "#" is ink, "." is blank.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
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
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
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
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    ";": [".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "(": ["...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"],
    ")": ["##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    '"': [".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "&": [".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"],
    "%": ["##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "=": [".....", ".....", "#####", ".....", "#####", ".....", "....."],
}

BLANK = ["....."] * 7


def text_width(s, scale):
    return len(s) * 6 * scale


def wrap(text, max_w, scale):
    """Split text into lines of at most max_w pixels at the given scale."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------- canvas ----
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def px(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i] = rgb[0]
            self.buf[i + 1] = rgb[1]
            self.buf[i + 2] = rgb[2]

    def rect(self, x0, y0, x1, y1, rgb):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        for y in range(y0, y1):
            base = (y * self.w + x0) * 3
            for x in range(x0, x1):
                i = base + (x - x0) * 3
                self.buf[i] = rgb[0]
                self.buf[i + 1] = rgb[1]
                self.buf[i + 2] = rgb[2]

    def border(self, x0, y0, x1, y1, w, rgb):
        self.rect(x0, y0, x1, y0 + w, rgb)
        self.rect(x0, y1 - w, x1, y1, rgb)
        self.rect(x0, y0, x0 + w, y1, rgb)
        self.rect(x1 - w, y0, x1, y1, rgb)

    def line(self, x0, y0, x1, y1, rgb, w=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            for ox in range(w):
                for oy in range(w):
                    self.px(x0 + ox - w // 2, y0 + oy - w // 2, rgb)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, rgb):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, rgb)

    def poly(self, points, rgb):
        """Scanline fill of a simple polygon (points in order)."""
        ys = [p[1] for p in points]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(points)
            for i in range(n):
                x0, y0 = points[i]
                x1, y1 = points[(i + 1) % n]
                if y0 == y1:
                    continue
                if (y0 <= y < y1) or (y1 <= y < y0):
                    t = (y - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.rect(int(xs[k]), y, int(xs[k + 1]) + 1, y + 1, rgb)

    def glyph(self, ch, x, y, scale, rgb):
        rows = FONT.get(ch, BLANK)
        for r, row in enumerate(rows):
            for c, bit in enumerate(row):
                if bit == "#":
                    self.rect(x + c * scale, y + r * scale,
                              x + c * scale + scale, y + r * scale + scale, rgb)

    def text(self, s, x, y, scale, rgb, align="left"):
        if align == "center":
            x -= text_width(s, scale) // 2
        elif align == "right":
            x -= text_width(s, scale)
        for ch in s:
            self.glyph(ch, x, y, scale, rgb)
            x += 6 * scale

    def text_block(self, lines, x, y, scale, rgb, leading):
        for line in lines:
            self.text(line, x, y, scale, rgb)
            y += leading
        return y


# -------------------------------------------------------------- png ------
def _chunk(typ, data):
    return (struct.pack(">I", len(data)) + typ + data +
            struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))


def write_png(cv, path):
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    row_len = cv.w * 3
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.buf[y * row_len:(y + 1) * row_len]
    data = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
            _chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(data)
    return len(data)


# ------------------------------------------------------------- palette ---
PAPER = (247, 243, 234)
INK = (20, 24, 31)
NAVY = (14, 42, 71)
RED = (179, 38, 30)
AMBER = (232, 163, 61)
TEAL = (11, 107, 98)
GOLD = (138, 97, 0)
SLATE = (46, 78, 107)
WHITE = (255, 255, 255)

SKY = (247, 220, 174)
SUN = (232, 163, 61)
SUN_IN = (242, 192, 99)
FAR_MTN = (138, 90, 68)
NEAR_RIDGE = (92, 53, 39)
GROUND = (201, 160, 106)
MINE = (36, 26, 20)
BUILDING = (74, 50, 38)
DUST = (232, 200, 154)
ROAD = (138, 106, 69)


# -------------------------------------------------------------- icons ----
def icon_building(cv, x0, y0, rgb):
    cv.rect(x0 + 4, y0 + 14, x0 + 16, y0 + 30, rgb)
    cv.rect(x0 + 20, y0 + 20, x0 + 32, y0 + 30, rgb)
    cv.circle(x0 + 10, y0 + 9, 3, rgb)
    cv.circle(x0 + 16, y0 + 6, 2, rgb)


def icon_tower(cv, x0, y0, rgb):
    cv.poly([(x0 + 12, y0 + 30), (x0 + 12, y0 + 12), (x0 + 18, y0 + 6),
             (x0 + 24, y0 + 12), (x0 + 24, y0 + 30)], rgb)
    cv.rect(x0 + 8, y0 + 30, x0 + 28, y0 + 33, rgb)


def icon_tunnel(cv, x0, y0, rgb):
    cv.poly([(x0, y0 + 30), (x0, y0 + 18), (x0 + 8, y0 + 10),
             (x0 + 28, y0 + 10), (x0 + 36, y0 + 18), (x0 + 36, y0 + 30)], rgb)


def icon_skyline(cv, x0, y0, rgb):
    cv.rect(x0, y0 + 18, x0 + 12, y0 + 30, rgb)
    cv.rect(x0 + 14, y0 + 12, x0 + 26, y0 + 30, rgb)
    cv.rect(x0 + 28, y0 + 20, x0 + 38, y0 + 30, rgb)
    cv.circle(x0 + 20, y0 + 8, 3, rgb)


ICONS = {"building": icon_building, "tower": icon_tower,
         "tunnel": icon_tunnel, "skyline": icon_skyline}


# -------------------------------------------------------------- layout ---
def draw_scene(cv):
    x0, y0, x1, y1 = 36, 136, 496, 440
    cv.rect(x0, y0, x1, 300, SKY)
    cv.circle(150, 195, 34, SUN)
    cv.circle(150, 195, 24, SUN_IN)
    cv.rect(x0, 300, x1, y1, GROUND)
    cv.poly([(x0, 300), (120, 222), (190, 268), (268, 214), (340, 262),
             (420, 208), (x1, 258), (x1, 300)], FAR_MTN)
    cv.poly([(x0, 330), (140, 282), (250, 322), (360, 288),
             (x1, 318), (x1, 330)], NEAR_RIDGE)
    cv.poly([(x0, y1), (210, 398), (x1, 418), (x1, y1)], ROAD)
    cv.circle(300, 380, 10, DUST)
    cv.circle(322, 392, 7, DUST)
    cv.circle(282, 396, 6, DUST)
    # Mine headframe silhouette.
    cv.line(352, 440, 378, 306, MINE, 4)
    cv.line(428, 440, 402, 306, MINE, 4)
    cv.line(362, 362, 418, 362, MINE, 3)
    cv.line(368, 332, 412, 332, MINE, 3)
    cv.rect(370, 300, 410, 312, MINE)
    cv.circle(390, 320, 11, MINE)
    cv.circle(390, 320, 6, GROUND)
    # Site buildings.
    cv.rect(296, 412, 336, 440, BUILDING)
    cv.poly([(296, 412), (316, 398), (336, 412)], BUILDING)
    cv.rect(440, 420, 474, 440, BUILDING)
    cv.poly([(440, 420), (457, 408), (474, 420)], BUILDING)
    cv.border(x0, y0, x1, y1, 2, NAVY)


def draw_card(cv, x0, y0, tag_rgb, tag, headline, body, source, icon):
    cv.rect(x0, y0, x0 + 475, y0 + 216, WHITE)
    cv.border(x0, y0, x0 + 475, y0 + 216, 2, NAVY)
    cv.rect(x0, y0, x0 + 475, y0 + 36, tag_rgb)
    cv.text(tag, x0 + 16, y0 + 11, 2, WHITE)
    ICONS[icon](cv, x0 + 415, y0 + 2, WHITE)
    y = y0 + 52
    for line in headline:
        cv.text(line, x0 + 16, y, 2, NAVY)
        y += 20
    lines = wrap(body, 443, 2)
    cv.text_block(lines, x0 + 16, y0 + 104, 2, INK, 18)
    cv.text(source, x0 + 16, y0 + 188, 2, tag_rgb)


def draw():
    cv = Canvas(W, H, PAPER)
    # Masthead.
    cv.rect(0, 0, W, 108, NAVY)
    cv.text("THE GLOBAL WIRE", 512, 22, 4, WHITE, align="center")
    cv.text("SUNDAY 6 DECEMBER 2026 - WORLD NEWS IN ONE PAGE",
            512, 68, 2, AMBER, align="center")
    cv.rect(0, 108, W, 112, AMBER)
    # Lead story panel.
    cv.rect(24, 124, 1000, 452, WHITE)
    cv.border(24, 124, 1000, 452, 3, NAVY)
    draw_scene(cv)
    cv.text("LEAD - SOUTH ASIA", 520, 142, 2, RED)
    cv.text("GUNMEN STORM PAKISTAN", 520, 172, 3, NAVY)
    cv.text("MINE; BARRICK HALTS WORK", 520, 202, 3, NAVY)
    cv.rect(520, 236, 988, 240, AMBER)
    body = ("EIGHT HOSTAGES KILLED, INCLUDING AN AUSTRALIAN AND TWO "
            "SOUTH AFRICANS, AS MILITANTS SEIZED THE REKO DIQ "
            "COPPER-GOLD SITE. TROOPS FREED MORE THAN 1,000 STAFF; "
            "ALL SEVEN ATTACKERS WERE KILLED.")
    cv.text_block(wrap(body, 468, 2), 520, 252, 2, INK, 18)
    cv.text("REUTERS - XINHUA - 6 DEC 2026", 520, 362, 2, RED)
    cv.border(520, 396, 740, 436, 2, NAVY)
    cv.text("8 KILLED", 630, 409, 2, INK, align="center")
    cv.border(752, 396, 988, 436, 2, NAVY)
    cv.text("1,000+ FREED", 870, 409, 2, INK, align="center")
    # Four story cards.
    draw_card(cv, 24, 468, RED, "MIDDLE EAST",
              ["HAMAS ARMED-WING CHIEF", "KILLED IN GAZA STRIKE"],
              "ISRAEL SAYS NAFEZ SBEIH DIED IN AN OVERNIGHT STRIKE ON "
              "GAZA CITY. SIX PEOPLE WERE KILLED, HOSPITAL OFFICIALS SAID.",
              "REUTERS - 6 DEC 2026", "building")
    draw_card(cv, 525, 468, GOLD, "THE GULF",
              ["SAUDI DEFENCES DOWN", "FOUR HOUTHI DRONES"],
              "FOUR DRONES WERE INTERCEPTED ON SUNDAY, THREE HEADED FOR "
              "THE CAPITAL. THE COALITION STRUCK LAUNCHERS IN SANAA AND DHAMAR.",
              "ARAB NEWS - 6 DEC 2026", "tower")
    draw_card(cv, 24, 700, TEAL, "ASIA",
              ["TUNNEL FIRE KILLS 26", "IN CHINA"],
              "A TRUCK TYRE CAUGHT FIRE IN THE JIKENG TUNNEL IN FUJIAN, "
              "TRAPPING A BUS. ALL 26 DEAD WERE PASSENGERS; 10 WERE HURT.",
              "XINHUA - 6 DEC 2026", "tunnel")
    draw_card(cv, 525, 700, SLATE, "AFRICA",
              ["HEAVY FIGHTING ERUPTS", "IN BAIDOA, SOMALIA"],
              "CLASHES BROKE OUT IN THE SOMALI CITY ON SUNDAY, WOUNDING "
              "AT LEAST EIGHT. AID GROUP MSF WARNS A HOSPITAL IS CAUGHT "
              "IN THE FIGHTING.",
              "REUTERS - 6 DEC 2026", "skyline")
    # Wire brief footer.
    cv.rect(0, 932, W, H, NAVY)
    cv.text("WIRE BRIEF - HORMUZ: US PROBES DOWNED F-16 AS POSSIBLE "
            "FRIENDLY FIRE", 512, 948, 2, WHITE, align="center")
    cv.text("CNN - 6 DEC 2026 - ALL STORIES REPORTED 6 DECEMBER 2026",
            512, 976, 2, AMBER, align="center")
    return cv


def main():
    outdir = (os.environ.get("MAKEFUN_OUTPUT_DIR")
              or os.environ.get("OUT") or "/output")
    os.makedirs(outdir, exist_ok=True)
    cv = draw()
    path = os.path.join(outdir, "entry.png")
    size = write_png(cv, path)
    print("wrote %s (%d bytes)" % (path, size))


if __name__ == "__main__":
    main()
