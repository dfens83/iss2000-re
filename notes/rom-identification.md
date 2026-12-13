# ROM identification

Filled from `tools/rom_info.py` output (never paste ROM contents here).

| Field | Value |
|-------|-------|
| Source | own cartridge dump with the [N64xCart Dumper](https://github.com/Auroxin/N64xCart-Dumper) (firmware `MH20260620`) |
| Cartridge | Brazilian release, Gradiente |
| Original format | five files from the dumper (`.z64` x2, `.v64` x2, `.n64` x1), identical after normalization |
| Size | 16,777,216 bytes (128 Mbit) |
| Internal title | `I.S.S.2000` |
| Game code | `NISE` (id `IS`) |
| Region | `E` = North America (NTSC-U) |
| Revision | header byte `0x3F` = `0x01` (tool prints "1.1"; No-Intro would call it Rev 1/Rev A) |
| Entry point | `0x80000400` |
| CRC1 / CRC2 | `0x96816CCD` / `0x0272EA8C` |
| SHA-1 (z64) | `47a993fe1316dfd9e208603370d3dddae05f1d1b` |
| MD5 (z64) | `de9498be76134bd066aa714ce2c71a16` |

## Method and reproduction

```bash
for f in rom/N64xCart-Dumper/ISS2000.NISE.*; do python3 tools/rom_info.py "$f"; done
python3 tools/rom_info.py rom/N64xCart-Dumper/ISS2000.NISE.Z1.z64 --convert rom/baserom.z64
```

Dumped 2026-12-12 (file timestamps show 2008-09-05, most likely the
dumper's own clock, not the dump date).

## Dumper

[N64xCart Dumper](https://github.com/Auroxin/N64xCart-Dumper) by Auroxin: an
RP2040 USB mass-storage cartridge dumper based on the
[DreamDumper64](https://github.com/khill25/Dreamdumper) hardware (khill25)
and the [DrmDmp64_mass](https://github.com/nopjne/drmdmp64_mass) firmware
(nopjne). The cartridge appears as a USB drive exposing the ROM in five
byte orders plus a `CartInfo.txt` report.

## Dumper cart report (`CartInfo.txt`)

Firmware `MH20260620`. Hardware facts read from the cartridge itself:

| Field | Value |
|-------|-------|
| CIC | NTSC 6102 |
| Save chip | none (EEPROM, SRAM and FlashRAM all "Not present") |
| Rom size | 16 MB |
| ProductCode / RomID | `NISE` / `4953` (`IS`) |
| CartType / Region / Version | `N` / `E` / `01` |

The dumper's file-letter convention: `D` DaisyDrive64, `G` Gopher64 /
EverDrive64, `S` SummerCart64, `V` Project64 / Mupen64Plus, `Z` ares.

## Observations

- The report matches the header parsed by `rom_info.py` field for field.
- CIC 6102 (NTSC) is consistent with an NTSC-U board; a PAL board would use
  a 7101-family CIC. Hardware and ROM both point to NA.
- No save chip on the cartridge: any save data (including a career mode, if
  one existed) would have to go to the Controller Pak.
- All five output files (`D1`, `G1`, `S1`, `V1`, `Z1`) normalize to the same
  SHA-1, so the dump is consistent across the dumper's output formats.
- `ISS2000.NISE.D1.n64` is actually byte-swapped (`v64` magic), despite its
  `.n64` extension. Harmless; the tool detects order from the magic bytes.
- The Gradiente cartridge carries the North American header unchanged: no
  `B` (Brazil) region byte and no Brazil-specific game code.
- **No-Intro match (2026-12-12):** SHA-1 and MD5 match the No-Intro entry
  "International Superstar Soccer 2000 (USA) (En,Es) (Rev 1)", serial
  `NISE`, CRC32 `4C433FDD`. Checked in two independent public DAT copies
  (`mroach/rom64` `dat/roms.dat.xml`; `Abdess/retrobios`
  `games/catalogs/no-intro/nintendo-64.json`). The Brazilian cartridge is
  byte-identical to the retail NA Rev 1 ROM.

## Reference hashes (No-Intro, z64)

| Release | Serial | SHA-1 |
|---------|--------|-------|
| USA (En,Es) | `NISE` | `e7bd36c410ce881d8b8dc853cb4b7b7961bf6a62` |
| USA (En,Es) (Rev 1) — **this cartridge** | `NISE` | `47a993fe1316dfd9e208603370d3dddae05f1d1b` |
| Europe (En,De) | `NISX` | `e7078e5f1e899382b1cc145df43ee8cfaa924297` |
| Europe (Fr,It) | `NISY` | `b0505e13ba0f029ea735378c50b224fd618be302` |

Source: `mroach/rom64` `dat/roms.dat.xml` on GitHub. The same three
Rev 1 / EU hashes appear in [Mabec-games/ISS2000-RECOMP](https://github.com/Mabec-games/ISS2000-RECOMP)
`src/iss_version.cpp`.
