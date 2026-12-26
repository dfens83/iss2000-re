#!/usr/bin/env python3
"""
career_layouts.py - Rearrange career sprite layouts for the video plugin.

Usage:
    python3 tools/career_layouts.py rom/baserom.z64    # list what changes

tools/build_patch.py calls layouts() for "make": "career_layouts:layouts".
No art is added: the same texels are drawn in the same places.

Two faults seen with the Project64 plugin tested (Jabo), none expected on a
console; the causes are inferred from screenshots:
 1. smoothing mixes in the texel next to a piece: a line at the seam when that
    texel is empty (File Select). The seam moves to where that texel is filled;
 2. the end pieces of the picture frame, 24 texels long, are one pixel late.
    They are cut into 8 and 16; room comes from joining plain pieces.
The faults common to the whole game are handled in tools/sprite_draw.py. That
code needs the starts as the ROM has them: never lower them here.

A layout entry has 12 bytes: flag, w, h, z, x, y (signed), s, t (1/32 texel).
Flag 0x10 = next crop, 0x80 = last entry.
"""
import struct
import sys

import mirror_check

SEG = mirror_check.SEG
ENTRY = ">BBBBhhHH"
PANELS = (0x804CCD94, 0x804CCFB0, 0x804CD1CC)  # File Select: 79/00 to 79/02
FRAME = 0x804CCA34                      # sprites 77/47 and 76/50


def read(rom, ram):
    out = []
    while not out or not out[-1][0] & 0x80:
        out.append(struct.unpack_from(ENTRY, rom, ram - SEG + 12 * len(out)))
    return out


def cut(e, widths, heights):
    """Cut one entry into a grid of smaller ones."""
    out, y = [], 0
    for h in heights:
        x = 0
        for w in widths:
            out.append((0, w, h, e[3], e[4] + x, e[5] + y,
                        (e[6] + 32 * x) & 0xFFFF, (e[7] + 32 * y) & 0xFFFF))
            x += w
        y += h
    assert (x, y) == e[1:3]
    return out


def pack(entries):
    """Set the flags again (one crop) and return bytes."""
    n = len(entries)
    flag = lambda i: (0x10 if i == 0 else 0) | (0x80 if i == n - 1 else 0)
    return b"".join(struct.pack(ENTRY, flag(i), *e[1:]) for i, e in enumerate(entries))


def panel(entries):
    """Move the seam before the mirrored right side 8 texels to the right.

    The art fills columns 11-47; column 48 is empty. At a seam the plugin's
    smoothing takes a quarter of the next column, so the seam must not be
    at column 48. Same number of entries, same texels on the console.
    """
    out = []
    for e in entries:
        if e[4] + e[1] == 252 and e[6] == 0x200 and e[1] <= 24:
            e = (e[0], e[1] + 8) + e[2:]
        elif e[6] == 0x7A00:
            assert e[1] == 48 and e[4] == 252
            e = (e[0], 40) + e[2:4] + (260, e[5], 0x7B00, e[7])
        out.append(e)
    return out


def frame(entries):
    out = []
    low = sorted((e for e in entries if e[6:] == (0x300, 0x300)), key=lambda e: e[4])
    for a, b in zip(low[::2], low[1::2]):
        assert b[4] == a[4] + 8
        out.append((0, 16) + a[2:6] + (20 * 32, 0x300))  # columns 20-35 are plain
    for e in entries:
        if e in low:
            continue
        out += cut(e, (8, 16), (16, 8)) if e[1:3] == (24, 24) and any(e[6:]) else [e]
    return out


def layouts(rom):
    """Return [(ROM offset, bytes)]."""
    out = []
    old = read(rom, FRAME)
    data = pack(frame(old))
    assert len(data) <= 12 * len(old)
    out.append((FRAME - SEG, data))
    for ram in PANELS:
        old = read(rom, ram)
        new = panel(old)
        out += [(ram - SEG + 12 * i, struct.pack(ENTRY, *n))
                for i, (o, n) in enumerate(zip(old, new)) if o != n]
    return out


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "rb") as f:
        for off, data in layouts(f.read()):
            print("0x%06X  %d bytes" % (off, len(data)))


if __name__ == "__main__":
    main()
