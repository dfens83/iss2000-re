# Phase 2 plan — restore the career mode as an official Main Select entry

Status: **in progress** (updated 2026-12-26; release 0.3.2, whose menu item the owner tested).
What is done is marked in "Progress on the goals" and in the milestones. Every step is marked as **known** (backed by evidence in
`notes/`), **assumption** (a reasonable guess that still needs a test) or
**to investigate** (open question).

## Goal

Ship a BPS patch for the Brazilian / NA Rev 1 ROM (SHA-1 `47a993fe…`) in
which the career mode:

1. is selected from the **Main Select** menu like any other mode, with its
   own item and label, no emulator script needed;
2. starts and plays its matches without hangs (sets the mode byte itself);
3. shows **no graphic corruption** in its menus and backgrounds;
4. shows **readable text everywhere**: the Japanese strings left in the NA
   build are translated into English;
5. leaves the eight existing modes working exactly as before.

### Progress on the goals (2026-12-26, release 0.3.2)

| Goal | State | What is left |
|------|-------|--------------|
| 1. Selected from Main Select | **reached** (0.3.0; 0.3.2 with the place and ball colour of the European menu; owner tests) | — |
| 2. Starts and plays matches | **reached for the first match** (owner test) | later matches, up to an ending |
| 3. No graphic corruption | **reached on the screens seen** (owner tests) | screens not reached yet; a screenshot of the "Data Change" box |
| 4. Readable text everywhere | **reached offline** (no Japanese left in the scripts, names and calendar); right on the screens seen | reading the rest in play; wording |
| 5. Eight modes unchanged | **not shown yet**: the old items open the same modes and scenes offline, and the owner reported no fault | playing the eight modes (section F) |

A side goal is a **completeness report**: once every screen and string is
readable, document how finished the mode was when it was hidden (what
works, what is placeholder, what is missing).

## Starting point (what is known)

| Item | Status | Evidence |
|------|--------|----------|
| Career code/text/data are in the ROM, uncompressed, loaded by working loaders | known | `notes/step3-static-chain.md` |
| Entry A `0x801BB640` boots the mode when it replaces the Main Select start `0x803C2FB0` | known | journal 2026-12-12 |
| Entry B `0x801BB728` writes `5` to the mode byte, loads 4 of the overlays, starts scene `0x801BB788` (n=5). Run from Main Select it skips player creation and ends in the "gave up" bad ending | known (owner test) | `notes/step3-static-chain.md` §2; journal 2026-12-25 (entry B) |
| With the mode byte `0x80130854` = 5 set before the Test Match, the match plays to the end and the story continues to the career hub | known (owner test) | journal 2026-12-25 |
| Career hub has a "Test mode for Developer." item (variable viewer, Japanese submenu) | known (owner test) | journal 2026-12-25 |
| Right-side tile corruption on career backgrounds | cause found and patched | journal 2026-12-25 |
| 879 scripts hold Japanese text that the NA font cannot draw | known; translated in releases 0.1.0 to 0.2.2 | `notes/career-text.md` |
| Teammates named `XXX-SMnn` are literal placeholder data | known | journal 2026-12-13 |
| Career code overlays load at RAM `0x804B2480`+, inside the Expansion Pak range (`0x80400000`+) | known | `notes/step3-static-chain.md` §1 |

## Workstreams

### A. Menu entry (Main Select)

**A0. Prerequisites** (state 2026-12-26: 1, 2 and 4 done; 3 open, and not needed for
the item)

1. **Mode ID map — done.** Read from the menu's own functions, run in a simulator:
   Pre-season 0, Option 1, PK 2, Scenario 3, Training 4, World League 6, International
   Cup 7, Euro Cup 13; `5` is used by none of them. Original task: run `docs/step3-pj64-runbook.md` §2: record the mode
   byte value and scene start for each of the eight visible modes. We must
   confirm that `5` is not already used by a visible mode, and learn how the
   menu sets the byte for the others.
2. **Main Select structure — done** (`tools/menu_items.py`, `tools/menu_career.py`).
   Original task: find, in the Main Select overlay (ROM
   `0x32F090` → RAM `0x803AC000`; start `0x803C2FB0`), the data that drives
   the menu: item count, cursor wrap limits, item → scene/mode mapping,
   item labels (text or textures?) and their screen positions.
   Method: breakpoints on reads of the cursor index while moving the
   cursor; `tools/find_xrefs.py` on the overlay range; `tools/mips_peek.py`
   on the handler.
3. **The halfword list at `0x801E5370`** (`1 2 3 4 5 6 7 8 9 10 12 -1`,
   11 missing) — assumption: it may be a mode list from which the career
   entry was removed. Test: find its readers.
4. **Entry B run test — done 2026-12-25.** `redirect(0x803C2FB0, 0x801BB728)`
   shows "Bad ending / episode 8". Entry B does not create a career: it
   reads the career state at `0x8012BEFA`, so it looks like a re-entry path
   (e.g. after a match; assumption). With an empty career (soul 0) the game
   picks ending code 3. Entry A stays the one to use for the menu item.

**A1. Minimal patch (v0.1, testable early).** Choose the smallest change
that makes the mode reachable without scripts, for example:

- a small code hook (trampoline) on the Main Select confirm handler that
  writes `5` to `0x80130854` and starts entry A when a reserved button
  combination is held; or
- ~~entry B directly~~ — ruled out by A0.4: it needs an existing career.

**Built 2026-12-25 and tested OK by the owner** (career opens, the Test
Match ends without the black screen): `patches/career-shortcut.json`
makes **D-pad left on Main Select** open the career (mode byte 5, scene
slot 8). Build it with
`python3 tools/build_patch.py patches/career-shortcut.json`; structure and
addresses in the journal (2026-12-25, Main Select).

Taken out of the release in 0.3.1, once the visible item worked.

This version is only a test vehicle: it proves the patch pipeline (E) and
gives the owner a ROM to play without the debugger.

**Found 2026-12-26:** the ROM still holds the item's own art: label, glow, motion blur and
ball caption "Career" (sprites 21, 31, 13, 50), as the fourth item, moved off the screen;
"Euro Cup" took its line (journal; `tools/menu_items.py`). A2 uses this art, so no label has
to be drawn. Left to solve: a ninth line, since Euro Cup stays.
**Built in 0.3.0** (`tools/menu_career.py`): nine lines, "Career" fifth; tested by the owner.
**0.3.2:** "Career" second, as in the European menu; tested by the owner.

**A2. Official item (v1.0). Done: 0.3.0, final place in 0.3.2.** Original task: add a ninth item, **"CAREER"**, to Main
Select: extend the item table and cursor limits, add the label (reuse the
text table or a texture, depending on A0.2), and map it to the career
entry with mode byte `5`. If a ninth item does not fit the layout,
alternatives in order of preference: a two-column/scroll tweak; a
submenu under an existing item. Replacing an existing mode is **not** an
option for the release.

**A3. Expansion Pak (to investigate).** The career overlays use the
Expansion Pak RAM range. Assumption: the mode needs the pak. If so, the
item must be hidden or greyed out without it, as the game does for other
pak-only features (if it does — to check).

### B. Graphics corruption

Symptom: blocks of wrong tiles on the right side of career backgrounds
and menus.

Candidate causes (all **assumptions**), cheapest test first:

| # | Hypothesis | Test |
|---|------------|------|
| G1 | Emulator artefact (graphics plugin or interpreter core) | Same save state in another graphics plugin, in ares (accuracy core), and on real hardware via flash cart if available |
| G2 | A setup step done by the removed menu path is skipped (texture/TMEM or tile descriptor init, background loader) | Compare the call trace of entry A vs entry B; diff the RDP display list of a background with a correct one from another mode |
| G3 | RAM overlap: a career overlay or its BSS overwrites a texture/heap buffer | Watchpoints on the corrupted texture's RAM; compare overlay ranges with the heap map |
| G4 | Hi-res / framebuffer width mismatch (right side only suggests a stride issue) | Check the VI and color image width used in career scenes vs other modes |

Status 2026-12-25: **cause found; none of G1-G4.** Art sheet `0x110` is
`0x9200` bytes shorter than its crop table expects: the right side of the
background photo is missing and 123 later crops point to the wrong place
(journal, 2026-12-25). `patches/career-graphics.json` moves the crops and
puts a dark block where the art is missing (0.0.0). **Tested by the owner
2026-12-25:** panel, month, gauges, icons and logo are clean on the hub and
story screens. The fill showed as a dark checker pattern, so release 0.1.0
loads a right side drawn by `tools/career_background.py`, guided by public
images of the PAL version (tested by the owner in 0.1.0).

Exit: the fix is a data or code patch included in the BPS, with before /
after evidence in the journal.

### C. Text: garbled glyphs and Japanese strings

**C1. Inventory (to investigate).** Build a full list of the strings the
career mode can show, with ROM offset, scene and class:

- English (OK);
- Japanese (encoded for the JP font: kana visible, kanji garbled);
- placeholder (`XXX-SMnn`, `Test TM`, `????`…);
- unknown / broken pointer.

Method: extend `tools/text_dump.py` to flag byte ranges outside the
decoded Latin table; find the font glyph table and its code ranges;
trace the dev submenu draw to see which codes it sends. The full dump
stays in `notes/dumps/` (git-ignored); only counts and short excerpts go
into `notes/`.

First count (2026-12-25, `tools/jp_text_scan.py`): about 880 of 4,799
scripts contain two-byte text; about 55% of its codes have no glyph in the
NA font (128 glyphs), so the game draws unrelated memory instead. This
list includes scripts that may never be shown.

**Kana solved 2026-12-25** without any JP dump: the codes follow the
standard kana order (`tools/text_dump.py` prints them). About 86% of the
two-byte codes are now readable; about 695 distinct kanji are not.

**C2. Decode the kanji. Done 2026-12-25** by context plus code order (the
codes are sorted by Chinese-style reading); no JP or EU dump was needed.
Method, certainty and names: `notes/career-text.md`.

**C3. Translate into English. Built 2026-12-25; seen in game by the owner on the
screens reached so far.**
4,385 script entries and 249 other texts in `patches/career-text-en.json`, applied by
`tools/career_text.py`; bodies are packed again inside their blocks, so no
free ROM space was needed. The repo holds only script numbers, offsets and our
own English text. Open: review of the wording after playing.

**C4. Placeholder data (optional).** `XXX-SMnn` names and `Test TM` are
data the developers left. Options: keep them (historical accuracy) or
generate plausible names in a separate optional patch. Default: keep. Recorded
for milestone M5 (`rom-faults.md`, R4-R6).

### D. Developer test mode

Known: a hub item "Test mode for Developer." opens a variable viewer
(~90 named variables such as `w soul`, `w tired`, event flags `w girl2`…;
face/name selector; Japanese submenu).

Plan:

0. The submenu is "career mode test": Test (A), Test (M), no test. Test (M)
   is an **event launcher** (scripts `0x107C`-`0x10A0`): each page starts one
   of two story events or goes to the next page (journal 2026-12-25).
1. Map the variable list (index → name → meaning → RAM address) and the
   controls of the viewer. Useful to test story events without playing
   months of calendar, and to measure completeness.
2. Translate its submenu (part of C). Built 2026-12-25 (release 0.1.0); not
   seen in game yet.
3. Release choice (**owner decision**): build two patch variants,
   `release` (item hidden) and `dev` (item kept). Default proposal: keep it
   only in `dev`.

### E. Patch packaging

State 2026-12-26: 1 to 3 done, except the owner's decision on giving out the BPS.
The version numbers in 4 were a plan; the rules in use are in `patches/CHANGELOG.md`.

1. `tools/build_patch.py` (stdlib only): read `rom/baserom.z64`, check its
   SHA-1, apply the edits listed in a patch definition file (address,
   new bytes, comment), **recompute the N64 header checksum** (CIC 6102),
   write `build/iss2000-career-v<version>.z64` (git-ignored) and a BPS file.
   Version rules and history: `patches/CHANGELOG.md`.
2. BPS encoder/decoder in stdlib Python (or document Flips as an external
   tool), with a round-trip test.
3. Patch definition files are original work: addresses and new bytes we
   write (hooks, our English text). They hold no copied ROM bytes.
   Assumption to confirm with the owner: distributing the BPS (in
   Releases, not in the tree) is acceptable under the repository rules.
4. Versioning: `v0.1` (A1), then one minor version per workstream, `v1.0`
   when all goals are met.

### F. Testing

Each patch version is tested on:

| Target | Why |
|--------|-----|
| Project64 3.x, Interpreter core | reference used so far |
| Project64 3.x, recompiler core | what most players use |
| ares (accuracy) | closer to hardware; also tests G1 |
| Real N64 + Expansion Pak via flash cart | final proof (only if the owner has the hardware) |

Checklist per version:

1. The eight existing modes start and play (regression).
2. Career: File Select → creation → squad → Test Match (played to the
   end) → story → hub → each hub action → next calendar step.
3. Save and reload a career on the Controller Pak.
4. No corrupted tiles on the screens listed in B; no garbled strings on
   the screens listed in C1.
5. Dev mode reachable only in the `dev` variant.

Working rule for manual tests: keep a named save state per checkpoint
(Project64 "Save State As" to a file), never overwrite the reference
states, change one thing at a time.

## Milestones

Reviewed 2026-12-26, release 0.3.2, against the owner's tests in the journal and the
changelog. **Done: M0, M1, M2 (on the screens seen). Partly: M3, M4. Open: M5.**

| # | Deliverable | Depends on | State |
|---|-------------|------------|-------|
| M0 | Mode ID map, Main Select structure, entry B result, text inventory | — | **done** |
| M1 | First BPS: career reachable without scripts, mode byte set | A0, E | **done** (0.0.0, owner test) |
| M2 | Graphics fixed | B | **done on the screens seen** (0.2.9, owner test); a fault on a screen not seen yet opens it again |
| M3 | Japanese text decoded and translated; completeness report draft | C, D1 | **partly**, see below |
| M4 | `v1.0`: official "CAREER" item, release + dev variants, full test pass | A2, A3, D3, F | **partly**, see below |
| M5 | Faults of the ROM itself, listed in [`rom-faults.md`](rom-faults.md) (R1-R8). Possible future work, after `v1.0`; each fix needs the owner's yes. M4 does not wait for it | M4, owner | **open**, list started |

What is left in M3 and M4:

- M3
  - [x] text decoded and translated (0.1.0 to 0.2.2)
  - [ ] map of the developer variables (D1)
  - [ ] completeness report
- M4
  - [x] official item on Main Select (0.3.0; European place in 0.3.2; owner tests)
  - [ ] behaviour without the Expansion Pak (A3)
  - [ ] developer item: release and dev variants (D3, owner's decision)
  - [ ] full test (F): the eight normal modes, the career up to an ending, saving and
    loading; so far one core and one video plugin

## Open decisions for the owner

1. Distribute the BPS (GitHub Releases) or keep it private.
2. Dev mode in the release build or only in the `dev` variant.
3. Keep or replace the placeholder names (kept for now; milestone M5).
4. Whether owned JP / EU dumps are available for C2.
5. Whether real hardware (N64 + Expansion Pak + flash cart) is available
   for F.
