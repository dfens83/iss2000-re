#!/usr/bin/env python3
"""
text_dump.py - Decode ISS 2000 in-game text (custom character table).

The game does not store menu/description text as ASCII. The table was
found with tools/relative_search.py (2026-12-12):

    0x00         space
    0x01-0x0A    digits '0'-'9'   ("96 to 0", "0:53" decode sensibly)
    0x0B-0x24    'A'-'Z'
    0x25-0x3E    'a'-'z'
    0x3F         '.'
    0x40 0x41    '?' '!'
    0x42         ':'
    0x45         '-'
    0x48 0x49    '(' ')'
    0x4A         ','
    0x51         apostrophe
    0xFF 0x10    line break       (shown as '/')
    0xFF 0x11    end of entry     (shown as ' | ')
    0xF6-0xFB nn two-byte code, index = (lead - 0xF6) * 256 + nn:
                 0x5E-0xAD hiragana, 0xAE-0xFD katakana (standard order
                 without the three obsolete letters of each set), found
                 2026-12-25; kanji are shown as <index>, or read with --kanji
    anything else is shown as {hh}

Usage:
    # decode every text run of >= 12 letters into a git-ignored dump
    python3 tools/text_dump.py rom/baserom.z64 --dump notes/dumps/text.txt

    # search decoded text (case-insensitive), print offset + short line
    python3 tools/text_dump.py rom/baserom.z64 -k career -k season

    # decode one small window (offset, byte count)
    python3 tools/text_dump.py rom/baserom.z64 --at 0x57F2E9 --len 160

    # one career script: its Japanese beside our English text or, when nothing
    # was translated, all of it (commands show as {hh})
    python3 tools/text_dump.py rom/baserom.z64 --script 0x154

Options:
    --min N   minimum letters for a run to count as text (default 12)
    --kanji   read kanji with notes/kanji-readings.txt (always on for --script).
              The readings are inferred, not in the ROM: it has no kanji font

--script needs the original ROM: a patched one holds the English text. The English
is our translation (patches/career-text-en.json); a * marks a meaning that depends
on kanji read from context.
"""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAGIC_Z64 = bytes([0x80, 0x37, 0x12, 0x40])

TABLE = {0x00: " ", 0x3F: ".", 0x40: "?", 0x41: "!", 0x42: ":", 0x45: "-",
         0x48: "(", 0x49: ")", 0x4A: ",", 0x51: "'"}
for i in range(10):
    TABLE[0x01 + i] = chr(ord("0") + i)
for i in range(26):
    TABLE[0x0B + i] = chr(ord("A") + i)
    TABLE[0x25 + i] = chr(ord("a") + i)


KANA = {0x00: " ", 0x09: "\u30fc"}
for i in range(10):
    KANA[0x20 + i] = chr(ord("0") + i)
for i in range(26):
    KANA[0x2A + i] = chr(ord("A") + i)
    KANA[0x44 + i] = chr(ord("a") + i)
for first, start in ((0x5E, 0x3041), (0xAE, 0x30A1)):
    # skip small wa, wi and we
    letters = [c for c in range(start, start + 83) if c - start not in (77, 79, 80)]
    for i, c in enumerate(letters):
        KANA[first + i] = chr(c)


# Punctuation, inferred from its use in about 4,400 texts and the kana around it
# (0x08 in "tsune-zune", 0xFE as "vu" in Culvan). 0x07, 0x1A and 0x1F stay unread.
KANA.update({0x01: "\u3002", 0x03: "\u30fb", 0x04: "\uff1a", 0x05: "\uff1f", 0x06: "\uff01",
             0x08: "\u3005", 0x0C: "\uff5e", 0x0D: "\uff08", 0x0E: "\uff09", 0x0F: "\u300e",
             0x10: "\u300f", 0x11: "\u300c", 0x12: "\u300d", 0xFE: "\u30f4"})


def readings():
    """Kanji read by this project: glyph index -> character."""
    text = (ROOT / "notes/kanji-readings.txt").read_text(encoding="utf-8")
    return {int(a, 16): c for a, c in re.findall(r"\b([0-9a-f]{3})=(\S)", text)}


def decode(data, kanji={}):
    out, i = [], 0
    while i < len(data):
        b = data[i]
        if 0xF6 <= b <= 0xFB and i + 1 < len(data):
            index = (b - 0xF6) * 256 + data[i + 1]
            out.append(KANA.get(index) or kanji.get(index, "<%x>" % index))
            i += 2
            continue
        if b == 0xFF and i + 1 < len(data) and data[i + 1] in (0x10, 0x11):
            out.append("/" if data[i + 1] == 0x10 else " | ")
            i += 2
            continue
        out.append(TABLE.get(b, "{%02x}" % b))
        i += 1
    return "".join(out)


def is_texty(b):
    return b in TABLE or b in (0xFF, 0x10, 0x11)


def runs(rom, min_letters):
    """Yield (offset, bytes) for spans that look like table text."""
    n, i = len(rom), 0
    while i < n:
        if not is_texty(rom[i]):
            i += 1
            continue
        j, letters, bad = i, 0, 0
        while j < n:
            b = rom[j]
            if 0x25 <= b <= 0x3E or 0x0B <= b <= 0x24:
                letters += 1
                bad = 0
            elif is_texty(b):
                pass
            else:
                bad += 1
                if bad > 3:  # tolerate a few unknown control bytes
                    break
            j += 1
        end = j - bad
        if letters >= min_letters:
            chunk = rom[i:end]
            # require mostly lowercase: rules out random byte ranges
            lower = sum(1 for b in chunk if 0x25 <= b <= 0x3E)
            if lower >= letters * 0.6:
                yield i, chunk
        i = max(j, i + 1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rom")
    ap.add_argument("--dump", metavar="FILE")
    ap.add_argument("-k", action="append", default=[], metavar="WORD")
    ap.add_argument("--at", metavar="OFFSET")
    ap.add_argument("--len", type=int, default=160)
    ap.add_argument("--min", type=int, default=12)
    ap.add_argument("--kanji", action="store_true")
    ap.add_argument("--script", metavar="NUMBER")
    args = ap.parse_args()

    rom = Path(args.rom).read_bytes()
    if rom[:4] != MAGIC_Z64:
        sys.exit("error: expected a z64 (big-endian) ROM")

    kanji = readings() if args.kanji or args.script else {}
    if args.script:
        with open(ROOT / "patches/career-text-en.json", encoding="utf-8") as f:
            entries = [e for e in json.load(f)["entries"] if int(e["s"], 0) == int(args.script, 0)]
        for e in entries:
            off = int(e["at"], 0)
            print(f"0x{off:06X}  {decode(rom[off:off + e['n']], kanji)}\n    {'*' if e.get('kanji') else ' '} {e['en']}")
        if not entries:
            from career_text import COUNT, TABLE_ROM, to_rom
            table = [int.from_bytes(rom[TABLE_ROM + 4 * i:TABLE_ROM + 4 * i + 4], "big") for i in range(COUNT)]
            number = int(args.script, 0)
            if not 0 <= number < COUNT:
                sys.exit("scripts go from 0 to 0x%x" % (COUNT - 1))
            off, later = to_rom(table[number]), [to_rom(p) for p in table if p > table[number]]
            print(f"0x{off:06X}  {decode(rom[off:min(later + [off + 512])], kanji)}")
        return

    if args.at:
        off = int(args.at, 0)
        print(f"0x{off:08X}  {decode(rom[off:off + min(args.len, 512)], kanji)}")
        return

    found = list(runs(rom, args.min))
    if args.dump:
        p = Path(args.dump)
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("w", encoding="utf-8") as f:
            for off, chunk in found:
                f.write(f"0x{off:08X}\t{decode(chunk, kanji)}\n")
        print(f"{len(found)} text runs written to {p}")

    for k in args.k:
        print(f"== {k}")
        hits = 0
        for off, chunk in found:
            text = decode(chunk, kanji)
            pos = text.lower().find(k.lower())
            while pos != -1:
                lo = max(0, pos - 50)
                print(f"  0x{off:08X}  ...{text[lo:pos + len(k) + 50]}...")
                hits += 1
                pos = text.lower().find(k.lower(), pos + 1)
        if not hits:
            print("  (no hits)")


if __name__ == "__main__":
    main()
