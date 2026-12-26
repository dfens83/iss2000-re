#!/usr/bin/env python3
"""
mips_run.py - Run single routines of the game without an emulator.

Usage:
    python3 tools/mips_run.py rom/baserom.z64 ADDRESS [ARGUMENT ...]
        # all in hex; prints the result (v0) and the number of instructions
    python3 tools/mips_run.py rom/baserom.z64 8000AEA8 67     # v0 = 1: 0x67 is in 0x64-0x69

From another script:
    m = Machine(rom)                    # boot segment already in RAM
    m.load(0x32F090, 0x379BE0, 0x803AC000)      # an overlay: ROM start, end, RAM
    m.hooks[0x8004BEAC] = lambda: None  # replace a routine; arguments in m.reg[4:8]
    v0 = m.call(0x803C3448, limit=20000)

Whole-number instructions only, no graphics, sound or timers. A routine that needs
more raises Stop with the address. With m.skip_float = True floating point is passed
over (results read as 0): only for routines where it does not matter. Give calls a limit: with
a wrong table a routine can loop for ever. Overlays and addresses: CLAUDE.md and
notes/step3-static-chain.md.
"""
import sys

M = 0xFFFFFFFF
END = 0xDEAD0000                # return address that ends a call
DMA = 0x80003964                # the game's copy from ROM: a0 ROM, a1 RAM, a2 size


class Stop(Exception):
    """The routine cannot go on, or passed its limit."""


def s32(x):
    x &= M
    return x - 0x100000000 if x >> 31 else x


def s16(x):
    x &= 0xFFFF
    return x - 0x10000 if x & 0x8000 else x


class Machine:
    def __init__(self, rom):
        self.rom, self.ram = rom, bytearray(0x800000)
        self.reg, self.hooks = [0] * 32, {DMA: self.dma}
        self.count, self.skip_float = 0, False
        self.load(0x1000, 0xA1000, 0x80000400)

    def load(self, start, end, ram):
        ram &= 0x7FFFFF
        self.ram[ram:ram + end - start] = self.rom[start:end]

    def dma(self):
        start, ram, size = self.reg[4:7]
        self.load(start, start + size, ram)

    def ld(self, at, size):
        at &= 0x7FFFFF
        return int.from_bytes(self.ram[at:at + size], "big")

    def st(self, at, value, size):
        at &= 0x7FFFFF
        self.ram[at:at + size] = (value & ((1 << 8 * size) - 1)).to_bytes(size, "big")

    def call(self, pc, *args, limit=60_000_000):
        """Run a routine up to its return; the result is v0."""
        g, ld, st, hilo = self.reg, self.ld, self.st, [0, 0]
        for i, a in enumerate(args):
            g[4 + i] = a & M
        g[29] = 0x807FFFF0
        g[31] = END
        npc = pc + 4
        n = 0
        while pc != END:
            n += 1
            if n > limit:
                raise Stop("limit pc=%x" % pc)
            if pc in self.hooks:
                self.hooks[pc]()
                pc = g[31]
                npc = pc + 4
                continue
            w = ld(pc, 4)
            op = w >> 26
            rs = w >> 21 & 31
            rt = w >> 16 & 31
            im = w & 0xFFFF
            si = s16(im)
            nn = npc + 4
            cur = pc
            skip = False
            if op == 0x0:
                rd = w >> 11 & 31
                sa = w >> 6 & 31
                f = w & 63
                if f in (0x21, 0x2d, 0x20, 0x2c):  # addu dadd
                    g[rd] = g[rs] + g[rt] & M
                elif f in (0x23, 0x2f, 0x22, 0x2e):  # subu dsub
                    g[rd] = g[rs] - g[rt] & M
                elif f == 0x0:  # sll
                    g[rd] = g[rt] << sa & M
                elif f == 0x2:  # srl
                    g[rd] = g[rt] >> sa
                elif f == 0x3:  # sra
                    g[rd] = s32(g[rt]) >> sa & M
                elif f == 0x4:  # sllv
                    g[rd] = g[rt] << (g[rs] & 31) & M
                elif f == 0x6:  # srlv
                    g[rd] = g[rt] >> (g[rs] & 31)
                elif f == 0x7:  # srav
                    g[rd] = s32(g[rt]) >> (g[rs] & 31) & M
                elif f == 0x24:  # and
                    g[rd] = g[rs] & g[rt]
                elif f == 0x25:  # or
                    g[rd] = g[rs] | g[rt]
                elif f == 0x26:  # xor
                    g[rd] = g[rs] ^ g[rt]
                elif f == 0x27:  # nor
                    g[rd] = ~(g[rs] | g[rt]) & M
                elif f == 0x2a:  # slt
                    g[rd] = int(s32(g[rs]) < s32(g[rt]))
                elif f == 0x2b:  # sltu
                    g[rd] = int(g[rs] < g[rt])
                elif f == 0x8:  # jr
                    nn = g[rs]
                elif f == 0x9:  # jalr
                    g[rd] = npc + 4
                    nn = g[rs]
                elif f == 0x10:  # mfhi
                    g[rd] = hilo[0]
                elif f == 0x12:  # mflo
                    g[rd] = hilo[1]
                elif f in (0x18, 0x19):  # mult multu
                    p = s32(g[rs]) * s32(g[rt]) if f == 24 else g[rs] * g[rt]
                    hilo[0] = p >> 32 & M
                    hilo[1] = p & M
                elif f in (0x1a, 0x1b):  # div divu
                    a, b = (s32(g[rs]), s32(g[rt])) if f == 26 else (g[rs], g[rt])
                    if b:
                        q = abs(a) // abs(b) * (1 if (a < 0) == (b < 0) else -1)
                        hilo[1] = q & M
                        hilo[0] = a - q * b & M
                elif f == 0xf:  # sync
                    pass
                else:
                    raise Stop("special %x @%x" % (f, cur))
            elif op in (0x8, 0x9, 0x18, 0x19):  # addi addiu daddi daddiu
                g[rt] = g[rs] + si & M
            elif op == 0xf:  # lui
                g[rt] = im << 16
            elif op == 0xd:  # ori
                g[rt] = g[rs] | im
            elif op == 0xc:  # andi
                g[rt] = g[rs] & im
            elif op == 0xe:  # xori
                g[rt] = g[rs] ^ im
            elif op == 0xa:  # slti
                g[rt] = int(s32(g[rs]) < si)
            elif op == 0xb:  # sltiu
                g[rt] = int(g[rs] < si & M)
            elif op == 0x24:  # lbu
                g[rt] = ld(g[rs] + si, 1)
            elif op == 0x20:  # lb
                v = ld(g[rs] + si, 1)
                g[rt] = (v - 256 if v & 128 else v) & M
            elif op == 0x25:  # lhu
                g[rt] = ld(g[rs] + si, 2)
            elif op == 0x21:  # lh
                g[rt] = s16(ld(g[rs] + si, 2)) & M
            elif op == 0x23:  # lw
                g[rt] = ld(g[rs] + si, 4)
            elif op == 0x28:  # sb
                st(g[rs] + si, g[rt], 1)
            elif op == 0x29:  # sh
                st(g[rs] + si, g[rt], 2)
            elif op == 0x2b:  # sw
                st(g[rs] + si, g[rt], 4)
            elif op in (0x4, 0x5, 0x6, 0x7, 0x14, 0x15, 0x16, 0x17, 0x1):
                # beq bne blez bgtz, their "likely" forms, and bltz bgez
                a = s32(g[rs])
                if op == 0x1:
                    c = a >= 0 if rt & 1 else a < 0
                    likely = rt & 2
                else:
                    c = {0: g[rs] == g[rt], 1: g[rs] != g[rt], 2: a <= 0, 3: a > 0}[op & 3]
                    likely = op & 16
                if c:
                    nn = npc + (si << 2)
                elif likely:
                    skip = True
            elif op in (0x2, 0x3):  # j jal
                if op == 0x3:
                    g[31] = npc + 4
                nn = npc & 0xF0000000 | (w & 0x3FFFFFF) << 2
            elif self.skip_float and op in (0x11, 0x31, 0x35, 0x39, 0x3d):
                if op == 0x11 and rs == 8:
                    raise Stop("float branch @%x" % cur)
                if op == 0x11 and rs == 0:  # mfc1
                    g[rt] = 0
            else:
                raise Stop("op %x @%x" % (op, cur))
            g[0] = 0
            if skip:
                pc = npc + 4
                npc = pc + 4
            else:
                pc = npc
                npc = nn & M
        self.count = n
        return g[2]


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    with open(sys.argv[1], "rb") as f:
        machine = Machine(f.read())
    try:
        result = machine.call(*[int(x, 16) for x in sys.argv[2:]])
    except Stop as why:
        sys.exit("stopped: %s" % why)
    print("v0 = 0x%08X (%d), %d instructions" % (result, s32(result), machine.count))
