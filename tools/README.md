# Tools

Look here before writing a script. Python 3, standard library only; each file explains
its use at the top. What they write goes to `build/` and `notes/dumps/`, which Git ignores
because it holds game data.

After cloning, put the ROM of your own cartridge (USA Rev 1) in the folder `rom/` and give
it the name the tools expect. Any byte order will do:

```bash
python3 tools/rom_info.py rom/YOUR_FILE --convert rom/baserom.z64
```

The commands are written to be run from the root of the repository. No path needs changing.

A script that can be used again belongs in this folder, with a docstring, and in this list.

These are living tools: when one shows an error or unexpected behaviour, correct it here
rather than work around it. Run it again on a case known to be right and one known to be
wrong, check the tools that import it, and note in `notes/journal.md` any earlier result
the error may have affected.

## Read the ROM

| Tool | Use |
|------|-----|
| `rom_info.py` | Identify a ROM, convert it to z64 |
| `check_env.py` | List missing programs |
| `overlay_map.py` | Blocks the game copies from ROM to RAM; other tools use its `blocks()` |
| `disasm.py` | Disassemble by RAM address, in any block (needs objdump) |
| `mips_peek.py` | The same for short ranges, without objdump |
| `find_xrefs.py` | Code that builds or reads an address; `--all` searches every block |
| `resources.py` | List or unpack art and data |
| `compare_syms.py` | Match two builds by the sizes of their functions |

## Text

| Tool | Use |
|------|-----|
| `find_strings.py`, `relative_search.py` | Search for text, also with an unknown character table |
| `text_dump.py` | Decode, search and dump the text; `--script N` shows a career script, with our English beside the Japanese |
| `jp_text_scan.py` | Count the Japanese text left in a ROM |
| `kanji_order.py` | What a kanji code can be; checks `notes/kanji-readings.txt` |
| `name_flags.py` | Script commands that reveal a character's name |

## Run and check without an emulator

| Tool | Use |
|------|-----|
| `mips_run.py` | Run one routine of the game; other tools use its `Machine` |
| `menu_items.py` | Items and tables of the original Main Select |
| `menu_check.py` | Run the functions of Main Select and check every line |
| `menu_draw.py` | Sketch of Main Select |
| `sprite_check.py` | Original against patched sprite routine |
| `mirror_check.py` | Career sprites a video plugin may draw wrongly |
| `compare_builds.py` | Where two ROMs differ; checks a BPS |

## Build the patch

| Tool | Use |
|------|-----|
| `build_patch.py` | Make the patched ROM and the BPS from `patches/*.json` |
| `menu_career.py`, `career_background.py`, `career_shapes.py`, `career_layouts.py`, `career_text.py`, `sprite_draw.py` | Parts of the patch, called by it |

Project64 scripts: [`pj64/`](pj64/).
