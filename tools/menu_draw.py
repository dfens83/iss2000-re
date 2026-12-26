#!/usr/bin/env python3
"""
menu_draw.py - Draw a sketch of Main Select from a ROM, without an emulator.

Usage:
    python3 tools/menu_draw.py rom/baserom.z64 [LINE]
    python3 tools/menu_draw.py build/iss2000-career-v0.3.2.z64 2

LINE is the chosen line, from 1. The picture goes to notes/dumps/menu_<ROM>.png, a
folder Git ignores: it holds letters of the game, so never commit or publish it.

Extracted from the ROM: letters, glow and places. Drawn plainly instead: the ball,
the dots, all colours and the background. Good for checking places, not looks.
"""
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from menu_career import SEG, SPRITES  # noqa: E402
from menu_check import lines  # noqa: E402
from resources import unpack  # noqa: E402

W, H = 320, 240
CROPS, SHEET, SHEET_RAM = 0x803D92DC, 0x22, 0x8023DC00
BAR, TITLE = 8, range(36, 45)           # sprites


def draw(rom, chosen):
    art, menu = unpack(rom, SHEET), lines(rom)
    pic = [[(30, 110, 220)] * W for _ in range(H)]

    def sprite(n, ox, oy, colour, strength=1.0):
        _, crop, _, at = struct.unpack_from(">HHII", rom, SPRITES - SEG + 12 * n)
        at, crop, flag = at - SEG, crop - 1, 0
        while not flag & 0x80:
            flag, w, h, _, x, y, s, t = struct.unpack_from(">BBBBhhHH", rom, at)
            at += 12
            crop += flag >> 4 & 1
            cw, ch, _, _, _, data = struct.unpack_from(">HHBBHI", rom, CROPS - SEG + 12 * crop)
            data -= SHEET_RAM
            for j in range(h):
                for i in range(w):
                    u, v, px, py = s // 32 + i, t // 32 + j, ox + x + i, oy + y + j
                    if u >= cw:                 # mirrored
                        u = 2 * cw - 1 - u
                    if v >= ch or not (0 <= px < W and 0 <= py < H):
                        continue
                    a = (art[data + (v * cw + u) // 2] >> (0 if u & 1 else 4) & 15) / 15 * strength
                    pic[py][px] = tuple(int(p * (1 - a) + c * a) for p, c in zip(pic[py][px], colour))

    for line in menu:
        x, y = line["bar"]
        for py in range(y, min(y + 19, H)):
            pic[py][120:310] = [tuple(c // 3 for c in p) for p in pic[py][120:310]]
        sprite(BAR, x, y, (60, 60, 200), 0.6)
    for py in range(H):
        for px in range(W):
            if (px - 72) ** 2 + (py - 143) ** 2 < 104 ** 2:
                pic[py][px] = (140, 220, 250)
    for n, line in enumerate(menu, 1):
        x, y = line["dot"]
        for j in range(-6, 7):
            for i in range(-6, 7):
                if i * i + j * j < 30 and 0 <= y + 7 + j < H:
                    pic[y + 7 + j][x + 7 + i] = (90, 250, 230) if n == chosen else (20, 20, 200)
        if n == chosen:
            sprite(line["glow"], 0, 0, (255, 255, 60))
        sprite(line["label"], 0, 0, (255, 255, 255))
    for n in TITLE:
        sprite(n, 0, 0, (230, 240, 255))
    return pic


def png(pic, scale=2):
    rows = b"".join((b"\0" + b"".join(bytes(p) * scale for p in row)) * scale for row in pic)

    def chunk(name, data):
        return struct.pack(">I", len(data)) + name + data + struct.pack(">I", zlib.crc32(name + data))
    head = struct.pack(">IIBBBBB", len(pic[0]) * scale, len(pic) * scale, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    source = Path(sys.argv[1])
    out = Path(__file__).resolve().parent.parent / "notes/dumps" / ("menu_%s.png" % source.stem)
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(png(draw(source.read_bytes(), int(sys.argv[2]) if len(sys.argv) == 3 else 1)))
    print("wrote", out)
