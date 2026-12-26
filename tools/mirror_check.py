#!/usr/bin/env python3
"""
mirror_check.py - Find career sprites that a video plugin may draw wrongly.

Usage:
    python3 tools/mirror_check.py rom/baserom.z64
    python3 tools/mirror_check.py build/<release>.z64 --base rom/baserom.z64
    options: -v lists every sprite with a fault

The console mirrors career textures every 512 texels. The Project64 plugin
tested (Jabo) mirrors at the texture size: right only for powers of two, or
when the start coordinate is negative (start - 1024 is the same place on the
console). This checks every element of every career sprite, both axes.
With the change of tools/sprite_draw.py in the ROM, the starts are taken as
that code sends them (from 512 up: 1024 lower).
It also counts sprites with starts near texel 1024 or odd-size pieces, which
that plugin may draw one window pixel late.
With --base it compares what the console draws, pixel by pixel. "other texels"
lists sprites that read another place of the texture: right only where the art
is plain there (see career_layouts.py). The exit code is 1 on a mirror fault,
a start near 1024 or another shape.
"""
import argparse
import struct
import sys

SEG = 0x7FF779D0              # RAM - ROM of the sprite data
GROUPS, GROUP0, NGROUP = 0x7A800, 0x50, 60
BANKS, BANK0, BANK1 = 0x7A33C, 0x50, 0x74
DRAW_CODE, CHANGED = 0x424E0, 0x39AD4000   # xori t5,t5,0x4000


def texel(p, period):
    p %= 2 * period
    return p if p < period else 2 * period - 1 - p


def tables(rom):
    groups = struct.unpack_from(">%dI" % NGROUP, rom, GROUPS)
    banks = struct.unpack_from(">%dI" % (BANK1 - BANK0), rom, BANKS)
    return groups, banks


def descriptors(rom):
    """Yield (sprite name, bank, first crop, layout address)."""
    groups, _ = tables(rom)
    ok = [g for g in groups if 0x804E0000 <= g < 0x804F0000]
    starts = sorted(set(ok))
    for g, ram in enumerate(groups):
        if ram not in ok:
            continue
        end = next((s for s in starts if s > ram), ram + 2400)
        for i in range(min((end - ram) // 12, 256)):
            bank, crop, _, _, lay = struct.unpack_from(">HHHHI", rom, ram - SEG + 12 * i)
            if BANK0 <= bank < BANK1 and 0x804C0000 <= lay < 0x804E4000:
                yield "%02x/%02x" % (g + GROUP0, i), bank, crop, lay


def sprites(rom):
    """Yield (sprite name, layout address)."""
    return ((name, lay) for name, _, _, lay in descriptors(rom))


def elements(rom):
    """Return {sprite: [(crop, crop size, entry)]}."""
    _, banks = tables(rom)
    out = {}
    low = struct.unpack_from(">I", rom, DRAW_CODE)[0] == CHANGED
    for name, bank, crop, lay in descriptors(rom):
        c, rows = crop - 1, []
        for k in range(400):
            e = struct.unpack_from(">BBBBhhHH", rom, lay - SEG + 12 * k)
            if e[0] & 0x10 or c < crop:
                c += 1
            if low:
                e = e[:6] + tuple(v | 0x8000 if v >= 0x4000 else v for v in e[6:])
            size = struct.unpack_from(">HH", rom, banks[bank - BANK0] - SEG + 12 * c)
            rows.append(("%X/%d" % (bank, c), size, e))
            if e[0] & 0x80:
                break
        out[name] = rows
    return out


def columns(v, n, period):
    start = ((v ^ 0x8000) - 0x8000) >> 5
    return [texel(start + j, period) for j in range(n)]


def canvas(rows):
    """What the console draws: {(x, y): [(crop, column, row), ...]}."""
    out = {}
    for crop, _, e in rows:
        s, t = columns(e[6], e[1], 512), columns(e[7], e[2], 512)
        for j, v in enumerate(t):
            for i, u in enumerate(s):
                out.setdefault((e[4] + i, e[5] + j), []).append((crop, u, v))
    return out


def main():
    ap = argparse.ArgumentParser(description="Check career sprite layouts.")
    ap.add_argument("rom")
    ap.add_argument("--base")
    ap.add_argument("-v", action="store_true")
    a = ap.parse_args()
    with open(a.rom, "rb") as f:
        now = elements(f.read())
    faults, late, odd = {}, set(), set()
    for name, rows in now.items():
        for crop, size, e in rows:
            for axis, v, n, period in (("column", e[6], e[1], size[0]),
                                       ("row", e[7], e[2], size[1])):
                if 0x4000 <= v < 0x8000:
                    late.add(name)
                if v and n & (n - 1):
                    odd.add(name)
                if n and period:
                    want = columns(v, n, 512)
                    if max(want) < period and want != columns(v, n, period):
                        faults.setdefault((crop, axis), []).append(name)
    print("%d sprites, %d elements" % (len(now), sum(map(len, now.values()))))
    print("mirrored wrongly: %d elements in %d textures"
          % (sum(map(len, faults.values())), len(faults)))
    for key, names in sorted(faults.items()):
        print("  crop %s %s: %d" % (*key, len(names)), sorted(set(names)) if a.v else "")
    print("sprites with a start near texel 1024: %d" % len(late))
    print("sprites with odd-size pieces (may show a one-pixel step): %d" % len(odd),
          sorted(odd) if a.v else "")
    bad = len(faults) + len(late)
    if a.base:
        with open(a.base, "rb") as f:
            old = elements(f.read())
        shape, art = [], []
        for name in old:
            if old[name] == now.get(name):
                continue
            p, q = canvas(old[name]), canvas(now[name])
            if {k: len(v) for k, v in p.items()} != {k: len(v) for k, v in q.items()}:
                shape.append(name)
            elif p != q:
                art.append(name)
        print("against the base, on the console: other shape %s, other texels %s" % (shape, art))
        bad += len(shape)
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
