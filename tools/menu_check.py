#!/usr/bin/env python3
"""
menu_check.py - Run the functions of Main Select and check every line.

Usage:
    python3 tools/menu_check.py rom/baserom.z64
    python3 tools/menu_check.py build/iss2000-career-v0.3.2.z64

For each line it asks the game's own functions (tools/mips_run.py) for the label,
glow, blur, caption, ball palette and place, for the mode byte and scene that A
gives, and for where the cursor goes. Ends with an error if an item opens another
mode or scene than it should, if the cursor does not go round all lines, or if two
items share a ball palette. It does not show the menu nor replace a test in game.

Origin: modes and scenes of the eight items are what the original ROM gives; those
of Career are its scene slot (8) and mode (5), see notes/journal.md, 2026-12-26.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from menu_career import LOOPS, SEG  # noqa: E402
from mips_run import Machine, s16  # noqa: E402

OVERLAYS = [(0x2E0D90, 0x3166C0, 0x801B00B0), (0x32F090, 0x379BE0, 0x803AC000)]
CURSOR, MODE = 0x803F6D68, 0x80130854
OBJ, DATA = 0x80700000, 0x80700100      # a made-up menu object and its data
LEAVE = 0x8000C348                      # leaves the menu: a0 = scene slot
SILENT = [0x801B2890, 0x80007738, 0x8000A4F4, 0x8000A568, 0x80043548,
          0x803C5108, 0x803C518C, 0x8004BEAC, 0x801B8500]
# label sprite: name, mode, scene slot
ITEMS = {18: ("Pre-season", 0, 0), 21: ("Career", 5, 8), 19: ("World League", 6, 1),
         20: ("Int. Cup", 7, 2), 56: ("Euro Cup", 13, 3), 22: ("PK", 2, 4),
         23: ("Scenario", 3, 5), 24: ("Training", 4, 6), 25: ("Option", 1, 7)}


def lines(rom):
    """What each line of the menu shows and does, as a list of dicts."""
    m, log = Machine(rom), []
    for part in OVERLAYS:
        m.load(*part)

    def note():
        log.append(tuple(s16(m.reg[k]) for k in (5, 6, 7)))
        m.reg[2] = 0
    for at in SILENT:
        m.hooks[at] = note
    scene = []
    m.hooks[LEAVE] = lambda: scene.append(m.reg[4] & 0xFF)
    m.st(OBJ + 56, DATA, 4)

    def run(at, *args):
        log.clear()
        m.call(at, *args, limit=20000)
        return list(log)
    out = []
    for n in range(struct.unpack_from(">I", rom, LOOPS[0] - SEG)[0] & 0xFF):
        m.st(CURSOR, n, 1)
        m.st(DATA + 33, n, 1)
        m.st(MODE, 99, 1)
        scene.clear()
        run(0x803C3274)
        line = {"mode": m.ld(MODE, 1), "scene": scene[-1] if scene else None}
        for key, at in (("label", 0x803C2AD8), ("glow", 0x803C2D40), ("blur", 0x803C299C)):
            line[key] = run(at, OBJ)[0][0]
        line["bar"] = run(0x803C2954, OBJ)[0][:2]
        line["dot"] = run(0x803C2B5C, OBJ)[0][:2]
        line["palette"] = run(0x803C27AC, OBJ)[0][1]
        m.st(DATA + 33, 0, 1)
        line["caption"] = run(0x803C24C8, OBJ)[0][0]
        line["moves"] = []
        for way in range(2):                    # up, down
            m.st(CURSOR, n, 1)
            m.call(0x803C37DC, way, limit=20000)
            line["moves"].append(m.ld(CURSOR, 1))
        out.append(line)
    return out


def faults(menu):
    out, size = [], len(menu)
    for n, line in enumerate(menu):
        name, mode, scene = ITEMS.get(line["label"], ("?", None, None))
        if (line["mode"], line["scene"]) != (mode, scene):
            out.append("line %d (%s): opens mode %s, scene %s" % (n + 1, name, line["mode"], line["scene"]))
        if line["moves"] != [(n - 1) % size, (n + 1) % size]:
            out.append("line %d (%s): cursor goes to %s" % (n + 1, name, line["moves"]))
    if len({line["label"] for line in menu}) != size:
        out.append("an item is there twice")
    if len({line["palette"] for line in menu}) != size:
        out.append("two items share a ball palette")
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "rb") as f:
        found = lines(f.read())
    for n, line in enumerate(found):
        print("%d %-12s mode %2d  scene %s  label %d  glow %d  blur %d  caption %d  ball 0x%x  bar %s  dot %s"
              % (n + 1, ITEMS.get(line["label"], ("?",))[0], line["mode"], line["scene"], line["label"],
                 line["glow"], line["blur"], line["caption"], line["palette"], line["bar"], line["dot"]))
    wrong = faults(found)
    print("\n".join(wrong) or "all %d lines right" % len(found))
    sys.exit(bool(wrong))
