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
