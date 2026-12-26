# Investigation journal

Newest entries at the bottom. Format: see `.claude/commands/log.md`.

---

## 2026-11-01 — Setup: repository created

- Done: repository scaffold, analysis tools (`rom_info.py`,
  `find_strings.py`), Phase 1 guide, hypotheses H1–H4.
- Evidence: tools tested against synthetic ROMs in z64/v64/n64 byte orders;
  conversions byte-identical.
- Result: ready for Step 1.
- Hypotheses affected: none.
- Next step: run `/rom-check` on the owner's ROM.

## 2026-11-01 — Planning: register BR vs EU comparison and port study

- Done: published the repository on GitHub, added `CONTRIBUTING.md`, and
  registered the next study in `docs/study-eu-port.md`. The study compares
  the Brazilian ROM against the European ROM, locates the career-mode code,
  and ports it to the Brazilian build.
- Evidence: none yet (planning entry).
- Result: study planned. Its scope depends on Step 1: full port if BR is
  NA-based, gate/menu search if BR is EU-based.
- Hypotheses affected: none. The study tests H1/H3, and its scope narrows if
  H2/H4 hold.
- Next step: Step 1 (`/rom-check`). Then obtain an owned EU dump
  (`rom/eu.z64`) and write `tools/rom_diff.py`.

## 2026-12-12 — Step 1: Brazilian cartridge identified as the NA build

- Done: dumped the Gradiente cartridge with N64xCart-Dumper (5 output
  files) and ran `tools/rom_info.py` on each; normalized to
  `rom/baserom.z64`.
- Evidence: all five files normalize to SHA-1
  `47a993fe1316dfd9e208603370d3dddae05f1d1b`; header game code `NISE`,
  region byte `0x3E` = `E`, revision byte `0x3F` = `0x01`,
  CRC `0x96816CCD`/`0x0272EA8C`. Dumper cart report: CIC NTSC 6102, no
  save chip. Details in `notes/rom-identification.md`.
- Result: the Brazilian release is the North American ROM; no
  Brazil-specific build.
- Hypotheses affected: H1 supported; H2 and H4 weakened; H3 stays open and
  becomes the main line.
- Next step: match the SHA-1 against No-Intro (USA); Step 2 text search for
  career-mode strings; obtain an EU dump for `docs/study-eu-port.md`.

## 2026-12-12 — No-Intro match and existing public projects

- Done: matched the dump's SHA-1 against public No-Intro DATs; searched
  GitHub for ISS 2000 projects.
- Evidence: SHA-1 `47a993fe…` = "International Superstar Soccer 2000
  (USA) (En,Es) (Rev 1)" in `mroach/rom64` and `Abdess/retrobios` DATs.
  Four public ISS 2000 projects exist (recomps and a decomp); see
  `notes/existing-projects.md`.
- Result: Brazilian cartridge is byte-identical to the retail NA Rev 1
  ROM. The "no public decompilation" fact in `CLAUDE.md` is outdated.
- Hypotheses affected: H1 further supported (identical bytes, so any
  career-mode remains would be in every NA Rev 1 copy too).
- Next step: review the existing projects for career-mode references;
  Step 2 text search.

## 2026-12-12 — Step 2: career-mode text found in the NA ROM

- Done: plain-text search (negative: game text is not ASCII); wrote
  `tools/relative_search.py`, found the game's character table
  ('a' = `0x25`, 'A' = `0x0B`, space = `0x00`); wrote `tools/text_dump.py`
  and decoded all text (4976 runs, `notes/dumps/text.txt`).
- Evidence: English career ("Success") script at about
  `0x00590000`–`0x005F2000`, e.g. "And today is the first day of my career
  at the Top." at `0x0059EA1D`; cast list with `Dorm Mother`,
  `Fortune Teller`, `NTManager` at `0x00571A90`–`0x0057337C`; training
  ability texts at `0x0057E610`. Story is English only, while regular menus
  also exist in Spanish. Full details: `notes/step2-text-search.md`.
- Result: the career mode's text data survives in the NA (and therefore
  Brazilian) ROM. Done without consulting external projects.
- Hypotheses affected: H3 supported; H1 amended (data kept, access
  removed).
- Next step: Step 3/4 — check whether code references this text and
  whether the mode's code and menu entry remain.

## 2026-12-12 — Step 3 (static): career code overlay and entry points found

- Done: wrote `tools/find_xrefs.py`, `tools/overlay_map.py`,
  `tools/mips_peek.py`; traced code that loads the career data.
- Evidence: boot loaders at RAM `0x80057710`–`0x800579D8` DMA the career
  overlays; ROM `0x53AAB0`–`0x57E610` (271 KB) is MIPS code loaded to
  `0x804B2480`. Loaders are called from front-end overlay entry functions
  `0x801BB640` and `0x801BB728`; `0x801BB640` is slot 8 of a scene table at
  `0x801E5340`. Byte `0x80130854` is likely the game-mode ID. Full chain:
  `notes/step3-static-chain.md`.
- Result: career-mode code (not only text) is present in the NA ROM with
  intact loading path. Whether a menu still reaches it is unknown.
- Hypotheses affected: H3 strongly supported.
- Next step: Project64 experiments listed in `notes/step3-static-chain.md`
  (breakpoints on `0x801BB640`/`0x801BB728`, redirect a scene-table slot).

## 2026-12-12 — Step 3 (dynamic) §1: scene table confirmed in Project64

- Done: installed `tools/pj64/` scripts in Project64 3.0.1 and ran
  `career_watch.js`; `dumpTable()` at the "Please Select"
  (Pre-season Match / Mini League) screen.
- Evidence: RAM `0x801E5340`–`0x801E536C` reads
  `801F65F0 803AF154 803AF1A0 803AF1F8 803AC000 803B3060 803B3760 803B2880
  801BB640 801B77C0 801B7AE8 801B7B28`, identical to the static table in
  `notes/step3-static-chain.md` §3; slot 8 = career entry `0x801BB640`.
  Mode byte `0x80130854` = 0 on that screen.
- Result: static analysis matches runtime; the front-end overlay with the
  career entry is resident while menus run.
- Hypotheses affected: H3 (support confirmed at runtime).
- Next step: runbook §2 (map modes) and §3 (entry breakpoints).

## 2026-12-12 — Step 3 (dynamic) §2: Pre-season Match scene path

- Done: logged scene calls while choosing "Pre-season Match" on the
  "Please Select" screen with `career_watch.js`.
- Evidence (console): `scene manager: start=0x803BF984 table=0x801FFA40`,
  `scene set: next=0x803BF9B0 n=6`, then
  `scene manager: start=0x803C2FB0 table=0x801E5340`,
  `scene set: next=0x803C2FDC n=8`, `scene set: next=0x803C3068 n=2`.
- Result: execution hooks fire (CPU core: Interpreter; Recompiler untested). The scene manager
  receives the scene's start function directly; `0x803C2FB0` has the same
  shape as career entry `0x801BB640` (setup, then `0x801B6714(next, 8)`).
  `n` is not a table slot (8 also used by unrelated scenes). Project64
  3.0.1 write callbacks carry no value/PC; scripts adjusted (mode now read
  at scene events) and `career_redirect.js` now swaps the start function
  (one-shot) instead of a table slot.
- Hypotheses affected: none.
- Next step: runbook §4 with Pre-season Match redirected to `0x801BB640`.

## 2026-12-12 — Step 3 (dynamic) §4: first redirect attempt, path mapped

- Done: armed `career_redirect.js` (start `0x803C2FB0` -> `0x801BB640`)
  and went Please Select -> Pre-season Match -> Player vs CPU -> match
  setup screen (USA vs Canada). CPU core: Interpreter.
- Evidence (scene manager starts, in order): `0x803BF984` (Please
  Select), `0x803C0758` (Player Number), `0x802A53B4`, `0x802ABAA4`,
  `0x802B9AB4`, `0x802A6860`, `0x802B980C` (match setup). Second argument
  differs per scene (`0x801FFA40`, `0x801FFA4C`, `0x801FFA54`, ...,
  `0x803F1180`), so it is a per-scene argument, not always a table. On the
  setup screen `0x801B6714(0x8029DB18, 13)` runs every frame. Mode byte
  stayed 0 throughout.
- Result: redirect did not fire: `0x803C2FB0` with `0x801E5340` is not on
  the Pre-season Match path. In the first logged run it followed Please
  Select directly, so it is probably the "Go back" (B) transition to the
  main menu. `career_watch.js` now collapses repeated lines and labels the
  second argument `arg`.
- Hypotheses affected: none.
- Next step: repeat from Please Select pressing B (Go back).

## 2026-12-12 — Step 3 (dynamic) §4: Main Select start found; script merge

- Done: from Please Select pressed B (Go back) with redirect armed in a
  second script (`career_redirect.js`).
- Evidence: console shows `scene manager: start=0x803C2FB0
  arg=0x801E5340`, `scene set: next=0x803C2FDC n=8`,
  `scene set: next=0x803C3068 n=2`; screen shows **Main Select** with 8
  items: Pre-season Match, World League, International Cup, Euro Cup, PK,
  Scenario, Training, Option. The redirect script logged nothing.
- Result: `0x803C2FB0` = Main Select scene start. Exec events at
  `0x8000FC50` reached only `career_watch.js`; Project64 3.0.1 apparently
  delivers an exec hook to one script per address. Redirect moved into
  `career_watch.js` as `redirect(from, to)` (Eval box);
  `career_redirect.js` removed.
- Hypotheses affected: none.
- Next step: `redirect(0x803C2FB0)` then B on Please Select.

## 2026-12-12 — Step 3 (dynamic) §4: CAREER MODE BOOTS on the Brazilian ROM

- Done: Please Select save state -> `career_watch.js` -> Eval
  `redirect(0x803C2FB0)` -> pressed B (Go back). CPU core: Interpreter.
  Project64 3.0.1. ROM: USA Rev 1 = Brazilian Gradiente cartridge.
- Evidence (console, in order):
  `scene manager: start=0x803C2FB0 arg=0x801E5340`,
  `redirect: start 0x803C2FB0 -> 0x801BB640 (OK)`,
  `>>> CAREER ENTRY A (0x801BB640) EXECUTED <<<`,
  `>>> career code overlay loader (0x80057710) called <<<`,
  `scene set: next=0x801BB6AC n=8`,
  `scene manager: start=0x8057F7DC arg=0x801E5420`,
  `scene set: next=0x8057F810 n=5`, `scene set: next=0x8057F878 n=3`.
  Screen: title card **"CAREER — International Superstar Soccer 2000"**
  with a player silhouette; the right third of the screen shows
  corrupted/garbled tiles. Screenshot kept locally, not committed.
- Result: the career mode is present and starts when its entry function
  is called. `0x8057F7DC` lies in the overlay ROM `0x5F7410`-`0x604CD0`
  -> RAM `0x80574D40` (loaded by the career loaders). The partial
  graphics corruption suggests some asset/setup normally done on the
  real path is missing (to investigate).
- Hypotheses affected: H3 confirmed (code present and runnable); H1
  rejected in its "mode removed" form: only the menu access was removed.
- Next step: advance past the title card and see how far the mode runs;
  investigate the corrupted tiles.

## 2026-12-12 — Career mode: File Select screen reached

- Done: advanced from the CAREER title card.
- Evidence: `scene manager: start=0x8058324C arg=0x801E5428`,
  `scene set: next=0x80583688 n=5`. Screen "File Select": File 1 / File 2
  "No Data", "New Start" each, "Delete File", "B Return". Same partial
  tile corruption on the right side. `0x8058324C` is in the overlay ROM
  `0x604CD0`-`0x6069A0` -> RAM `0x80582760` (career loaders).
- Result: the career front-end runs and offers save files; saves must
  go to the Controller Pak (no save chip on the cartridge).
- Next step: File 1 -> New Start.

## 2026-12-12 — Career mode: New Start -> Country select

- Done: File Select -> File 1 -> New Start.
- Evidence: `scene set: next=0x805838F4 n=16`,
  `scene set: next=0x8000C720 n=5`,
  `scene manager: start=0x80574FC4 arg=0x801E5448`,
  `scene set: next=0x80574FF0 n=6`, `scene set: next=0x8057501C n=2`.
  Screen: "COUNTRY England", list England, Sweden, Norway, Portuguese,
  Spain (scrolls further), "L,Z,R" page arrows, message box
  "Country select." Same tile corruption on the right. `0x80574FC4` is
  in the overlay ROM `0x5F7410`-`0x604CD0` -> RAM `0x80574D40`.
- Result: player creation runs. The visible list is European, consistent
  with the mode being carried over from the European release.
- Next step: scroll the full list (check for Brazil), pick a country and
  continue.
- Update: the list is international, not only European: further down it
  shows South Africa, United States, Mexico, **Brazil**, Argentina.
  Brazil is selectable ("COUNTRY Brazil").

## 2026-12-12 — Career mode: Face type select

- Evidence: after choosing Brazil, `scene set: next=0x80574E3C n=2`;
  screen "FACE TYPE FACE 01", ten face portraits TYPE 01-10 (L,Z,R pages),
  message "Facetype select." Portraits render correctly; right-side tile
  corruption persists.
- Result: player creation continues normally within the same scene.

## 2026-12-12 — Career mode: full player/club creation runs

- Done: continued player creation after Face type (Brazil chosen).
- Evidence (screens, save-state slots pj4-pj10): "NAME" input with an
  on-screen keyboard including accented Latin letters; "HEIGHT 175 cm"
  ("Stature input."); "POSITION" list GK GoalKeeper, DF Sweeper /
  CentreBack / Stopper / SideBack, MF WingBack ... ("Position select.");
  club "HOME" town list Turiassu, Sao Paulo, Sao Jorge, Rio de janeiro,
  Belo Horizonte ("Rival-team data check."); HOME uniform SHIRT /
  PATTERN / COLOR ("HOME Uniform pattern and colors select."); club flag
  ("ClubFlag select."). Player 3D model renders. No new scene-manager
  events after `0x80574E3C` (all creation runs in one scene). Right-side
  tile corruption persists.
- Result: the whole creation flow works; town list is country-specific
  (Brazilian cities for Brazil).
- Next step: finish creation and reach the story / first season.

## 2026-12-13 — Career mode: squad screen, "Test Match", first story scene

- Done: finished creation and advanced into the mode (Interpreter core).
- Evidence (screens): squad formation with 11 players: `BRA-SM01` ...
  `BRA-SM15` (placeholder-style names), the created player `AAA` (#10
  FW/SK), a captain-like slot `(Brazil)`, and #2 with a **garbled name**;
  "Test Match" card `BBB` (Germany flag, Player) vs `Test TM` (France
  flag, CPU) with Play Game / View Results; match status screen
  "2nd half. 1:00", score 0-0, menu StartGame / Controller / OwnStatus /
  ClubInfo, line "BBB's" followed by **garbled glyphs**; a story scene
  with a training-ground photo and the text "Tweet! Tweet!".
  Right-side tile corruption persists on story backgrounds.
- Evidence (console): scene starts cycle
  `0x804108E4` (arg `0x801E5434`) -> `0x804B6C34` (`0x801E5450`) ->
  `0x8041F970` (`0x801E5460`), then `0x804B6C68` (`0x801E5458`).
  `0x804108E4`/`0x8041F970` are in overlay ROM `0x519050`-`0x536E60` ->
  RAM `0x80410000`; `0x804B6C34`/`0x804B6C68` are in the career code
  overlay (RAM `0x804B2480`). No crash.
- Result: the mode runs past creation into its event/match loop. Open
  issues: (1) right-side tile corruption; (2) garbled strings in some
  names/messages, possibly untranslated or missing-font text; (3) whether
  a match actually plays inside the mode. "Test Match" may be the
  story's tryout game (unverified).
- Next step: StartGame on the Test Match to check the match engine
  inside the career; then commit and investigate issues (1)-(2).
- Update: after the Test Match screen the game goes to a **black screen
  and stops responding** (owner report). Issue (4): match start hangs.
  Lead: the mode byte `0x80130854` stayed 0 throughout, while career
  entry B (`0x801BB728`) writes 5 and the front-end (`0x803C2FDC`) tests
  for 5 and 1. The real (removed) menu path probably set it. Test: set it
  to 5 before StartGame.

## 2026-12-13 — Reference media (reduced) and dumper citation

- Done: reviewed PR #1 by brunorios (box/cartridge photos, full manual PDF,
  menu screenshot, MP4 and GIF, guard and rule changes). With the owner,
  kept a reduced set: box front, Main Select screenshot, and the manual
  spreads for printed pages 14–15 and 16–17 (extracted losslessly from
  the PDF's embedded JPEGs, scan pages 9 and 10; rotation/cropping
  pending). No guard change needed (all files < 1 MiB). Cited the dumper.
- Evidence: manual p. 15 "Career (Carreira)" and p. 16 "Modo Carreira",
  "Partidas de Carreira" ("Play a match", "View Results"), matching the
  observed Test Match screen. Main Select screenshot shows 8 items, no
  Career.
- Result: the Brazilian manual's career description matches the hidden
  mode found in the ROM.
- Hypotheses affected: none (H3 already confirmed).
- Next step: rotate/crop the manual excerpts; mode-byte test.

## 2026-12-13 — Manual excerpts rotated and cropped

- Done: replaced the two scanned spreads (pp. 14–15, 16–17) in
  `docs/references/` with upright single pages 15 and 16, using
  `jpegtran` (libjpeg-turbo 2.1.2), which rotates and crops without
  recompressing. Commands are in `docs/references/README.md`.
- Result: `iss2000-brazilian-manual-p15.jpg` (1312x2080, 274 KB) and
  `…-p16.jpg` (1344x2080, 259 KB); third-party content reduced to the
  pages that describe the career mode.
- Hypotheses affected: none.
- Next step: mode-byte test at the Test Match screen.

## 2026-12-13 — NA vs EU code sections (metadata only)

- Done: compared the public N64Recomp symbol files of
  `Mabec-games/ISS2000-RECOMP` (US Rev 1 vs EU En/De) with the new
  `tools/compare_syms.py`, matching sections by function-size
  fingerprints. No EU ROM used.
- Evidence: 58 of 66 US sections match at ≥ 85%. The only sections with
  order < 75% are the NA career overlays ROM `0x519050` (8%) and
  `0x53AAB0` (11%). EU sections `0x516CE0`, `0x523120`, `0x564670` have
  no NA match. Details and reproduction in `notes/na-vs-eu-sections.md`.
- Result: EU career code likely exists in those three sections but is
  laid out differently from NA's; `0x519050` classified as career code.
- Hypotheses affected: none directly (H3 stays confirmed).
- Next step: instruction-level comparison needs an owned EU dump.

## 2026-12-13 — Placeholder teammate names in the career squad

- Observed (owner, savestate `pj10`, squad screen before the Test
  Match): teammates named `BRA-SM01`, `BRA-SM03`…`BRA-SM15`; slot 7 shows
  `(Brazil)`, slot 2 garbled glyphs; the created player `AAA` (#10 FW/SK)
  is the only real name.
- Method: encoded `SM01` and `BRA` with the game's text table
  (`0x1D 0x17 0x01 0x02`, `0x0C 0x1C 0x0B`) and searched the ROM; then
  decoded the hits with `tools/text_dump.py`.
- Evidence:
  - `python3 tools/text_dump.py rom/baserom.z64 --at 0x573600 --len 80`
    gives `NOENTRY`, `Test TM`, `Local TM`, `Town TM`, then
    `ENG-SM01ENG-SM02…`.
  - The table spans ROM `0x573634`–`0x574494`: 460 entries of 8 bytes
    (`XXX-SMnn`, `0x45` = `-`), i.e. 23 countries × 20 players.
  - Countries: ENG SWE NOR POR SPA FRA HOL BER DEM GER ITA CZE GRE TUR NIG
    CAM SAF USA MEX BRA ARG JPN KOR.
  - `BRA-SM01` is at `0x574214`. The table lies inside the career code
    overlay (ROM `0x53AAB0`–`0x57E610`).
  - It is followed by a list of personal names (`Ye`, `Sun.Xi`, `Ling.W`…).
  - No ASCII `-SM` exists in the ROM.
- Result: the names are **literal placeholder data shipped in the NA
  career overlay**, not a name table that failed to load. The team name
  `Test TM` seen on the Test Match card comes from the same list. This
  is consistent with an unfinished mode left hidden in NA.
- Open: the source of the slot 7 `(Brazil)` and slot 2 glyphs; whether
  the EU build has real names in this table (needs an owned EU dump).
- Hypotheses affected: none (H3 stays confirmed).
- Next step: mode-byte test at the Test Match.


## 2026-12-25 — Career mode: mode-byte test passes; developer test mode found

Source: manual test by the owner in Project64 3.0.1 (core not recorded),
reported in conversation. No screenshots are committed.

- Done: mode-byte test from the 2026-12-13 entry.
- Method: loaded save state `pj10` (squad screen before the Test Match);
  in the Scripts **Eval** box ran `mem.u8[0x80130854] = 5` (an assignment
  prints nothing; read back with `console.log(mem.u8[0x80130854])`);
  then Test Match → Play Game → StartGame.
- Result (issue 1 resolved): the match starts without the black screen,
  responds to input and plays to the end. Story scenes follow (player's
  room, talk with the coach) and the game returns to the **career hub**
  (training-ground photo, panel of eight action icons). Placeholder squad
  names `BRA-SMnn` appear as expected. Right-side tile corruption persists.
- Observed: the last hub icon is described as **"Test mode for
  Developer."**. It opens a numbered list of named values:
  - 12–14 `w girl2`, `w girl3`, `w girl4`, all `fg:0` (event-flag-like);
  - 24 `w soul` 122, 25 `w tired` 130, 26 `w tired d` 14
    (player-attribute-like; the manual p. 15 lists HP, heart and spirit);
  - entries from about 90 on are empty (91–93 shown blank);
  - a portrait/name selector is independent of the list (shows the
    created player `AAA`, or another face with name `????`);
  - after leaving and reopening, the list resumes at the last position;
    the owner did not find how to return to entries 0–11;
  - a submenu shows three lines of **Japanese text**: kana such as す,
    い, た render, kanji are garbled. Reading "話す (A) / (M)" (talk) is
    an assumption.
- Interpretation (assumptions): the list is a developer viewer of the
  career variables; the garbled glyphs in this submenu are untranslated
  Japanese strings, not a corrupted font (refines issue 3).
- Note: save state slot `pj10` was overwritten during this session and no
  longer holds the squad screen.
- Hypotheses affected: none (H3 stays confirmed). The removed menu path
  most likely set the mode byte to 5 (consistent with entry B).
- Next step: Phase 2 plan, `docs/phase2-plan.md` (mode ID map, Main
  Select structure, entry B run test, text inventory).

## 2026-12-25 — Entry B reaches the "gave up" bad ending (empty career)

Source: owner test in Project64 3.0.1 plus static analysis of the career
overlay ROM `0x519050` -> RAM `0x80410000` (`tools/mips_peek.py`, delta
`7FEF6FB0`). The screenshot is not committed.

- Method: `redirect(0x803C2FB0, 0x801BB728)`, then with the "Bad ending /
  episode 8" screen reached, in Eval:
  `console.log(mem.u16[0x8012BB92], mem.u16[0x8012B8E6], mem.u16[0x8012BB3A], mem.u16[0x8012BEFA])`
- Result: `3 0 0 1` = ending code 3, soul 0, date 0, career state 1. The
  script also logged `scene set: next=0x80410A00 n=6 mode=5`.
- Ending selector: `0x804147B8` (ROM `0x51D808`); its result is stored at
  `0x8012BB92` by `0x804132B8` (ROM `0x51C308`):

  | Code | Condition | Script (index in table `0x804219E0`) |
  |------|-----------|--------|
  | 0 | none of the others | career continues |
  | 1 | date 3124, squad check `0x80414850` = 0, halfword `0x8012BA5E` >= 200, `0x8012BA98` > 0 | `0x17`, makes the National Team |
  | 2 | date 3124, any of those fails | `0x18`, not selected |
  | 3 | other dates, soul (`0x8012B8E6`) = 0 | `0x19`, "I'm going to give it up" |
  | 5 | other dates, soul not 0, bit `0x10` of `0x8012BAD4` set | `0x1A`, resignation |

  Date 3124 reads as year 3, month 12, week 4 (assumption). An injury
  ending uses a separate path (`0x80413B94`).
- Path with an empty career: state 1 -> `0x80411DFC` -> `0x80412850` ->
  `0x804132B8` (static reading; the state value 1 was observed).
- Reproduce: `python3 tools/mips_peek.py rom/baserom.z64 51D808 51D8A0 7FEF6FB0`
- Conclusion: the screen is a genuine career ending, reached early because
  entry B starts without a created career. Entry B is not a menu entry.
- Open: the title "Bad ending / episode 8" was not found as text in the
  encodings tried; it may be an image (assumption). The kanji under it look
  like 怠惰 ("laziness"), partly cut off.
- Hypotheses affected: none (H3 stays confirmed).
- Next step: mode ID map and Main Select structure (plan A0.1, A0.2).

## 2026-12-25 — Main Select structure; career shortcut patch built

Static analysis of overlay ROM `0x32F090` -> RAM `0x803AC000`
(`tools/mips_peek.py`, delta `8007CF70`). Answers plan A0.2 except labels
and icon positions; gives most of A0.1.

- Buttons: `0x803C320C` calls a handler from the table at `0x803F2288`
  (ROM `0x375318`): A `0x803C3274`, B `0x803C32B0`, up `0x803C32D8`,
  down `0x803C3300`; left, right and "other" point to three empty stubs
  (`0x803C3328`, `0x803C3330`, `0x803C3338`: `jr ra` / `nop`). No other
  pointer or jump to these stubs was found in the ROM.
- Cursor: byte `0x803F6D68`, 0-7. Navigation table `0x803D7144`, five
  bytes per item (enabled, up, down, left, right), eight items, followed
  directly by other data, so a ninth item needs the table moved.
- A button: `0x803C34B8` writes the mode byte, then `0x803C364C` turns the
  item into a scene slot and `0x8000C308(slot)` leaves the menu. The slot
  indexes the scene table (`0x801E5340`), where **slot 8 is career entry A**.
- Mode byte per cursor position (static; names follow the on-screen order,
  not checked in game):

  | Cursor | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
  |--------|---|---|---|---|---|---|---|---|
  | Mode   | 0 | 6 | 7 | 13 | 2 | 3 | 4 | 1 |

  No visible item writes 5. When Main Select starts it treats modes 5 and 1
  as a special case (`0x803C2FDC`).
- Patch `patches/career-shortcut.json`: the stubs become a handler that
  writes 5 to `0x80130854` and calls `0x8000C308(8)`; right and "other" are
  redirected to another empty stub (`0x803C3D3C`).
- Tool `tools/build_patch.py`: checks the base SHA-1, applies the edits,
  recomputes the header checksum (it reproduces the original one first) and
  writes a ROM and a BPS to `build/` (git-ignored). The BPS round trip
  passes. The header checksum does not change: both edits are outside the
  range it covers.
- Patched ROM SHA-1: `0d7a63357abf03724d2dd402ca76cb842a5d58ee`.
- **Tested by the owner (2026-12-25):** D-pad left opens the career and the
  Test Match ends without the black screen. Setting mode byte 5 before File
  Select and player creation caused no reported problem.
- Hypotheses affected: none.
- Next step: graphics corruption (plan B), then a visible ninth item (A2).
  Old save states restore the unpatched menu code; test from a cold boot.

## 2026-12-25 — Garbled text explained

Two separate problems were mixed under "corruption".

**1. Garbled characters: missing font (static finding).**

- Routine `0x80048A64` (ROM `0x49664`) turns a two-byte code into a glyph
  index: `(lead - 0xF6) * 256 + second`. Glyphs are 16x12 at 4 bits, 96
  bytes each; `0x8004A138` reads them from `0x803A9000`, `0x80281D40` or
  `0x8023DC00`, chosen by the byte `0x800C12B0`.
- The font is resource `0x0C` (ROM `0xC5E980`, unpacked size `0x3000`), so
  it has **128 glyphs**: punctuation, digits, Latin letters and the first
  part of the hiragana. Indices from 128 up read whatever follows the font;
  after `0x803A9000` that is `0x803AC000`, the menu overlay.
- `tools/jp_text_scan.py`: about 880 of 4,799 career scripts hold two-byte
  text; 21,287 codes have a glyph and 25,877 do not. Heuristic (runs of
  three or more codes), and some of these scripts may never be shown.
- No kanji font was seen among the resources rendered so far; the search
  was not exhaustive.
- Conclusion: for these strings the cause is the unfinished NA localisation,
  not the emulator. Which font base each career screen uses was not
  confirmed in game.

**2. Wrong tiles on the right side: cause found, see the next entry.**

## 2026-12-25 — Wrong tiles: crop table and sheet do not match

- Owner test: with GLideN64, early screens that Jabo drew correctly are
  corrupted too, so that plugin is not a fix. Later evidence below does not
  depend on any emulator.
- Career art is in resources `0x110`-`0x113` (list `0x80421390`). The crop
  table at `0x804C77A0` (ROM `0x54FDD0`) has 12-byte records: width,
  height (16 bit), type (`& 0x18`: 0 = 4-bit, 8 = 8-bit), palette, 16 bits
  unknown, pointer. `0x80041E7C` reads them; it is the same drawing code
  the other modes use.
- Resource `0x110` unpacks to `0x17C80` bytes, but its RAM slot
  (`0x80431D80`-`0x80452C00`) and its crops both end at `0x20E80`. The other
  three sheets match their slots and tables exactly.
- The sheet lacks `0x9200` bytes from offset `0xC6C0`: 19 of the 40 blocks
  of the 320x240 background photo (`0x8C00` bytes, the right side) and one
  96x32 panel (`0x600`). The 123 crops after them still use the old offsets.
- Check: moving those crops back by `0x9200` gives clean month names, HEART,
  Week, Year, gauges, digits and the Major A logo; among shifts tried in
  steps of `0x40`, `0x9200` scores best. Drawing the photo with the original
  table reproduces the broken right side offline.
- Conclusion: the main cause is **data in the ROM** (art shortened, table
  not updated), not rendering. Whether it explains every glitch seen in the
  game is not confirmed yet.
- Patch `patches/career-graphics.json`: 123 pointers moved by `-0x9200`; 24
  records with no art (4 of them empty) point to the dark block at `0xBEC0`.
  `tools/build_patch.py` gained a "rebase" edit for this. In the patched ROM
  no crop runs past the sheet.
- Method: the game's own unpacker (`0x80007DE8`) was run offline in a small
  MIPS interpreter that is not in the repository, so the unpacking step is
  not reproducible from `tools/` yet. The size mismatch is: unpacked sizes
  are in the table at `0x800979C8`.
- Build: `python3 tools/build_patch.py patches/career-shortcut.json
  patches/career-graphics.json --name career`; ROM SHA-1
  `cb508032ea0356a661c22882f1ec98dc42b0dcf9`.
- **Tested by the owner (Project64 3.0.1):** on the hub and story screens the
  attribute panel, month, gauges, icons and logo are clean. What is left: the
  dark fill shows as a checker pattern on the right side.
- The original right side of the photo was not found; the search covered
  this sheet only. The EU or JP release may have it (needs an owned dump).
- Hypotheses affected: none (H1-H4). Plan B: G1-G4 replaced by this cause.
- Next step: better fill for the right side of the photo.

## 2026-12-25 — Kana decoded; the developer menu is an event launcher

- Kana codes follow the standard order without the small wa, wi and we:
  hiragana `0x5E`-`0xAD`, katakana `0xAE`-`0xFD` (index as in the font
  entry above). Check: they spell real words, e.g. イベント (event),
  ランダム (random), コマンドイベントテスト (command event test).
  `tools/text_dump.py` now prints kana; kanji are shown as `<index>`.
- Coverage: 40,668 of 47,164 two-byte codes (86%) are readable, including
  digits and spaces; 695 distinct kanji codes are not.
- "Test mode for Developer." submenu, ROM `0x5F0F40`: a 0-9 ruler (line
  width test), then キャリアモードテスト (career mode test) with three
  choices: test (A), test (M) and "don't want to test". These are the
  number sequence and the garbled line seen by the owner.
  - (A) opens script `0x104E`, a numbered list that includes an item test,
    an event test and a parameter test. The variable viewer is probably the
    last one (assumption).
  - (M) opens script `0x104F`, which leads to the launcher.
- Launcher: pages `0x107C`-`0x10A0`, each with up to two events and "to the
  next table". Bytes: `0C n` = n choices, `0D k <u16>` = script for choice k,
  `0A <u16>` = script for the last line. Examples (script started):

  | Page | Label (English) | Script |
  |------|-----------------|--------|
  | `0x1081` | (kanji) appeal minigame | `0x0006` |
  | `0x1092` | Can you become captain? | `0x0350` |
  | `0x1092` | Birthday | `0x032F` |
  | `0x1093` | Valentine's Day | `0x0506` |
  | `0x1097` | Christmas | `0x04DB` |
  | `0x108C` | To the championship | `0x032E` |

- Reproduce: `python3 tools/text_dump.py rom/baserom.z64 --at 0x5F0F40
  --len 260`; page pointers are in the script table at ROM `0x52AA30`.
- Hypotheses affected: none. The launcher was read statically; no event was
  started from it in game yet.
- Next step: translate this submenu and the launcher labels into English.

## 2026-12-25 — Text in English, background completed, release 0.1.0

- **Text.** 4,335 entries translated; findings and limits in
  `notes/career-text.md`. In the built ROM no two-byte code lacks a glyph
  (`python3 tools/jp_text_scan.py build/iss2000-career-v0.1.0.z64`).
- **European version, public videos.** Thumbnails of a German PAL career
  playthrough (`youtube.com/watch?v=DLPV7Qxiqu4`) and of `v=EMgPjUfNsUI`
  show the finished screen: the same blue background with a player's
  silhouette on the left, plain blue on the right, the attribute panel, a
  small photo window and the dialogue box. They also show a "Career" line in
  the PAL Main Select menu. So the career art of the NA ROM is the European
  one with parts removed (observation from images; no EU dump compared).
- **Background.** The palette is at ROM `0x54D250` (best match among all
  256-colour runs tried; it gives the blue of the PAL screen). It is a single
  black-blue-cyan ramp, so `tools/career_background.py` can draw the 19
  missing tiles from typed brightness values. No image was copied.
- **Loading it.** Career start (`0x80410000`) queues the resource list
  `0x80421390`; `0x80009FB0` loads each (id, address) pair up to the flag
  `0x40000000`, and `0x80053150` reads a resource without unpacking when
  bit 31 of its ROM start is clear. The patch uses the empty resource slot
  `0x4C` for the tiles (ROM `0xFE0000`, to `0x80449A00`) and the empty
  slots `0x3F`/`0x40` to hold the new two-entry list.
- **Builder.** `tools/build_patch.py` takes a release file with a version;
  rules and history in `patches/CHANGELOG.md`. The BPS now refers to moved
  game data by its place in the base ROM instead of storing it.
- Offline checks: BPS round trip; every script walked byte by byte against
  the original; script order kept; the game's loader, run in the interpreter,
  puts the sheet and the tiles at the right addresses; all crops inside the
  loaded art.
- Build: `python3 tools/build_patch.py patches/iss2000-career.json`; ROM
  SHA-1 `b12cbba5dff100f2b98eea3d9dda271bcd36ca98`.
- **Not tested in game yet.** To check: background, dialogue wrapping, choice
  menus, the developer menu, and that a match still starts and returns.
- Hypotheses affected: none (H1-H4).
- Next step: owner test of 0.1.0.

## 2026-12-25 — Owner test of 0.1.0; panel corners, CAREER letters, names (0.2.0)

- **Owner test of 0.1.0** (Project64 3.0.1): the background is right. Reported:
  notches in the green uniform panel, dotted blocks over the background,
  unreadable speaker names.
- **Dotted blocks (extracted).** Crop 539 (96x32, 4-bit intensity), whose art
  is missing, is used by layouts `0x804D892C` and `0x804D89BC`. Both draw its
  cells in the order 1-2-3-4-4-3, twice, in two sizes: C-A-R-E-E-R. 0.1.0
  pointed it at a dark tile, which shows as dots.
  - Created: the letters (`tools/career_shapes.py`), in the square style of
    the CAREER sign in the ROM title picture, drawn from strokes. That sign is
    inside a compressed photo, 10 pixels high, so the crop cannot point to it.
  - Public PAL images show an italic "Career" there; the original NA art is
    unknown. The missing 0x9200 bytes are now fully explained: 19 tiles
    (0x8C00) and this crop (0x600).
- **Panel corners.** Extracted: layout `0x804DE02C` (sprite `0x70`/`0x11`)
  mirrors a 48x16 texture for the right side (S = `0x7C00`, 992). Sprites start
  with flags `0x26642` (ROM code `0x80008594`): mirror every 512 texels, so
  the console reads columns 31-0. Inferred: the video plugin (Jabo) mirrors at the texture
  width, 992 mod 96 = 32, and reads the empty columns 32-47; this matches the
  owner's screenshot (4 filled rows, 12 empty). Not checked on a console.
  - Fix (created): the same shape as a 64x16 texture, right in both cases.
  - Eight more career textures are mirrored with a size that is not a power
    of two and may show the same fault: crops 13 (bank `0x57`), 61 and 62 (`0x5A`),
    18 and 42 (`0x69`), 51 and 55 (`0x6A`), 1 (`0x6B`). Not changed.
  - Open: on the uniform screen only a thin piece of the right arrow shows.
    This cause does not explain it.
- **Names and calendar:** see `notes/career-text.md`.
- Offline checks: BPS round trip; scripts walked against the original; name
  pointers followed (no Japanese left); loader run in the interpreter.
- Build: `python3 tools/build_patch.py patches/iss2000-career.json`, ROM SHA-1
  `4c30428a0fc06286c9e8644296de1d308de4b01a`. **Not tested in game yet.**
- Hypotheses affected: none (H1-H4).
- Next step: owner test of 0.2.0.

## 2026-12-25 — Checking our readings against the ROM; what can be corrected

- **Owner decision:** no label is changed for now. The aim is to find, with
  data from the ROM itself, what can be corrected. The patch stays at 0.2.0.
- **Kanji codes follow JIS X 0208 level 1.** 345 of our first 348 readings
  fitted that order. The ROM also still has the Japanese name-entry keyboard
  (kanji rows ROM `0x318E30`, syllable of each row `0x319BF0`), which gives the
  first syllable of each code. Reproduce: `python3 tools/kanji_order.py`.
- The three that did not fit were our errors: `0x154` and `0x239` (meaning of
  the English lines not affected) and `0x484`, which is "hundred", not "ten".
- Cause: readings were taken from context without testing them against the code
  order. Full account of the error and the correction: `notes/career-text.md`,
  "Correction: wrong kanji readings".
- Wrong or doubtful in 0.2.0, **not changed yet**:

  | Where | 0.2.0 | ROM evidence |
  |-------|-------|--------------|
  | First name of Busujima (`0x236`) | Satoru | row "ko", between two known codes: only two characters fit, read Hikaru (or Hikari) |
  | First name of Miyamoto, Japan (`0x3A5`) | Shinzo | row "ta", so not "zo"; likely Shinta |
  | Script `0x820`, two lines | Beating ten men | hundred men |
  | Script `0x122E`, two lines | Soccer World guide | Soccer World encyclopedia |
  | Script `0x1054`, place 5-N (`0x1D4`) | Airport | does not fit; likely Bridge |

- **Country order** of the name tables is that of the squad tables (ENG, SWE,
  NOR, POR, ...), so each foreign name now has a known country. Spellings to
  review with it: Auguste is the Danish one (August Laudrup).
- **"(surname)" labels:** 36 characters have a first-name table (pointers ROM
  `0x5734E4`) and a surname table (`0x573574`); 29 surnames are the first name
  or role plus "(surname)". No other list in the ROM searched so far fills them.
- **Brazil:** both career squads (`BRA-SMnn` ROM `0x574214`, `BRA-RMnn`
  `0x575704`) are placeholders, as is "(Brazil)" in the name tables. Real names
  exist only for Turkey (`0x575164`), Japan (`0x5758E4`) and China (`0x574494`,
  `0x575AC4`). "Sawada" is spelled so in the Japan list. No Brazilian names
  were found; team data that is compressed was not searched.
- 348 of the 696 kanji used have no confirmed reading (918 uses); the two
  sources above narrow them to a median of 16 characters each.
- Hypotheses affected: none (H1-H4).
- Next step: read the other 348 codes with the two sources and list the
  English lines they change.

## 2026-12-25 — Second reading of the kanji finished

- 331 more kanji read with the JIS order and context; 695 of the 696 used now
  have an *inferred* reading (`notes/kanji-readings.txt`). Only `0x561` is open.
  Check: `python3 tools/kanji_order.py` (695 of 695 in order; this is
  consistency, not proof).
- Read again against the English: 23 lines have a wrong meaning in 0.2.0 (five
  were known), 5 are weaker cases. Table with offsets and proposals:
  `notes/career-text.md`, "Second reading of the kanji".
- Nothing changed in the patch or the labels (owner decision).
- Hypotheses affected: none (H1-H4).
- Next step: the owner decides which lines to correct in a next version.

## 2026-12-25 — Patch 0.2.1: 23 lines corrected

- On the owner's word the 23 lines with a wrong meaning were corrected in
  `patches/career-text-en.json`. The five weaker cases, the names and the
  labels were not changed.
- Offline checks: BPS round trip; 4,385 of 4,385 entries found through the
  script pointers, order of the scripts kept, no Japanese left in the scripts,
  loader run in the interpreter.
- Build: `python3 tools/build_patch.py patches/iss2000-career.json`, ROM SHA-1
  `3d880802a088f02d8793d3dca49242a587fb894b`. **Not tested in game yet.**
- Hypotheses affected: none (H1-H4).
- Next step: owner test of 0.2.1.

## 2026-12-25 — Patch 0.2.2: two first names corrected

- The owner allowed the change if the readings are right. Evidence: code
  `0x236` (Busujima) is also in the word for sightseeing at ROM `0x5CDD6D`,
  which confirms the character; for `0x3A5` (Miyamoto, Japan) seven characters
  fit and only one is usual in names. Neither fits Satoru or Shinzo.
- Now Hikaru and Shinta. The pronunciation stays *inferred*: the ROM has no
  kana spelling of either name.
- Compared with 0.2.1 only six bytes differ, in those two names (ROM
  `0x571384`, `0x596C88`). "(surname)" labels are unchanged.
- Build ROM SHA-1 `ff1fc49969ab4cb666199dc6c3ee4402ae846f8c`. **Not tested in
  game yet.**
- Hypotheses affected: none (H1-H4).
- Next step: owner test of 0.2.2.

## 2026-12-26 — Web check of the kanji readings

- The published cast list of the Japanese version (Japanese Wikipedia) agrees
  with our readings: 49 kanji confirmed through names, among them the two first
  names corrected in 0.2.2. Pronunciation is not given there.
- An official guide to the career mode exists (ISBN 9784575161861). No ready
  character table was found. Details, leads for the "(surname)" labels and the
  recommended method: `notes/career-text.md`, "Outside check of the kanji".
- All outside sources are now cited in `docs/sources.md`.
- Patch and labels unchanged. Hypotheses affected: none (H1-H4).
- Next step: owner test of 0.2.2; for full certainty, the font of an owned
  Japanese cartridge.

## 2026-12-26 — Owner test of 0.2.2; the right arrow beside SHIRT (0.2.3)

- **Owner test of 0.2.2** (Project64 3.0.1, screenshots): the green panel
  corners are right; the word CAREER drifts over the background, whole and in
  the style of the sign in the title picture. Left over: a thin red sliver
  beside SHIRT on the uniform screen.
- **Cause.** Extracted: the arrows are crop 44 of bank `0x5D` (48x16, sheet
  `0x113` offset `0xA400`), whose first 8 columns hold the left arrow. The
  right one is drawn from column 1016, mirrored (sprite `0x78`/`0x74`, layout
  `0x804D8D94`, x 48 and 152, y 80). The console mirrors every 512 columns and
  gets 7-0. Inferred: the video plugin mirrors every 48 and gets 39-32, the
  edge of the word next to it: 3 filled columns by 10 rows, which is the sliver
  in the screenshot. Same cause as the panel corners.
- **Fix, no new art.** The start column is now -8. It equals 1016 on the
  console (coordinates repeat every 1024) and gives 7-0 with the plugin as
  well. The drawing code (`0x80041BD0`-`0x80041CAC`) passes all 16 bits on.
  Changed: the second element of sprites `0x78`/`0x63`, `0x74`, `0x75`,
  `0x76` and `0x98`.
- **Correction:** the earlier list of nine textures with this fault stopped at
  sprite 914. Over all 1,496 sprites there are 14: also `0x5D`/25, `0x5D`/44
  (fixed here), `0x5E`/3, `0x5F`/6 and `0x5F`/24. Twelve are not changed; the
  same edit should fit them.
- Offline checks as before; compared with 0.2.2 only five bytes differ. Build
  ROM SHA-1 `7962c1522a401277e74f507996f68a39fac7d0f9`. **Not tested in game
  yet**; that the plugin reads -8 as a negative number is an assumption.
- Hypotheses affected: none (H1-H4).
- Next step: owner test of 0.2.3; if the arrow is right, use the same edit for
  the other twelve.

## 2026-12-26 — Picture frame and the name "????" (owner screenshots)

- **Name "????" (extracted): it is the game's own.** The text is at ROM
  `0x570F60`. All 36 characters have a first-name and a surname table
  (pointers `0x5734E4`, `0x573574`), and entry 0 of all 72 tables is "????".
  The code at `0x8041BFA4` (ROM `0x524FF4`) reads the halfword
  `0x8012B76C` + 2 x character: zero shows entry 0, anything else the name.
- A routine that fills the character data (ROM `0x5F8514`, rule at `0x5F8B2C`)
  sets that halfword to 1 for characters 27, 28 and 31-35, to 0 for the rest.
  Inferred: this is the start of a career, and the player learns the other
  names on meeting them. The code that sets the halfword later was not found.
- **Picture frame.** Extracted: sprite `0x76`/`0x50` (layout `0x804CCA34`, 38
  pieces, crop `0x5C`/95) is one frame used around any picture; the owner's
  screenshots show it around the title sign and a stadium photo. The patch
  leaves the layout alone. In the crop record (ROM `0x553700`) only the texture
  address changes, as for all of sheet `0x110` since 0.1.0; all 38 pieces share
  it, so it cannot move some pieces and not others.
- In both screenshots the bottom edge is one pixel lower at the two ends (the
  24x24 corner pieces) than in the middle (8x8 pieces). The ROM layout puts
  both on the same line, so the step appears in drawing. Cause not known; not
  compared with a console or another plugin.
- **Title sign.** Not made by this project: no edit of the patch draws it. Its
  own picture file was not identified (30 photos `0x1A1`-`0x1BE` tried).
- Hypotheses affected: none (H1-H4).

## 2026-12-26 — Owner test of 0.2.3; File Select and frame edges (0.2.4)

- **Owner test of 0.2.3** (Project64 3.0.1): the right arrow is right, so the
  plugin does read a start of -8 as negative. Reported: File Select panels
  broken on the right; one-pixel step under the blue message box.
- **File Select (extracted).** The panels are sprites `0x79`/`0x00` and `0x01`,
  crop `0x5E`/3 (112x24), right side from column 976, mirrored. Layouts and crop
  record are the same bytes in 0.2.3 and in the base ROM: an old fault, not one
  made by a release. The console gets columns 47-0; mirroring at 112 gives
  80-111 and back, the slanted corner repeated, as in the screenshot.
- **Fix for the whole class.** The start is 1024 lower in 34 layouts, all 14
  textures. `tools/mirror_check.py`: 16,133 elements, faults 234 -> 0, and no
  element differs on the console. The corner texture drawn for 0.2.0 is removed
  and its crop record is the ROM's again.
- **One-pixel step.** Measured: one window pixel, half a game pixel, in the
  message box (sprite `0x5C`/`0x16`) and the picture frame (`0x76`/`0x50`).
  The middle is right, the end pieces are late. Inferred: when the picture is
  enlarged, the plugin rounds down a sample that falls exactly between two
  rows. Fix: the end pieces read 1/16 texel further, too little to pick another
  row on the console without filtering. **The effect was not simulated**; only
  the game shows it. Other frames were not measured.
- Room at ROM `0x596A58` (0x400 bytes): old script bytes around our text are now
  zero. The scripts were packed elsewhere; no pointer reads the zeroed part.
- Build ROM SHA-1 `fe1c3f19e03ef8a07b48bbdd15ce484e5b2c8a41`. **Not tested in
  game yet.** Lessons: `docs/lessons.md`.
- Hypotheses affected: none (H1-H4).
- Next step: owner test of 0.2.4.

## 2026-12-26 — Owner test of 0.2.4; line in File Select, frame ends (0.2.5)

- **Owner test of 0.2.4** (Project64 3.0.1): File Select panels are whole, with
  a thin vertical line; the picture frame did not change.
- **Measured in the screenshots** (window at 2x): the line is one window pixel
  at x = 504, the seam at game x 252, and also crosses the Delete File bar. The
  frame is the same as in 0.2.2, so the 1/16 texel shift of 0.2.4 did nothing.
  The rounding explanation given for 0.2.4 was incomplete.
- **Which pieces are late (inferred from those measurements).** One window pixel
  late: pieces 24 or 48 texels long that do not start at texel 0 (frame ends,
  File Select right side), and pieces that start near texel 1024 (right edge of
  the message box). In place: the 8 and 16 pieces measured that start near 0,
  also mirrored ones (the arrow at -8). Why the plugin does so is not known.
- **Fix (created arrangement, ROM art).** `tools/career_layouts.py`: every start
  from 512 up is now 1024 lower; the File Select panels, the bar (sprite
  `0x79`/`0x02`, pointer ROM `0x5702E8` moved by three entries) and the frame
  (layout `0x804CCA34`) are cut into 8, 16 and 32 pieces. Room comes from joining
  plain pieces.
- **Checks.** `tools/mirror_check.py --base`: no sprite covers other pixels;
  mirror faults 234 -> 0; sprites with starts near 1024: 311 -> 0. Three sprites
  read other texels. Frame: all 5,440 pixels get the same art value. Panels: same
  columns, other rows of a part that is plain (the Delete File bar shows it).
- **Left:** 205 sprites still have pieces of odd size and may show such a step.
  No list of which are visible.
- Build ROM SHA-1 `48deffc45c07be27169d230f6b19341ee1252bf6`. **Not tested in
  game yet.**
- Hypotheses affected: none (H1-H4).
- Next step: owner test of 0.2.5.

## 2026-12-26 — File Select: 0.2.5 withdrawn, line explained (0.2.6)

- **Owner test of 0.2.5**: horizontal gaps across the File Select panels; the
  vertical line was still there.
- **Cause of the gaps: a mistake of this project.** 0.2.5 drew the plain part in
  rows of 24 on the claim that texture rows 16-23 are plain. The art had not
  been looked at. Extracted now (sheet `0x113`, offset `0xCBC0`, 112x24, 4-bit):
  rows 21-23 are empty.
- **Cause of the line.** Extracted: the art fills columns 11-47 and column 48 is
  empty; the right side starts at column 47, mirrored. Inferred: here the plugin
  smooths the picture and takes a quarter of the next column in the first window
  pixel. A model of this gives 0.75 opacity at x = 504 (0.73 measured) and the
  gaps of 0.2.5 (each within 4 window pixels, vertical offset fitted).
  The piece-size rule noted for 0.2.5 does not explain this line.
- **Fix.** Pieces as in 0.2.4; the seam moves from x 252 to 260, where the next
  column (40) is filled. No entry added or removed.
- **Checks with the real art**, for each of the three sprites: 0 pixels differ
  on the console; flaws predicted in the window for a large panel: 0.2.4 140,
  0.2.5 7,180, 0.2.6 none.
- The picture frame and the message box are as in 0.2.5; no owner result yet.
- Build ROM SHA-1 `a32745cd937b49ff431e6f244ce9da29946e54d5`. **Not tested in
  game yet.**
- Hypotheses affected: none (H1-H4).
- Next step: owner test of 0.2.6.

## 2026-12-26 — File Select side by side, from the unpatched ROM on

- Owner's idea: the first versions showed no fault on this screen; compare them.
- **Data.** The File Select sprites (group `0x79`), the crop table of bank `0x5E`
  and the code overlays (ROM `0x5F7000`-`0x6069A0`) are the same in the base ROM
  and in every build up to 0.2.3. The sprites first change in 0.2.4.
- **Pictures.** The screenshot of 2026-12-12 (no patch, career opened by the
  redirect) already shows the slanted pieces on the right of the panel, in the
  same places as in 0.2.3. The corrupted background hid them; they became plain
  once the background was fixed. So the fault was there from the start.
- **Yellow border.** That screenshot shows one around File 1; the three recent
  ones do not. Extracted: the code at `0x80582798` sets sprite `0x79`/`0x30`-`0x32`
  by the selected item; the script at `0x80583E10` repeats `8A 01`, wait 8,
  `8A 00`, wait 8. Confirmed by the owner in game: the border blinks and is
  present in all versions tested; the recent pictures were taken in the off half.
  The patch does not touch this code.
- The screenshots are not committed.
- Hypotheses affected: none (H1-H4).
- Next step: owner test of 0.2.6.

## 2026-12-26 — "Data Change" box, one fix for all sprites, new letters (0.2.7)

- **Owner test of 0.2.6**: File Select whole, picture frame right. Reported: wrong
  right corners on the box of the "Data Change" screen (normal game); the right
  side of the yellow File Select border looks thinner.
- **The box: not caused by the patch.** The patch changes none of its data.
  Extracted: layout ROM `0x48EBE0` (descriptor `0x4933A4`, bank `0x1C`, crop 29),
  right side drawn from S `0x7800`-`0x7E00`, mirrored. The crop record at ROM
  `0x35B754` reads 80x8; its place is inferred (the size fits the layout, which
  uses columns 0-71 and 8 rows). Mirrored at 80 instead of 512, the top right
  corner shows the art of the bottom left one and the reverse, as in the
  screenshot. Same fault as in the career sprites. The untouched ROM was not
  tested on this screen.
- **Yellow border.** Measured: the right side is 6 or 7 window pixels wide by row,
  the left always 6. The same in the screenshot of 2026-12-12, without the patch.
- **One rule for the late pixels (inferred).** The plugin spreads n texels over
  2n+1 window pixels. It gives 12 of 12 measured edges, right and wrong ones, of
  three sprites. A start 1/4 texel further leaves no late texel (sizes 1-128, 2x).
- **Fix** (`tools/sprite_draw.py`, 21 words changed in ROM `0x424C8`-`0x42A74`): in
  the routine that draws the sprites, starts from 512 up go 1024 lower, and modes
  without smoothing start 1/4 texel further. `career_layouts.py` keeps only the
  File Select seam and the frame.
- **Checks** (old and new routine run in the interpreter): 296 runs over career
  sprites, 2,717 rectangles, and the 550 mirrored layouts found outside the career,
  13,708 rectangles: same places, same texels on the console, no start left near
  1024. Career layouts reach the plugin as in 0.2.6, plus the 1/4 texel.
  Limits: sprites drawn scaled, and window sizes other than 2x, were not checked.
- **Letters.** The owner asked why their widths differ, and for the closest match
  to an original. The earlier ones followed the sign of the opening picture:
  upright capitals, all 18 pixels wide, one every 19 (extracted). The layouts place
  the letters 22, 20, 19, 22 and 21 apart (extracted), which does not fit it. The
  European stills show "Career" in italics; there a-r is 20.7 and r-e 18.5 pixels,
  against 20 and 19 in the layout. So the letters are now drawn after them.
  Created art; the ROM layouts are unchanged.
- Build ROM SHA-1 `70325a7e94b8f6faecb739165699a1a3565dc6f4`. **Not tested in
  game yet.**
- Hypotheses affected: none (H1-H4).
- Next step: owner test of 0.2.7.

## 2026-12-26 — Search for the "Career" letters in the whole ROM; the title screen

- **Owner's screenshot**: the title screen of the career, "CAREER" in italics, a tall C
  and small capitals. The owner sees the same letters as in the European background.
  The entry above compared another picture (the sign inside the story photo).
- **Comparison.** The C is the same design: resampled to 20x13, the title's C matches
  ours (drawn after the European one) with correlation 0.93. The other letters differ:
  capitals A, R, E on the title, lower case a, r, e in the European background.
- **Which one fits the ROM layouts.** On the title R takes more room than E (31 and 27
  pixels, measured). In the layouts of the background it takes less: 19 against 22,
  and 14 against 19 in the small size (extracted). Inferred: lower case, as in Europe.
- **Title art (extracted):** sprites `0x74`/`0x2A` and `0x2B`, bank `0x6B`, crops 2 and 3;
  position and size agree with the screenshot.
- **Search.** All 738 non-empty resources were unpacked (5 table entries are empty) and
  compared, with ROM `0x0`-`0xC56DE0` and `0xFD94E6`-`0x1000000` as raw data. Templates:
  our 96x32 sheet (4 and 8 bits per texel) and each large letter alone (4 bits, rows of
  8-160 bytes), new and old designs. A planted copy scores 1.00.
  - Best score for the whole sheet: 0.34. The 32 best places for the letter C were
    looked at one by one; only one is a sign in this style, below.
  - Limits: letters of another size, or packed data outside the resource table, would
    be missed.
- **Found (extracted):** resource `0x114`, offset `0x680`, 64x32, 4 bits: CAR / EER in
  italic capitals, 12 rows high; crop record ROM `0x388FF0`. The same resource has two
  striped bands (128x16, 128x8). Loaded by the list entry at ROM `0x7A8F0`. Which screen
  uses it is not known. It is not the missing sheet: other size, other arrangement.
- **Owner decision:** keep the letters after the European version, as built in 0.2.7,
  not the capitals of resource `0x114`.
- Hypotheses affected: H3, more career art in the NA ROM.
- Next step: owner test of 0.2.7; find the screen that uses `0x114`.

## 2026-12-26 — Owner test of 0.2.7; texture step instead of start (0.2.8)

- **Owner test of 0.2.7** (three screenshots): yellow border right, "Career" letters
  natural. The lower edge of the thin blue border still has a vertical step. Seen in
  the first screenshot by this project: thin vertical lines in the File Select panels,
  every 64 window pixels, not there in 0.2.6.
- **Both are faults of 0.2.7, or made worse by it.**
  - Lines: the 1/4 texel reached the panels, whose picture the plugin smooths; the
    last pixel of a piece mixed in the empty column 48. The script of these sprites
    (RAM `0x80583ECE` on) has the command `E5 13`. Inferred: drawing mode 19 (`0x13`), which
    takes only transparency from the texture. It asks for no smoothing, but the
    plugin smooths it.
  - Blue border (sprite `0x5C`/`0x16`, texture `0x51`/9, extracted): straight on the
    console. The mirrored pieces (lower corners, right side) were one window pixel
    late in every older screenshot, the one of 2026-12-12 without the patch too, and
    two in 0.2.7. So the plugin applies a fraction of a texel the other way round to
    mirrored pieces. The model used for 0.2.7 had no mirrored case with an outcome to
    compare; it was only assumed.
- **Fix** (`tools/sprite_draw.py`): starts as the ROM has them (1024 lower from 512 up),
  and the texture step grows by 1/(2n) for a piece of n texels. That undoes the
  spread of n texels over 2n+1 pixels in both directions. Not in mode 19, in the
  smoothed modes or in scaled sprites. Room: checks for division by zero dropped.
- **Checks** (old and new routine in the interpreter): 9,680 rectangles of career and
  common sprites, same places and same texels on the console; the model predicts no
  wrong window pixel in the pieces changed. Scaled part: 3,000 random cases, same
  results. The three File Select panels are sent as in 0.2.6.
  Not known: how the plugin treats a step other than 1 or 4; only a test shows it.
- Build ROM SHA-1 `1c60d6a8ba02e181c018b6e1867d83a2ee8d019f`. **Not tested in game yet.**
- Hypotheses affected: none (H1-H4).
- Next step: owner test of 0.2.8.

## 2026-12-26 — Owner test of 0.2.8; the step in copy mode only (0.2.9)

- **Owner test of 0.2.8** (four screenshots): yellow and blue borders right; the larger
  step works in the plugin. New fault: thin vertical lines in the green panels
  (country, face and club name screens).
- **Cause: this project's change.** The green panel (sprite `0x70`/`0x11`, texture
  `0x69`/17, 48x16; extracted) is drawn in a blended mode, not in copy mode. Inferred: the
  plugin spreads n texels over 2n+1 window pixels in copy mode only, and over 2n in the
  others. There the larger step made the last pixel of a piece show the next column,
  which is empty. With this rule and the real art the predicted lines (x = 85, 101,
  133, 149, 181, 197) are those of the screenshot; with the old step, none.
  This also corrects the entry above: the File Select panels were never late.
- **Fix** (`tools/sprite_draw.py`): the larger step is for copy mode only. All other
  sprites get the step of the original game.
- **Checks**: 10,680 rectangles of career and common sprites: same places and texels on
  the console, the step changed in copy mode and nowhere else. Green and File Select
  panels are sent as in 0.2.6.
- Build ROM SHA-1 `fd8c035757abd33ada1e45932dd4ac1f860303e0`. **Not tested in game yet.**
- Hypotheses affected: none (H1-H4).
- Next step: owner test of 0.2.9.

## 2026-12-26 — Owner test of 0.2.9

- Owner: everything right. The screenshot shows the country screen: green panel without
  lines, blue border straight. The other screens have no screenshot of this version,
  the "Data Change" box of the normal game among them.
- Next step: choose the next item of Phase 2 (`docs/phase2-plan.md`).

## 2026-12-26 — "????" stays after the introduction; art search in block 0x804B2480

- **Owner's screenshot (0.2.9):** the coach says "My name's Kitoh(surname), and I'm your
  coach." and the label still shows "????".
- **How a name is revealed (extracted).** The script reader is in the block RAM
  `0x804B2480` (ROM `0x53AAB0`-`0x57E610`), command table `0x804F5280` (263 entries).
  Command `20 hh ll vv` (`0x804B4330`) stores `vv` in variable `hhll`; the variable
  addresses are at RAM `0x80428D00` (ROM `0x531D50`), among them the name flags
  `0x8012B76C` + 2 x character. This answers the open point of the entry on "????".
  Reproduce: `python3 tools/name_flags.py rom/baserom.z64`.
- **Which names are revealed (extracted).** 23 commands, for characters 2-8 and 21-24.
  The meeting is script `0x325`: the manager (17, Jinguji), the coach (18, Kitoh) and
  the trainer (19, Ohbayashi) say their names, but it has commands only for the team
  mates 2, 3 and 4. No script has one for 17, 18 or 19, and no other code that
  stores to these flags was found. So their label stays "????" for good.
- **Not a fault of the patch:** the 23 commands are the same in the ROM and in 0.2.9.
- Inferred: an oversight or unfinished work of the NA version, since the lines give the
  names. Not checked in the Japanese or European game. Others without a command: 9-16,
  20, 25, 26, 29, 30; whether they ever say their names was not checked.
- Possible fix (would be *created*): the game's own command, three times, in script
  `0x325`. Not applied; owner's decision.

- **Art search (owner's request): the block does not hold the missing art.**
  - Contents (extracted): code, script reader, palettes (512 bytes each, the parts that
    look like noise), crop records, sprite layouts, texts and number tables.
  - Background: the 19 tiles were tested as one run, 8 bits, 64 wide, at every even
    offset: mean brightness step over 1,712 seams, with each other and with the 21 tiles
    that exist. Control (13 of the known tiles, same test): 7.0, at the right offset.
    Best in the block: 58.1. Best in the whole raw ROM: 41.2. Best in the unpacked
    resources: 21.4 (`0x22`), three times the control.
  - Single tiles by smoothness, in the palette of the background: one weak match in the
    block, ROM `0x576EA8`, which is a list of pointers.
  - "Career" letters: the search above had covered this block too; best score for the
    sheet 0.33 (a planted copy scores 1.00).
  - No zlib stream in the block.
  - Limits: art packed in another format, in other sizes or in pieces apart would be
    missed.
- Hypotheses affected: none (H1-H4).
- **Owner decision:** the three names are not changed. All faults of the ROM itself are
  recorded as possible future fixes, with their own milestone: M5 in
  `docs/phase2-plan.md`, list R1-R7 in `docs/rom-faults.md`. The patch stays at 0.2.9.
- Next step: choose the next item of Phase 2.

## 2026-12-26 — Goals and milestones brought up to date

- Checked against the entries above: Phase 1 done; Phase 2 M0 and M1 done, M2 done on
  the screens seen, M3 partly, M4 and M5 open. Reasons and what is left:
  `docs/phase2-plan.md`. README and the findings page follow it.
- Not claimed: matches after the first one, an ending, and a full test of the eight
  normal modes have not been played with the patch.
- Next step: visible CAREER item (M4) or completeness report (M3).

## 2026-12-26 — The "Career" item of Main Select is still in the ROM

Question (owner): is a career button hidden in Main Select or in "Please Select"?

- **Main Select: yes, its art and records are there (extracted).** The label sheet is
  resource `0x22` (RAM `0x8023DC00`), crop table `0x803D92DC` (ROM `0x35C36C`).
  - Crop 92 reads "Career Scenario / Training Option"; crop 72 is the same with the glow;
    crop 90 holds the small caption "Career" for the picture in the ball.
  - Sprites 21 (label), 31 (glow) and 13 (motion blur) are a fourth item. Their place is
    x 168, **y -88**, outside the screen. The other seven stand at y 58, 78, 99, 142, 163,
    184, 204: the gap is the fourth line.
  - "Euro Cup", which is on that line now, uses sprites 56-59, at the end of the list.
  - Item tables: label 18 19 20 **56** 22 23 24 25; motion 10 11 12 **57** 14 15 16 17;
    caption 47 48 49 **58** 51 52 53 54. The glow table still has **31**, so Euro Cup is
    given the glow of "Career", outside the screen.
  - Reproduce: `python3 tools/menu_items.py rom/baserom.z64`.
- **Logic (extracted):** the start of the menu treats mode 5 (career) as a special case
  (`0x803C2FDC`), and slot 8 of the scene table is the career. But the tables from item to
  mode and from mode to slot have no entry for mode 5: no button leads there.
- **Inferred:** in an earlier state of this menu "Career" was the fourth of eight items,
  and "Euro Cup" (mode 13, the highest number) was put in its place. Not known: whether
  that was a build for another region.
- **"Please Select": nothing found.** The "Career" label, its glow, the caption and the
  sign of resource `0x114` were searched in the 738 unpacked resources (4 and 8 bits, 12 row
  lengths). Each is found in its own place (score 1.00). Next best 0.90, a glow in
  resource `0x16`: another text. The sheets of the menus (`0x15`-`0x1E`, `0x1F`-`0x21`,
  `0x23`-`0x28`) were also looked at. Limit: a label in other letters would be missed.
- **Resource `0x114` (open since the letter search):** a ball, the CAREER sign and
  shaded bars. Loaded by the code at `0x802B679C` (block ROM `0x379BE0`-`0x389970`, RAM
  `0x802A8D40`), which is called from `0x800537D0`. It shows pages from a list at
  `0x8012BF04`, next to the career data, and waits for A. Inferred: a career screen after a
  match, not a menu button. Not seen in game.
- Hypotheses affected: H3, further support (the menu item was replaced, not all removed).
- Next step: use this label for the visible item (M4).

## 2026-12-26 — "Career" item back on Main Select (0.3.0)

- **How the menu makes its lines (extracted).** Three scripts repeat eight times
  (`F4000008` at ROM `0x35A76C`, `0x35A840`, `0x35A8C0`) and make a bar, a label and a dot
  for each line. The functions at `0x803C24C8`-`0x803C2E54` read the tables; some go by
  line, others by scene slot (`0x803C35DC`, mode to slot). The career is slot 8, so it goes
  last in the tables by slot.
- **Change** (`tools/menu_career.py`, `patches/career-menu.json`): tables of nine written
  over the old ones; three jump tables replaced by a look-up; loops of nine; layouts moved.
  Origin of each value: docstring of the tool.
- **Order**: "Career" is fifth, after the three cups and before PK. In the ROM's older
  state it was fourth, also right before PK (inferred from the free line).
- **Palette `0x31`** (ROM `0x3619A0`) is green and used by no item; the items use `0x30` and
  `0x32`-`0x38`. That it was the career's is inferred.
- **Checks (offline).** The menu's own functions were run in a MIPS simulator, on the
  original and on the built ROM: the eight old items keep sprites, colours, mode and
  scene; "Career" gives mode 5, scene 8, and the cursor comes back to its line; up and
  down go round the nine lines. The only other difference is the glow of Euro Cup.
  The lines were drawn from the layouts and looked right. Against 0.2.9 only the menu
  block and nothing of the earlier edits changed. Not simulated: the motion on entry.
- The pool holds 220 objects (`0x801B6948`); the menu makes three more than before.
- `0x803C2B24` and the paths at `0x803EED00` are not used by anything found.
- Next step: test in game: look of the menu, the item, the eight others, Option last.

## 2026-12-26 — 0.3.0 tested; the black frame around the picture

- **Owner's test**: "it works". Main Select shows nine lines, "Career" chosen, green ball
  with the caption; the career goes on to the face screen.
- **Owner's remark**: the picture looks shifted, with a black frame. It is not new:
  - Right and bottom, 8 to 10 pixels: in all 26 full-window screenshots of the day measured
    at the right edge, from every version. The picture is 640x480, the inside of the
    Project64 window about 650x490. Inferred: the window or plugin, not the ROM.
  - Left 7 to 8 and top 4 pixels, on screens with the blue background: the same in the
    "Data Change" screenshot of an earlier version, and dark in the photo of the
    original menu (`assets/gameplay/`; first 6 columns, first 2 rows). That is how
    the game places this background (2 to 4 pixels of its own 320x240).
  - The ball and the title picture reach the left edge, so the whole picture is not moved.
- What 0.3.0 did move: the lines of the menu, 4 pixels up at the top, 10 down at the end.
- **0.3.1** (owner decision): the D-pad left shortcut is out of the release. Against 0.3.0
  only its 7 words (ROM `0x3463B8`-`0x3463CB`, `0x37532C`-`0x375333`) changed, all back to
  the original bytes.

## 2026-12-26 — Ball colour on Main Select and background colour by mode

- **Owner's remark**: the ball sometimes has the colour of the background of the menu the
  item opens (Option: green), but not for Career; nor for some other modes, so it is a
  tendency, not a rule.
- **Extracted**: `0x803CB308` (ROM `0x34E398`) sets a colour by the mode byte, through the
  jump table `0x803F2EB8`; used by three scripts (`0x803F2D14`, `0x803F2DA0`,
  `0x803F2DE0`). Red, green, blue:

  | Mode | Item | Colour | Ball palette |
  |------|------|--------|--------------|
  | 0 | Pre-season | 0, 0, 152 | `0x30` blue |
  | 6 | World League | 32, 0, 112 | `0x32` violet |
  | 7 | International Cup | 0, 0, 144 | `0x33` blue |
  | 13 | Euro Cup | 128, 0, 0 | `0x34` red |
  | 5 | **Career** | **0, 0, 144** | the ROM has none; the patch uses `0x31`, green |
  | 2 | PK | 0, 0, 120 | `0x35` dark blue |
  | 3 | Scenario | 0, 8, 80 | `0x36` dark blue |
  | 4 | Training | 66, 69, 0 | `0x37` yellow |
  | 1 | Option | 0, 80, 0 | `0x38` green |

- That this colour is the menu background is inferred: Option is green in the owner's
  screenshot, as in the table. Not every screen need use it.
- Mode 5 has its own entry, but the same value as modes 7 to 11: it may be a default.
- **Correction** to the entry on 0.3.0: that palette `0x31` was the career's is weaker than
  stated. The palettes stand in menu order, and `0x31` is between the first and the second
  item. The place of "Career", the fourth, has `0x34`, red, now Euro Cup's.
- **Owner's finding**: no two items share a ball colour, even when they open screens of the
  same blue (Pre-season, International Cup, Career; screenshots). Checked in the ROM: the
  eight items use eight different palettes; of the run of nine, `0x30`-`0x38`, only `0x31`
  is left over.
- **Conclusion**: green `0x31` stays. Any palette of the other items would break that rule,
  and `0x31` is the ROM's own. Still inferred that it was meant for the career.

## 2026-12-26 — Ball palettes follow the menu order

Question (owner): do the palette numbers follow the order of the menu? Yes, with one gap.

| Palette | Item in the ROM (table `0x803F1EF8`) | Colour |
|---------|--------------------------------------|--------|
| `0x30` | Pre-season Match | blue |
| **`0x31`** | **none** | **dark green** |
| `0x32` | World League | violet |
| `0x33` | International Cup | lighter blue |
| `0x34` | Euro Cup (the line that was Career's) | red |
| `0x35` | PK | dark blue |
| `0x36` | Scenario | greyish blue |
| `0x37` | Training | yellow |
| `0x38` | Option | green |

Numbers, order and colours are extracted. Current reading (all inferred):

1. `0x31` belonged to an item removed between Pre-season and World League. A hint only:
   the label sheet of another menu (resource `0x17`) has "Pre-season Match" and then "Mini
   League"; Main Select has no such label. Or:
2. `0x31` was a spare, never tied to an item.
3. Either way, by its place Career's own colour may have been the red `0x34`, passed on to
   Euro Cup with the line. Against it: the colour by mode of Euro Cup is red as well.

Decision unchanged: Career keeps `0x31`, the only palette in the ROM that no item uses.
(Settled later the same day by the European menu: `0x31` is Career's.)

## 2026-12-26 — Web search for the European or Japanese main menu

- Wanted: the place of "Career" on Main Select, and its ball colour, in a version that has
  the mode. **Not found so far.**
- Seen: LaunchBox (a Main Select with Euro Cup and no Career), djcube (12 Japanese
  screenshots, no menu), thumbnails of 9 videos (no menu). MobyGames and GameFAQs refuse
  automated reading. Sources: `docs/sources.md`.
- The career screens in the European and Japanese thumbnails are blue, as the colour by
  mode says for mode 5. This says nothing on the ball.
- Next step: look for the menu in the PAL longplay. (Done: see the next entry.)

## 2026-12-26 — The European and the Japanese main menu, seen; release 0.3.2

Both seen on YouTube (links in `docs/sources.md`). This replaces "not found so far" and the
three readings in "Ball palettes follow the menu order".

| Line | European (longplay, 1:59; found by the owner) | Japanese (first seconds) | NA ROM |
|------|------------------------------|--------------------------|--------|
| 1 | Pre-season Match | Pre-season Match | Pre-season Match |
| 2 | **Career** | J League | World League |
| 3 | World League | Tournament | International Cup |
| 4 | International Cup | **Success** | Euro Cup ("Career" hidden under it) |
| 5 | Euro Cup | PK | PK |
| 6 | Penalties | Scenario | Scenario |
| 7 | Scenario | Training | Training |
| 8 | Training | Option | Option |
| 9 | Option | | |

- **European ball: dark green with Career chosen.** The palettes `0x30`-`0x38` are the nine
  European lines in order, and `0x31` is the second: Career's (match extracted from the ROM
  and the video; that the ROM's palettes come from the nine-line menu is inferred).
- **Japanese ball: dark blue with Success chosen**, caption in blue-green letters.
- The hidden "Career" label is the fourth item because Success is the fourth in Japan
  (inferred): the NA menu keeps the Japanese eight lines, with Euro Cup in that place, and
  has the palettes of the European nine.
- Place of the European lines, measured on the owner's capture by matching the ball with
  ours (correlation 0.94): first bar at y 48, 20 pixels apart; dots at x 143, 160, 171, 176,
  179, 179, 176, 167, 157, within about 2 pixels.
- **0.3.2** follows the European menu. Checks: the menu's own functions run in a simulator
  (eight old items open the same modes and scenes, Career mode 5 and scene 8, the cursor
  goes round all nine lines; the only other difference is Euro Cup's own glow, on purpose
  since 0.3.0); nothing outside the menu block changed against 0.3.1; BPS round trip;
  `mirror_check.py` as before.

## 2026-12-26 — Release 0.3.2 tested by the owner

- "It works": screenshot of Main Select with Career second, dark green ball, own caption.
- Black frame: the KCEO logo screen (screenshot) is black at the right and bottom only, and
  Main Select also at the left and top. This fits the earlier reading: right and bottom come
  from the emulator window (inferred), left and top from where the game puts the menu
  background; older versions have both. Owner's decision: leave it as it is.

## 2026-12-26 — Milestones reviewed at 0.3.2

- Done: M0, M1, and M2 on the screens seen. Partly: M3 (text done, report missing) and M4
  (menu item done, full test missing). Open: M5. Lists: `docs/phase2-plan.md`.
- M0 loses its reservation: the mode IDs now come from running the menu's own functions,
  and Career opens in game with mode 5.
- Corrected in the plan: wrong release numbers (the background and the translation
  started in 0.1.0, not 0.2.3) and finished steps that were not marked.
- Not claimed: a career played to an ending, or the eight normal modes played with the
  patch.

## 2026-12-26 — Offline tools put into the repository

- `tools/mips_run.py` (interpreter), `resources.py`, `menu_check.py`, `menu_draw.py`: written
  by this project, used for the checks above, until now only in a temporary folder.
- Checks: the menu of the original ROM (8 lines) and of 0.3.2 (9 lines) pass; three menus
  broken on purpose (wrong mode, shared palette, wrong cursor move) are reported. Resources:
  691 by the game's routine, 45 zlib, 2 raw, 5 empty, as counted before; one of each kind
  unpacks to the size the table gives.
- Left out: the scripts that measured the European capture (used once; the method is in the
  entry on 0.3.2).

## 2026-12-26 — More tools versioned; Japanese punctuation read

- All 143 helper scripts of the sessions so far were reviewed (session record). Rewritten for
  `tools/`: `disasm.py`, `sprite_check.py`, `compare_builds.py`; extended: `find_xrefs.py`
  (`--all`), `text_dump.py` (`--script`, `--kanji`), `overlay_map.py` (importable, same
  output). The rest were for one use, or are covered by these. Index: `tools/README.md`.
- Checks: `sprite_check.py` passes for all 666 career layouts (12,892 rectangles) and
  reports two faults made on purpose, one of them that of 0.2.8. `compare_builds.py` on
  0.3.0 and 0.3.1 finds the 7 words known to differ. `find_xrefs.py` without `--all` gives
  the same output as before.
- **Punctuation codes** `0x01`, `0x03`-`0x06`, `0x08`, `0x0C`-`0x12` and `0xFE`: inferred from
  their use in the 4,385 translated runs (for example `0x01` ends 1,888 runs we ended with a
  full stop). `0x07`, `0x1A`, `0x1F` and one kanji (`0x561`) stay unread.
- Every command in the docstrings of `tools/*.py` was run in a fresh clone from GitHub with
  the ROM in `rom/` (except `compare_syms.py`, which needs outside symbol files): all work, and
  0.3.2 builds to the same SHA-1. `career_text.py` and `career_background.py` depended on the
  current folder: corrected. The offline test of
  `tools/pj64/career_watch.js` passes there too, with Node.js of Linux (26.15) and of Windows;
  the script itself was not run again in the emulator.
