#!/usr/bin/env python3
"""Match code sections of two N64Recomp symbol files by function sizes.

Usage:
    python3 tools/compare_syms.py US.syms.toml EU.syms.toml [--min 0.5]

Inputs are N64Recomp `*.syms.toml` files (one [[section]] per code
section, with name/rom/vram/size and a list of functions with vram/size),
e.g. `recomp/iss2000.syms.toml` and `recomp/iss2000.eu.ende.syms.toml`
from the public Mabec-games/ISS2000-RECOMP repository. No ROM is read:
the comparison uses only offsets and function sizes.

Two builds usually load the same overlay at different RAM addresses, so
sections are matched by fingerprint instead of address. For each section
of the first file it prints the best section of the second file with:
  sizes  shared function sizes (multiset overlap) / larger function count
  order  difflib ratio of the two function-size sequences (same order)
Then it lists sections of the second file that no section of the first
matches at or above --min (default 0.5) on `sizes`.

Size fingerprints are weak evidence for tiny functions; treat a low score
as "laid out or compiled differently", not as "absent".
"""
import re
import sys
from collections import Counter
from difflib import SequenceMatcher

SECTION = re.compile(r'name\s*=\s*"([^"]+)"\s*\n\s*rom\s*=\s*(0x[0-9A-Fa-f]+)'
                     r'\s*\n\s*vram\s*=\s*(0x[0-9A-Fa-f]+)\s*\n\s*size\s*=\s*'
                     r'(0x[0-9A-Fa-f]+)')
FUNC = re.compile(r'vram\s*=\s*(0x[0-9A-Fa-f]+),\s*size\s*=\s*(0x[0-9A-Fa-f]+)')


def load(path):
    """Return a list of (rom, vram, size, [function sizes]) per section."""
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    sections = []
    for block in re.split(r'\n\[\[section\]\]', text):
        m = SECTION.search(block)
        if not m:
            continue
        funcs = [int(size, 16) for _, size in FUNC.findall(block[m.end():])]
        sections.append((int(m[2], 16), int(m[3], 16), int(m[4], 16), funcs))
    return sections


def overlap(a, b):
    """Shared function sizes divided by the larger function count."""
    if not a or not b:
        return 0.0
    return sum((Counter(a) & Counter(b)).values()) / max(len(a), len(b))


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    threshold = 0.5
    if "--min" in argv:
        threshold = float(argv[argv.index("--min") + 1])
        args.remove(argv[argv.index("--min") + 1])
    if len(args) != 2:
        print(__doc__)
        return 2
    first, second = load(args[0]), load(args[1])
    print(f"{len(first)} sections in A, {len(second)} in B")
    print(f"{'A rom':>9} {'A vram':>10} {'size':>8} {'n':>4} | "
          f"{'B rom':>9} {'B vram':>10} {'size':>8} {'n':>4} | sizes order")
    matched = set()
    for rom, vram, size, funcs in first:
        score, best = max((overlap(funcs, s[3]), i)
                          for i, s in enumerate(second))
        brom, bvram, bsize, bfuncs = second[best]
        order = SequenceMatcher(None, funcs, bfuncs, autojunk=False).ratio()
        if score >= threshold:
            matched.add(best)
        print(f"{rom:#09x} {vram:#010x} {size:#08x} {len(funcs):4} | "
              f"{brom:#09x} {bvram:#010x} {bsize:#08x} {len(bfuncs):4} | "
              f"{score:5.0%} {order:5.0%}")
    print(f"\nSections of B with no match in A (sizes >= {threshold:.0%}):")
    for i, (rom, vram, size, funcs) in enumerate(second):
        if i not in matched:
            print(f"  {rom:#09x} {vram:#010x} size {size:#08x} n={len(funcs)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
