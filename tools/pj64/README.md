# Project64 scripts

Scripts for the JavaScript console of **Project64 3.x** (tested on 3.0.1),
used in Phase 1, Step 3 (dynamic analysis). Valid only for the USA Rev 1 ROM
(SHA-1 `47a993fe1316dfd9e208603370d3dddae05f1d1b`), which is also the
Brazilian Gradiente cartridge.

| File | Purpose |
|------|---------|
| `career_watch.js` | Logs scene changes, the game-mode byte and the career entry points; `redirect()` forces the career mode |
| `test_scripts.js` | Offline test of `career_watch.js` against a mock of the Project64 API (Node.js) |

## Install

1. Enable the debugger: Options → Configuration → Options page → untick
   **Hide advanced settings** → Advanced page → tick **Enable Debugger**.
2. Copy `career_watch.js` into the `Scripts` folder next to `Project64.exe`
   (create it if missing; under `Program Files` this needs administrator
   rights once).
3. **Required:** set the game's CPU core to **Interpreter** (Options →
   Configuration → game settings → CPU core style). With the recompiler
   cores, exec hooks are skipped and the scripts do not work as expected.

## Use

Debugger → Scripts… → select `career_watch.js` → **Run**. Type commands in
the **Eval** box:

| Command | Effect |
|---------|--------|
| `dumpTable()` | Print the front-end scene table at `0x801E5340`; slot 8 must be `0x801BB640` |
| `redirect(0x803C2FB0)` | Arm a one-shot swap: the next Main Select start becomes career entry A (`0x801BB640`) |
| `redirect(0x803C2FB0, 0x801BB728)` | Same, with career entry B |
| `unredirect()` | Disarm |
| `mem.u8[0x80130854] = 5` | Set the game-mode byte (next test, see journal 2026-12-13) |

To boot the career mode: go to the **Please Select** screen (Pre-season
Match / Mini League), run `redirect(0x803C2FB0)`, press **B (Go back)**.

## Project64 3.0.1 quirks found

- An exec hook seems to reach only **one** running script per address. Keep
  every hook in `career_watch.js` and run it alone.
- Write hooks receive no value and no PC; the script reads the byte back at
  the next scene event.
- The console ignores `\n`: one `console.log` per line.
- Writing `cpu.gpr.a0` inside an exec hook works.

## Test offline

```bash
node tools/pj64/test_scripts.js tools/pj64/career_watch.js
```

From WSL with Node.js installed only on Windows:

```bash
"/mnt/c/Program Files/nodejs/node.exe" "$(wslpath -w tools/pj64/test_scripts.js)" "$(wslpath -w tools/pj64/career_watch.js)"
```

Full procedure and outcomes: [`docs/step3-pj64-runbook.md`](../../docs/step3-pj64-runbook.md).
