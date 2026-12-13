# Step 3/4 (static part) — Career-mode code chain (2026-12-12)

ROM: `rom/baserom.z64`, USA Rev 1, SHA-1 `47a993fe…`. All work below is
static (no emulator yet) and was done without consulting external
projects. Addresses: "ROM" = file offset in the z64 image; "RAM" = KSEG0
address at run time. Boot segment mapping: RAM = ROM + `0x7FFFF400`.

Tools: `tools/find_xrefs.py` (lui/addiu constant search),
`tools/overlay_map.py` (all DMA copies), `tools/mips_peek.py` (small
disassembly windows).

## 1. The career text and code are overlays loaded by boot code

`python3 tools/find_xrefs.py rom/baserom.z64 --lo 0x540000 --hi 0x600000`
finds boot code at RAM `0x80057750`–`0x80057A40` that builds the career
ROM offsets. Each function calls the DMA helper `0x80003964`
(rom_start, ram_dest, size), then `0x8005C5A0` on a RAM range (BSS clear),
and sets a "loaded" bit in a flag word at `0x8012BF6C`.

Career-related rows from `python3 tools/overlay_map.py rom/baserom.z64`:

| ROM range | Size | RAM dest | Loader (RAM) | Content |
|-----------|------|----------|--------------|---------|
| `0x519050`–`0x536E60` | `0x1DE10` | `0x80410000` | — | career code (scene starts `0x804108E4`, `0x8041F970` run during career, journal 2026-12-12; code part `0x110F4`, 652 functions per `notes/na-vs-eu-sections.md`) |
| `0x536E60`–`0x53AAB0` | `0x03C50` | `0x8042E120` | `0x800577F8` | data |
| **`0x53AAB0`–`0x57E610`** | **`0x43B60`** | **`0x804B2480`** | `0x80057710` | **MIPS code**: 291 `jr ra`, 175 `addiu sp,sp,-n`, 1523 `jal`; text lists (cast, positions) near its end |
| `0x57E610`–`0x596E80` | `0x18870` | `0x804FBF00` | `0x80057870` | ability/skill texts (`0x57E610` = first entry) |
| `0x596E80`–`0x59E7C0` | `0x07940` | `0x80514780` | `0x80057960` | data/text |
| `0x59E7C0`–`0x5F0F40` | `0x52780` | `0x8051C0C0` | `0x800578E8` | story dialogue (Step 2) |
| `0x5F0F40`–`0x5F7410` | `0x064D0` | `0x8056E840` | `0x80057794` | data/text |

Code-density check (counts of `0x03E00008` and `0x27BDxxxx` with a
negative immediate per range) was done with a one-off Python loop over
the ranges above; only `0x53AAB0`–`0x57E610` contains code.

**Conclusion: a 271 KB code overlay for the career mode is present in the
NA ROM, with working loader functions in the boot segment.**

## 2. Who loads them: mode-entry functions in the front-end overlay

Searching the whole ROM for `jal` to the six loaders finds callers only
at ROM `0x2EC340`–`0x2EC71C`. That lies in the front-end overlay
ROM `0x2E0D90`–`0x3166C0` → RAM `0x801B00B0` (loader at boot RAM
`0x800574EC`; delta `0x7FECF320`).

`python3 tools/mips_peek.py rom/baserom.z64 2EC320 2EC3D0 7FECF320`:

- **RAM `0x801BB640`** (entry A): calls `0x8004AEEC`, clears the
  overlay-loaded flags (`sw zero, 0x8012BF6C`), calls `0x80057674`, then
  every career loader (`0x80057794`, `…77F8`, `…7870`, `…7710`,
  `…79D8`, `…78E8`), then `0x801B6714(0x801BB6AC, 8)`.
- **RAM `0x801BB728`** (entry B): same pattern, but first writes `5` to
  the byte at `0x80130854`, loads four of the overlays, then
  `0x801B6714(0x801BB788, 5)`.

## 3. Entry A is slot 8 of a scene table

The only references to `0x801BB640` / `0x801BB728` are data words at
ROM `0x316010`, `0x316040`, `0x31610C` (RAM `0x801E5330`, `0x801E5360`,
`0x801E542C`).

Code at RAM `0x801B7904` and `0x801B7A80` builds the address
`0x801E5340` and passes it to `0x8000FC50` (seen at `0x801B78F8`:
`0x8000FC50(0x803C2F84, 0x801E5340)`; `0x803C2F84` is a function in the
overlay ROM `0x32F090` → RAM `0x803AC000`). This looks like a
scene/state manager taking a starting function and a table of scenes.

Table at RAM `0x801E5340` (ROM `0x316020`):

| Index | Pointer | Index | Pointer |
|-------|---------|-------|---------|
| 0 | `0x801F65F0` | 6 | `0x803B3760` |
| 1 | `0x803AF154` | 7 | `0x803B2880` |
| 2 | `0x803AF1A0` | **8** | **`0x801BB640` (career entry A)** |
| 3 | `0x803AF1F8` | 9 | `0x801B77C0` |
| 4 | `0x803AC000` | 10 | `0x801B7AE8` |
| 5 | `0x803B3060` | 11 | `0x801B7B28` |

Right after it (RAM `0x801E5370`) is a halfword list
`1 2 3 4 5 6 7 8 9 10 12 -1`: **11 is missing**. No code reference to
it was found yet; it may or may not be a mode list.

## 4. Mode variable

The byte at RAM `0x80130854` is read in ~50 places and written by entry B
(value 5). It is very likely the current game-mode ID. Writers found:
boot `0x80007020`, front-end `0x801BB740`.

```bash
python3 tools/find_xrefs.py rom/baserom.z64 --lo 0x80130854 --hi 0x80130855
python3 tools/find_xrefs.py rom/baserom.z64 --scan-start 0x2E0D90 --scan-end 0x3166C0 --ram-base 0x801B00B0 --lo 0x80130854 --hi 0x80130855
```

## Runtime confirmation

- 2026-12-12, Project64 3.0.1: the table above read from RAM matches all
  12 entries (see journal).

## Status

- Proven statically: career code overlay present; loaders present; two
  entry functions present and referenced from data tables in the
  front-end.
- **Not yet known:** whether any menu still selects scene 8 (or entry B),
  and whether the career code runs correctly once entered.

## Next: Project64 experiments (Step 3, dynamic)

1. Boot to the main mode-select menu. Confirm that the front-end overlay
   is in RAM: the word at `0x801E5360` must read `801BB640`.
2. Watch the byte `0x80130854` while choosing each visible mode; record
   the value per mode (maps mode IDs).
3. Set an execution breakpoint at `0x801BB640` and at `0x801BB728`. Try
   every menu option; if one hits, the mode is reachable (answer A).
4. Redirect test (runbook: `docs/step3-pj64-runbook.md`): replace a reachable scene's pointer in the table at
   `0x801E5340` with `801BB640` (or put a breakpoint on `0x8000FC50` and
   change its argument), then select that mode. If the career mode
   starts, it is restorable by a small patch.
