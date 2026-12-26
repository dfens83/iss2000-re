#!/usr/bin/env python3
"""
menu_career.py - Bring the "Career" item back to Main Select, as a ninth line.

Usage:
    python3 tools/menu_career.py rom/baserom.z64     # print the new lines
Used by tools/build_patch.py ("make": "menu_career:edits").

Origin of what is shown:
  extracted  label, glow, motion blur and ball caption "Career" (sprites 21, 31,
             13 and 50, left in the ROM off the screen); scene slot 8 and mode 5;
             ball colour: palette 0x31, which no item of this ROM uses
  European   the order (second line), the green ball and the place of the nine lines.
             Seen in the PAL longplay on YouTube, channel LongplayArchive, and measured
             on one capture of it by matching the ball (within about 2 pixels)
  created    caption colours, close to those of the same capture

The item tables of the menu hold eight entries and stand side by side, so they
are written again, with nine, over the room of the old tables and of three jump
tables that a short look-up replaces. Tables by scene slot get "Career" at the
end (slot 8); tables by line get it after "Pre-season Match".
"""
import struct
import sys

SEG = 0x803AC000 - 0x32F090     # RAM - ROM of the menu block
LINE = 1                        # place of "Career", counted from 0
TOP, STEP = 48, 20              # y of the first row bar, and distance
DOT_X = [143, 160, 171, 176, 179, 179, 176, 167, 157]
SPRITES = 0x803D716C
CAREER_COLOURS = (bytes((50, 214, 140)), bytes((33, 150, 93)))

# Sprites (label, blur) of the original lines; glow uses the label's layout.
LINES = [(18, 10), (19, 11), (20, 12), (56, 57), (22, 14), (23, 15), (24, 16), (25, 17)]
CAREER = (21, 13)
LABEL_DX, BLUR_DX = 13, -22     # from the dot to the label, from label to blur

# old table: (entry size, new place, code that reads it, new last entry by slot)
BY_SLOT = {
    0x803F2108: (0x803F2108, [0x803C29C8], 13),       # blur
    0x803F2110: (0x803F2111, [0x803C2A18], 0x2D),     # blur sheets: the values
    0x803F2118: (0x803F211A, [0x803C2A68], 0x27),     # that the fourth entry,
    0x803F2120: (0x803F2123, [0x803C2AB8], 0x21),     # once "Career", still has
    0x803F2128: (0x803F212C, [0x803C2B04], 21),       # label
    0x803F21C0: (0x803F2135, [0x803C2D70, 0x803C2DD0], 31),  # glow
    0x803F1E94: (0x803F213E, [0x803C2504], 50),       # caption
}
PALETTE = (0x803F1EF8, 0x803F2147, [0x803C27C8, 0x803C28C0])
COLOURS = [(0x803F1E9C, 0x803F1E94, [0x803C255C, 0x803C2568, 0x803C2578]),
           (0x803F1EB4, 0x803F1EAF, [0x803C25C0, 0x803C25CC, 0x803C25D8])]
# positions: old, new, x offset and y from the bar, code reading x, code reading y
BARS = [(0x803F1FCC, 0x803F22A8, [0x803C2978, 0x803C2C74, 0x803C2CE0],
         [0x803C2988, 0x803C2C80, 0x803C2CEC]),
        (0x803F21F4, 0x803F22CC, [0x803C2E34], [0x803C2E44])]
DOTS = (0x803F2130, 0x803F22F0, [0x803C2B84], [0x803C2B98])
DELAYS = (0x803F1FCC, [(0x803D75EC, 0), (0x803D7630, 0), (0x803D766C, 2)])
LOOPS = [0x803D76DC, 0x803D77B0, 0x803D7830]
MODES = (0x803D713C, 0x803D7144)
FREE = 0x803C34F0               # left by the old line-to-mode code (160 bytes)


def whole_words(rom, parts):
    """The same edits as runs of whole 32-bit words; no byte may be set twice."""
    new = {}
    for off, data in parts:
        for i, v in enumerate(data):
            assert off + i not in new, "0x%X is set twice" % (off + i)
            new[off + i] = v
    out = []
    for w in sorted({k & ~3 for k in new}):
        word = bytes(new.get(k, rom[k]) for k in range(w, w + 4))
        if out and out[-1][0] + len(out[-1][1]) == w:
            out[-1] = (out[-1][0], out[-1][1] + word)
        else:
            out.append((w, word))
    return out


def edits(rom):
    """(ROM offset, bytes) pairs."""
    out = []

    def get(fmt, ram):
        return struct.unpack_from(">" + fmt, rom, ram - SEG)

    def put(ram, data):
        out.append((ram - SEG, data))

    def low(ram, target):
        """New low half of the address in a load that keeps its lui."""
        word, = get("I", ram)
        assert word >> 26 in (32, 33, 36, 37) and target >> 15 == 0x803F0000 >> 15, hex(ram)
        put(ram + 2, struct.pack(">H", target & 0xFFFF))

    def insert(row, item):
        return row[:LINE] + [item] + row[LINE:]

    # Tables by scene slot, "Career" last. Sprite 56 keeps "Euro Cup"; its glow
    # must be 59, as 31 is the glow of "Career" and now stands on the screen.
    for old, (new, code, last) in BY_SLOT.items():
        row = list(rom[old - SEG:old - SEG + 8])
        if old == 0x803F21C0:
            assert row[3] == 31
            row[3] = 59
        put(new, bytes(row + [last]))
        for ram in code:
            low(ram, new)

    # Tables by line.
    old, new, code = PALETTE
    put(new, bytes(insert(list(rom[old - SEG:old - SEG + 8]), 0x31)))
    for ram in code:
        low(ram, new)
    for (old, new, code), colour in zip(COLOURS, CAREER_COLOURS):
        row = [rom[old - SEG + 3 * i:old - SEG + 3 * i + 3] for i in range(8)]
        put(new, b"".join(insert(row, colour)))
        for i, ram in enumerate(code):
            low(ram, new + i)
    bars = [TOP + STEP * i for i in range(9)]
    for old, new, xs, ys in BARS:
        x = get("h", old)[0]
        put(new, b"".join(struct.pack(">hh", x, y) for y in bars))
        for ram in xs + ys:     # the code itself adds 2 for y
            low(ram, new)
    old, new, xs, ys = DOTS
    v = get("16h", old)
    was = list(zip(v[::2], v[1::2]))
    dots = [(x, y + 2) for x, y in zip(DOT_X, bars)]
    put(new, b"".join(struct.pack(">hh", *p) for p in dots))
    for ram in xs + ys:
        low(ram, new)
    new, users = DELAYS
    put(new, struct.pack(">10H", *range(0, 100, 10)))
    for ram, add in users:
        put(ram, struct.pack(">I", new + add))

    # Place of the labels and of their blur (each sprite has its own layout).
    def layout(n):
        return get("I", SPRITES + 12 * n + 8)[0]

    def move(n, dx, dy):
        ram = layout(n)
        while True:
            flag, x, y = get("B3xhh", ram)
            put(ram + 4, struct.pack(">hh", x + dx, y + dy))
            if flag & 0x80:
                return
            ram += 12

    def place(n):
        return get("hh", layout(n) + 4)

    for i, pair in enumerate(insert(list(LINES), CAREER)):
        x, y = dots[i]
        if pair == CAREER:
            lx = x + LABEL_DX
            for n, to in ((pair[0], lx), (pair[1], lx + BLUR_DX)):
                move(n, to - place(n)[0], y - 1 - place(n)[1])
        else:
            ox, oy = was[i - (i > LINE)]
            for n in pair:
                move(n, x - ox, y - 1 - place(n)[1])

    # Line -> mode, mode -> line, mode -> scene slot, and per line: in use, up, down, left, right.
    modes = insert(list(rom[MODES[0] - SEG:MODES[0] - SEG + 8]), 5)
    slots = {0: 0, 6: 1, 7: 2, 13: 3, 2: 4, 3: 5, 4: 6, 1: 7, 5: 8}
    line_of = bytes(modes.index(m) if m in modes else 0 for m in range(14))
    slot_of = bytes(slots.get(m, 0) for m in range(14))
    put(FREE, bytes(modes) + line_of + slot_of + bytes(3))
    put(MODES[0], b"".join(bytes((1, (i - 1) % 9, (i + 1) % 9, i, i)) for i in range(9)))
    to_mode, to_line, to_slot = FREE, FREE + 9, FREE + 23

    def look(reg, table):
        """lui at / addu at,at,reg / lb v0,table(at)"""
        assert table & 0x8000 == 0
        return [0x3C010000 | table >> 16, 0x00200821 | reg << 16, 0x80220000 | table & 0xFFFF]

    def code(ram, words):
        put(ram, struct.pack(">%dI" % len(words), *words))

    V1, A0, RET = 3, 4, [0x03E00008, 0]
    code(0x803C3458, [0] + look(V1, to_line) + RET)            # mode -> line
    code(0x803C34D0, [0x2C620009])                             # sltiu v0,v1,9
    code(0x803C34DC, look(V1, to_mode)
         + [0x08000000 | (0x803C3594 & 0xFFFFFFF) >> 2, 0xA082FFF2])  # sb v0,-14(a0)
    code(0x803C35EC, look(A0, to_slot) + RET)                  # mode -> slot
    for ram in LOOPS:
        assert get("I", ram)[0] == 0xF4000008
        put(ram, struct.pack(">I", 0xF4000009))
    # The two readers of the old line-to-mode and direction tables.
    code(0x803C365C, look(A0, to_mode)[:2])
    code(0x803C3668, [0x80240000 | to_mode & 0xFFFF])          # lb a0,to_mode(at)
    code(0x803C37E4, [0x3C050000 | (MODES[0] >> 16) + (MODES[0] >> 15 & 1),
                      0x24A50000 | MODES[0] & 0xFFFF])         # a1 = directions
    return whole_words(rom, out)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "rb") as f:
        data = f.read()
    for off, new in edits(data):
        print("ROM 0x%06X  RAM 0x%08X  %3d bytes  %s"
              % (off, off + SEG, len(new), new[:18].hex(" ")))
