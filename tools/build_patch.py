#!/usr/bin/env python3
"""
build_patch.py - Apply a patch definition to the ROM; write a ROM and a BPS.

Usage:
    python3 tools/build_patch.py patches/iss2000-career.json    # a release
    python3 tools/build_patch.py patches/career-shortcut.json   # one part

Options:
    --rom PATH   base ROM (default rom/baserom.z64)
    --out DIR    output folder, git-ignored (default build)
    --name NAME  output file name (default: name of the definition)

A release file has "name", "version" and "parts" (definitions of the same
folder); the output is <name>-v<version>.z64 and .bps. Rules for versions:
patches/CHANGELOG.md.

A definition is a JSON file with "name", "description" and "edits". Each edit
has a "comment" and one of these:
    "rom" + "words"    new 32-bit words (hex) at a file offset
    "rom" + "rebase"   every "stride" bytes from "rom", "count" times, a word
                       with "min" <= word < "max" gets "add" added, or is
                       replaced by "set"; "expect" words must match
    "rom" + "draw"     bytes made by "module:function" of tools/ (default
                       function: blocks)
    "make"             (offset, bytes) pairs from "module:function" of tools/
    "text"             English text file, applied by tools/career_text.py
Definitions hold only data made for this project, never bytes copied from the
game. The BPS refers to moved game data by its place in the base ROM: a run
of 8 or more bytes of the changed areas is never stored in the patch.

The base ROM must be USA Rev 1 (SHA-1 below). The header checksum (CIC
6102 algorithm) is recomputed; the script first checks that it reproduces
the checksum of the untouched ROM. The BPS is applied back to the base ROM
and compared with the patched ROM before the script reports success.
"""
import argparse
import hashlib
import importlib
import json
import os
import struct
import sys
import zlib

import career_text

BASE_SHA1 = "47a993fe1316dfd9e208603370d3dddae05f1d1b"
M = 0xFFFFFFFF


def checksum(rom):
    """Header checksum of CIC 6102 games, over ROM 0x1000-0x101000."""
    seed = 0xF8CA4DDC
    t1 = t2 = t3 = t4 = t5 = t6 = seed
    for (d,) in struct.iter_unpack(">I", rom[0x1000:0x101000]):
        if (t6 + d) & M < t6:
            t4 = (t4 + 1) & M
        t6 = (t6 + d) & M
        t3 ^= d
        n = d & 0x1F
        r = ((d << n) | (d >> (32 - n))) & M
        t5 = (t5 + r) & M
        t2 ^= r if t2 > d else t6 ^ d
        t1 = (t1 + (t5 ^ d)) & M
    return struct.pack(">II", t6 ^ t4 ^ t3, t5 ^ t2 ^ t1)


def number(n):
    """BPS variable-length number."""
    out = bytearray()
    while True:
        x = n & 0x7F
        n >>= 7
        if n == 0:
            out.append(x | 0x80)
            return bytes(out)
        out.append(x)
        n -= 1


def bps_create(src, dst):
    """BPS for same-size files: same place, copy from the source, literal."""
    out = bytearray(b"BPS1" + number(len(src)) + number(len(dst)) + number(0))
    size, page, least = len(src), 4096, 8
    pages = [i for i in range(0, size, page) if src[i:i + page] != dst[i:i + page]]
    index = {}
    for i in pages:
        for j in range(i, min(i + page, size - least)):
            index.setdefault(src[j:j + least], j)
    literal, rel, pos = bytearray(), 0, 0

    def flush():
        if literal:
            out.extend(number(((len(literal) - 1) << 2) | 1) + literal)
            literal.clear()

    def same(a, b, end):
        n = 0
        while b + n < end and a + n < size and src[a + n] == dst[b + n]:
            n += 1
        return n

    read = 0  # bytes waiting to be written as one SourceRead
    for i in pages:
        read += i - pos
        pos, end = i, min(i + page, size)
        while pos < end:
            n = same(pos, pos, end)
            if n >= least or n == end - pos or (n and read):
                flush()
                read += n
                pos += n
                continue
            if read:
                out += number((read - 1) << 2)
                read = 0
            at = index.get(dst[pos:pos + least])
            if at is None:
                literal.append(dst[pos])
                pos += 1
                continue
            flush()
            n = same(at, pos, end)
            out += number(((n - 1) << 2) | 2) + number(abs(at - rel) << 1 | (at < rel))
            rel = at + n
            pos += n
    flush()
    read += size - pos
    if read:
        out += number((read - 1) << 2)
    out += struct.pack("<II", zlib.crc32(src), zlib.crc32(dst))
    return bytes(out + struct.pack("<I", zlib.crc32(out)))


def bps_apply(src, patch):
    """Apply a BPS that uses SourceRead, TargetRead and SourceCopy."""
    if patch[:4] != b"BPS1" or zlib.crc32(patch[:-4]) != struct.unpack("<I", patch[-4:])[0]:
        raise ValueError("bad BPS")
    p = 4

    def read():
        nonlocal p
        val, shift = 0, 1
        while True:
            x = patch[p]
            p += 1
            val += (x & 0x7F) * shift
            if x & 0x80:
                return val
            shift <<= 7
            val += shift

    read(), read()
    meta = read()  # not `p += read()`: read() itself moves p
    p += meta
    out, rel = bytearray(), 0
    while p < len(patch) - 12:
        cmd = read()
        n = (cmd >> 2) + 1
        if cmd & 3 == 0:
            out += src[len(out):len(out) + n]
        elif cmd & 3 == 1:
            out += patch[p:p + n]
            p += n
        elif cmd & 3 == 2:
            d = read()
            rel += -(d >> 1) if d & 1 else d >> 1
            out += src[rel:rel + n]
            rel += n
        else:
            raise ValueError("unsupported BPS action")
    if struct.unpack("<II", patch[-12:-4]) != (zlib.crc32(src), zlib.crc32(out)):
        raise ValueError("BPS checksum mismatch")
    return bytes(out)


def rebase(base, e):
    """Expand a "rebase" edit into (offset, new word) pairs."""
    r = e["rebase"]
    lo, hi = int(r["min"], 16), int(r["max"], 16)
    out = []
    for i in range(r["count"]):
        off = int(e["rom"], 16) + i * r["stride"]
        (w,) = struct.unpack_from(">I", base, off)
        if lo <= w < hi:
            out.append((off, int(r["set"], 16) if "set" in r else w + int(r["add"], 16)))
    if len(out) != r["expect"]:
        sys.exit("error: rebase at %s matched %d words, expected %d"
                 % (e["rom"], len(out), r["expect"]))
    return out


def pieces(base, folder, e):
    """Expand one edit into (offset, bytes) pairs."""
    if "text" in e:
        return career_text.apply(base, os.path.join(folder, e["text"]))
    if "make" in e:
        module, _, name = e["make"].partition(":")
        return getattr(importlib.import_module(module), name)(base)
    off = int(e["rom"], 16)
    if "draw" in e:
        module, _, name = e["draw"].partition(":")
        return [(off, getattr(importlib.import_module(module), name or "blocks")(base))]
    if "rebase" in e:
        return [(o, struct.pack(">I", w)) for o, w in rebase(base, e)]
    return [(off, b"".join(struct.pack(">I", int(w, 16)) for w in e["words"]))]


def load(path):
    """Return (output name, [(path, definition)])."""
    with open(path, encoding="utf-8") as f:
        spec = json.load(f)
    if "parts" not in spec:
        return spec["name"], [(path, spec)]
    folder = os.path.dirname(path)
    parts = [os.path.join(folder, p) for p in spec["parts"]]
    return "%s-v%s" % (spec["name"], spec["version"]), [x for p in parts for x in load(p)[1]]


def main():
    ap = argparse.ArgumentParser(description="Build a patched ROM and a BPS.")
    ap.add_argument("definition")
    ap.add_argument("--rom", default="rom/baserom.z64")
    ap.add_argument("--out", default="build")
    ap.add_argument("--name")
    args = ap.parse_args()

    with open(args.rom, "rb") as f:
        base = f.read()
    if hashlib.sha1(base).hexdigest() != BASE_SHA1:
        sys.exit("error: base ROM is not USA Rev 1 (SHA-1 mismatch)")
    if checksum(base) != base[0x10:0x18]:
        sys.exit("error: checksum algorithm does not match the base ROM")

    rom = bytearray(base)
    name, parts = load(args.definition)
    name = args.name or name
    used = []
    for path, spec in parts:
        for e in spec["edits"]:
            new = pieces(base, os.path.dirname(path), e)
            for off, data in new:
                if off % 4 or not 0x1000 <= off <= len(rom) - len(data):
                    sys.exit("error: bad offset 0x%X in %s" % (off, path))
                used.append((off, off + len(data), path))
                rom[off:off + len(data)] = data
            print("0x%06X  %6d bytes  %s" % (min(o for o, _ in new),
                                             sum(len(d) for _, d in new), e["comment"]))
    used.sort()
    for (_, end, p), (start, _, q) in zip(used, used[1:]):
        if start < end:
            sys.exit("error: %s and %s both edit 0x%X" % (p, q, start))
    rom[0x10:0x18] = checksum(rom)
    rom = bytes(rom)

    patch = bps_create(base, rom)
    if bps_apply(base, patch) != rom:
        sys.exit("error: BPS round trip failed")
    os.makedirs(args.out, exist_ok=True)
    for ext, data in ((".z64", rom), (".bps", patch)):
        out = os.path.join(args.out, name + ext)
        with open(out, "wb") as f:
            f.write(data)
        print("wrote %s (%d bytes, SHA-1 %s)" % (out, len(data), hashlib.sha1(data).hexdigest()))


if __name__ == "__main__":
    main()
