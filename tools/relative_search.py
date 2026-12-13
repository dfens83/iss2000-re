#!/usr/bin/env python3
"""
relative_search.py - Find text stored with an unknown character table.

Many games do not store text as ASCII; they use their own table where,
for example, 'A' = 0x0A, 'B' = 0x0B, ... Letters are usually still in
alphabetical order, so the *differences* between consecutive letters are
the same as in ASCII. A relative search looks for that difference pattern
instead of the bytes themselves.

Usage:
    python3 tools/relative_search.py rom/baserom.z64 -k BRAZIL -k ENGLAND
    python3 tools/relative_search.py rom/baserom.z64 -k EXHIBITION --width 2
    python3 tools/relative_search.py rom/baserom.z64 -k BRAZIL --max-hits 5

Options:
    -k WORD      word to search (letters only; repeat as needed). Case is
                 ignored: an all-uppercase or all-lowercase table matches.
    --width N    1 = one byte per character (default), 2 = 16-bit big-endian
                 characters, 0 = both.
    --max-hits N stop listing a word after N hits (default 20).

Output: ROM offset, width, the value the table gives to 'A' (so you can
guess the table), and the raw bytes of the hit in hex. Only the matched
bytes are printed, never surrounding ROM data.

Words shorter than 5 letters give many false positives; prefer long ones.
"""

import argparse
import sys
from array import array
from pathlib import Path

MAGIC_Z64 = bytes([0x80, 0x37, 0x12, 0x40])


def deltas(values, mask):
    return [(values[i + 1] - values[i]) & mask for i in range(len(values) - 1)]


def diff_stream_8(rom):
    # d[i] = (rom[i+1] - rom[i]) mod 256, as a bytes object for fast .find
    shifted = rom[1:]
    return bytes((b - a) & 0xFF for a, b in zip(rom, shifted))


def diff_streams_16(rom):
    # Two alignments (even / odd start). Each stream holds 16-bit deltas
    # packed big-endian, so a pattern can be searched with bytes.find.
    out = []
    for align in (0, 1):
        data = rom[align:]
        data = data[: len(data) // 2 * 2]
        words = array("H", data)
        if sys.byteorder == "little":
            words.byteswap()
        d = array("H", ((words[i + 1] - words[i]) & 0xFFFF for i in range(len(words) - 1)))
        if sys.byteorder == "little":
            d.byteswap()
        out.append((align, d.tobytes()))
    return out


def find_all(hay, needle, step):
    i = hay.find(needle)
    while i != -1:
        if i % step == 0:
            yield i
        i = hay.find(needle, i + 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rom")
    ap.add_argument("-k", action="append", required=True, metavar="WORD")
    ap.add_argument("--width", type=int, choices=(0, 1, 2), default=1)
    ap.add_argument("--max-hits", type=int, default=20)
    args = ap.parse_args()

    rom = Path(args.rom).read_bytes()
    if rom[:4] != MAGIC_Z64:
        sys.exit("error: expected a z64 (big-endian) ROM; run rom_info.py --convert first")

    words = []
    for w in args.k:
        w = w.upper()
        if not w.isalpha():
            sys.exit(f"error: '{w}': letters only")
        words.append(w)

    d8 = diff_stream_8(rom) if args.width in (0, 1) else None
    d16 = diff_streams_16(rom) if args.width in (0, 2) else None

    for w in words:
        codes = [ord(c) for c in w]
        print(f"== {w}")
        hits = 0
        if d8 is not None:
            pat = bytes(deltas(codes, 0xFF))
            for i in find_all(d8, pat, 1):
                raw = rom[i : i + len(w)]
                base = (raw[0] - (codes[0] - ord("A"))) & 0xFF
                print(f"  0x{i:08X}  w=1  'A'=0x{base:02X}  {raw.hex(' ')}")
                hits += 1
                if hits >= args.max_hits:
                    break
        if d16 is not None and hits < args.max_hits:
            pat16 = array("H", deltas(codes, 0xFFFF))
            if sys.byteorder == "little":
                pat16.byteswap()
            pat = pat16.tobytes()
            for align, stream in d16:
                for j in find_all(stream, pat, 2):
                    off = align + j
                    raw = rom[off : off + 2 * len(w)]
                    first = int.from_bytes(raw[:2], "big")
                    base = (first - (codes[0] - ord("A"))) & 0xFFFF
                    print(f"  0x{off:08X}  w=2  'A'=0x{base:04X}  {raw.hex(' ')}")
                    hits += 1
                    if hits >= args.max_hits:
                        break
                if hits >= args.max_hits:
                    break
        if hits == 0:
            print("  (no hits)")


if __name__ == "__main__":
    main()
