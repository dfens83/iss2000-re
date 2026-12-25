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
5. Prefer small, dependency-free Python 3 scripts in `tools/`. Each script
   has a docstring with usage.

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
  It runs through File Select, player creation, squad and story scenes.
  Open issues: starting the "Test Match" hangs (black screen); right-side
  tile corruption; some garbled strings.
- **2026-12-25: Test Match hang resolved** (owner test): with the mode byte
  `0x80130854` = 5 the match plays and the story reaches the career hub,
  which has a "Test mode for Developer." item (journal 2026-12-25).
  Phase 2 plan (draft): `docs/phase2-plan.md`.
- Next study (planned): compare BR vs EU ROMs, locate the career-mode code
  and port it to the BR build. Plan: `docs/study-eu-port.md`.

## Phases

| Phase | Goal |
|-------|------|
| 1 | Find the career mode (guide: `docs/phase1-guide.md`) |
| 2 | ROM hack restoring findings (patch format: BPS) |
| 3 | Native port, likely via N64Recomp |

## Repository layout

```
CLAUDE.md            this file
README.md            public overview
.claude/             Claude Code settings and slash commands
.githooks/           pre-commit guard against ROM commits
tools/               analysis scripts (Python 3, stdlib only)
tools/pj64/          Project64 scripts + offline test (README inside)
docs/                guides and technical documentation
                     (summary: docs/career-mode-findings.md)
docs/references/     manual excerpts on the career mode (third-party)
assets/              box front photo and menu screenshot (third-party)
notes/               journal, hypotheses, ROM identification (evidence)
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

1. Read `notes/journal.md` (latest entries) and `notes/hypotheses.md`.
2. Confirm with the owner what he wants to do today.
3. After any finding: update journal + hypotheses, then propose a commit.
4. Update **Current status** above when a step completes.

## Git

- Enable the guard once per clone: `git config core.hooksPath .githooks`
- Small, descriptive commits in English.
