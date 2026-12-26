# iss2000-re

Reverse-engineering study of **International Superstar Soccer 2000** for the
Nintendo 64 (Konami / KCEO – Major A), focused on the **Brazilian release**
distributed by Gradiente.

<p align="center">
  <img src="assets/physical-media/iss2000-brazilian-box-front.jpg" alt="Brazilian retail box of International Superstar Soccer 2000 (Gradiente)" width="420">
</p>

## The mystery

The Brazilian manual describes a **career mode** that never appears in the
game's menus.

- The Japanese version (*Jikkyou J-League 1999: Perfect Striker 2*) has a
  career mode called **"Success"** (サクセス).
- The European N64 release kept it; the North American release dropped it.
- Is the Brazilian cartridge the NA build with a manual translated from the
  European one? Or is the mode still in the ROM, hidden or disabled?

## Status (2026-12-26)

The Brazilian cartridge is the North American Rev 1 ROM, and **the career
mode is still inside it**: its text, its code and its entry point are
intact. Forcing that entry point in Project64 boots the mode through player
creation and into its story. Only the menu entry is missing.
A patch (release 0.3.2, built from your own ROM) puts the "Career" item back on
Main Select, with the label left in the ROM, repairs its graphics and puts the text left in Japanese into English;
the first match plays and the story goes on. Not played to an ending yet. Summary: [`docs/career-mode-findings.md`](docs/career-mode-findings.md).

What we have established:

- **The cartridge is the NA ROM.** Dumped with the
  [N64xCart Dumper](https://github.com/Auroxin/N64xCart-Dumper); byte-identical
  to No-Intro "International Superstar Soccer 2000 (USA) (En,Es) (Rev 1)".
- **The manual is right.** It describes Career on pages 15–16
  ([excerpts](docs/references/)), and the mode's English script, cast and
  texts are in the ROM.
- **The code is there.** A 271 KB career code overlay, its loaders and entry
  function `0x801BB640` are intact.
- **It runs.** In Project64, calling that entry instead of the Main Select
  scene opens the CAREER title, save files, player creation (Brazil and
  Brazilian home towns included), squad and story scenes.
- **Only the menu entry is gone.** The visible Main Select has no Career item:

<p align="center">
  <img src="assets/gameplay/iss2000-brazilian-main-menu.png" alt="Main Select menu of the Brazilian cartridge, without a Career entry" width="400">
</p>

## Roadmap

| Phase | Goal | Status |
|-------|------|--------|
| 1 | Find the career mode | **done** |
| 2 | ROM hack restoring findings (BPS patch) | in progress, 0.3.2: [`docs/phase2-plan.md`](docs/phase2-plan.md), [`patches/CHANGELOG.md`](patches/CHANGELOG.md) |
| 3 | Native port (likely via N64Recomp) | — |

## Quick start (Linux / WSL)

```bash
git clone https://github.com/dfens83/iss2000-re.git
cd iss2000-re
git config core.hooksPath .githooks      # enables the anti-ROM commit guard
python3 tools/rom_info.py rom/YOUR_FILE --convert rom/baserom.z64
python3 tools/find_strings.py rom/baserom.z64 --entropy
python3 tools/check_env.py              # lists missing dependencies
```

### Try the patch and the checks yourself

Python 3 and your own ROM (USA Rev 1, SHA-1 `47a993fe…`, as `rom/baserom.z64` from the
step above) are enough; no emulator is needed for this part.

```bash
python3 tools/build_patch.py patches/iss2000-career.json    # patched ROM and BPS in build/
python3 tools/menu_check.py build/iss2000-career-v0.3.2.z64  # runs the menu's own code
python3 tools/menu_draw.py build/iss2000-career-v0.3.2.z64 2 # sketch of the menu, a PNG
python3 tools/resources.py rom/baserom.z64                   # list of art and data
python3 tools/mips_run.py rom/baserom.z64 8000AEA8 67        # run one routine of the game
```

The Japanese text left in the ROM can be read too:

```bash
python3 tools/text_dump.py rom/baserom.z64 --script 0x154  # Japanese beside our English
python3 tools/jp_text_scan.py rom/baserom.z64              # how much Japanese is left
python3 tools/kanji_order.py 236                           # what a kanji code can be
```

The ROM has no kanji font, so the kanji are inferred: from the order of the codes and from
context. Method, certainty and names: [`notes/career-text.md`](notes/career-text.md).

All tools: [`tools/README.md`](tools/README.md); each one explains itself at the top of
its file. What they write goes to `build/` and `notes/dumps/`, which Git ignores: it holds
game data, so please do not publish it.

Dependencies by phase (Python only for the scripts; Project64 on Windows
for the emulator work): [`docs/setup.md`](docs/setup.md).

Full guide: [`docs/phase1-guide.md`](docs/phase1-guide.md) ·
Findings: [`docs/career-mode-findings.md`](docs/career-mode-findings.md) ·
Emulator scripts: [`tools/pj64/`](tools/pj64/) ·
Evidence: [`notes/`](notes/) ·
Next study: [`docs/study-eu-port.md`](docs/study-eu-port.md) ·
Contributing: [`CONTRIBUTING.md`](CONTRIBUTING.md)

## Layout

```
tools/   analysis scripts (Python 3, standard library only)
         tools/pj64/: Project64 JavaScript scripts
docs/    guides
notes/   journal, hypotheses and evidence
assets/  reference photo and screenshot (third-party, see Legal)
rom/     your ROM (git-ignored)
.claude/ Claude Code project settings and commands
```

## Legal

*International Superstar Soccer 2000* is © Konami. **No ROM, game code or
data extracted from the game is, or will be, distributed here.** You need a
dump of a cartridge you own.

A few reference images are included for identification and commentary: the
front of the Brazilian box, one Main Select screenshot, and the two manual
pages that describe the career mode (not the whole manual). The
maintainers own the original copy shown. These images are © Konami /
Nintendo / Gradiente, are **not** covered by the MIT License, and will be
removed on request of the rights holders. See the README in each of
`assets/physical-media/`, `assets/gameplay/` and `docs/references/`.

Tools and documentation are released under the MIT License (see `LICENSE`).

## Credits

All outside sources consulted (Wikipedia, videos of the European version and
others) are listed in [`docs/sources.md`](docs/sources.md).

- Reference photos, screenshot and manual scans:
  [brunorios](https://github.com/brunorios).
- Cartridge dump: [N64xCart Dumper](https://github.com/Auroxin/N64xCart-Dumper)
  by Auroxin, based on [DreamDumper64](https://github.com/khill25/Dreamdumper)
  by khill25 and the [DrmDmp64_mass](https://github.com/nopjne/drmdmp64_mass)
  firmware by nopjne.
- NA vs EU section comparison: symbol maps from
  [Mabec-games/ISS2000-RECOMP](https://github.com/Mabec-games/ISS2000-RECOMP)
  (GPL-3.0), a static-recompilation port of ISS 2000. Only offsets and
  function sizes are used; no file is copied
  ([`notes/na-vs-eu-sections.md`](notes/na-vs-eu-sections.md)).
