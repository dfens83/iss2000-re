#!/usr/bin/env python3
"""
career_shapes.py - Draw the "Career" letters for the career mode.

Usage:
    python3 tools/career_shapes.py    # print them as text

tools/build_patch.py calls it for "draw": "career_shapes:letters".

letters(): the word "Career" that drifts over the career background, one sheet
of 96x32, 4-bit intensity: C, a, r, e in two sizes; the layouts reuse them.
Origin:
- extracted: sheet size and format, the cells and the distance between letters
  (layouts of sprites 51/10 and 51/11);
- created: the letters. This sheet was not found in the ROM
  (search: notes/journal.md, 2026-12-26), so they are drawn here after public stills of the European version
  (docs/sources.md). Widths, heights, slant and position in the cells were
  measured on those stills and agree with the layouts within one pixel;
- inferred: the empty row above each letter.
"""
import sys

SLANT = 0.4       # pixels to the right per pixel up
FINE = 6          # samples per pixel and axis, for smooth edges

# letter: cell x, first column, width at the base line, height
BIG = (14, {"C": (0, 1, 15.2, 13), "a": (24, 0, 16.4, 11), "r": (48, 1, 12.2, 11), "e": (72, 0, 16.0, 11)})
SMALL = (28, {"C": (0, 1, 13.0, 11), "a": (24, 0, 13.8, 9), "r": (48, 1, 10.8, 9), "e": (64, 3, 13.4, 9)})


def box(u, v, x0, y0, x1, y1, r=0.0, corners=""):
    """Inside a box? corners: which of a (bottom left), b (bottom right),
    c (top left), d (top right) are round, with radius r."""
    if not (x0 <= u < x1 and y0 <= v < y1):
        return False
    for name, cx, cy, sx, sy in (("a", x0 + r, y0 + r, -1, -1), ("b", x1 - r, y0 + r, 1, -1),
                                 ("c", x0 + r, y1 - r, -1, 1), ("d", x1 - r, y1 - r, 1, 1)):
        dx, dy = (u - cx) * sx, (v - cy) * sy
        if name in corners and dx > 0 and dy > 0 and dx * dx + dy * dy > r * r:
            return False
    return True


def ink(letter, u, v, w, h):
    """Is the point drawn? u from the left, v up from the base line, upright."""
    s, t = 0.21 * h + 2.3, 0.05 * h + 1.45      # stem and bar thickness
    r = 0.27 * h
    if letter == "C":
        w += 1.4 * (1 - v / h)                  # the lower bar is a little longer
        return box(u, v, 0, 0, w, h, r, "ac") and not box(u, v, s, t, w, h - t, r / 2, "ac")
    if letter == "r":
        return box(u, v, 0, 0, s, h) or box(u, v, 0, h - t, w, h)
    mid = 0.5 * h
    if letter == "e":
        return (box(u, v, 0, 0, w, h, r, "acd")
                and not box(u, v, s, mid + t / 2, w - s + 1, h - t, 0.6, "abcd")
                and not box(u, v, s, t, w, mid - t / 2, 0.6, "ac"))
    top = 0.64 * h                              # a: top of the bowl
    return (box(u, v, 0, 0, w, top, r * 0.8, "ac")
            and not box(u, v, s - 0.5, t, w - s, top - t, 0.6, "abcd")
            or box(u, v, 1.5, h - t, w, h, r, "d")
            or box(u, v, w - s, 0, w, h, r, "d"))


def letters(base=None):
    img = [[0] * 96 for _ in range(32)]
    n = FINE * FINE
    for line, cells in (BIG, SMALL):
        for letter, (cell, first, w, h) in cells.items():
            for y in range(line - h, line):
                for x in range(cell, min(cell + 24, 96)):
                    hit = 0
                    for k in range(n):
                        v = line - y - (k // FINE + 0.5) / FINE
                        u = x - cell - first + (k % FINE + 0.5) / FINE - SLANT * v
                        hit += ink(letter, u, v, w, h)
                    if hit:
                        img[y][x] = max(img[y][x], round(15 * hit / n))
    return bytes(a << 4 | b for r in img for a, b in zip(r[::2], r[1::2]))


def main():
    if len(sys.argv) != 1:
        sys.exit(__doc__)
    data = letters()
    for k in range(0, len(data), 48):
        print(data[k:k + 48].hex().replace("0", "."))


if __name__ == "__main__":
    main()
