#!/usr/bin/env python3
"""
disasm.py - Disassemble code by its RAM address, in any block of the game.

Usage:
    python3 tools/disasm.py rom/baserom.z64 800414C0 [COUNT]
    python3 tools/disasm.py rom/baserom.z64 801B00B0 [COUNT] --block 2E0D90

COUNT is the number of instructions (default 40, at most 400). The block of the ROM
is found with tools/overlay_map.py. Several blocks can use the same RAM at different
times: then they are listed, and --block (ROM start, hex) chooses one.
Needs mips-linux-gnu-objdump (binutils-mips-linux-gnu, see docs/setup.md); without
it, tools/mips_peek.py reads the most common instructions.
"""
import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from overlay_map import blocks  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rom")
    ap.add_argument("address")
    ap.add_argument("count", nargs="?", type=int, default=40)
    ap.add_argument("--block")
    a = ap.parse_args()
    rom, at = Path(a.rom).read_bytes(), int(a.address, 16)
    found = [b for b in blocks(rom) if b[2] <= at < b[2] + b[1] - b[0]]
    if a.block:
        found = [b for b in found if b[0] == int(a.block, 16)]
    if len(found) != 1:
        for start, end, ram in found:
            print("ROM 0x%06X-0x%06X -> RAM 0x%08X" % (start, end, ram))
        sys.exit("several blocks use this address: choose one with --block" if found
                 else "no known block holds this address")
    start, end, ram = found[0]
    off = start + at - ram
    size = min(4 * max(1, min(a.count, 400)), end - off)
    print("block ROM 0x%06X -> RAM 0x%08X; this code is at ROM 0x%06X" % (start, ram, off))
    with tempfile.NamedTemporaryFile() as f:
        f.write(rom[off:off + size])
        f.flush()
        try:
            text = subprocess.run(["mips-linux-gnu-objdump", "-D", "-z", "-b", "binary", "-m", "mips:4300",
                                   "-EB", "--adjust-vma=0x%x" % at, f.name],
                                  capture_output=True, text=True, check=True).stdout
        except FileNotFoundError:
            sys.exit("mips-linux-gnu-objdump is missing: sudo apt install binutils-mips-linux-gnu")
    for line in text.split("\n")[7:]:
        cells = line.split("\t")
        if len(cells) > 2:
            print(cells[0].strip()[-9:], " ".join(cells[2:]))


if __name__ == "__main__":
    main()
