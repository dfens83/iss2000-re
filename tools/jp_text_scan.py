"""Count Japanese (two-byte) text left in the career scripts.

Two-byte codes use a lead byte 0xF6-0xFB; the glyph index is
(lead - 0xF6) * 256 + second byte (routine 0x80048A64). The NA font
(resource 0x0C) has 128 glyphs, so any index >= 128 has no glyph.
Heuristic: only runs of 3 or more such codes count as text.

Usage: python3 tools/jp_text_scan.py [--list] [rom]   (default rom/baserom.z64)
Also counts texts outside the scripts (names, calendar; ROM 0x570940-0x573480)
that hold a code without a glyph. Single codes inside scripts are not seen.
Prints totals; --list also prints script index, ROM offset and code counts.
No text is printed.
"""
import bisect
import collections
import re
import struct
import sys

SIDE = 0x570940, 0x573480
SIDE_RUN = re.compile(rb'(?:[\xF6-\xFB].)+(?=\xFF[\x10\x11])', re.S)
TABLE, COUNT, GLYPHS = 0x52AA30, 4799, 128
SEGMENTS = [(0x8042E120, 0x536E60), (0x804FBF00, 0x57E610), (0x80514780, 0x596E80),
            (0x8051C0C0, 0x59E7C0), (0x8056E840, 0x5F0F40)]


def to_rom(p):
    for ram, rom in reversed(SEGMENTS):
        if p >= ram:
            return p - ram + rom
    return None


def runs(b):
    k, run = 0, []
    while k < len(b) - 1:
        if 0xF6 <= b[k] <= 0xFB:
            run.append((b[k] - 0xF6) * 256 + b[k + 1])
            k += 2
        elif b[k] == 0xFF:
            k += 2
        else:
            if len(run) >= 3:
                yield run
            run = []
            k += 1
    if len(run) >= 3:
        yield run


def main():
    paths = [a for a in sys.argv[1:] if a != '--list']
    with open(paths[0] if paths else 'rom/baserom.z64', 'rb') as f:
        d = f.read()
    ptrs = struct.unpack_from('>%dI' % COUNT, d, TABLE)
    order = sorted(set(ptrs))
    pages, scripts = collections.Counter(), 0
    inside = outside = 0
    for i, p in enumerate(ptrs):
        o = to_rom(p)
        if o is None:
            continue
        j = bisect.bisect_right(order, p)
        e = to_rom(order[j]) if j < len(order) else o + 64
        if not o < e < o + 0x4000:
            continue
        codes = [c for r in runs(d[o:e]) for c in r]
        if not codes:
            continue
        scripts += 1
        for c in codes:
            pages[c >> 8] += 1
        bad = sum(c >= GLYPHS for c in codes)
        outside += bad
        inside += len(codes) - bad
        if '--list' in sys.argv:
            print('%#06x  ROM %#x  codes %d  missing %d' % (i, o, len(codes), bad))
    side = sum(any((r[k] - 0xF6) * 256 + r[k + 1] >= GLYPHS for k in range(0, len(r), 2))
               for r in SIDE_RUN.findall(d[SIDE[0]:SIDE[1]]))
    print('texts outside the scripts without a glyph:', side)
    print('scripts with two-byte text:', scripts)
    print('codes with a glyph:', inside, ' without:', outside)
    print('codes per page:', dict(sorted(pages.items())))


if __name__ == '__main__':
    main()
