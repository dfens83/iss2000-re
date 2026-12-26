#!/usr/bin/env python3
"""
menu_items.py - Show the item tables of Main Select and the sprites left unused.

Usage:
    python3 tools/menu_items.py rom/baserom.z64

Each table has one sprite number per item, in screen order. A sprite record is
12 bytes at ROM 0x35A1FC (RAM 0x803D716C): bank, crop, flags, layout. The layout
gives the place on the screen. Prints the table, and the sprite numbers that a
table skips inside its run, with their place.
"""
import struct
import sys

SEG = 0x803AC000 - 0x32F090     # RAM - ROM of the menu block
SPRITES = 0x803D716C
TABLES = [("label", 0x803F2128), ("glow", 0x803F21C0),
          ("motion", 0x803F2108), ("ball caption", 0x803F1E94)]
ITEMS = ["Pre-season", "World League", "Int. Cup", "Euro Cup", "PK",
         "Scenario", "Training", "Option"]


def sprite(rom, n):
    bank, crop, _, lay = struct.unpack_from(">HHII", rom, SPRITES - SEG + 12 * n)
    e = struct.unpack_from(">BBBBhhHH", rom, lay - SEG)
    return "sprite %2d: bank 0x%X crop %2d, x %d y %d" % (n, bank, crop, e[4], e[5])


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "rb") as f:
        rom = f.read()
    for name, ram in TABLES:
        row = rom[ram - SEG:ram - SEG + 8]
        print("%s (ROM 0x%X)" % (name, ram - SEG))
        for item, n in zip(ITEMS, row):
            print("   %-12s %s" % (item, sprite(rom, n)))
        run = range(row[0], row[0] + 8)
        for n in sorted(set(run) - set(row)):
            print("   %-12s %s" % ("(skipped)", sprite(rom, n)))


if __name__ == "__main__":
    main()
