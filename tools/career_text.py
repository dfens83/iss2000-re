#!/usr/bin/env python3
"""
career_text.py - Put the English career-mode text into the script bodies.

Usage:
    python3 tools/career_text.py patches/career-text-en.json   # check only

tools/build_patch.py calls apply() for an edit with "text": "<file>".

The text file holds no text of the game: each entry has the script number
("s"), the ROM offset and byte length of the Japanese run it replaces
("at", "n"), our English text ("en") and, when kanji had to be read from
context because the ROM has no kanji font, "kanji": 1.

"strings" lists texts outside the scripts (names, calendar, kick-off words).
Each has "at", "n" (room in bytes) and "en", which is written over the old
text with the end code FF11; without "end" a text is a run inside a longer
string. A text longer than its room goes to the TAIL and the pointers in
"ptr" (ROM offsets) are updated. "slot" [from, to] marks a long string whose
runs are packed again. "from" tells the origin: "inferred" by us, or
"rom" = spelling the game itself uses elsewhere.

Scripts: 4,799 pointers at ROM 0x52AA30. A body runs up to the next pointer
and mixes opcodes with text; jumps between scripts use script numbers, so
bytes inside a body may move. Some English bodies are longer than the old
ones and most are shorter, so the bodies of a block are packed again one
after another and their pointers updated. Free bytes at the end become zero.
A few pointers (INNER) aim inside a body and are moved with their target.
"""
import bisect
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from text_dump import TABLE  # noqa: E402

TABLE_ROM, COUNT = 0x52AA30, 4799
# RAM start, ROM start, whether bodies may be moved inside the block. The
# first block shares its addresses with variables, so it is edited in place.
BLOCKS = [(0x8042E120, 0x536E60, False), (0x804FBF00, 0x57E610, True),
          (0x80514780, 0x596E80, True)]
# Room kept free at the end of the second block: ROM start, RAM start, bytes.
# The first 0x200 bytes held a texture up to release 0.2.3; now zero.
TAIL_ROM, TAIL_RAM, TAIL, TAIL_TEXT = 0x596A58, 0x80514348, 0x400, 0x200
END = b"\xff\x11"
INNER = [0x52AA08 + 4 * i for i in range(7)]
CODES = {v: k for k, v in TABLE.items()}


def to_rom(ram):
    base, rom, _ = max(b for b in BLOCKS if b[0] <= ram)
    return ram - base + rom


def encode(text):
    bad = sorted({c for c in text if c not in CODES})
    if bad:
        raise ValueError("no code for %r in %r" % (bad, text))
    return bytes(CODES[c] for c in text)


def rebuild(base, lo, hi, items, targets):
    """New body for ROM lo..hi, and the new position of each target offset."""
    body, pos, moved = bytearray(), lo, {}
    for at, n, en in sorted(items) + [(hi, 0, "")]:
        if at < pos or at + n > hi:
            raise ValueError("overlap or overflow at 0x%X" % at)
        for t in targets:
            if pos <= t <= at:
                moved[t] = len(body) + t - pos
            elif at < t < at + n:
                raise ValueError("pointer into replaced text 0x%X" % t)
        body += base[pos:at] + encode(en)
        pos = at + n
    return bytes(body), moved


def strings(base, items):
    """Return [(offset, bytes)] for the texts outside the scripts."""
    out, tail = [], b""
    slots, slot_ptr = {}, {}

    def to_tail(data, ptrs):
        nonlocal tail
        for p in ptrs:
            out.append((int(p, 16), struct.pack(">I", TAIL_RAM + TAIL_TEXT + len(tail))))
        tail += data + bytes(-len(data) % 4)

    for e in items:
        at, text = int(e["at"], 16), encode(e["en"])
        if "slot" in e:
            slots.setdefault(tuple(int(x, 16) for x in e["slot"]), []).append((at, e["n"], e["en"]))
            slot_ptr[tuple(int(x, 16) for x in e["slot"])] = e.get("ptr")
        elif len(text) + 2 <= e["n"]:
            out.append((at, (text + END).ljust(e["n"], b"\0")))
        else:
            to_tail(text + END, e["ptr"])
    for (lo, hi), runs in slots.items():
        body, _ = rebuild(base, lo, hi, runs, [])
        body = body[:body.rindex(END) + 2]
        if len(body) > hi - lo:
            if not slot_ptr[lo, hi]:
                raise ValueError("text does not fit at 0x%X" % lo)
            to_tail(body, slot_ptr[lo, hi])
            continue
        out.append((lo, body.ljust(hi - lo, b"\0")))
    if len(tail) > TAIL - TAIL_TEXT:
        raise ValueError("tail is full")
    return out + [(TAIL_ROM, (bytes(TAIL_TEXT) + tail).ljust(TAIL, b"\0"))]


def apply(base, path):
    """Return [(offset, bytes)]: the text blocks, the pointers, INNER."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    entries = data["entries"]
    table = struct.unpack_from(">%dI" % COUNT, base, TABLE_ROM)
    starts = sorted(set(table))
    roms = [to_rom(p) for p in starts]
    items, inner = {}, {}
    for e in entries:
        at = int(e["at"], 16)
        items.setdefault(bisect.bisect_right(roms, at) - 1, []).append((at, e["n"], e["en"]))
    for o in INNER:
        (p,) = struct.unpack_from(">I", base, o)
        k = bisect.bisect_right(starts, p) - 1
        if p != starts[k]:
            inner.setdefault(k, []).append((o, to_rom(p)))
    new, out = {}, []
    for ram, rom, movable in BLOCKS:
        later = [b[0] for b in BLOCKS if b[0] > ram]
        ks = [k for k, p in enumerate(starts) if p >= ram and (not later or p < min(later))]
        ks, last = ks[:-1], ks[-1]  # the last body has no known end: untouched
        assert last not in items
        size = roms[last] - rom
        if rom < TAIL_ROM < rom + size:
            size = TAIL_ROM - rom
        buf, end = bytearray(size), 0
        buf[:roms[ks[0]] - rom] = base[rom:roms[ks[0]]]
        for k in ks:
            old = roms[k] - rom
            body, moved = rebuild(base, roms[k], roms[k + 1], items.get(k, []),
                                  [t for _, t in inner.get(k, [])])
            at = end + 3 & ~3 if movable and end else old
            if end > at or at + len(body) > len(buf):
                raise ValueError("text does not fit at 0x%X" % roms[k])
            buf[at:at + len(body)] = body
            end = at + len(body)
            new[starts[k]] = ram + at
            out += [(o, struct.pack(">I", ram + at + moved[t])) for o, t in inner.get(k, [])]
        out.append((rom, bytes(buf)))
    out.append((TABLE_ROM, struct.pack(">%dI" % COUNT, *(new.get(p, p) for p in table))))
    return out + strings(base, data.get("strings", []))


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    base = (Path(__file__).resolve().parent.parent / "rom/baserom.z64").read_bytes()
    out = apply(base, sys.argv[1])
    for off, data in out:
        diff = sum(a != b for a, b in zip(base[off:off + len(data)], data))
        print("0x%06X  %6d bytes, %6d changed" % (off, len(data), diff))


if __name__ == "__main__":
    main()
