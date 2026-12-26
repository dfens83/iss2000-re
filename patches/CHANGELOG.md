# Patch releases

Base ROM: USA Rev 1 (`NISE`, SHA-1 `47a993fe1316dfd9e208603370d3dddae05f1d1b`),
the same as the Brazilian cartridge.

- File name: `iss2000-career-v<MAJOR>.<MINOR>.<PATCH>.bps`, set by `version`
  in `iss2000-career.json`. MINOR: new content. PATCH: fixes only. 1.0.0: the
  career mode is playable to its endings with nothing broken known, apart from
  the open faults of the ROM in `docs/rom-faults.md`.
- The `.bps` and `.z64` are not in Git. The definitions here rebuild them:
  `python3 tools/build_patch.py patches/iss2000-career.json`.
- Raise the version before giving out a changed build, and add its SHA-1 here.
- Saves: start from a cold boot. Save states of another version bring back
  the old code and text.

## 0.3.2

Date: 2026-12-26. ROM SHA-1 `6cbdda01e2f32100674022e46d84a91cdc8fe8a2`.
Status: tested in game by the owner: it works (screenshot of Main Select with Career chosen).

- Main Select: "Career" is the second of the nine lines, after Pre-season Match, as in the
  European version (it was fifth in 0.3.0 and 0.3.1). The nine lines stand where that
  version has them: 5 pixels higher, on a slightly different curve.
- The green ball (palette `0x31`) is confirmed by the European version. Its caption colours
  are still created, now closer to the European ones.

## 0.3.1

Date: 2026-12-26. ROM SHA-1 `413d9cc43f9b466b33d0e911e26d8f16043a9a59`.
Status: checked offline; not tested in game.

- Main Select: D-pad left no longer opens the career; the visible item does. The bytes
  of the shortcut are those of the original game again, and nothing else changed.
  `career-shortcut.json` stays here as a separate test definition.

## 0.3.0

Date: 2026-12-26. ROM SHA-1 `551fb82be7a76d46cd3771460d926ec392a8da66`.
Status: tested in game by the owner: the item shows and works (screenshots of Main Select
and of the face screen). The eight other items were not reported on one by one.

- Main Select has a visible "Career" item, the fifth of nine lines, between Euro Cup and
  PK (`career-menu.json`, `tools/menu_career.py`). A opens the career.
- Extracted: its label, glow, motion blur and ball caption were in the ROM, off the
  screen. Inferred: the green ball colour (palette `0x31`, used by no item). Created: the
  caption colours and the places of the nine lines, 20 pixels apart instead of 20 to 21,
  from 4 pixels higher to 10 pixels lower.
- "Euro Cup" gets its own glow. The ROM gave it the one of "Career", which was off the
  screen and now would light up the wrong line.
- D-pad left still opens the career, in case the item fails. To be removed once the item
  is tested.

## 0.2.9

Date: 2026-12-26. ROM SHA-1 `fd8c035757abd33ada1e45932dd4ac1f860303e0`.
Status: tested in game by the owner ("all right"; screenshot of the country screen).

- Green panels: the thin vertical lines made by 0.2.8 should be gone. The larger
  texture step is now used in copy mode only (opaque sprites, such as the yellow
  and blue borders); every other sprite has the step of the original game.

## 0.2.8

Date: 2026-12-26. ROM SHA-1 `1c60d6a8ba02e181c018b6e1867d83a2ee8d019f`.
Status: tested in game by the owner: yellow and blue borders right, File Select
without lines. Fault made by this release: thin vertical lines in the green panels.

- Thin blue border of the message boxes: the lower corners and the right side
  should line up. The routine now corrects the texture step, not the start.
- File Select: the thin vertical lines made by 0.2.7 should be gone; the panels
  are drawn as in 0.2.6.

## 0.2.7

Date: 2026-12-26. ROM SHA-1 `70325a7e94b8f6faecb739165699a1a3565dc6f4`.
Status: tested in game by the owner: yellow border and "Career" letters right.
Faults made by this release: thin vertical lines in the File Select panels; the
step in the blue box border grew from one to two window pixels.

- Whole game, not only the career: the sprite drawing routine sends starts that
  the Project64 plugin draws in place (`tools/sprite_draw.py`). Repairs the right
  corners of the "Data Change" box, a fault of the untouched ROM with that plugin,
  and should repair the uneven right side of the yellow File Select border.
- Background letters: "Career" in italics, redrawn after the European version, in
  place of the upright capitals. Created art; positions from the ROM's layouts.
- `tools/career_layouts.py` no longer lowers the starts; the routine does it.

## 0.2.6

Date: 2026-12-26. ROM SHA-1 `a32745cd937b49ff431e6f244ce9da29946e54d5`.
Status: tested in game by the owner (File Select and picture frame).

- File Select: back to the pieces of 0.2.4 (the gaps of 0.2.5 are gone). Only the
  seam before the right side moves 8 texels, away from an empty texture column;
  this removes the vertical line, also in the Delete File bar.
- Everything else as in 0.2.5.
- Owner test: File Select whole, no line and no gaps; picture frame right. The
  right side of the yellow border is uneven (seen without the patch too).

## 0.2.5

Date: 2026-12-26. ROM SHA-1 `48deffc45c07be27169d230f6b19341ee1252bf6`.
Status: **withdrawn**. Owner test: horizontal gaps across the File Select panels,
made by this release, and the vertical line still there.

- File Select: the thin vertical line at the right of the panels and of the
  Delete File bar (pieces cut again in sizes the video plugin places right).
- Picture frame: same treatment for the ends; the 0.2.4 attempt is removed.
- Message box and every other sprite with pieces that start near texel 1024:
  they now start 1024 lower, the same place on the console.
- No new art. All layout changes come from `tools/career_layouts.py`.

## 0.2.4

Date: 2026-12-26. ROM SHA-1 `fe1c3f19e03ef8a07b48bbdd15ce484e5b2c8a41`.
Status: tested in game by the owner: File Select panels are whole. Found: a
thin vertical line in them; the picture frame did not change.

- File Select panels: the right side is no longer broken into pieces. The fault
  was in the game data with this video plugin, not made by an earlier release.
- The same fix for all 14 textures that had this fault (34 layouts).
- Green panel corners: the ROM's own texture is back; the one drawn for 0.2.0 is
  gone.
- Message box and picture frame: the ends of the bottom edge should no longer
  sit one window pixel too low.
- Old text bytes left behind by the packed scripts (never shown) set to zero.

## 0.2.3

Date: 2026-12-26. ROM SHA-1 `7962c1522a401277e74f507996f68a39fac7d0f9`.
Status: tested in game by the owner: the right arrow is right. Found: broken
right side of the File Select panels, one-pixel step in two frames.

- Right arrow of the option menus (uniform screen and four more sprites): it
  showed as a thin red sliver. The art is the ROM's own; only the start column
  in five layouts changed. Nothing else changed since 0.2.2.

## 0.2.2

Date: 2026-12-25. ROM SHA-1 `ff1fc49969ab4cb666199dc6c3ee4402ae846f8c`.
Status: tested in game by the owner: panel corners and the CAREER letters are
right. Found: a red sliver in place of the right arrow beside SHIRT.

- Two first names corrected: Miyamoto (Japan) is Shinta, not Shinzo; Busujima
  is Hikaru, not Satoru. Nothing else changed since 0.2.1.

## 0.2.1

Date: 2026-12-25. ROM SHA-1 `3d880802a088f02d8793d3dca49242a587fb894b`.
Status: checked offline; **not tested in game yet**.

- 23 English lines with a wrong meaning corrected, after the kanji were read
  again with the code order of the ROM. List: "Second reading of the kanji" in
  `notes/career-text.md`.
- Names and labels are unchanged, so the first names Satoru and Shinzo are
  still wrong (corrected in 0.2.2). Graphics and shortcut are the same as in 0.2.0.

## 0.2.0

Date: 2026-12-25. ROM SHA-1 `4c30428a0fc06286c9e8644296de1d308de4b01a`.
Status: checked offline; **not tested in game yet**.

- Speaker and team-mate names, the yearly calendar, event names and kick-off
  words are in English. 0.1.0 missed them: they are outside the scripts.
- 50 lone first syllables of stuttered lines ("W-What?") are in English.
- Names follow the spelling the ROM uses: Kitoh, Ohbayashi, Culvan. Typing
  errors in three ROM name tags corrected (Calros, Heinrih, Nisizawa).
- The dotted blocks drifting over the background are now the word CAREER.
- Right corners of the green menu panel.

Known errors (ours, found after the build; fixed in 0.2.1, the names in 0.2.2): first
names Satoru and Shinzo, "ten men", "Soccer World guide" and "Airport". See
"Correction: wrong kanji readings" in `notes/career-text.md`. A full second
reading found 23 lines with a wrong meaning; they are listed in the same file.

## 0.1.0

Date: 2026-12-25. ROM SHA-1 `b12cbba5dff100f2b98eea3d9dda271bcd36ca98`.
Status: tested in game by the owner: the new background looks right. Found:
unreadable speaker names, dotted blocks on the background, cut panel corners.

- Main Select, D-pad left: opens the career mode (`career-shortcut.json`).
  Tested in game as an earlier build.
- Career panels, months, gauges and logo drawn from the right place
  (`career-graphics.json`). Tested in game as an earlier build.
- New: right side of the career background, drawn by
  `tools/career_background.py`, in place of the dark checker pattern.
- New: 4,335 Japanese text entries in English, including the developer test
  menu (`career-text.json`, `career-text-en.json`).

## 0.0.0

Date: 2026-12-25. ROM SHA-1 `cb508032…`.
Status: tested in game by the owner. The last build before 0.1.0, numbered
afterwards to keep the history; its files were named `career` before.

- Main Select, D-pad left: opens the career mode.
- Career panels, months, gauges and logo drawn from the right place.
- Kept as files only: the graphics definition has changed since, so today's
  definitions do not rebuild it.

An earlier build, `career-shortcut` (`0d7a6335…`), has the shortcut only and
keeps its name.
