#!/usr/bin/env python3
"""
overlay_map.py - List every DMA copy (ROM -> RAM) the code performs.

ISS 2000 loads code/data overlays with a DMA helper at RAM 0x80003964,
called as dma(rom_start, ram_dest, size) where size is computed with
`subu a2, a2, a0` in the delay slot (a2 holds rom_end before it).
This script finds every `jal 0x80003964` in the ROM and reconstructs the
lui/addiu constants loaded into a0, a1 and a2 just before it.

Usage:
    python3 tools/overlay_map.py rom/baserom.z64

Output (one line per distinct copy, sorted by RAM destination):
    RAM <dest> <- ROM <start>-<end> (<size>)  call@ROM <offset of the jal>

Calls whose arguments are computed at run time (not constants) are not
listed; confirm hits in Ghidra or the emulator. Other tools use copies() and blocks().
"""

import struct
import sys

DMA, BOOT = 0x80003964, (0x1000, 0xA0000, 0x80000400)


def signed(x):
    return x - 0x10000 if x & 0x8000 else x


def copies(rom):
    """Sorted list of (RAM destination, ROM start, ROM end, ROM offset of the call)."""
    words = struct.unpack(">%dI" % (len(rom) // 4), rom[:len(rom) & ~3])
    jal, out = 0x0C000000 | (DMA >> 2) & 0x3FFFFFF, set()
    for i, x in enumerate(words):
        if x != jal:
            continue
        regs = {}
        for y in words[max(0, i - 24):i + 2]:
            op, rs, rt, imm = y >> 26, y >> 21 & 31, y >> 16 & 31, y & 0xFFFF
            if op == 0x0F:                                  # lui
                regs[rt] = imm << 16
            elif op == 0x09 and rs in regs:                 # addiu
                regs[rt] = regs[rs] + signed(imm) & 0xFFFFFFFF
            elif op == 0 and y & 63 == 0x23 and rs in regs:  # subu: size = end - start
                regs["end", y >> 11 & 31] = regs[rs]
        start, ram, end = regs.get(4), regs.get(5), regs.get(("end", 6), regs.get(6))
        if None not in (start, ram, end) and start < 0x1000000 and ram >= 0x80000000:
            out.add((ram, start, end, 4 * i))
    return sorted(out)


def blocks(rom):
    """Boot segment and every block the game copies: sorted (ROM start, end, RAM)."""
    return sorted({BOOT} | {(s, e, ram) for ram, s, e, _ in copies(rom) if s < e <= len(rom)})


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "rb") as f:
        for ram, start, end, at in copies(f.read()):
            print("RAM 0x%08X <- ROM 0x%06X-0x%06X (0x%05X)  call@ROM 0x%06X"
                  % (ram, start, end, end - start & 0xFFFFFFFF, at))
