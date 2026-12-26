#!/usr/bin/env python3
"""
career_background.py - Draw the missing right side of the career background.

Usage:
    python3 tools/career_background.py out.ppm   # preview of the new part

tools/build_patch.py calls blocks() for an edit with "draw":
"career_background". The 320x240 background is a set of 8-bit tiles; the NA
ROM holds 21 of 40. The other 19 are drawn here from a formula: brightness
values typed in below, spread smoothly over the empty area and dithered. No
image of the game is copied. The European game was used as a visual guide
only: plain blue, darker at the top and to the right.

The palette (ROM 0x54D250) is one ramp, black - blue - cyan, so one number
per pixel is enough: level = green + blue, 0 to about 440.
"""
import struct
import sys
from pathlib import Path

PALETTE_ROM = 0x54D250
STEP = 4  # the smooth field is solved on a grid of 4x4 pixels
# levels along the border of the empty area, (x, y, level)
BORDER = [(256, 0, 8), (256, 8, 24), (256, 16, 42), (256, 32, 74),
          (240, 32, 82), (224, 32, 104), (208, 32, 124), (192, 32, 158),
          (192, 40, 176), (192, 56, 206), (192, 72, 230), (192, 88, 248),
          (192, 104, 270), (192, 120, 294), (192, 128, 300), (176, 128, 302), (160, 128, 310),
          (144, 128, 325), (128, 128, 340), (128, 136, 356), (128, 152, 374),
          (128, 168, 395), (128, 184, 390), (128, 200, 384), (128, 216, 376),
          (128, 239, 362)]
# levels wanted far from the border, by height
FAR = [(0, 4), (32, 60), (64, 130), (96, 185), (128, 222), (160, 240),
       (200, 236), (239, 200)]
PULL = 0.004  # how strongly the far levels act at each grid point


def missing():
    """(x, y, height) of the 19 tiles, in the order of the crop table."""
    halves = [(2, 0), (3, 0), (2, 1), (3, 1), (4, 0), (4, 1)]
    tiles = [(c * 64, half * 128 + k * 32, 16 if half and k == 3 else 32)
             for c, half in halves for k in range(4)]
    return tiles[5:]


def ramp(points, t):
    for (a, u), (b, v) in zip(points, points[1:]):
        if t <= b:
            return u + (v - u) * (t - a) / (b - a)
    return points[-1][1]


def field():
    """Smooth level for each grid point of the empty area."""
    w, h = 320 // STEP + 1, 240 // STEP + 1
    empty = lambda x, y: (x > 256 or y > 32 and x > 192 or y > 128 and x > 128)
    fixed = {}
    for (x0, y0, a), (x1, y1, b) in zip(BORDER, BORDER[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            fixed[round(x / STEP), round(y / STEP)] = a + (b - a) * i / n
    far = [ramp(FAR, y * STEP) for y in range(h)]
    v = {(x, y): fixed.get((x, y), far[y]) for y in range(h) for x in range(w)
         if empty(x * STEP, y * STEP) or (x, y) in fixed}
    free = [p for p in v if p not in fixed]
    for _ in range(220):  # over-relaxed Gauss-Seidel
        for x, y in free:
            near = [v[q] for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)) if q in v]
            goal = (sum(near) + 4 * PULL * far[y]) / (len(near) + 4 * PULL)
            v[x, y] += 1.7 * (goal - v[x, y])
    return v


def beams(x, y):
    """Faint curved streaks, so that the area is not a flat gradient."""
    if x < 192:
        inside = min(x - 128, y - 128)
    elif y < 128:
        inside = min(x - 192, y - 32)
    else:
        inside = max(x - 192, min(x - 128, y - 128))
    fade = min(1.0, max(0.0, inside / 48))
    out = 0.0
    for radius, width, gain in ((150, 9, 16), (205, 14, 20), (262, 8, 12)):
        d = (((x - 90) ** 2 + (y - 262) ** 2) ** 0.5 - radius) / width
        out += gain * fade / (1 + d * d)
    return out


def blocks(base):
    """The 19 tiles as palette indices, 0x8C00 bytes."""
    ramp_ = sorted(((c >> 6 & 31) * 8 + (c >> 1 & 31) * 8, i) for i, c in
                   enumerate(struct.unpack_from(">256H", base, PALETTE_ROM))
                   if (c >> 11) <= 2 and i)
    levels = {}
    for lev, i in ramp_:
        levels.setdefault(lev, i)
    levels = sorted(levels.items())
    # nearest entry at or below each level, and the next one
    table = []
    k = 0
    for lev in range(500):
        while k + 1 < len(levels) and levels[k + 1][0] <= lev:
            k += 1
        table.append((levels[k], levels[min(k + 1, len(levels) - 1)]))
    bayer = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5]
    v, out = field(), bytearray()
    for tx, ty, h in missing():
        for y in range(ty, ty + h):
            for x in range(tx, tx + 64):
                gx, gy, fx, fy = x // STEP, y // STEP, x % STEP / STEP, y % STEP / STEP
                val = sum(v[gx + a, gy + b] * (fx if a else 1 - fx) * (fy if b else 1 - fy)
                          for a in (0, 1) for b in (0, 1)) + beams(x, y)
                (l0, i0), (l1, i1) = table[max(0, min(499, int(val)))]
                part = (val - l0) / (l1 - l0) if l1 > l0 else 0
                out.append(i1 if part > (bayer[y % 4 * 4 + x % 4] + 0.5) / 16 else i0)
    return bytes(out)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(Path(__file__).resolve().parent.parent / "rom/baserom.z64", "rb") as f:
        base = f.read()
    pal = [bytes((c >> s & 31) * 255 // 31 for s in (11, 6, 1))
           for c in struct.unpack_from(">256H", base, PALETTE_ROM)]
    data, img, k = blocks(base), bytearray(320 * 240 * 3), 0
    for tx, ty, h in missing():
        for y in range(ty, ty + h):
            for x in range(tx, tx + 64):
                img[(y * 320 + x) * 3:(y * 320 + x) * 3 + 3] = pal[data[k]]
                k += 1
    with open(sys.argv[1], "wb") as f:
        f.write(b"P6 320 240 255\n" + bytes(img))
    print("%d bytes in 19 tiles" % len(data))


if __name__ == "__main__":
    main()
