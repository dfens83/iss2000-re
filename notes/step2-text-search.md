# Step 2 — Text search (2026-12-12)

ROM: `rom/baserom.z64`, USA Rev 1, SHA-1 `47a993fe…` (see
`notes/rom-identification.md`). Done before consulting any external
project (owner's instruction).

## 1. Plain-text search: negative, but not conclusive

```bash
python3 tools/find_strings.py rom/baserom.z64 -k EXHIBITION -k PENALTY -k OPTION --entropy
python3 tools/find_strings.py rom/baserom.z64 --dump notes/dumps/strings.txt
```

- No career keyword in ASCII, Latin-1 or Shift-JIS. Shift-JIS hits are
  random byte noise (e.g. kanji runs at `0x0006E857`).
- Visible menu words (`EXHIBITION`, `OPTION`) and team names (`Brazil`)
  are **not** in ASCII either, so game text uses another encoding.
- ASCII strings that do exist are developer-side:
  - `0x0009F318`–`0x0009FDD8`: tuning-variable names for an internal
    parameter editor (`CPU_LEVEL1`, `KP_MODE`, `PN_EDIT`, `SCS_PLN`, …),
    followed by printf formats (`order %d`, `%d %s %f`).
  - `0x000A03AA`: `SRAM DEBUG`, `SRAM DEGUB MODE OFF` (sic),
    `PLAYER EDIT DATA WRITE`, `ORIGINAL TEAM EDIT DATA INIT`,
    `1P CONTPACK ID CRUSH`, `SRAM INIT`: a debug/save-maintenance menu.
  - `0x000A064E`: `Game_sel_end`.

## 2. Relative search finds the game's character table

New tool `tools/relative_search.py` searches for the *difference pattern*
between letters instead of the letters themselves.

```bash
python3 tools/relative_search.py rom/baserom.z64 --width 0 -k TRAINING -k PENALTY
```

`TRAINING` and `PENALTY` each hit several times with the same base,
'A' = `0x25` (e.g. `0x0057EBAA`, `0x0057F319`). Decoding around the hits
showed the text is mixed case, giving this table:

| Byte | Char | Byte | Char |
|------|------|------|------|
| `00` | space | `3F` | `.` |
| `01`–`0A` | `0`–`9` | `40` / `41` | `?` / `!` |
| `0B`–`24` | `A`–`Z` | `42` | `:` |
| `25`–`3E` | `a`–`z` | `45` | `-` |
| `FF 10` | line break | `48` / `49` | `(` / `)` |
| `FF 11` | end of entry | `4A` / `51` | `,` / `'` |

New tool `tools/text_dump.py` implements this table.

```bash
python3 tools/text_dump.py rom/baserom.z64 --dump notes/dumps/text.txt   # 4976 runs
python3 tools/text_dump.py rom/baserom.z64 -k career -k season -k transfer
python3 tools/text_dump.py rom/baserom.z64 --at 0x0059EA1D --len 160
```

## 3. Finding: the career ("Success") mode text is in the NA ROM

Uncompressed English text for the career mode exists in the USA Rev 1
ROM. Short excerpts as evidence:

| Offset | Content (excerpt) | What it is |
|--------|-------------------|------------|
| `0x00570838` | `GoalKeeper`, `Defender`, `MidFielder`, `Forward` | position labels |
| `0x00571A90`–`0x0057337C` | `Nishizawa`, `Tanaka`, …, `NTManager`, `Mami`, `Dorm Mother`, `Sakurako`, `Fortune Teller`, `Doctor`, `Gangster A` (each tagged `(surname)`) | story cast list; dorm, fortune teller and girlfriend characters are the hallmark of Konami's "Success" mode |
| `0x0057E610` | "Rate of parameter value increase during training better than usual." / "Increases parameters necessary for MF." | special-ability descriptions tied to training growth |
| `0x0059EA1D` | "And today is the first day of my career at the Top." | story opening |
| `0x0059EA4C` region | "make sure you train with an emphasis on the key parameters for the position … they'll be in yellow" | training tutorial |
| `0x005A4968`, `0x005ABB7C` | "the last game of the season", "this season's new recruits", captain retirement | season progression |
| `0x005BC59A` | "A perfect 96 to 0 World Season Championship!" | ending |

Extent: dense dialogue from about `0x00590000` to `0x005F2000`
(≈ 390,000 decoded characters), plus lists at `0x00570000`–`0x0057FFFF`.
Measured with:

```bash
awk -F'\t' '{o=strtonum($1)} o>=0x500000 && o<0x610000 {b=int(o/65536); n[b]++; L[b]+=length($2)} END{for(b in n) printf "0x%06X runs=%d chars=%d\n", b*65536, n[b], L[b]}' notes/dumps/text.txt | sort
```

Language: the story is **English only**. Spanish exists in the ROM for
the regular menus (e.g. transfer menu at `0x0050B3FE`: "Selecciona el
jugador a transferir"), but searches for `temporada`, `entrenamiento`,
`carrera` find nothing. The NA build localized its menus into Spanish but
never translated the career script, which fits a mode cut from the NA
release while its English (European) data stayed in the ROM.

## What this does not prove yet

- That the **code** for the mode is still present and working. Text is
  data; the menu or state-machine entry may be gone.
- Whether any code references this text block. Next: Step 3/4 — find
  pointers to `0x0059xxxx`/`0x0057xxxx` text, and the mode-select table.
- Some control bytes (`{80}{4e}{89}…`, `{f6}xx`, speaker/portrait codes in
  dialogue) are not decoded yet.
