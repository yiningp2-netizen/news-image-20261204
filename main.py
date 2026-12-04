#!/usr/bin/env python3
"""make.fun bounty entry: "Sum up 4 December's world news in one image".

Generates a 1024x1024 PNG news poster summarising the world news of
Friday 4 December 2026.  Pure Python 3 standard library only: no network,
no third-party packages, no Pillow.  The PNG is encoded by hand
(zlib + struct + binascii) and all text is drawn with an embedded 5x7
bitmap font, so the output is fully deterministic: running the program
twice produces byte-identical files.

Usage:
    python3 main.py                 # writes /output/entry.png
    python3 main.py out/entry.png   # writes to the given path instead

Output: PNG, 1024x1024, RGB, at most 1 MiB.
"""

import binascii
import os
import struct
import sys
import zlib

WIDTH, HEIGHT = 1024, 1024

# ---------------------------------------------------------------------------
# Colours
# ---------------------------------------------------------------------------
BG = (10, 30, 60)          # deep navy background
PANEL = (16, 42, 78)       # slightly lighter navy (unused accent)
WHITE = (255, 255, 255)
AMBER = (245, 166, 35)     # accent
MUTED = (185, 198, 216)    # secondary text
BODY = (232, 238, 245)     # body text, near-white
RULE = (61, 92, 138)       # hairline divider

# ---------------------------------------------------------------------------
# 5x7 bitmap font.  Each glyph is 7 rows of 5 characters ('#' = pixel on).
# Only the characters used by this poster are included; anything else
# renders as '?'.
# ---------------------------------------------------------------------------
FONT = {
    'A': ("#####", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'B': ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    'C': (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    'D': ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    'E': ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    'F': ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    'G': (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    'H': ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    'I': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    'J': ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    'K': ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    'L': ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    'M': ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    'N': ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    'O': (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'P': ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    'Q': (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    'R': ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    'S': (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    'T': ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    'U': ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    'V': ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    'W': ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    'X': ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    'Y': ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    'Z': ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    '0': (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    '1': ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    '2': (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    '3': ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    '4': ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    '5': ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    '6': (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    '7': ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    '8': (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    '9': (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    ' ': (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    '.': (".....", ".....", ".....", ".....", ".....", ".....", ".##.."),
    ',': (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ':': (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ';': (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    '-': (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    '!': ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    '?': (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '/': ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    '%': ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    '$': ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    '(': ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ')': ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    '&': (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    '+': (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    '=': (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    # Filled bullet.
    '\u2022': (".....", ".....", ".###.", ".###.", ".###.", ".....", "....."),
}

# Normalise fancy punctuation to the ASCII the font supports.
_NORMALISE = {
    "\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
    "\u2013": "-", "\u2014": "-", "\u00a0": " ",
}


def normalise(text):
    return "".join(_NORMALISE.get(ch, ch) for ch in text.upper())


def glyph(char):
    return FONT.get(char, FONT['?'])


def text_width(text, scale):
    """Pixel width of text at the given integer scale."""
    if not text:
        return 0
    return len(text) * 6 * scale - scale


def wrap_text(text, max_width, scale):
    """Greedy word wrap.  Returns a list of lines (each <= max_width)."""
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        trial = word if not current else current + " " + word
        if text_width(trial, scale) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            # A single over-long word is hard-split by character.
            while text_width(word, scale) > max_width:
                cut = max_width // (6 * scale)
                lines.append(word[:cut])
                word = word[cut:]
            current = word
    if current:
        lines.append(current)
    return lines


# ---------------------------------------------------------------------------
# Framebuffer and drawing
# ---------------------------------------------------------------------------
class Canvas:
    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.pixels = bytearray(colour * (width * height))

    def set_pixel(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            i = (y * self.width + x) * 3
            self.pixels[i:i + 3] = bytes(colour)

    def fill_rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        row = bytes(colour) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.width + x0) * 3
            self.pixels[i:i + len(row)] = row

    def draw_text(self, text, x, y, scale, colour):
        """Draw text with its top-left corner at (x, y)."""
        text = normalise(text)
        cx = x
        for char in text:
            rows = glyph(char)
            for r in range(7):
                bits = rows[r]
                for c in range(5):
                    if bits[c] == '#':
                        self.fill_rect(cx + c * scale, y + r * scale,
                                       scale, scale, colour)
            cx += 6 * scale
        return cx


# ---------------------------------------------------------------------------
# PNG encoding (colour type 2, RGB, 8-bit, no interlace)
# ---------------------------------------------------------------------------
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", binascii.crc32(kind + data) & 0xFFFFFFFF)
    return out


def png_bytes(canvas):
    raw = bytearray()
    stride = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)  # filter type 0 (none)
        start = y * stride
        raw += canvas.pixels[start:start + stride]
    ihdr = struct.pack(">IIBBBBB", canvas.width, canvas.height,
                       8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))


# ---------------------------------------------------------------------------
# Content: the world news of Friday 4 December 2026.
# Every item was verified against real reporting published on 4 Dec 2026.
# Sources are listed in README.md.
# ---------------------------------------------------------------------------
TITLE = "4 DECEMBER 2026"
KICKER = "THE WORLD IN ONE IMAGE"
SUBTITLE = "FRIDAY  \u2022  FIVE STORIES THAT DEFINED THE DAY"

# (tag, tag colour, headline, one-line summary)
STORIES = [
    ("ASIA", (62, 142, 222),
     "KIM RETURNS HOME FROM CHINA",
     "Kim Jong Un crossed into North Korea at dawn after talks with Xi."),
    ("TECH", (245, 166, 35),
     "NVIDIA CHIEF: OUR AI CHIPS ARE SMUGGLED INTO CHINA",
     "Jensen Huang told the US Senate that Nvidia chips are reaching China."),
    ("UKRAINE", (229, 72, 77),
     "RUSSIAN STRIKE HITS KYIV SHOPPING MALL, FOUR KILLED",
     "A Russian strike hit a shopping mall in Kyiv, killing four people."),
    ("MIDDLE EAST", (31, 158, 142),
     "500 TROOPS TO DEPLOY TO GAZA WITHIN 60 DAYS",
     "A US-led force will send up to 500 troops to Gaza over the next 60 days."),
    ("CLIMATE", (47, 163, 107),
     "STRONGEST EL NINO ON RECORD TO LAST UNTIL MARCH 2027",
     "The WMO says the strongest El Nino since 1950 lasts until March 2027."),
]

FOOTER_LINES = [
    "ALSO: BITCOIN $52,358, TWO-YEAR LOW  \u2022  GERMANY SENDS MORE IRIS-T MISSILES",
    "SOURCES: REUTERS  \u2022  KCNA  \u2022  WMO  \u2022  UN NEWS",
]

MARGIN = 48
TEXT_X = 72
TEXT_W = WIDTH - MARGIN - TEXT_X   # 904 px


def build_image():
    canvas = Canvas(WIDTH, HEIGHT, BG)

    # Header.
    canvas.draw_text(KICKER, MARGIN, 38, 3, AMBER)
    canvas.draw_text(TITLE, MARGIN, 70, 8, WHITE)
    canvas.draw_text(SUBTITLE, MARGIN, 140, 3, MUTED)
    canvas.fill_rect(MARGIN, 172, WIDTH - 2 * MARGIN, 4, AMBER)

    # Stories.  Headlines at scale 5 (35 px glyphs, 38 px pitch),
    # body text at scale 3 (21 px glyphs, 24 px pitch).
    y = 198
    for index, (tag, colour, headline, summary) in enumerate(STORIES):
        head_lines = wrap_text(normalise(headline), TEXT_W, 5)
        body_lines = wrap_text(normalise(summary), TEXT_W, 3)
        assert len(head_lines) <= 2, headline
        assert len(body_lines) <= 2, summary
        block_h = 22 + 4 + len(head_lines) * 38 + 4 + len(body_lines) * 24
        canvas.fill_rect(MARGIN, y, 10, block_h, colour)
        canvas.draw_text(tag, TEXT_X, y, 3, colour)
        hy = y + 26
        for line in head_lines:
            canvas.draw_text(line, TEXT_X, hy, 5, WHITE)
            hy += 38
        by = hy + 4
        for line in body_lines:
            canvas.draw_text(line, TEXT_X, by, 3, BODY)
            by += 24
        y += block_h
        if index < len(STORIES) - 1:
            canvas.fill_rect(MARGIN, y + 3, WIDTH - 2 * MARGIN, 2, RULE)
        y += 8

    # Footer.
    fy = y + 2
    for line in FOOTER_LINES:
        canvas.draw_text(line, MARGIN, fy, 2, MUTED)
        fy += 18
    assert fy <= HEIGHT - 8, "layout overflow: footer ends at %d" % fy
    return canvas


def main(argv):
    out_path = argv[1] if len(argv) > 1 else os.environ.get(
        "ENTRY_OUTPUT", "/output/entry.png")
    canvas = build_image()
    data = png_bytes(canvas)
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(out_path, "wb") as fh:
        fh.write(data)
    print("wrote %s (%d bytes, %dx%d)" % (out_path, len(data), WIDTH, HEIGHT))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
