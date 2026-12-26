#!/usr/bin/env python3
"""
sprite_draw.py - Change how the game asks for the texture of a sprite.

Usage:
    python3 tools/sprite_draw.py rom/baserom.z64    # list the changed words

tools/build_patch.py calls code() for "make": "sprite_draw:code".

One routine (RAM 0x800414C0) draws the 2D sprites of the whole game. With the
Project64 plugin tested (Jabo) two things go wrong, in the common screens too
(rules inferred from measurements in screenshots):
 1. it mirrors at the texture size, while the console mirrors every 512 texels
    (starts of 512 and more are used to draw mirrored right and lower sides);
 2. in copy mode (opaque sprites, 4 texels per cycle) it spreads n texels over
    2n+1 window pixels at 2x: the second half of a piece is one pixel late.
Changes, for S and T:
 1. a start from 512 to 1023 becomes 1024 lower: the same place on the console;
 2. the texture step grows by 1/(2n), which undoes the spread. Over a piece this
    adds less than half a texel, so the console still picks the same texels.
Change 2 is for copy mode only. The other modes are drawn in place; with a larger
step, the last pixel of a piece shows the next texel (lines in the green panels of
0.2.8). Version 0.2.7 moved the start by 1/4 texel instead: worse for mirrored
pieces and for the File Select panels.

Room: the compiler's checks for division by zero in the part for scaled sprites
are dropped (they stop the game; a scale of 1024 or more would be needed).
The game subtracts an offset at 0x800C040C from S and T. It now also holds 0x4000
(512 texels); with one XOR per axis 0x4000-0x7FFF becomes 0xC000-0xFFFF and the
rest is kept. No start in the ROM is negative (checked).
"""
import struct
import sys

SEG = 0x7FFFF400
DRAW, SCALED, STEP, SCALED_END = 0x800418C8, 0x8004198C, 0x800419E4, 0x80041A54
JUMP, DONE, MODE = 0x80041CCC, 0x80041D00, 0x80041D94
AT, V0, V1, A0, A1, A2, A3 = range(1, 8)
T0, T1, T2, T3, T4, T5, T6, T7, S0, S1, S2, S3 = range(8, 20)
S8, SP = 30, 29
LW, LH, LHU, LBU, SH, SW = 35, 33, 37, 36, 41, 43
BEQ, BNE, ADDIU, XORI, LUI = 4, 5, 9, 14, 15
SLL, SRL, MFLO, DIV, ADDU, SUBU = 0, 2, 18, 26, 33, 35
NOP = 0


def i(op, rs, rt, imm):
    return op << 26 | rs << 21 | rt << 16 | imm & 0xFFFF


def r(fn, rs, rt, rd, sa=0):
    return rs << 21 | rt << 16 | rd << 11 | sa << 6 | fn


def jump(to):
    return 2 << 26 | (to & 0x0FFFFFFF) >> 2


def code(rom):
    """Return [(ROM offset, bytes)]."""
    def branch(op, rs, rt, at, to):
        return i(op, rs, rt, (to - at - 4) >> 2)

    parts = {
        DRAW: [
            i(LHU, S0, A0, 6),
            i(LUI, 0, V0, 0x800C),
            i(LH, V0, V0, 0x040C),
            i(LHU, S0, V1, 8),
            r(SUBU, A0, V0, T5),
            r(SUBU, V1, V0, T6),
            i(XORI, T5, T5, 0x4000),
            branch(BNE, S8, 0, DRAW + 28, SCALED),
            i(XORI, T6, T6, 0x4000)],
        SCALED: [  # as before, without the checks: A1, A2, V1, A0 = places / step
            i(LH, S0, V1, 2),
            r(SLL, 0, V1, A1, 10),
            r(DIV, A1, S3, 0),
            i(LH, S0, A0, 4),
            i(LBU, S0, T3, -1),
            r(MFLO, 0, 0, A1),
            r(SLL, 0, A0, A2, 10),
            r(ADDU, V1, T3, V1),
            r(DIV, A2, S2, 0),
            r(SLL, 0, V1, V1, 10),
            i(LBU, S0, T4, 0),
            r(MFLO, 0, 0, A2),
            r(ADDU, A0, T4, A0),
            r(SLL, 0, A0, A0, 10),
            r(DIV, V1, S3, 0),
            NOP,
            r(MFLO, 0, 0, V1),
            NOP,
            NOP,
            r(DIV, A0, S2, 0),
            jump(SCALED_END),
            r(MFLO, 0, 0, A0)],
        STEP: [  # V0 = both steps, at 4(A0); places x4 in T0-T2 and A3-T1
            i(LW, SP, T3, 88),                  # 1 in copy mode, else 0
            r(SUBU, T2, T0, T4),
            branch(BEQ, T3, 0, STEP + 8, DONE),
            i(ADDIU, T4, T4, 4),                # width x4, both ends included
            i(ADDIU, 0, V1, 2048),
            i(ADDIU, 0, T3, 8192),              # the step in S is for 4 texels
            r(DIV, T3, T4, 0),
            r(SUBU, T1, A3, T4),
            i(ADDIU, T4, T4, 4),                # height x4
            r(MFLO, 0, 0, T3),
            r(SLL, 0, T3, T3, 16),
            r(ADDU, V0, T3, V0),
            r(DIV, V1, T4, 0),
            r(MFLO, 0, 0, T4),
            r(ADDU, V0, T4, V0),
            jump(DONE),
            i(SW, A0, V0, 4)] + [NOP] * 11,
        JUMP: [jump(STEP)],
        MODE: [
            r(SRL, 0, T0, V0, 6),
            i(LW, A1, V1, 0),
            r(SLL, 0, V0, V0, 4),
            i(ADDIU, V0, V0, -0x4000),
            i(LUI, 0, AT, 0x800C),
            i(SH, AT, V0, 0x040C),
            i(LUI, 0, V0, 0xDE00)],
    }
    assert SCALED + 4 * len(parts[SCALED]) == STEP
    assert STEP + 4 * len(parts[STEP]) == SCALED_END
    assert struct.unpack_from(">I", rom, DRAW - SEG)[0] == i(LHU, S0, A0, 6)
    assert struct.unpack_from(">I", rom, JUMP - SEG)[0] == jump(DONE)
    return [(ram - SEG, struct.pack(">%dI" % len(w), *w)) for ram, w in sorted(parts.items())]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "rb") as f:
        for off, data in code(f.read()):
            print("0x%06X  %d words" % (off, len(data) // 4))


if __name__ == "__main__":
    main()
