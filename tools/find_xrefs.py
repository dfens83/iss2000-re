#!/usr/bin/env python3
"""
find_xrefs.py - Find MIPS code that builds a given 32-bit constant/address.

MIPS loads a 32-bit value in two instructions:

    lui   rX, HI          ; rX = HI << 16
    addiu rY, rX, LO      ; rY = rX + sign_extend(LO)    (or ori: zero-extend)

Loads and stores use the same split (lw rY, LO(rX)). This script scans a
ROM range for `lui` and pairs it with a following addiu/ori/load/store on
the same register, reconstructing the full value. It reports every value
inside a target range.

Usage:
    # code that builds ROM offsets inside 0x570000-0x5F2000
    python3 tools/find_xrefs.py rom/baserom.z64 --lo 0x570000 --hi 0x5F2000

    # references to one RAM address (exact)
    python3 tools/find_xrefs.py rom/baserom.z64 --lo 0x8007ABD0 --hi 0x8007ABD1

    # the same, in every block of code the game loads
    python3 tools/find_xrefs.py rom/baserom.z64 --lo 0x80130854 --hi 0x80130855 --all

Options:
    --all                    search the boot segment and every block of
                             tools/overlay_map.py; replaces the three below
                             except --window
    --scan-start/--scan-end  ROM range treated as code
                             (default 0x1000-0xA0000, the boot segment)
    --window N               instructions to look ahead after lui (default 12)
    --ram-base               RAM address of --scan-start, used only to print
                             the RAM address of each hit (default 0x80000400,
                             the entry point)

Heuristic: data that happens to look like `lui` gives false positives;
confirm hits in Ghidra or the emulator.
"""

import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from overlay_map import blocks  # noqa: E402

MAGIC_Z64 = bytes([0x80, 0x37, 0x12, 0x40])

OP_LUI = 0x0F
OP_ADDIU = 0x09
OP_ORI = 0x0D
MEM_OPS = {0x20: "lb", 0x21: "lh", 0x23: "lw", 0x24: "lbu", 0x25: "lhu",
           0x28: "sb", 0x29: "sh", 0x2B: "sw", 0x31: "lwc1", 0x39: "swc1"}


def scan(rom, s0, s1, ram_base, lo, hi, window):
    """Print the references of one block of code; return how many."""
    n = (s1 - s0) // 4
    ins = struct.unpack(f">{n}I", rom[s0:s0 + 4 * n])

    hits = 0
    for i, w in enumerate(ins):
        if w >> 26 != OP_LUI:
            continue
        rt = (w >> 16) & 31
        hi16 = w & 0xFFFF
        for j in range(i + 1, min(n, i + 1 + window)):
            x = ins[j]
            op, rs, rd = x >> 26, (x >> 21) & 31, (x >> 16) & 31
            imm = x & 0xFFFF
            if op == OP_LUI and rd == rt:
                break  # register reloaded
            if rs != rt:
                continue
            if op == OP_ADDIU or op in MEM_OPS:
                val = ((hi16 << 16) + (imm - 0x10000 if imm & 0x8000 else imm)) & 0xFFFFFFFF
                name = "addiu" if op == OP_ADDIU else MEM_OPS[op]
            elif op == OP_ORI:
                val = (hi16 << 16) | imm
                name = "ori"
            else:
                continue
            if lo <= val < hi:
                rom_off = s0 + 4 * j
                ram = ram_base + (rom_off - s0)
                print(f"ROM 0x{rom_off:06X}  RAM 0x{ram:08X}  {name:5s} -> 0x{val:08X}")
                hits += 1
    return hits


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rom")
    ap.add_argument("--lo", required=True)
    ap.add_argument("--hi", required=True)
    ap.add_argument("--scan-start", default="0x1000")
    ap.add_argument("--scan-end", default="0xA0000")
    ap.add_argument("--window", type=int, default=12)
    ap.add_argument("--ram-base", default="0x80000400")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()

    lo, hi = int(args.lo, 0), int(args.hi, 0)
    rom = Path(args.rom).read_bytes()
    if rom[:4] != MAGIC_Z64:
        sys.exit("error: expected a z64 (big-endian) ROM")
    parts = [(int(args.scan_start, 0), int(args.scan_end, 0), int(args.ram_base, 0))]
    if args.all:
        parts = blocks(rom)
    hits = sum(scan(rom, *part, lo, hi, args.window) for part in parts)
    print(f"{hits} hits")


if __name__ == "__main__":
    main()
