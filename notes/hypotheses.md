# Hypotheses — career mode in the Brazilian release

Statuses: `open`, `supported`, `weakened`, `confirmed`, `rejected`.

| ID | Hypothesis | Test | Status | Evidence |
|----|------------|------|--------|----------|
| H1 | Brazilian ROM is the North American build (`NISE`); the mode was removed and the manual was translated from the European one | Step 1: game code | rejected as stated | `NISE`, region `E`, SHA-1 `47a993fe…`; see `notes/rom-identification.md` (2026-12-12). Amended by Step 2: the mode's *data* was not removed, only (apparently) its access |
| H2 | ROM is European-based; the mode exists but is hidden (code, button combo or unlock condition) | Steps 2–3 | weakened | Header is NA (`NISE`, region `E`), not EU (`NISP`/`NISX`/`NISY`) |
| H3 | Career-mode code is left over in the NA-based ROM without a menu entry | Steps 3–4: menu tables, unreferenced functions | **confirmed** | Full English career-mode script, cast list and ability texts present at `0x00570000`–`0x005F2000` (Step 2). Static Step 3: 271 KB career code overlay (ROM `0x53AAB0`–`0x57E610` → RAM `0x804B2480`), loaders, and entry function `0x801BB640` in scene table slot 8 (`notes/step3-static-chain.md`). 2026-12-12: forcing scene start `0x803C2FB0` -> `0x801BB640` in Project64 boots the CAREER title screen (journal). 2026-12-26: Main Select still holds the "Career" item art, off the screen, replaced by "Euro Cup" (journal) |
| H4 | The mode is gated by a region/language check | Step 4: reads of header byte `0x3E` or a language global | weakened | NA build; a gate would also need EU mode code present in an NA ROM |

## Known facts

- Japanese version: career mode "Success" (サクセス).
- European N64 release: has the mode.
- North American release: does not.
- Brazilian manual (Gradiente): describes a career mode.
