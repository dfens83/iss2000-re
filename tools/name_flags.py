#!/usr/bin/env python3
"""
name_flags.py - List the script commands that reveal a character's name.

Usage:
    python3 tools/name_flags.py rom/baserom.z64

A speaker is shown as "????" while the halfword 0x8012B76C + 2 x character is
zero. Script command 20 hh ll vv stores vv in variable hhll; the table of
variable addresses is at ROM 0x531D50 (RAM 0x80428D00). This looks for that
command in the script bodies, for the variables that are name flags.
Prints: character, value, script, offset in the script.
"""
import bisect
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from career_text import COUNT, TABLE_ROM, to_rom  # noqa: E402

VARS, FLAGS, PEOPLE = 0x531D50, 0x8012B76C, 36
BODIES = [(0x536E60, 0x53AAA8), (0x57E610, 0x5F0F40)]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "rb") as f:
        rom = f.read()
    word = lambda p: struct.unpack_from(">I", rom, p)[0]
    starts = sorted((to_rom(word(TABLE_ROM + 4 * i)), i) for i in range(COUNT))
    found, var = [], 0
    while 0x80120000 <= word(VARS + 4 * var) < 0x80140000:
        who = (word(VARS + 4 * var) - FLAGS) // 2
        for lo, hi in BODIES if 0 <= who < PEOPLE else ():
            head = struct.pack(">BH", 0x20, var)
            at = rom.find(head, lo, hi)
            while at >= 0:
                start, script = starts[bisect.bisect_right(starts, (at, COUNT)) - 1]
                if 1 <= rom[at + 3] <= 24:  # the name tables have 25 entries
                    found.append((who, rom[at + 3], script, at - start))
                at = rom.find(head, at + 1, hi)
        var += 1
    for who, value, script, at in sorted(found):
        print("character %2d  value %d  script 0x%03X +%d" % (who, value, script, at))
    print("no command for:", sorted(set(range(PEOPLE)) - {f[0] for f in found}))


if __name__ == "__main__":
    main()
