# Lessons learned

Mistakes made in this project and the rule that prevents each one. Evidence is
in `notes/journal.md` on the date given.

## Graphics

1. **Mirrored textures (2026-12-25/26).** The console mirrors career textures
   every 512 texels; the Project64 plugin tested mirrors at the texture size.
   Sizes that are not a power of two go wrong when the start is near 1024. Fix:
   start 1024 lower (-8 instead of 1016). It is the same place on the console
   and needs no new art.
2. **Fix the class, not the case.** The panel corner, the arrow and the File
   Select panel were one fault, fixed in three releases. After finding a cause,
   list every place it can occur and fix them together.
3. **Prove that a search covered everything.** The first list of faulty textures
   stopped at sprite 914 of 1,496 and missed five. Print how many items were
   checked and compare with the total. Now: `tools/mirror_check.py`.
4. **Prefer the ROM's own art.** The first corner fix drew a new texture; the
   start-column fix made it unnecessary. Look for a fix in coordinates or
   pointers before drawing anything.
5. **A step of half a game pixel comes from enlarging the picture.** Measure
   faults in window pixels: at 2x, an odd offset cannot come from the game's
   whole-pixel positions.
6. **A newly seen fault is not always a new fault.** Compare the ROM bytes with
   the base before blaming the last change, or before clearing it.

   **Look at the art before moving or resizing a piece (2026-12-26).** 0.2.5
   assumed that a texture was plain, and cut gaps into File Select. "Other
   texels" in `tools/mirror_check.py` must be compared with the real art.
   **Check the texel next to a seam.** The plugin's smoothing mixes it in; an
   empty one shows as a line.

   **Fix a common fault in the common code (2026-12-26).** Four releases repaired
   layouts one by one; all sprites pass through one routine, and 21 words
   there cover the whole game. Look for the shared code first.
   **Two fixes for one fault can undo each other.** Starts already lowered in the
   data would be raised by that routine; the data fix had to go.

## Text

7. **Do not read kanji from context alone (2026-12-25).** Wrong readings reached
   a release. Check against the character order (`tools/kanji_order.py`) and
   outside name lists, and mark what is still inferred.
8. **Odd text may be the game's own.** "????" is entry 0 of every name table, not
   a failed translation. Look in the untouched ROM first.

## Method

9. **Say what is not known.** Separate extracted, inferred and created, and
   "checked offline" from "tested in game".
10. **State a check's result only after running it.** On 2026-12-26 a note said a
    crop record was unchanged; the check showed that its address had moved.
11. **Wrong format looks like noise.** Before rejecting a match, test pixel
    format, row length and tile layout.
12. **When room is freed or reused, say what fills it.** Removing the drawn
    texture brought old Japanese bytes back; the text check caught it.
13. **Test an explanation on more than one case (2026-12-26).** The frame fix of
    0.2.4 rested on one guess and changed nothing. Measuring the pieces that were
    right as well as the wrong ones gave the real pattern.
14. **Reproduce the fault before fixing it.** A model must give the faults seen in
    the screenshots, for the good and the bad release, before it is used to
    say that a fix works.
15. **Change only what the fault needs.** 0.2.5 rebuilt whole panels to move one
    seam; 0.2.6 moves the seam.
16. **Run all checks on every build**, also when only one part changed.

17. **"Not in the ROM" needs a search that covers it.** The claim about the career
    letters was first made from one missing sheet. Say what was searched, how many
    items, and test the search on a planted copy.
18. **Look for the best reference before drawing.** The letters followed a sign in
    the ROM although the layout spacing did not fit it; the European stills fit.

19. **Ask which picture is meant.** "The opening" was the title screen; another picture
    was compared and the first answer was wrong. Name the screen compared.

20. **A common fix needs one test case of each kind (2026-12-26).** 0.2.7 changed all
    sprites on a rule measured on plain pieces; mirrored and smoothed ones got worse.
    Before release, list the kinds (plain, mirrored, smoothed, scaled) and have a
    measurement for each, or leave that kind out.
21. **Look at the whole screenshot.** The lines in File Select were not reported; compare
    every new screenshot with the last good one.

22. **Ask how the hardware draws the sprite before correcting it (2026-12-26).** The late
    pixel belongs to copy mode; 0.2.7 and 0.2.8 applied the cure to blended sprites,
    which were right. Limit a change to the mode in which the fault was measured.

23. **Search every block of code (2026-12-26).** "The code that sets the name flag was not
    found" was true only because the script reader's block (`0x804B2480`) had been left
    out. Take the list of blocks from `notes/step3-static-chain.md` and say which were
    searched.
24. **"Normal behaviour" must explain the whole case.** "????" was first put down to people
    the player has not met; the owner then showed it after an introduction. Find what
    should end a state before calling it normal.
25. **A byte pattern is not yet a command.** Letters use the same byte values as script
    commands, and code can match by chance. Limit the search to script bodies and check
    the value, or most hits are false.
26. **Test a search on something known to be there.** The search for the background tiles
    first ran on 13 tiles that exist (score 7.0, right place); only then does 58.1 for the
    best place in the block mean "not here".

27. **Run the original first, then the patched code, and compare.** For the nine-line menu
    this showed two wrong guesses at once: a table with a leading "in use" column, and
    code that already adds 2 to reach y. Give simulated calls an instruction limit, so a
    wrong table ends in an error and not in an endless loop.
28. **Look for the finished game early.** The place and the colour of the "Career" item were
    argued from tables for several rounds; two minutes of a European video settled both.
    A gap in a numbered series (`0x31`) was the right clue: it gave the place as well.
29. **A helper used twice belongs in `tools/`.** The interpreter and the menu test lived in a
    temporary folder that was wiped more than once and had to be recovered from the session
    record. A review of all 143 helper scripts written so far showed the most used one, a
    disassembler (45 calls), had been left out as well. Rule 8 of `CLAUDE.md`.

## Checks for each release

- `python3 tools/build_patch.py patches/iss2000-career.json` (BPS round trip)
- `python3 tools/mirror_check.py build/<release>.z64 --base rom/baserom.z64`
- `python3 tools/jp_text_scan.py build/<release>.z64`
- `python3 tools/menu_check.py build/<release>.z64`
- `python3 tools/sprite_check.py rom/baserom.z64`
- `python3 tools/compare_builds.py build/<previous>.z64 build/<release>.z64 --base rom/baserom.z64 --bps build/<release>.bps`
- Open the ROM without a save state and look at the screens that changed.
