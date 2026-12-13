/*
 * career_watch.js - Project64 3.x script: observe (and optionally force)
 * the career-mode entry path.
 *
 * Read-only unless you call redirect(). It logs to the Scripts console:
 *   - writes to the game-mode byte 0x80130854 (flagged; the value is
 *     printed as "mode=N" on every scene event);
 *   - every call to the scene manager 0x8000FC50 (a0 = start function,
 *     a1 = argument; not always a table, it varies per scene);
 *   - every call to 0x801B6714 (a0 = next function, a1 = number; some
 *     screens call it every frame, so repeats are collapsed);
 *   - any execution of the career entry functions 0x801BB640 / 0x801BB728
 *     (and of the career code loader 0x80057710);
 *   - on request, the current contents of the scene table 0x801E5340.
 *
 * Usage:
 *   1. Copy this file into Project64's "Scripts" folder.
 *   2. Debugger > Scripts..., select career_watch.js, click Run.
 *   3. Play; read the console. Type `dumpTable()` in the Eval box to
 *      print the scene table at any moment.
 *
 * Redirect experiment (one script only: Project64 3.0.1 appears to deliver
 * an exec event to just one script per address, so redirecting from a
 * second script did not work):
 *   Type in the Eval box, e.g.
 *       redirect(0x803C2FB0)              // Main Select start -> entry A
 *       redirect(0x803C2FB0, 0x801BB728)  // ... -> entry B
 *   The next scene-manager call whose start function (a0) equals the first
 *   argument gets a0 replaced by the second (default 0x801BB640). One-shot.
 *   0x803C2FB0 is the Main Select start function (seen 2026-12-12 when
 *   pressing B on the Please Select screen). `unredirect()` disarms.
 *
 * Addresses come from notes/step3-static-chain.md (USA Rev 1 ROM,
 * SHA-1 47a993fe...). They are only valid for that ROM.
 */

var MODE_BYTE = 0x80130854;
var SCENE_MGR = 0x8000FC50;
var SCENE_SET = 0x801B6714;
var SCENE_TABLE = 0x801E5340;
var ENTRY_A = 0x801BB640;
var ENTRY_B = 0x801BB728;
var LOAD_CAREER_CODE = 0x80057710;

function hex(v, n) {
    var s = (v >>> 0).toString(16).toUpperCase();
    while (s.length < (n || 8)) s = "0" + s;
    return "0x" + s;
}

// Project64 3.0 exposes registers as cpu.gpr; 2.4 used a global gpr.
function reg(name) {
    if (typeof cpu !== "undefined" && cpu.gpr) return cpu.gpr[name] >>> 0;
    return gpr[name] >>> 0;
}

function dumpTable() {
    // One console.log per line: the Project64 console ignores "\n".
    console.log("scene table @" + hex(SCENE_TABLE) + ":");
    for (var i = 0; i < 12; i++) {
        console.log("  [" + i + "] " + hex(mem.u32[SCENE_TABLE + 4 * i]));
    }
    var a = mem.u32[SCENE_TABLE + 0x20] >>> 0;
    console.log(a === ENTRY_A
        ? "slot 8 = 0x801BB640 (career entry A) - front-end overlay is loaded"
        : "slot 8 = " + hex(a) + " - front-end overlay NOT loaded (or wrong ROM)");
}

var lastMode = mem.u8[MODE_BYTE];
console.log("career_watch: started. mode byte = " + lastMode);

// Project64 3.0.1 does not pass the stored value (or the PC) to write
// callbacks, so the write is only flagged here and the byte is read back
// at the next scene event, after the store has completed.
events.onwrite(MODE_BYTE, function () {
    out("mode byte written (value shown at next scene event)");
});

// Collapse identical consecutive lines (some scenes call 0x801B6714 every
// frame); the count is printed when a different line arrives.
var lastLine = null, repeats = 0;
function out(line) {
    if (line === lastLine) { repeats++; return; }
    if (repeats > 0) console.log("  (previous line repeated " + repeats + " more times)");
    lastLine = line;
    repeats = 0;
    console.log(line);
}

// Wrap a hook so an exception is printed instead of silently lost.
function safe(name, fn) {
    return function (e) {
        try { fn(e); } catch (err) { console.log("watch: ERROR in " + name + " hook: " + err); }
    };
}

function modeNow() {
    var m = mem.u8[MODE_BYTE];
    var s = "mode=" + m;
    if (m !== lastMode) s += " (was " + lastMode + ")";
    lastMode = m;
    return s;
}

// Project64 3.0 exposes registers as cpu.gpr; 2.4 used a global gpr.
function regs() {
    if (typeof cpu !== "undefined" && cpu.gpr) return cpu.gpr;
    return gpr;
}

var redirFrom = 0, redirTo = 0;
function redirect(from, to) {
    redirFrom = from >>> 0;
    redirTo = (to === undefined ? ENTRY_A : to) >>> 0;
    console.log("redirect: armed, next start " + hex(redirFrom) + " -> " + hex(redirTo));
}
function unredirect() {
    redirFrom = 0;
    console.log("redirect: disarmed");
}

events.onexec(SCENE_MGR, safe("scene manager", function () {
    var a0 = reg("a0");
    out("scene manager: start=" + hex(a0) + " arg=" + hex(reg("a1")) + "  " + modeNow());
    if (redirFrom && a0 === redirFrom) {
        redirFrom = 0; // one-shot, disarm before writing in case it throws
        out("redirect: matched, writing a0...");
        regs().a0 = redirTo;
        out("redirect: start " + hex(a0) + " -> " + hex(reg("a0")) +
            (reg("a0") === redirTo ? " (OK)" : " (register write NOT accepted)"));
    }
}));

events.onexec(SCENE_SET, safe("scene set", function () {
    out("scene set: next=" + hex(reg("a0")) + " n=" + (reg("a1") | 0) + "  " + modeNow());
}));

events.onexec(ENTRY_A, function () {
    out(">>> CAREER ENTRY A (0x801BB640) EXECUTED <<<");
});
events.onexec(ENTRY_B, function () {
    out(">>> CAREER ENTRY B (0x801BB728) EXECUTED <<<");
});
events.onexec(LOAD_CAREER_CODE, function () {
    out(">>> career code overlay loader (0x80057710) called <<<");
});
