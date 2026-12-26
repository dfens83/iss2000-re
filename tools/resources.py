#!/usr/bin/env python3
"""
resources.py - List or unpack the art and data resources of the game.

Usage:
    python3 tools/resources.py rom/baserom.z64          # list the table
    python3 tools/resources.py rom/baserom.z64 22       # unpack resource 0x22

The result goes to notes/dumps/resource_<number>.dat, a folder Git ignores. It is
game data: never commit or publish it.

Table: ROM places at RAM 0x80099104 (start, end; the top bit of the start is a
flag), sizes at 0x800979C8, 743 entries counted from 1. Most are unpacked with the
game's own routine (0x80007DE8) in tools/mips_run.py; 45 are zlib after a 4-byte
header (the game uses an overlay for them); 2 are stored as they are.
"""
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mips_run import Machine, Stop  # noqa: E402

BOOT = 0x7FFFF400
PLACES, SIZES = 0x80099104, 0x800979C8
COUNT = (PLACES - SIZES) // 8
UNPACK, ZLIB_OVERLAY, WORK = 0x80007DE8, 0x80281D40, 0x800A0914


def info(rom, n):
    """(ROM start, ROM end, unpacked size, flag)"""
    start, end = struct.unpack_from(">II", rom, PLACES - BOOT + 8 * (n - 1))
    a, b = struct.unpack_from(">II", rom, SIZES - BOOT + 8 * (n - 1))
    return start & 0x7FFFFFFF, end, b - a if b > a else b & 0xFFFFFF, start >> 31


def unpack(rom, n):
    if not 1 <= n <= COUNT:
        raise ValueError("no such resource: 0x%x" % n)
    start, end, size, flag = info(rom, n)
    if not 0 < start < end <= len(rom):
        raise ValueError("resource 0x%x is empty" % n)
    if rom[start:start + 2] != b"\0\0" and not flag and size == end - start:
        return bytes(rom[start:end])
    m = Machine(rom)
    m.st(WORK, 0x80600000, 4)

    def overlay():
        raise Stop("zlib")
    m.hooks[ZLIB_OVERLAY] = overlay
    try:
        m.call(UNPACK, start, 0x80400000, end - start)
    except Stop as why:
        if str(why) != "zlib":
            raise
        return zlib.decompressobj().decompress(rom[start + 4:end])
    return bytes(m.ram[0x400000:0x400000 + size])


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    with open(sys.argv[1], "rb") as f:
        data = f.read()
    if len(sys.argv) == 2:
        for num in range(1, COUNT + 1):
            s, e, z, _ = info(data, num)
            print("0x%03x  ROM 0x%06X-0x%06X  %7d -> %7d bytes" % (num, s, e, e - s, z)
                  if 0 < s < e else "0x%03x  empty" % num)
    else:
        num = int(sys.argv[2], 16)
        out = Path(__file__).resolve().parent.parent / "notes/dumps" / ("resource_%x.dat" % num)
        try:
            art = unpack(data, num)
        except ValueError as why:
            sys.exit(str(why))
        out.parent.mkdir(exist_ok=True)
        out.write_bytes(art)
        print("wrote %s (%d bytes)" % (out, len(art)))
