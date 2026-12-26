# CLAUDE.md — iss2000-re

Context file for Claude Code. Read it fully at the start of every session.

## Project in one paragraph

Reverse-engineering study of *International Superstar Soccer 2000* for the
Nintendo 64 (Konami / KCEO – Major A), **Brazilian release distributed by
Gradiente**. The Brazilian manual describes a **career mode** that no player
ever found in the game. Finding out whether that mode exists in the ROM —
and how to reach it — is the first goal. Long-term goals are a ROM hack that
restores what is found and, later, a native PC port.

## Owner and communication

- Owner: Junior (Brazil). Beginner in reverse engineering, MIPS assembly and
  C. Engineer by profession: comfortable with technical reasoning, new to this
  domain. Explain *why* a step matters, briefly, before asking him to run it.
- **Talk to the owner in Brazilian Portuguese**, formal and technical, direct.
- **Everything committed to the repository is in English** (code, comments,
  docs, notes, commit messages). The repository is public.
- Ask clarifying questions before long or detailed work.

## Hard rules

1. **Never commit a ROM, a fragment of it, or any Konami asset** (code bytes,
   textures, audio, text dumps). `.gitignore` and `.githooks/pre-commit` guard
   this; do not weaken them. **Only exception** (owner decision, 2026-12-13):
   the reference images listed in `assets/physical-media/`, `assets/gameplay/`
   and `docs/references/` (box front, one menu screenshot, the two manual
   pages on the career mode), each under 1 MiB and with an attribution
   README. Do not add more third-party media (no video, GIF, full manual,
   box back) without the owner's explicit approval.
2. **Never load the ROM into context** with Read or `cat`/`xxd` of large
   ranges. Use the scripts in `tools/`, and print only small, targeted ranges
   (offsets + a few dozen bytes) when needed. Listing directories (`ls`,
   file names and sizes) is allowed everywhere, including `rom/`; small text
   reports from dump tools (e.g. `CartInfo.txt`) may be read. ROM and save
   files stay unreadable: `.claude/settings.json` denies Read on
   `*.z64 *.v64 *.n64 *.rom *.bin *.eep *.sra *.fla *.mpk`.
3. Short excerpts needed to explain a finding (an address, an instruction,
   a short string) are fine in notes. Bulk dumps go to `notes/dumps/`
   (git-ignored).
4. Every claim in `notes/` must carry evidence: ROM offset or RAM address,
   method used, and how to reproduce.
5. **Fidelity first** (owner decision, 2026-12-25): restore the career mode
   as close to the original as possible. Use what the ROM itself holds
   (spellings, art, layouts) before anything new; new art or text only where
   the ROM has nothing, in the style of the original.
6. **Always state the origin** of a text, name, image or value, in the notes
   and in the patch definitions: *extracted* (read straight from the ROM),
   *inferred* (our reading or deduction, with the reason) or *created* (made
   by this project). Never present an inference as a ROM fact.
7. Prefer small, dependency-free Python 3 scripts in `tools/`. Each script
   has a docstring with usage.
8. **Reusable scripts are saved in the repository** (owner decision, 2026-12-26). At the
   start of a session read `tools/README.md`, and use or extend what is there before
   writing a script. A script that can serve again goes to `tools/` in the same session,
   with paths relative to the repository (it must work in a fresh clone with the ROM at
   `rom/baserom.z64`), a docstring, a test with a known right and a known wrong case, and a line in
   `tools/README.md`. Temporary folders are wiped: only throw-away scripts stay there.
   The tools are **living tools**: when one shows an error or unexpected behaviour, find
   the cause and correct the tool itself in the repository, not with a script beside it.
   Then run its checks again, and those of the tools that import it, and note in the
   journal any earlier result the error may have affected.

## Known facts (with sources)

- Developer: Major A / Konami Computer Entertainment Osaka; same studio made
  ISS 64 and ISS '98, so the engine is likely shared. (MobyGames)
- Japanese version: *Jikkyou J-League 1999: Perfect Striker 2*, has the
  career mode "Success" (サクセス). (Wikipedia)
- Success mode exists in the European N64 release, not in the North American
  one. (Wikipedia)
- Public recompilation and decompilation projects exist (found 2026-12-12;
  `notes/existing-projects.md`). The 2026-11-01 search had found none.
- Known GameShark addresses exist (e.g. player stats around `0x801A840C`,
  NTSC-U), useful as RAM landmarks. (almarsguides.com)

## Technical findings to reuse

Evidence in `notes/journal.md` on the dates given.

- **All 2D sprites** pass through one routine, RAM `0x800414C0` (ROM = RAM -
  `0x7FFFF400`). The console mirrors every 512 texels (default object flags
  `0x26642`). A fault seen in several screens is fixed there first
  (`tools/sprite_draw.py`), not layout by layout. (2026-12-26)
- **Project64's Jabo plugin** (inferred): mirrors at the texture size; in copy mode
  (opaque sprites) spreads n texels over 2n+1 window pixels at 2x, corrected by the
  texture step; other modes are in place and must keep the original step. Smoothing
  mixes in the texel next to a seam. GLideN64 makes other screens worse.
  (2026-12-25/26)
- `sprite_draw.py` needs the layout starts as the ROM has them: do not lower
  starts of 512 or more in the data as well. (2026-12-26)
- **Resources**: the table has 743 entries, 5 of them empty. 691 unpack with the
  game's own routine (`0x80007DE8`), 45 are zlib after a 4-byte header (overlay
  ROM `0x3AB0E0`) and 2 are not compressed. (2026-12-26)
- **Offline checks**: `tools/mips_run.py` runs routines of the game without an emulator;
  `menu_check.py`, `menu_draw.py`, `sprite_check.py` and `resources.py` build on it.
  Reading code: `disasm.py`, `find_xrefs.py --all`. Comparing releases:
  `compare_builds.py`. (2026-12-26)
- **Career art**: sheet `0x110` lacks its last `0x9200` bytes (19 background tiles
  and the "Career" letters); what the patch shows there is created. The letter
  spacing in the layouts fits the European italic "Career", not the upright
  sign of the opening picture. (2026-12-25/26)
- **Career scripts**: reader in the block RAM `0x804B2480` (ROM = RAM - `0x7FF779D0`),
  command table `0x804F5280`; `20 hh ll vv` sets variable `hhll` (addresses at ROM
  `0x531D50`). Names: `tools/name_flags.py`. The manager, coach and trainer keep the
  label "????" because the ROM has no command for them. (2026-12-26)
- The missing background tiles and letters are not in that block either, nor
  uncompressed anywhere else in the ROM as far as tested. (2026-12-26)
- **Main Select** still holds the "Career" item: sprites 21 (label), 31 (glow), 13, 50, at
  y -88, off the screen; "Euro Cup" replaced it as fourth item. Tables and offsets:
  `tools/menu_items.py`. Nothing of the kind in "Please Select". (2026-12-26)
- **Main Select code**: cursor `0x803F6D68`; lines are made by loops `F4000008` in scripts
  (ROM `0x35A76C`, `0x35A840`, `0x35A8C0`); some tables go by line, others by scene slot
  (career = 8, mode byte 5); direction table: in use, up, down, left, right. The menus'
  script commands: table `0x801BDF40`, 256 entries; pool of 220 objects. (2026-12-26)
- **Colour by mode**: `0x803CB308`, jump table `0x803F2EB8`; the career (mode 5) is blue
  (0, 0, 144), like modes 7-11. Ball colours are another matter:
  palettes `0x30`-`0x38` are the nine lines of the European menu, in order; `0x31` (green) is
  Career's, second line. In Japan Success is the fourth of eight, ball dark blue. (2026-12-26)
- **Career blocks** (ROM -> RAM): `0x519050` -> `0x80410000`, `0x53AAB0` ->
  `0x804B2480`, `0x57E610` -> `0x804FBF00`, `0x596E80` -> `0x80514780`, `0x5F7410` ->
  `0x80574D40`; shared menus `0x2E0D90` -> `0x801B00B0`. Search all of them before
  saying that something is not in the code. (2026-12-26)
- **Crop records** are 12 bytes (width, height, type, palette, unknown, pointer);
  background tiles are 8-bit, 64 wide, palette ROM `0x54D250`; palettes of 512 bytes
  look like noise in the block `0x53AAB0`. (2026-12-25/26)
- The File Select border blinks, and "????" is the game's own name for people the
  player has not met: neither is a fault. That it stays after an introduction is a
  fault of the ROM (R1 in `docs/rom-faults.md`). (2026-12-26)

## Working hypotheses

Tracked in `notes/hypotheses.md`. Summary:

- **H1** Brazilian ROM = North American ROM; mode removed; manual translated
  from the European one.
- **H2** ROM is European-based; mode exists but is hidden.
- **H3** Residual career-mode code in the NA-based ROM, no menu entry.
- **H4** Mode gated by a region/language check.

## Current status

- Phase 1, **Step 1 done** (2026-12-12): Brazilian cartridge = NA ROM
  (`NISE`, region `E`, rev byte `0x01`, SHA-1 `47a993fe…`), byte-identical
  to No-Intro "USA (En,Es) (Rev 1)". H1 supported,
  H2/H4 weakened.
- Phase 1, **Step 2 done** (2026-12-12): English career-mode text found in
  the NA ROM (`0x00570000`–`0x005F2000`); H3 supported. Custom text table
  decoded (`tools/text_dump.py`).
- Phase 1, **Step 3 static part done** (2026-12-12): 271 KB career code
  overlay + loaders + entry `0x801BB640` (scene table `0x801E5340`, slot 8)
  found (`notes/step3-static-chain.md`). Project64 runbook: `docs/step3-pj64-runbook.md`.
- **2026-12-12: career mode boots** on the BR/NA ROM when its entry
  `0x801BB640` replaces the Main Select start `0x803C2FB0` (RAM redirect).
  Phase 1 is done. It runs through File Select, player creation, squad and story scenes.
- **2026-12-25: Test Match hang resolved** (owner test): with the mode byte
  `0x80130854` = 5 the match plays and the story reaches the career hub,
  which has a "Test mode for Developer." item (journal 2026-12-25).
  Phase 2 plan: `docs/phase2-plan.md`.
- **Phase 2 milestones** (reviewed 2026-12-26, release 0.3.2): M0 and M1 done, M2 done on
  the screens seen; M3 partly (text done; variable map and completeness report missing);
  M4 partly (menu item done; Expansion Pak check, dev variant and full test missing); M5
  (faults of the ROM) open. Lists: `docs/phase2-plan.md`.
- **2026-12-26: patch 0.2.9 built** (menu shortcut, graphics, English text, sprite
  fix for the whole game, italic letters); tested by the owner, all right.
  Versions: `patches/CHANGELOG.md`; translation:
  `notes/career-text.md`.
- **2026-12-26: patch 0.3.0 built**: visible "Career" item on Main Select (fifth of nine
  lines, art of the ROM, `tools/menu_career.py`). Tested by the owner: it works. **0.3.1** takes
  out the D-pad left shortcut; **0.3.2** makes Career the second line, as in the European
  menu (tested by the owner: it works).
- **2026-12-26: letter search done**: the sheet of the drifting "Career" letters was
  not found in the 738 resources nor in the raw ROM area. Resource `0x114` holds
  another CAREER sign (64x32, italic capitals), for a screen after a match (inferred).
- **Faults of the ROM itself** (owner decision, 2026-12-26): record each one in
  `docs/rom-faults.md` (milestone M5); do not correct it without the owner's yes.
- Next study (planned): compare BR vs EU ROMs, locate the career-mode code
  and port it to the BR build. Plan: `docs/study-eu-port.md`.

## Phases

| Phase | Goal |
|-------|------|
| 1 | Find the career mode (guide: `docs/phase1-guide.md`) — done |
| 2 | ROM hack restoring findings (patch format: BPS) — in progress |
| 3 | Native port, likely via N64Recomp |

## Repository layout

```
CLAUDE.md            this file
README.md            public overview
.claude/             Claude Code settings and slash commands
.githooks/           pre-commit guard against ROM commits
tools/               analysis scripts (Python 3, stdlib only);
                     index: tools/README.md
tools/pj64/          Project64 scripts + offline test (README inside)
docs/                guides and technical documentation
                     (summary: docs/career-mode-findings.md)
docs/sources.md      outside sources consulted, with links
docs/rom-faults.md   faults of the ROM itself, possible future fixes (M5)
docs/lessons.md      mistakes made and how to avoid them
docs/references/     manual excerpts on the career mode (third-party)
assets/              box front photo and menu screenshot (third-party)
notes/               journal, hypotheses, ROM identification (evidence)
patches/             patch definitions, English text, release history
notes/dumps/         bulk outputs, git-ignored
rom/                 owner's ROM, git-ignored (expected: rom/baserom.z64)
```

## Toolchain

- WSL2 (Ubuntu) for scripts and git.
- Windows host: Project64 3.x+ (debugger, memory search, breakpoints),
  Ghidra + JDK 21 + N64LoaderWV extension.
- Later phases: splat, m2c, asm-differ, N64Recomp.
- Full dependency list per phase: `docs/setup.md`; check with
  `python3 tools/check_env.py`. In WSL, nvm Node needs an interactive
  shell (`bash -ic`).

## Slash commands

- `/rom-check [path]`  identify and normalize the ROM, fill the ID sheet
- `/find-text [words]` keyword search in the ROM
- `/log [summary]`     add a dated journal entry
- `/hypothesis [id] [update]` update the hypotheses table

## Session checklist

1. Read `notes/journal.md` (latest entries), `notes/hypotheses.md`,
   `docs/lessons.md` and `tools/README.md` (the tools at hand).
2. Confirm with the owner what he wants to do today.
3. After any finding: update journal + hypotheses, then propose a commit. What can be
   reused goes to "Technical findings to reuse" here, mistakes to `docs/lessons.md`,
   faults of the ROM to `docs/rom-faults.md` (owner's standing wish, 2026-12-26).
4. Update **Current status** above when a step completes.

## Git

- Enable the guard once per clone: `git config core.hooksPath .githooks`
- Small, descriptive commits in English.
