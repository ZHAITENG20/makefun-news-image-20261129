"""make.fun bounty entry: Sum up 29 November 2026 world news in one image.

Deterministic, offline, pure-stdlib Python 3 program.
It writes a 1024x1024 PNG to /output/entry.png (the path the bounty
specifies); if that directory cannot be created, it writes to
output/entry.png next to this file instead. No network, no clock,
no randomness: two runs produce byte-identical output.

Run:  python3 main.py
News covered: eight stories reported on Sunday 29 November 2026
(see NEWS.md for sources and date checks).
"""

import hashlib
import os
import struct
import sys
import zlib

WIDTH = 1024
HEIGHT = 1024

NAVY = (16, 35, 63)
GOLD = (201, 162, 39)
GOLD_LIGHT = (232, 199, 102)
WHITE = (255, 255, 255)
INK = (16, 35, 63)
GREY = (74, 85, 104)
CARD = (247, 248, 250)
BORDER = (217, 222, 230)
FOOT = (90, 100, 114)

# 5x7 bitmap font, '#' = pixel on. Uppercase ASCII, digits and the
# punctuation used by the headlines below.
FONT = {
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
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "...#.", "..#..", ".#...", "#...."),
}

# (number, headline, detail, accent colour)
# Every story was reported on Sunday 29 November 2026; see NEWS.md.
ITEMS = [
    ("01", "SPAIN SWINGS RIGHT: PP AND VOX WIN MAJORITY",
     "PM Sanchez concedes defeat after eight years in office.",
     (178, 34, 34)),
    ("02", "PAKISTAN SENDS TROOPS TO SAUDI ARABIA",
     "Deployment follows Houthi strikes on Jeddah port and gas sites.",
     (146, 90, 16)),
    ("03", "TWO TANKERS HIT MINES IN STRAIT OF HORMUZ",
     "Iran reports the strikes as a US blockade of its ports continues.",
     (13, 92, 102)),
    ("04", "RUSSIA SAYS 1,246 DRONES DOWNED OVERNIGHT",
     "Strikes across Ukraine kill at least 10 people.",
     (90, 60, 140)),
    ("05", "EISENKOT REJECTS NETANYAHU UNITY OFFER",
     "Talks on a rotating premiership end with no deal in sight.",
     (16, 60, 120)),
    ("06", "ISRAEL APPROVES GAZA STABILIZATION FORCE",
     "Pilot deployment is a first step in the US-backed Gaza plan.",
     (34, 110, 60)),
    ("07", "TAIWAN RULING PARTY GAINS IN LOCAL VOTE",
     "DPP nearly doubles its local areas, KMT holds Taipei.",
     (120, 70, 20)),
    ("08", "SHENZHOU-23 HEADS HOME FROM SPACE STATION",
     "Chinese capsule carries three astronauts, one from Pakistan.",
     (180, 110, 20)),
]


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_rect(px, x, y, w, h, color):
    for yy in range(max(0, y), min(HEIGHT, y + h)):
        base = (yy * WIDTH + max(0, x)) * 3
        for xx in range(max(0, x), min(WIDTH, x + w)):
            i = (yy * WIDTH + xx) * 3
            px[i], px[i + 1], px[i + 2] = color


def draw_text(px, x, y, text, scale, color):
    text = text.upper()  # the bitmap font only defines uppercase glyphs
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            line = glyph[row]
            for col in range(5):
                if line[col] == "#":
                    draw_rect(px, cx + col * scale, y + row * scale,
                              scale, scale, color)
        cx += 6 * scale


def draw_centered(px, y, text, scale, color):
    draw_text(px, (WIDTH - text_width(text, scale)) // 2, y, text, scale,
              color)


def wrap(text, max_chars):
    words, lines, cur = text.split(" "), [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def render():
    px = bytearray([255]) * (WIDTH * HEIGHT * 3)
    # Header.
    draw_rect(px, 0, 0, WIDTH, 168, NAVY)
    draw_rect(px, 0, 168, WIDTH, 8, GOLD)
    draw_centered(px, 24, "29 NOVEMBER 2026", 5, WHITE)
    draw_centered(px, 76, "WORLD NEWS IN ONE IMAGE", 3, GOLD_LIGHT)
    draw_centered(px, 118, "SUNDAY - THE DAY IN EIGHT STORIES", 2, WHITE)
    # Story rows.
    y = 184
    for number, headline, detail, accent in ITEMS:
        draw_rect(px, 16, y, 992, 90, CARD)
        draw_rect(px, 16, y, 992, 1, BORDER)
        draw_rect(px, 16, y + 89, 992, 1, BORDER)
        draw_rect(px, 16, y, 12, 90, accent)
        draw_text(px, 48, y + 18, number, 3, accent)
        lines = wrap(headline, 48)
        ly = y + 14
        for line in lines:
            draw_text(px, 112, ly, line, 3, INK)
            ly += 26
        draw_text(px, 112, y + 58, detail, 2, GREY)
        y += 96
    # Footer.
    draw_centered(px, 962, "SOURCES: REUTERS, PBS, BBC, AL JAZEERA, THE GUARDIAN",
                  2, FOOT)
    draw_centered(px, 986, "ALL STORIES REPORTED ON SUNDAY 29 NOVEMBER 2026",
                  2, FOOT)
    return bytes(px)


def png_bytes(rgb):
    def chunk(kind, data):
        out = struct.pack(">I", len(data)) + kind + data
        return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", WIDTH, HEIGHT, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = WIDTH * 3
    for row in range(HEIGHT):
        raw.append(0)
        raw += rgb[row * stride:(row + 1) * stride]
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def output_path():
    for candidate in ("/output/entry.png", "output/entry.png"):
        directory = os.path.dirname(candidate)
        try:
            os.makedirs(directory, exist_ok=True)
            return candidate
        except OSError:
            continue
    return "output/entry.png"


def main():
    data = png_bytes(render())
    path = output_path()
    with open(path, "wb") as fh:
        fh.write(data)
    digest = hashlib.sha256(data).hexdigest()
    print("wrote %s (%d bytes, sha256 %s)" % (path, len(data), digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
