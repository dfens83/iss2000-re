#!/usr/bin/env python3
"""
sprite_check.py - Compare the original sprite drawing routine with the patched one.

Usage:
    python3 tools/sprite_check.py rom/baserom.z64 [--every N]

Runs the routine (RAM 0x800414C0) in tools/mips_run.py, as the ROM has it and with
the change of tools/sprite_draw.py, for the career sprites (all layouts, or every
Nth) in their own drawing mode and in one other, and compares the rectangles sent to
the console. The change must keep the places and pick the same texels on the console,
leave no start from 512 to 1023, and change the texture step in copy mode only. The
exit code is 1 if not. Uses up to 4 processes.

It says nothing on how a video plugin draws them: that needs a test in game.
"""
import math
import multiprocessing
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sprite_draw  # noqa: E402
from mips_run import Machine  # noqa: E402
from mirror_check import SEG, descriptors, texel  # noqa: E402

DATA = (0x54F000, 0x572000)                 # career layouts and crops
OBJ, LIST = 0x80600000, 0x80700000          # made-up sprite object, display list
NEW, SET, PREPARE, DRAW = 0x80008594, 0x800077D0, 0x800412F0, 0x800414C0
LIST_PTR, WORK, SCISSOR = 0x800A09B0, 0x800A0914, 0x80146850
MODES = [*range(1, 20), 0x25, 0x45, 0x4B]


def images(rom):
    """The machine and its RAM with the original and the changed routine."""
    m = Machine(rom)
    m.skip_float = True
    m.load(*DATA, DATA[0] + SEG)
    old = bytes(m.ram)
    new = bytearray(old)
    for off, data in sprite_draw.code(rom):
        at = off + sprite_draw.SEG & 0x7FFFFF
        new[at:at + len(data)] = data
    return m, old, bytes(new)


def rectangles(m, ram, group, index, mode):
    """[(corner, corner, starts S and T, steps S and T)] as the routine sends them."""
    m.ram[:] = ram
    m.call(NEW, OBJ)
    m.call(SET, OBJ, group, index)
    m.st(OBJ + 4, 1, 1)
    m.st(OBJ + 32, 0, 2)
    m.st(OBJ + 36, 0, 2)
    if mode is not None:
        m.st(OBJ + 8, m.ld(OBJ + 8, 4) & 0x01BFFFFF | mode << 25, 4)
    m.st(OBJ + 24, 0x80650000, 4)
    for k, v in enumerate((0, 0, 1280, 960, 1280, 960, 1276, 956)):
        m.st(SCISSOR + 4 * k, v, 4)
    m.st(WORK, 0x80660000, 4)
    m.st(LIST_PTR, LIST, 4)
    m.st(0x801465C4, 0, 4)
    m.call(PREPARE)
    m.st(LIST_PTR, LIST, 4)
    m.call(DRAW, OBJ, limit=2_000_000)
    w = [m.ld(a, 4) for a in range(LIST, m.ld(LIST_PTR, 4), 4)]
    return [(w[k], w[k + 1], w[k + 3], w[k + 5]) for k in range(0, len(w) - 5, 2)
            if w[k] >> 24 == 0xE4 and w[k + 2] == 0xE1000000]


def texels(start, step, count):
    first = ((start ^ 0x8000) - 0x8000) / 32
    return [texel(math.floor(first + j * step / 1024 + 1e-9), 512) for j in range(count)]


def compare(old, new):
    """(rectangles, changed starts, changed steps, faults)"""
    if len(old) != len(new):
        return len(old), 0, 0, ["another number of rectangles"]
    starts = steps = 0
    faults = []
    for p, q in zip(old, new):
        copy = p[3] >> 16 == 4096
        if p[:2] != q[:2]:
            faults.append("another place")
        for shift, unit in ((16, 4 if copy else 1), (0, 1)):    # S, then T
            size = ((p[0] >> (12 if shift else 0) & 0xFFF) - (p[1] >> (12 if shift else 0) & 0xFFF)) // 4 + copy
            u, v, a, b = (x >> shift & 0xFFFF for x in (p[2], q[2], p[3], q[3]))
            starts += u != v
            steps += a != b
            if texels(u, a / unit, size) != texels(v, b / unit, size):
                faults.append("other texels")
            if 0x4000 <= v < 0x7F00:
                faults.append("start from 512 to 1023")
            if a != b and not copy:
                faults.append("step changed outside copy mode")
    return len(old), starts, steps, faults


def work(job):
    path, names, modes = job
    with open(path, "rb") as f:
        m, old, new = images(f.read())
    out = []
    for name, extra in zip(names, modes):
        group, index = (int(x, 16) for x in name.split("/"))
        for mode in (None, extra):
            out.append((name, mode, compare(rectangles(m, old, group, index, mode),
                                            rectangles(m, new, group, index, mode))))
    return out


def main():
    args = sys.argv[1:]
    every = 1
    if len(args) == 3 and args[1] == "--every":
        every = max(1, int(args[2]))
    elif len(args) != 1:
        sys.exit(__doc__)
    with open(args[0], "rb") as f:
        rom = f.read()
    if rom[0x424E0:0x424E4] == b"\x39\xad\x40\x00":
        sys.exit("give the original ROM: this one has the changed routine already")
    one = {}
    for name, _, _, layout in descriptors(rom):
        one.setdefault(layout, name)
    names = list(one.values())[::every]
    modes = [MODES[k % len(MODES)] for k in range(len(names))]
    n = min(4, multiprocessing.cpu_count())
    with multiprocessing.Pool(n) as pool:
        found = [x for part in pool.map(work, [(args[0], names[k::n], modes[k::n]) for k in range(n)]) for x in part]
    print("%d sprites of %d, %d rectangles: %d starts and %d steps changed"
          % (len(names), len(one), *(sum(r[2][k] for r in found) for k in range(3))))
    bad = [(name, mode, sorted(set(r[3]))) for name, mode, r in found if r[3]]
    for name, mode, why in bad[:20]:
        print("  sprite %s, mode %s: %s" % (name, "own" if mode is None else mode, ", ".join(why)))
    print("faults: %d" % len(bad))
    sys.exit(bool(bad) or not sum(r[2][0] for r in found))


if __name__ == "__main__":
    main()
