# Step 3 runbook — Project64 experiments on the career-mode entry

Goal: find out whether the career mode, whose code and entry function
were found statically (`notes/step3-static-chain.md`), can be reached
and whether it runs.

Valid only for the **USA Rev 1** ROM (SHA-1 `47a993fe…`), i.e. the
Brazilian Gradiente cartridge. Everything here changes RAM only; the ROM
file is never modified. Expected time: 30–60 minutes.

Scripts used (original code, in this repo):

- `tools/pj64/career_watch.js`: logger; its `redirect()` function (typed
  in the Eval box) performs the redirect test.
- `tools/pj64/test_scripts.js`: offline test of the script (Node.js).

> The scripts use the Project64 3.x JavaScript API (`events.onexec`,
> `events.onwrite`, `mem.u32`, `cpu.gpr`; 2.4's global `gpr` is also
> handled). They pass a syntax check and an offline test against a mock
> of that API (`tools/pj64/test_scripts.js`, 19 checks), but have not yet
> run inside the real emulator. If the console shows an error, copy it
> into the journal and use the manual fallback in each section.

---

## 0. Setup (once)

1. **Enable the debugger:** Options → Configuration. The "Advanced"
   page is hidden by default: on the **Options** page, untick **Hide
   advanced settings**, click Apply, then open the new **Advanced** page
   and tick **Enable Debugger**. A **Debugger** menu appears in the main
   window.
2. **Install the script:** copy `tools/pj64/career_watch.js` into the
   `Scripts` folder inside the Project64 install folder. From Windows the
   repo is at
   `\\wsl.localhost\Ubuntu-22.04\home\dfens83\claude\code\iss2000-re\`.
3. **Open the ROM:** `rom\baserom.z64` at the same path (or copy it to a
   Windows folder; never into a synced/shared folder).
4. **Required:** set the CPU core to **Interpreter** (Options →
   Configuration → the game's settings → CPU core style). With the
   recompiler cores, exec hooks and breakpoints are skipped or fire
   unreliably, so the scripts in `tools/pj64/` do not work as expected
   (confirmed in our tests on 2026-12-12).

## 1. Confirm the addresses (2 min)

Why: proves the static analysis matches what runs, before any experiment.

1. Boot the game and go to the **main mode-select menu**.
2. Debugger → Scripts… → select `career_watch.js` → **Run**.
3. In the script console input, type `dumpTable()` and press Enter.
   (If the console says `dumpTable` is not defined, the input runs in a
   different context: use the manual fallback below.)

Expected: `slot 8 = 0x801BB640 (career entry A) - front-end overlay is
loaded`, plus the 12 slots, which should match the table in
`notes/step3-static-chain.md` §3.

Manual fallback: Debugger → Memory…, go to `801E5340`; the 9th word
(`801E5360`) must read `80 1B B6 40`.

**Record:** match yes/no; the 12 values if they differ.

## 2. Map modes to IDs and scenes (10–15 min)

Why: tells which menu option uses which scene slot and mode number. The
redirect test (§4) needs a slot that a visible option uses.

With `career_watch.js` running:

1. Make a save state at the main menu (**F5**).
2. Choose each visible mode in turn (Exhibition, International Cup,
   World League, Scenario, Penalty, Training, Options…). After each one,
   copy the new console lines, then load the state (**F7**).

The console prints lines like:

```
MODE write: 0 -> 3   (pc 0x8000xxxx)
scene set: next=0x801BXXXX n=4
scene manager: start=0x803CXXXX table=0x801E5340
```

**Record** a table: menu option → `MODE` value → `scene set` values →
`scene manager` values.

## 3. Does any menu still reach the career entry? (10 min)

Why: if any option or button combination executes the entry function,
the mode is already reachable (Phase 1 exit **A**).

`career_watch.js` already prints `>>> CAREER ENTRY A … EXECUTED <<<` if
`0x801BB640` or `0x801BB728` runs.

1. Go through **every** menu and submenu, including Options and any
   Controller Pak screens.
2. On the title screen and main menu, try held buttons at boot and
   common Konami-style inputs (L/R/Z combinations, the Konami code with
   the D-pad), though no such code is known.

Manual fallback: Debugger → Commands…, type `801BB640` in the address
box, toggle a breakpoint on that line (click the line or use the
breakpoint button); do the same for `801BB728`.

**Record:** any hit (what you did just before), or "no hit after X".

## 4. Redirect test: force entry into the career mode (10 min)

Why: decisive. If the career mode starts and runs when entered directly,
it can be restored with a small, permanent patch (Phase 2).

Observed (2026-12-12):

- Pre-season Match does **not** pass through `0x803C2FB0`.
- Pressing **B (Go back)** on the Please Select screen opens **Main
  Select** via `scene manager: start=0x803C2FB0 arg=0x801E5340`.
- A second script hooking the same address got no events (Project64 3.0.1
  seems to deliver an exec event to one script per address), so the
  redirect lives inside `career_watch.js`. Run **only** that script.

Steps:

1. Load the save state on the **Please Select** screen (**F7**).
2. Stop all scripts; **Run** `career_watch.js`.
3. In the **Eval** box type `redirect(0x803C2FB0)` and press Enter. It
   prints `redirect: armed, next start 0x803C2FB0 -> 0x801BB640`.
4. Press **B (Go back)** in the game.
5. Expected log: `redirect: matched, writing a0...`,
   `redirect: start 0x803C2FB0 -> 0x801BB640 (OK)`, then
   `>>> CAREER ENTRY A (0x801BB640) EXECUTED <<<`. Wait ~30 s
   (Interpreter is slow) before judging the screen.

Outcomes to record (each one is useful):

| What happens | Meaning |
|--------------|---------|
| Career story/menus appear | Mode works; reachable via a small patch |
| `CAREER ENTRY A` logged, then black screen or crash | Entry runs, something after it is missing or needs setup (mode byte, save data) |
| `(register write NOT accepted)` | Emulator ignores register writes: use the manual fallback |
| Main Select appears, no `redirect:` lines | Hook not reached; send the full console |

Variant: `redirect(0x803C2FB0, 0x801BB728)` for entry B (which also sets
the mode byte to 5). `unredirect()` disarms.

Manual fallback: Debugger → Commands…, set a breakpoint at `8000FC50`,
press B; when it stops with A0 = `803C2FB0`, change register **A0** to
`801BB640` in the register panel and resume.

## 5. Report back

Paste the console output and your tables into the session (or run
`/log`). Screenshots of anything career-related are welcome. They stay
local: **do not commit screenshots** of game graphics (Konami assets).
