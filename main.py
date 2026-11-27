"""Entry for make.fun bounty "Sum up 27 November's world news in one image".

Draws a one-page newspaper front page (1024x1024) summing up Friday
27 November 2026, entirely with vector-style illustration drawn in code
-- no photographs, no copied artwork -- then writes it to
/output/entry.png (or $MAKEFUN_OUTPUT_DIR outside the grader) and to
entry.png next to this script.

Python 3.8+ (tested on 3.12.3), standard library only, no network.
Deterministic: two runs produce byte-identical PNG output (fixed zlib
level, no timestamps or metadata chunks in the PNG).
"""

import os
import struct
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUTPUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

W, H = 1024, 1024

PAPER = (247, 242, 231)   # newsprint cream
INK = (17, 17, 17)        # near-black
RED = (176, 42, 30)       # headline red
BLUE = (31, 78, 121)      # deep blue
NAVY = (22, 36, 62)       # night sky
GOLD = (212, 160, 44)     # accent gold
GRAY = (110, 108, 100)    # muted grey
LIGHT = (233, 226, 210)   # pale panel
SKY = (196, 214, 228)     # pale sky blue
WHITE = (255, 255, 255)

# ---------------------------------------------------------------- font --
# 5x7 bitmap font. Each glyph is 7 rows of 5 cells ('#' = on, '.' = off).
# All image text is upper-cased before drawing, so only capitals, digits
# and punctuation are needed.
FONT = {
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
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
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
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
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".....", ".##..", ".##..", ".....", ".##.."),
    ";": (".....", ".##..", ".....", ".##..", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".....", ".....", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "\u2022": (".....", ".....", ".###.", ".###.", ".###.", ".....", "....."),
    "\u2014": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "\u00c9": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
}

GLYPH_W, GLYPH_H, ADVANCE = 5, 7, 6


def text_width(text, scale):
    return sum(ADVANCE for _ in text) * scale - scale


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def outline(self, x, y, w, h, color, t=1):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x0 + a, y0 + b, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def triangle(self, pts, color):
        (x0, y0), (x1, y1), (x2, y2) = pts
        ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
        for yy in range(ymin, ymax + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x2, y2), (x0, y0))):
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by):
                    xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
            if len(xs) >= 2:
                for xx in range(int(min(xs)), int(max(xs)) + 1):
                    self.set(xx, yy, color)

    def burst(self, cx, cy, r1, r2, spikes, color):
        import math
        pts = []
        for i in range(spikes * 2):
            r = r1 if i % 2 == 0 else r2
            a = math.pi * i / spikes
            pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
        for i in range(len(pts)):
            self.triangle([(cx, cy), pts[i], pts[(i + 1) % len(pts)]], color)

    # ------------------------------------------------------------ text --
    def glyph(self, x, y, ch, scale, color):
        rows = FONT.get(ch)
        if rows is None:
            return
        for r, row in enumerate(rows):
            for c, cell in enumerate(row):
                if cell == "#":
                    self.rect(x + c * scale, y + r * scale, scale, scale, color)

    def text(self, x, y, s, scale, color, align="left"):
        s = s.upper().replace("\u00e9", "E").replace("\u2019", "'")
        w = text_width(s, scale)
        if align == "center":
            x -= w // 2
        elif align == "right":
            x -= w
        for ch in s:
            self.glyph(x, y, ch, scale, color)
            x += ADVANCE * scale
        return w

    def wrap(self, s, scale, max_w):
        s = s.upper().replace("\u00e9", "E").replace("\u2019", "'")
        words, lines, cur = s.split(" "), [], ""
        for word in words:
            trial = (cur + " " + word).strip()
            if text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, scale, color, max_w, leading=None):
        leading = leading or int(GLYPH_H * scale * 1.45)
        for line in self.wrap(s, scale, max_w):
            self.text(x, y, line, scale, color)
            y += leading
        return y


# ------------------------------------------------------------- artwork --
def draw_drone_scene(c, x, y, w, h):
    """Night sky over Kuwait: a drone, a burst, an oil derrick."""
    c.rect(x, y, w, h, NAVY)
    for sx, sy, r in ((18, 20, 2), (60, 44, 1), (120, 16, 2), (180, 52, 1),
                      (250, 24, 2), (300, 60, 1), (90, 70, 1), (210, 84, 1)):
        c.circle(x + sx, y + sy, r, WHITE)
    # moon
    c.circle(x + w - 52, y + 44, 22, GOLD)
    c.circle(x + w - 60, y + 38, 18, NAVY)
    # flight path (dashed)
    for i in range(0, 150, 14):
        c.rect(x + 30 + i, y + 150 + i // 6, 8, 2, (140, 150, 175))
    # drone
    dx, dy = x + 150, y + 120
    c.rect(dx - 34, dy - 8, 68, 16, (200, 205, 215))
    c.rect(dx - 12, dy - 16, 24, 10, (200, 205, 215))
    c.rect(dx - 4, dy + 8, 8, 14, (160, 165, 178))
    for ax in (dx - 44, dx + 44):
        c.line(ax - 14, dy - 16, ax + 14, dy - 16, (200, 205, 215), 2)
        c.circle(ax, dy - 18, 4, (200, 205, 215))
    c.circle(dx - 30, dy, 3, RED)
    c.circle(dx + 30, dy, 3, RED)
    # explosion burst on the ground
    bx, by = x + w - 70, y + h - 78
    c.burst(bx, by, 44, 20, 9, GOLD)
    c.burst(bx, by, 26, 12, 9, RED)
    c.circle(bx, by, 10, WHITE)
    # ground + oil derrick
    c.rect(x, y + h - 46, w, 46, (12, 20, 36))
    c.line(x, y + h - 46, x + w, y + h - 46, (90, 100, 125), 2)
    tx = x + 46
    c.line(tx, y + h - 46, tx + 26, y + h - 118, INK, 3)
    c.line(tx + 52, y + h - 46, tx + 26, y + h - 118, INK, 3)
    c.line(tx + 6, y + h - 70, tx + 46, y + h - 70, INK, 2)
    c.line(tx + 12, y + h - 94, tx + 40, y + h - 94, INK, 2)
    c.text(x + 14, y + h - 34, "KUWAIT", 2, (200, 205, 215))


def draw_storm_scene(c, x, y, w, h):
    """Storm cloud, rain and lightning over a flooded street."""
    c.rect(x, y, w, h, SKY)
    # cloud
    c.circle(x + 70, y + 52, 34, (90, 100, 115))
    c.circle(x + 120, y + 40, 42, (110, 120, 135))
    c.circle(x + 170, y + 56, 32, (90, 100, 115))
    c.rect(x + 44, y + 52, 160, 34, (100, 110, 125))
    # flooded street
    c.rect(x, y + h - 30, w, 30, (70, 95, 130))
    c.line(x, y + h - 30, x + w, y + h - 30, WHITE, 2)
    for wx in (30, 90, 150, 210):
        c.line(x + wx, y + h - 16, x + wx + 34, y + h - 16, WHITE, 2)
    # rain (kept inside the panel so it never touches the body text)
    for i, rx in enumerate(range(20, w - 10, 26)):
        c.line(x + rx, y + 88, x + rx - 10, y + 104, BLUE, 2)
    # lightning bolt (drawn last so it strikes over the water)
    c.triangle([(x + 210, y + 60), (x + 188, y + 60), (x + 200, y + 84)],
               GOLD)
    c.triangle([(x + 200, y + 84), (x + 214, y + 84), (x + 196, y + 106)],
               GOLD)


def draw_dove_scene(c, x, y, w, h):
    """A white dove with an olive branch on a pale panel."""
    c.rect(x, y, w, h, LIGHT)
    c.outline(x, y, w, h, GRAY, 1)
    cx, cy = x + w // 2 - 10, y + h // 2 - 6
    # tail
    c.triangle([(cx - 30, cy + 2), (cx - 78, cy - 14), (cx - 78, cy + 16)],
               WHITE)
    # body
    c.circle(cx, cy, 30, WHITE)
    c.circle(cx - 6, cy + 4, 26, WHITE)
    # head
    c.circle(cx + 30, cy - 22, 13, WHITE)
    c.triangle([(cx + 40, cy - 24), (cx + 54, cy - 20), (cx + 40, cy - 18)],
               GOLD)
    c.circle(cx + 33, cy - 25, 2, INK)
    # wing
    c.triangle([(cx - 18, cy - 12), (cx + 8, cy - 26), (cx + 16, cy + 2)],
               (225, 222, 210))
    # olive branch
    bx, by = x + w - 96, y + h - 44
    c.line(bx - 60, by + 8, bx, by - 10, (74, 110, 62), 3)
    for lx, ly in ((-52, 0), (-34, -4), (-16, -8)):
        c.triangle([(bx + lx, by + ly), (bx + lx + 16, by + ly - 12),
                    (bx + lx + 18, by + ly + 2)], (74, 110, 62))
        c.triangle([(bx + lx, by + ly), (bx + lx + 16, by + ly + 10),
                    (bx + lx + 18, by + ly - 4)], (96, 138, 80))


def draw_chart(c, x, y, w, h):
    """Bar chart: net migration falling to 77,000, lowest since 1997."""
    c.rect(x, y, w, h, LIGHT)
    c.outline(x, y, w, h, GRAY, 1)
    base = y + h - 34
    bars = [("PEAK", 76, GRAY), ("2024", 50, BLUE), ("2026", 26, RED)]
    bw, gap = 52, 34
    bx = x + 34
    for label, bh, color in bars:
        c.rect(bx, base - bh, bw, bh, color)
        c.text(bx + bw // 2, base + 8, label, 2, INK, align="center")
        bx += bw + gap
    c.line(x + 16, base, x + w - 16, base, INK, 2)
    c.text(x + w - 16, y + 10, "77,000", 3, RED, align="right")


# -------------------------------------------------------------- layout --
def render():
    c = Canvas(W, H, PAPER)
    MX = 36                      # margin
    RX = W - MX                  # right edge
    # --- top date line ---
    c.text(MX, 26, "FRIDAY 27 NOVEMBER 2026", 2, INK)
    c.text(RX, 26, "WORLD EDITION", 2, INK, align="right")
    c.rect(MX, 50, RX - MX, 2, INK)
    # --- masthead ---
    c.text(W // 2, 66, "THE WORLD IN ONE DAY", 8, INK, align="center")
    c.text(W // 2, 132, "FOUR STORIES THAT DEFINED FRIDAY - IN ONE PICTURE",
           2, RED, align="center")
    c.rect(MX, 156, RX - MX, 4, INK)
    c.rect(MX, 164, RX - MX, 1, INK)

    # --- lead story: Kuwait drone strike ---
    ly = 180
    c.text(MX, ly, "GULF TENSIONS SOAR", 2, RED)
    c.text(MX, ly + 24, "DRONE STRIKE IN KUWAIT", 4, INK)
    c.text(MX, ly + 56, "KILLS TWO ITALIANS", 4, INK)
    c.para(MX, ly + 100,
           "Two Italian workers were killed when a drone struck Kuwait, "
           "officials said on Friday. Tehran denied responsibility for "
           "the attack, which sharply raised tensions across the Gulf.",
           2, INK, 600)
    c.para(MX, ly + 196,
           "Kuwait said the strike hit a site employing the two men; "
           "Italy demanded answers as diplomats scrambled to contain "
           "the fallout. (Reuters / BBC)",
           2, GRAY, 600)
    draw_drone_scene(c, 664, ly, 324, 240)

    c.rect(MX, 448, RX - MX, 2, INK)

    # --- row 2: US storms (left) and Gaza (right) ---
    ry = 464
    col_w = 466
    # left: storms
    c.text(MX, ry, "THANKSGIVING IN THE DARK", 2, RED)
    c.text(MX, ry + 24, "STORMS BATTER", 3, INK)
    c.text(MX, ry + 48, "AMERICA", 3, INK)
    draw_storm_scene(c, MX, ry + 78, col_w, 100)
    c.para(MX, ry + 192,
           "Storms swept the US on Thanksgiving, leaving 900,000+ homes "
           "without power and grounding flights. New York postponed the "
           "100th Macy's parade. (BBC)",
           2, INK, col_w, leading=18)
    # right: Gaza
    gx = 522
    c.text(gx, ry, "CEASEFIRE UNDER STRAIN", 2, RED)
    c.text(gx, ry + 24, "ISRAELI STRIKES", 3, INK)
    c.text(gx, ry + 48, "KILL 10 IN GAZA", 3, INK)
    draw_dove_scene(c, gx, ry + 78, col_w, 100)
    c.para(gx, ry + 192,
           "Hamas weighed its response after Israeli strikes killed 10 "
           "in Gaza, including a Hamas political official and his wife. "
           "Fears grow for the fragile ceasefire. (Reuters / BBC)",
           2, INK, col_w, leading=18)

    c.rect(MX, 748, RX - MX, 2, INK)

    # --- row 3: UK migration band ---
    my = 764
    c.text(MX, my, "BRITAIN", 2, RED)
    c.text(MX, my + 24, "UK NET MIGRATION FALLS TO", 3, INK)
    c.text(MX, my + 48, "LOWEST SINCE 1997", 3, INK)
    c.para(MX, my + 82,
           "Net migration to Britain fell to 77,000 in the year to June, "
           "the lowest since 1997 outside the pandemic. (BBC / NYT)",
           2, INK, 600, leading=18)
    draw_chart(c, 664, my, 324, 128)

    c.rect(MX, 912, RX - MX, 2, INK)

    # --- bottom strip: in brief ---
    by = 926
    c.text(MX, by, "IN BRIEF", 2, RED)
    c.text(RX, by, "SOURCES: BBC - REUTERS - NYT - GUARDIAN", 2, GRAY,
           align="right")
    briefs = [
        "BANGKOK BLAST: NINE HURT AT OIL REFINERY, THREE CRITICALLY. (BBC)",
        "IBIZA TANKER SINKS: ONE DEAD AS DIESEL SHIP CAPSIZES. (BBC)",
        "DEPARDIEU TO STAND TRIAL OVER AN ALLEGED RAPE IN 2018. (BBC)",
    ]
    bw, gap = 304, 20
    bx = MX
    for b in briefs:
        c.para(bx, by + 22, b, 2, INK, bw, leading=20)
        bx += bw + gap

    return c


# ----------------------------------------------------------------- png --
def png_bytes(c):
    raw = bytearray()
    stride = c.w * 3
    for y in range(c.h):
        raw.append(0)  # filter: none
        raw += c.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", c.w, c.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    data = png_bytes(render())
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "entry.png").write_bytes(data)
    (HERE / "entry.png").write_bytes(data)


if __name__ == "__main__":
    main()
