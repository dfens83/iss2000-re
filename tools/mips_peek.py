#!/usr/bin/env python3
"""
mips_peek.py - Tiny MIPS disassembler for short, targeted ROM ranges.

Decodes the handful of instructions needed to follow control flow and
constants (lui, addiu, ori, andi, slti, loads/stores, beq/bne, j/jal, jr,
addu, or). Everything else is printed as .word. For real work use Ghidra;
this exists so notes can cite reproducible one-liners.

Usage:
    python3 tools/mips_peek.py rom/baserom.z64 START END [DELTA]

    START, END  ROM offsets in hex (keep ranges small: a few hundred bytes)
    DELTA       hex value added to a ROM offset to get its RAM address.
                Default 7FFFF400 (boot segment: ROM 0x1000 -> 0x80000400).
                For an overlay: DELTA = ram_dest - rom_start
                (see tools/overlay_map.py), e.g. 7FECF320 for the
                overlay ROM 0x2E0D90 -> RAM 0x801B00B0.

Example:
    python3 tools/mips_peek.py rom/baserom.z64 2EC320 2EC3D0 7FECF320
"""

import struct
import sys

R=['zero','at','v0','v1','a0','a1','a2','a3','t0','t1','t2','t3','t4','t5','t6','t7','s0','s1','s2','s3','s4','s5','s6','s7','t8','t9','k0','k1','gp','sp','fp','ra']
if len(sys.argv) < 4: sys.exit(__doc__)
rom=open(sys.argv[1],"rb").read(); a=int(sys.argv[2],16); b=int(sys.argv[3],16); D=int(sys.argv[4],16) if len(sys.argv)>4 else 0x7FFFF400
def se(x): return x-0x10000 if x&0x8000 else x
I={0x09:'addiu',0x0D:'ori',0x0C:'andi',0x0A:'slti',0x0B:'sltiu',0x23:'lw',0x2B:'sw',0x21:'lh',0x25:'lhu',0x24:'lbu',0x20:'lb',0x28:'sb',0x29:'sh'}
for off in range(a,b,4):
    w=struct.unpack('>I',rom[off:off+4])[0]; op=w>>26; rs=(w>>21)&31; rt=(w>>16)&31; imm=w&0xFFFF
    ram=(off+D)&0xFFFFFFFF
    if w==0: s='nop'
    elif op==3: s='jal  0x%08X'%(0x80000000|((w&0x3FFFFFF)<<2))
    elif op==2: s='j    0x%08X'%(0x80000000|((w&0x3FFFFFF)<<2))
    elif op==0x0F: s='lui  %s,0x%04X'%(R[rt],imm)
    elif op in (4,5,0x14,0x15): s='%s %s,%s,0x%08X'%({4:'beq',5:'bne',0x14:'beql',0x15:'bnel'}[op],R[rs],R[rt],ram+4+4*se(imm))
    elif op in I:
        if op in (0x23,0x2B,0x21,0x25,0x24,0x20,0x28,0x29): s='%-5s %s,%d(%s)'%(I[op],R[rt],se(imm),R[rs])
        else: s='%-5s %s,%s,%d'%(I[op],R[rt],R[rs],se(imm) if op!=0x0D and op!=0x0C else imm)
    elif op==0 and (w&63)==8: s='jr   %s'%R[rs]
    elif op==0 and (w&63)==0x21: s='addu %s,%s,%s'%(R[(w>>11)&31],R[rs],R[rt])
    elif op==0 and (w&63)==0x25: s='or   %s,%s,%s'%(R[(w>>11)&31],R[rs],R[rt])
    else: s='.word 0x%08X'%w
    print('%08X  %s'%(ram,s))
