# NA vs EU: code sections compared by function sizes

Status: **preliminary** (2026-12-13). Metadata only; no European ROM was
used or downloaded.

## Question

Is the career mode hidden in the NA/BR ROM (see
[`step3-static-chain.md`](step3-static-chain.md)) the same code as the
European release's career mode?

## Source

The public repository
[`Mabec-games/ISS2000-RECOMP`](https://github.com/Mabec-games/ISS2000-RECOMP)
(GPL-3.0, commit `7ebb705`) publishes N64Recomp symbol files that list
every code section (ROM offset, RAM address, size) and every function
(RAM address, size) per version:

- `recomp/iss2000.syms.toml`: USA Rev 1, the same ROM as ours (the repo
  pins SHA-1 `47a993fe…` in `src/iss_version.cpp`);
- `recomp/iss2000.eu.ende.syms.toml`: Europe (English, German).

These files hold offsets and sizes only, no game bytes. They are not
copied into this repository.

## Method

```bash
mkdir -p notes/dumps/ext && cd notes/dumps/ext
for f in iss2000.syms.toml iss2000.eu.ende.syms.toml; do
  gh api repos/Mabec-games/ISS2000-RECOMP/contents/recomp/$f \
    -H "Accept: application/vnd.github.raw" > $f
done
cd - && python3 tools/compare_syms.py notes/dumps/ext/iss2000.syms.toml \
  notes/dumps/ext/iss2000.eu.ende.syms.toml
```

The two builds load the same overlay at different RAM addresses, so
`tools/compare_syms.py` matches sections by fingerprint:

- **sizes**: shared function sizes (multiset) over the larger function count;
- **order**: similarity of the two function-size sequences (difflib ratio).

## Result

- **The rest of the game matches.**
  - 58 of the 66 US sections match an EU section at 85% or more on sizes.
  - Many match at 100%: main segment 98%/98%, front-end overlay ROM
    `0x2E0D90` 98%/97%, match engine `0x32F090` 96%/96%.
  - Of the other 8, six keep order ≥ 75% (small edits).
- **The two career code overlays have no EU counterpart in order.** They
  are the only sections with an order score below 75%.

  | US ROM | US RAM | Functions | Best EU section | sizes | order |
  |--------|--------|-----------|-----------------|-------|-------|
  | `0x519050` | `0x80410000` | 652 | `0x2DEE70` (the EU front-end) | 70% | 8% |
  | `0x53AAB0` | `0x804B2480` | 261 | `0x46FC80` (a match-engine overlay) | 60% | 11% |

  Both are career code:
  - `0x53AAB0` is the career code overlay (Step 3).
  - `0x519050` is loaded by the same boot loaders. During the career run,
    scene start functions `0x804108E4` and `0x8041F970` lie in it
    (journal 2026-12-12). This classifies the row "not yet classified" in
    `step3-static-chain.md`.
- **Three EU sections have no US match** at 50% or more on sizes:

  | EU ROM | EU RAM | Size | Functions |
  |--------|--------|------|-----------|
  | `0x516CE0` | `0x801EF060` | `0xAD50` | 368 |
  | `0x523120` | `0x80212700` | `0xB7F8` | 444 |
  | `0x564670` | `0x80257310` | `0x4A5C` | 149 |

  A fourth, `0x314A80` (2 functions), is a tie with an identical tiny
  section, not a real gap.
- **Sizes are comparable.** The US career code is `0x110F4 + 0x82A4` =
  101 KB in 913 functions. The three EU sections are 108 KB in 961
  functions. Pairwise, the US `0x519050` shares 410 function sizes with
  the EU `0x523120`, but only 212 are in the same order.

## Interpretation

- The EU career mode most likely lives in the three unmatched EU sections.
- It is **not a byte-level copy** of the NA career code. Everything else
  in the game lines up section by section, but this code is laid out
  differently: split into different overlays, and loaded at different
  RAM addresses (EU `0x801EF060`/`0x80212700`/`0x80257310` vs NA
  `0x80410000`/`0x804B2480`: both above `0x80400000`, i.e. in the
  Expansion Pak's extra 4 MiB, while the EU sections sit in base RAM). This
  may mean a different revision of the mode, consistent with it being
  hidden in NA.

## Limits

- Function sizes are a weak fingerprint, especially for small functions.
  A low order score means "laid out differently", not "different logic".
- Instruction-level comparison is needed to say what changed, for example
  whether the EU entry sets mode byte `0x80130854` = 5. That needs a dump
  of a European cartridge owned by the person doing the work.
- Section boundaries come from a third-party recompilation config and may
  not match the game's own overlay table exactly.

## Next steps

- Map the NA career overlays onto the three EU sections function by
  function. This needs owned ROMs or more metadata.
- Check whether the NA career's Expansion Pak placement relates to the tile corruption or the Test Match hang.

## Reference

- [Mabec-games/ISS2000-RECOMP](https://github.com/Mabec-games/ISS2000-RECOMP): static recompilation of ISS 2000 for Windows and Linux,
  GPL-3.0. Files used: `recomp/iss2000.syms.toml` and
  `recomp/iss2000.eu.ende.syms.toml` at commit
  [`7ebb705`](https://github.com/Mabec-games/ISS2000-RECOMP/tree/7ebb705865cfb8bee6d7eceac0b45f3a4d225ef4/recomp).
  Read for comparison only; not redistributed here.
