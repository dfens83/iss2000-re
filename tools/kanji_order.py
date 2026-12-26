#!/usr/bin/env python3
"""
kanji_order.py - Check kanji readings with the order of the codes in the ROM.

Usage:
    python3 tools/kanji_order.py              # check notes/kanji-readings.txt
    python3 tools/kanji_order.py 236 3a5      # what a code can be

The NA ROM has kanji codes but no kanji font. Two things in the ROM say what
a code can be:
  1. The codes follow the order of the Japanese standard JIS X 0208, level 1.
     A code between two known ones must be a character between them.
  2. The Japanese name-entry keyboard, still in the ROM (0x318E30), lists the
     codes in rows, and 0x319BF0 gives the first syllable of each row.
"""
import bisect
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from text_dump import decode  # noqa: E402

ROWS, INDEX, INDEX_END = 0x318E30, 0x319BF0, 0x319E72


def jis(c):
    b = c.encode("euc_jp")
    return b[0] << 8 | b[1]


def lines(rom, lo, hi):
    while lo < hi:
        e = min(x for x in (rom.find(b"\xff\x10", lo), rom.find(b"\xff\x11", lo)) if x > 0)
        yield rom[lo:e]
        lo = e + 2


def syllables(rom):
    rows = [b.lstrip(b"\0") for b in lines(rom, ROWS, 0x319B9A)]
    rows = [b for b in rows if len(b) >= 16]
    names = [t for t in (decode(b).strip() for b in lines(rom, INDEX, INDEX_END)) if t]
    out, now = {}, ""
    for b, t in zip(rows, names):
        now = now if t.endswith(">") else t[-1]
        for k in range(0, len(b) - 1, 2):
            out[(b[k] - 0xF6) * 256 + b[k + 1]] = now
    return out


def in_order(items):
    """Longest run of (code, char) whose JIS codes rise."""
    best = []
    for k, (_, c) in enumerate(items):
        prev = max((best[a] for a in range(k) if jis(items[a][1]) < jis(c)), key=len, default=[])
        best.append(prev + [k])
    return [items[k] for k in max(best, key=len)]


def candidates(good, code):
    good = [g for g in good if g[0] != code]
    k = bisect.bisect(good, (code, ""))
    lo = jis(good[k - 1][1]) if k else 0xB0A0
    hi = jis(good[k][1]) if k < len(good) else 0xCFD4
    return "".join(bytes([j >> 8, j & 255]).decode("euc_jp") for j in range(lo + 1, hi)
                   if 0xA1 <= j & 255 <= 0xFE)


def main():
    root = Path(__file__).resolve().parent.parent
    rom = (root / "rom/baserom.z64").read_bytes()
    text = (root / "notes/kanji-readings.txt").read_text(encoding="utf-8")
    items = sorted((int(a, 16), c) for a, c in re.findall(r"\b([0-9a-f]{3})=(\S)", text))
    good, kana, known = in_order(items), syllables(rom), dict(items)
    if len(sys.argv) > 1:
        for a in sys.argv[1:]:
            code = int(a, 16)
            print(a, known.get(code, "-"), "syllable", kana.get(code), "can be", candidates(good, code))
        return
    print("%d of %d readings follow the JIS order" % (len(good), len(items)))
    for code, c in items:
        if (code, c) not in good:
            print("%x=%s does not fit; can be %s" % (code, c, candidates(good, code)))


if __name__ == "__main__":
    main()
