# Faults of the ROM itself — possible future fixes

Milestone **M5** of [`phase2-plan.md`](phase2-plan.md). Started 2026-12-26.

This lists what is wrong or unfinished in the **untouched** NA Rev 1 ROM (SHA-1
`47a993fe…`), as found so far. Nothing under "Open" is in the patch: the owner
decided on 2026-12-26 to record these faults, not to correct them now. Each one needs
the owner's yes before it is built.

- *Extracted*, *inferred* and *created* have the meaning given in `CLAUDE.md`, rule 6.
- "Fault" is our reading. An unfinished part may have been left so on purpose, since
  the mode was hidden. The Japanese and European games were not compared.

## Open

| ID | Fault (extracted) | Where | Possible fix | Origin of the fix | Needs first |
|----|-------------------|-------|--------------|-------------------|-------------|
| R1 | Manager, coach and trainer (17 Jinguji, 18 Kitoh, 19 Ohbayashi) say their names, but their label stays "????" | script `0x325`: no command `20 hh ll 01` for them; `tools/name_flags.py` | the game's own command, once for each, after each introduction | created (command and names are the ROM's) | test in game; the label may then show "(surname)", see R3 |
| R2 | Characters 9-16, 20, 25, 26, 29 and 30 have no such command either | same tool | as R1, only for those who say their names | created | read their scripts: whether they ever say their names was not checked |
| R3 | 29 surnames are the first name or role plus "(surname)" | tables from the pointers at ROM `0x573574`; texts `0x5718CF`-`0x573472` | real surnames, or drop the "(surname)" | external (the Japanese cast list has some, `notes/career-text.md`), the rest created | owner's choice of source; the spelling would be ours |
| R4 | For Brazil, China and Turkey, characters 1-3 are called "(Brazil)", "(China)", "(Turkey)" | ROM `0x571064`-`0x5717E8` | names for the three countries | created; no names found in the ROM | choice of names |
| R5 | Team-mates are called `XXX-SMnn`; Brazil's second list `BRA-RMnn` | ROM `0x573634`-`0x574494` (23 countries x 20); `0x575704` | names in place of the codes | created; the ROM has real lists only for Turkey, Japan and China | choice of names; 8 bytes for each |
| R6 | Opponents are called "Test TM", "Local TM", "Town TM" | ROM `0x573610`-`0x573633` | team names | created | find which matches use them |
| R7 | Club names and positions still in Japanese, in the main game | ROM `0x319EDC`-`0x31A1C0` | English text | created | find out whether the game can show them |
| R8 | "Euro Cup" on Main Select takes three motion pictures from the sheets of "Career" and Scenario, not of its own (inferred from the crop numbers; hardly visible) | tables ROM `0x3751A3`, `0x3751AB`, `0x3751B3`: 45, 39, 33 | 44, 38, 32, as for PK | extracted values, inferred use | look at the menu in motion |

Suggested order: R1 (small, uses only what the ROM has), R2, then the names (R3-R6)
together, R7 last.

## Corrected by the patch already

| Fault of the ROM | Fixed in | Record |
|------------------|----------|--------|
| No menu entry for the career; its normal entry does not set the mode byte (`0x80130854` = 5), so the first match hung | 0.0.0 (D-pad shortcut, removed in 0.3.1), 0.3.0 (menu item) | journal 2026-12-25 and 2026-12-26 |
| "Euro Cup" on Main Select has no glow when chosen: the table (ROM `0x375253`) names sprite 31, the glow of "Career", off the screen | 0.3.0 (sprite 59, which the ROM has for it and never uses); needed for the item, or the "Career" line would glow | `tools/menu_items.py` |
| Art sheet `0x110` is `0x9200` bytes short and 123 crops point to the wrong place | 0.0.0 (pointers); right side of the background 0.1.0 and letters 0.2.0, last redrawn in 0.2.7 (both created) | journal 2026-12-25 and 2026-12-26 |
| Japanese text left in 879 scripts and in names, calendar and events, with no glyphs in the NA font | 0.1.0 to 0.2.2 | `notes/career-text.md` |
| Typing errors in name tags: Calros, Heinrih, Nisizawa | 0.2.0 | `notes/career-text.md` |

## Not faults of the ROM

- Steps and lines in borders and panels, mirrored corners: from the video plugin
  (inferred); by the ROM's data the console draws them right. The patch works
  around them (`tools/sprite_draw.py`).
- "????" for people the player has not met: the game's own way.
- The thin black edge left of and above the blue background: the original has it too
  (journal 2026-12-26). The one at the right and bottom is the Project64 window.
- "Test mode for Developer.": a tool left in, not a fault (plan, section D).

## Adding an entry

Next free ID, evidence (offset and method), what the fix would be, its origin, and what
must be known first. When a fix is built, move the row to the second table with the
release number.
