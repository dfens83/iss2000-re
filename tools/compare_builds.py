#!/usr/bin/env python3
"""
compare_builds.py - Show where two ROMs differ, block by block.

Usage:
    python3 tools/compare_builds.py OLD.z64 NEW.z64 [--base rom/baserom.z64] [--bps FILE]

Lists the changed ranges (pieces less than 16 bytes apart are joined) with the block
of the game they belong to. With --base each range also says how many of its changed
bytes are back to the original. With --base and --bps it applies the BPS to the base
and compares the result with NEW; the exit code is 1 if they differ.
Prints places and counts only, no bytes of the ROMs.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_patch import bps_apply  # noqa: E402
from overlay_map import blocks  # noqa: E402


def ranges(old, new):
    out = []
    for page in range(0, len(new), 4096):
        if old[page:page + 4096] == new[page:page + 4096]:
            continue
        for i in range(page, min(page + 4096, len(new))):
            if old[i] != new[i]:
                if out and i - out[-1][1] < 16:
                    out[-1][1] = i + 1
                    out[-1][2] += 1
                else:
                    out.append([i, i + 1, 1])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--base")
    ap.add_argument("--bps")
    a = ap.parse_args()
    if a.bps and not a.base:
        ap.error("--bps needs --base")
    old, new = Path(a.old).read_bytes(), Path(a.new).read_bytes()
    base = Path(a.base).read_bytes() if a.base else None
    if len(old) != len(new) or base and len(base) != len(new):
        sys.exit("the ROMs have different sizes")
    where, found, total = blocks(new), ranges(old, new), {}
    for start, end, count in found:
        block = next(("block ROM 0x%06X -> RAM 0x%08X" % (s, ram) for s, e, ram in where if s <= start < e),
                     "header" if start < 0x1000 else "other data")
        total.setdefault(block, []).append((start, end, count))
    for block, parts in total.items():
        print("%s: %d bytes in %d ranges" % (block, sum(p[2] for p in parts), len(parts)))
        for start, end, count in parts[:12]:
            line = "  0x%06X-0x%06X  %d bytes" % (start, end, count)
            if base:
                same = sum(new[i] == base[i] != old[i] for i in range(start, end))
                line += ", %d back to the original" % same
            print(line)
        if len(parts) > 12:
            print("  ... %d more" % (len(parts) - 12))
    print("%d bytes differ" % sum(p[2] for p in found))
    if a.bps:
        right = bps_apply(base, Path(a.bps).read_bytes()) == new
        print("base + BPS = new ROM:", right)
        sys.exit(not right)


if __name__ == "__main__":
    main()
