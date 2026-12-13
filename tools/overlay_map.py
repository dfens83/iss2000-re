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
listed; confirm hits in Ghidra or the emulator.
"""

import struct
import sys

if len(sys.argv) != 2: sys.exit(__doc__)
r=open(sys.argv[1],'rb').read(); n=len(r)//4; w=struct.unpack('>%dI'%n,r[:n*4])
JAL=0x0C000000|((0x80003964>>2)&0x3FFFFFF)
def se(x): return x-0x10000 if x&0x8000 else x
out=set()
for i,x in enumerate(w):
    if x!=JAL: continue
    regs={}
    for j in range(max(0,i-24),i+2):
        y=w[j]; op=y>>26; rs=(y>>21)&31; rt=(y>>16)&31; imm=y&0xFFFF
        if op==0x0F: regs[rt]=imm<<16
        elif op==0x09 and rs in regs: regs[rt]=(regs[rs]+se(imm))&0xFFFFFFFF
        elif op==0 and (y&63)==0x23: # subu
            rd=(y>>11)&31
            if rs in regs: regs[('end',rd)]=regs[rs]
    a0=regs.get(4); a1=regs.get(5); end=regs.get(('end',6), regs.get(6))
    if a0 is not None and a1 is not None and end is not None and a0<0x1000000 and a1>=0x80000000:
        out.add((a1,a0,end,4*i))
for a1,a0,end,at in sorted(out):
    print('RAM 0x%08X <- ROM 0x%06X-0x%06X (0x%05X)  call@ROM 0x%06X'%(a1,a0,end,(end-a0)&0xFFFFFFFF,at))
