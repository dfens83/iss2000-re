# Existing public projects for ISS 2000 (N64)

Found 2026-12-12 with the GitHub API
(`gh api -X GET search/repositories -f q='iss2000 in:name,description'`).
This supersedes the 2026-11-01 note in `CLAUDE.md` that no public
decompilation existed. Descriptions are the repositories' own; none has
been reviewed in depth yet.

| Repository | Description (from GitHub) | Last push |
|------------|---------------------------|-----------|
| [Mabec-games/ISS2000-RECOMP](https://github.com/Mabec-games/ISS2000-RECOMP) | Native Windows & Linux widescreen port via static recompilation | 2026-12-04 |
| `djultra64/ISS2000` | Native PC recompilation; requires a user-supplied PAL ROM | 2026-10-23 |
| `Icegod895/ISS2000Decomp` | Decompilation project | 2026-10-22 |
| `ncusanoai-cloud/ISS2000-PC-releases` | PC beta release packages only | 2026-11-17 |

## Why they matter here

- `ISS2000-RECOMP` supports USA Rev 1 (our ROM) and both EU builds, with
  per-version address tables in `src/iss_version.cpp` (e.g. match engine
  ROM offset `0x32F090` US vs `0x32AE00` EU En/De). Useful landmarks for the
  BR vs EU comparison (`docs/study-eu-port.md`) and a ready base for Phase 3.
- `djultra64/ISS2000` targets the PAL build, the one that should contain
  the career mode.
- `ISS2000Decomp` may already name functions and menus.

## To do

- Check licenses before reusing any code or tables.
- Search these repositories for career/"Success"-mode references.
- Done 2026-12-13: compared the US and EU En/De `*.syms.toml` files of
  `ISS2000-RECOMP` (license GPL-3.0; files read, not copied) with
  `tools/compare_syms.py`; see `notes/na-vs-eu-sections.md`.
