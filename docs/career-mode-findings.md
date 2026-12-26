# Career mode in the Brazilian ISS 2000 — findings (2026-12-12/13)

One-page summary of Phase 1 (done). Updated 2026-12-26. Every claim links to the note that
holds its evidence and reproduction steps.

## Answer so far

The career ("Success") mode described in the Brazilian manual **is in the
cartridge**. Only its menu entry is missing. When its entry function is
called, it boots and runs through save-file selection, player creation,
squad and story scenes. With the mode byte set to 5, its first match
plays to the end and the story continues to the career hub (2026-12-25).

## How we got here

| Step | Question | Method | Result | Evidence |
|------|----------|--------|--------|----------|
| 1 | Which build is the Brazilian cartridge? | Dump with N64xCart-Dumper; `tools/rom_info.py`; No-Intro DAT match | Byte-identical to **USA (En,Es) (Rev 1)**, `NISE`, CIC 6102, no save chip | `notes/rom-identification.md` |
| 2 | Is career text in the ROM? | ASCII search negative → `tools/relative_search.py` found a custom text table → `tools/text_dump.py` | Full **English career script**, cast (Dorm Mother, Fortune Teller…), training-ability texts; story is English-only | `notes/step2-text-search.md` |
| 3a | Is career code in the ROM? | `tools/find_xrefs.py`, `tools/overlay_map.py`, `tools/mips_peek.py` | **271 KB code overlay** (ROM `0x53AAB0`–`0x57E610` → RAM `0x804B2480`), loaders, entry functions `0x801BB640` / `0x801BB728` | `notes/step3-static-chain.md` |
| 3b | Does it run? | Project64 3.0.1 + `tools/pj64/career_watch.js`: swap Main Select start `0x803C2FB0` → `0x801BB640` | **CAREER title → File Select → creation → squad → Test Match → story** | `notes/journal.md`, `docs/step3-pj64-runbook.md` |

## What runs (observed in Project64, Interpreter core)

1. Title card "CAREER — International Superstar Soccer 2000".
2. File Select: two save files, New Start / Delete File (saves go to the
   Controller Pak; the cartridge has no save chip).
3. Player creation: country (international list, **Brazil included**), face
   type, name (keyboard with accented letters), height, position, home town
   (Brazilian cities for Brazil), home uniform, club flag.
4. Squad screen, "Test Match" (own club vs "Test TM"), a story scene.
5. After the match: the career hub and dated story scenes with the panel of
   abilities, HEART and HP (seen: 1st Year, September, 1st Week).

## The menu item

Main Select still holds a "Career" label with its glow and caption, in the style of the
other items. It was the fourth item; its place was set outside the screen and "Euro Cup" was
put on its line (2026-12-26; `tools/menu_items.py`, journal). The Japanese menu has Success in
that same fourth place; the European one has Career second, with a green ball, and the patch
follows it since 0.3.2.

## Cross-check with the Brazilian manual

The manual describes Career on pages 15–16
([`docs/references/`](references/)). What it says matches what runs:

| Manual | Observed in the emulator |
|--------|--------------------------|
| "Primeiro, selecione um arquivo e escolha um país" (p. 15) | File Select, then Country select |
| Calendar, HP/heart/spirit, training, rest, talk (p. 15) | Panel with date, HP, heart and abilities seen; hub reached. Training, rest and talk not checked one by one |
| Start as a rookie, 3 years, aim for the International Cup team (p. 16) | Squad screen with the created player |
| "Play a match / View Results" (p. 16) | "Test Match" screen: Play Game / View Results |

## Open issues

| # | Issue | Lead |
|---|-------|------|
| 1 | ~~Starting the Test Match → black screen, hang~~ **Resolved 2026-12-25** | Setting the mode byte `0x80130854` to 5 before StartGame lets the match play to the end; the story continues to the career hub (journal 2026-12-25) |
| 2 | Right-side tile corruption on career backgrounds | **Cause found and patched 2026-12-25:** art sheet `0x110` is shorter than its crop table expects. Pointer fix tested OK; the missing right side is now drawn by `tools/career_background.py` (tested OK by the owner in 0.2.2) |
| 3 | Garbled glyphs in some names/messages | Cause found: 879 scripts still held Japanese text and the NA font has only 128 glyphs. Translated into English (releases 0.1.0 to 0.2.2); right on the screens the owner has seen (`notes/career-text.md`) |
| 4 | Squad teammates named `BRA-SM01`…`BRA-SM15` | **Not a load failure:** the career overlay data holds these placeholder names literally (ROM `0x573634`–`0x574494`, 23 countries × 20 entries `XXX-SMnn`, after team names `NOENTRY`, `Test TM`, `Local TM`, `Town TM`). Whether the EU build has real names there is unknown |
| 5 | Career hub item "Test mode for Developer." | Variable viewer (~90 named values, event flags and player attributes) and a story event launcher, both behind a Japanese submenu; see journal 2026-12-25 and `docs/phase2-plan.md` §D |

## NA vs EU (preliminary)

Public N64Recomp symbol files from
[Mabec-games/ISS2000-RECOMP](https://github.com/Mabec-games/ISS2000-RECOMP) list every code section and function size
of both builds. Matched by function-size fingerprints, the game lines up
section by section, except the two NA career code overlays (ROM
`0x519050` and `0x53AAB0`, loaded in the Expansion Pak range). They have
no counterpart in the same order, while three EU sections of similar
total size have no NA match. The EU career mode is likely laid out or
built differently, not a byte copy. Details: [`notes/na-vs-eu-sections.md`](../notes/na-vs-eu-sections.md).

## Hypotheses

- **H1** (NA build, mode removed): NA build confirmed; "removed" rejected.
  Only the access was removed.
- **H2** (EU-based ROM): weakened. It is the NA build.
- **H3** (leftover code without menu entry): **confirmed**.
- **H4** (region gate): weakened. No gate needed; the menu entry is simply
  absent.

Details: `notes/hypotheses.md`.

## Tools added

| Tool | Purpose |
|------|---------|
| `tools/relative_search.py` | Find text stored with an unknown character table |
| `tools/text_dump.py` | Decode the game's text table; search and dump |
| `tools/find_xrefs.py` | Find MIPS `lui`/`addiu` pairs that build a constant |
| `tools/overlay_map.py` | List every ROM→RAM DMA copy (overlay map) |
| `tools/mips_peek.py` | Disassemble small ROM windows |
| `tools/mips_run.py` | Run single routines of the game without an emulator |
| `tools/resources.py` | List or unpack the art and data resources |
| `tools/menu_check.py` | Run the functions of Main Select and check every line |
| `tools/menu_draw.py` | Sketch of Main Select from a ROM (output is git-ignored) |
| `tools/compare_syms.py` | Match two builds' code sections by function sizes (no ROM needed) |
| `tools/pj64/` | Project64 script and its offline test (see its README) |

## Next

Phase 2 plan: [`phase2-plan.md`](phase2-plan.md). Done: graphics and
text on the screens seen, BPS packaging. The Main Select item is built
(0.3.0, European place in 0.3.2; tested by the owner). Left: the completeness report, the
Expansion Pak check, the developer variant and the full test.
