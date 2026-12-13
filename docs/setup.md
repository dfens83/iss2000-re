# Setup and dependencies

What you need after cloning, by phase. Check your machine with:

```bash
python3 tools/check_env.py
```

Tested on Ubuntu 22.04 under WSL2, with a Windows 10/11 host for the
emulator and Ghidra.

## Required (all phases)

| Dependency | Why | Install (Ubuntu / WSL) |
|------------|-----|------------------------|
| git | clone, commit guard | `sudo apt install git` |
| Python ≥ 3.8 | every script in `tools/` (standard library only, no pip packages) | `sudo apt install python3` |
| A dump of a cartridge you own | analysis input, placed in `rom/` (git-ignored) | e.g. [N64xCart Dumper](https://github.com/Auroxin/N64xCart-Dumper) |

After cloning, enable the anti-ROM commit guard once:

```bash
git config core.hooksPath .githooks
```

Then normalize the ROM:

```bash
python3 tools/rom_info.py rom/YOUR_FILE --convert rom/baserom.z64
```

If `apt install` fails with "Failed to fetch" or 404 errors, refresh the
package lists first with `sudo apt update`.

## Phase 1: finding the career mode

| Dependency | Why | Install |
|------------|-----|---------|
| Project64 3.0.x (Windows) | run the ROM, debugger, JavaScript hooks in `tools/pj64/` | [pj64-emu.com](https://www.pj64-emu.com/); enable the debugger and set the CPU core to **Interpreter**: [`docs/step3-pj64-runbook.md`](step3-pj64-runbook.md) |
| Node.js (optional) | offline test of the Project64 scripts: `node tools/pj64/test_scripts.js tools/pj64/career_watch.js` | [nvm](https://github.com/nvm-sh/nvm) in WSL; recent Node builds also need `sudo apt install libatomic1` |
| Ghidra + JDK 21 + N64LoaderWV (optional) | static disassembly beyond `tools/mips_peek.py` | [ghidra-sre.org](https://ghidra-sre.org/), [N64LoaderWV](https://github.com/zeroKilo/N64LoaderWV) |
| libjpeg-turbo tools (optional) | lossless rotate/crop of reference scans (`jpegtran`) | `sudo apt install libjpeg-turbo-progs` |

> **Project64 CPU core must be Interpreter.** With the recompiler cores,
> exec hooks and breakpoints are skipped or fire unreliably, and the
> scripts in `tools/pj64/` do not work as expected. Set it in Options →
> Configuration → the game's settings → CPU core style.

## Phase 2: ROM patch (BPS)

| Dependency | Why | Install |
|------------|-----|---------|
| MIPS binutils | assemble and disassemble patch code | `sudo apt install binutils-mips-linux-gnu` |
| gcc, make | build patch tools such as Flips | `sudo apt install build-essential` |
| Flips | create and apply BPS patches | build from source (not in Ubuntu 22.04 apt), see below |

Build [Flips](https://github.com/Alcaro/Flips) as a command-line tool
(needs `build-essential`; installs to `~/.local/bin`, which must be on
`PATH`):

```bash
git clone https://github.com/Alcaro/Flips.git ~/src/Flips
cd ~/src/Flips && make TARGET=cli && install -m 755 flips ~/.local/bin/
```

`python3 tools/check_env.py` should then report `Floating IPS v199` or newer.

## Phase 3: native port (later)

splat, m2c, asm-differ and N64Recomp, plus `cmake` and `clang`. Not needed
yet; this section will be filled in when the phase starts.
