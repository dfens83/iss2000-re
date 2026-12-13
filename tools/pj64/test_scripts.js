/*
 * test_scripts.js - Offline test of the Project64 scripts in this folder.
 *
 * Mocks the parts of the Project64 3.x JavaScript API the scripts use
 * (events.onexec/onwrite/remove, mem.u8/u32, cpu.gpr, console.log), runs
 * each script in a sandbox and fires the events the game would fire.
 * It checks script logic only; it cannot prove the real emulator API
 * behaves the same.
 *
 * Usage (Node.js 18+):
 *   node tools/pj64/test_scripts.js tools/pj64/career_watch.js
 * From WSL with Node installed on Windows:
 *   "/mnt/c/Program Files/nodejs/node.exe" "$(wslpath -w tools/pj64/test_scripts.js)" \
 *       "$(wslpath -w tools/pj64/career_watch.js)"
 *
 * Exit code 0 = all checks passed.
 */
const fs = require('fs'), vm = require('vm');
function makeEnv(label) {
  const store = new Map();                 // byte-addressed, big-endian
  const rd8 = a => store.get(a >>> 0) || 0;
  const wr8 = (a, v) => store.set(a >>> 0, v & 0xFF);
  const u8 = new Proxy({}, { get: (_, k) => rd8(+k), set: (_, k, v) => (wr8(+k, v), true) });
  const u32 = new Proxy({}, {
    get: (_, k) => { k = +k; return ((rd8(k) << 24) | (rd8(k+1) << 16) | (rd8(k+2) << 8) | rd8(k+3)) >>> 0; },
    set: (_, k, v) => { k = +k; wr8(k, v >>> 24); wr8(k+1, v >>> 16); wr8(k+2, v >>> 8); wr8(k+3, v); return true; } });
  const hooks = { exec: [], write: [] }; let nextId = 1;
  const log = [];
  const env = {
    mem: { u8, u32 },
    cpu: { pc: 0, gpr: { a0: 0, a1: 0 } },
    console: { log: s => { log.push(String(s)); } },
    events: {
      onexec: (addr, cb) => { const id = nextId++; hooks.exec.push({ id, addr: addr >>> 0, cb }); return id; },
      onwrite: (addr, cb) => { const id = nextId++; hooks.write.push({ id, addr: addr >>> 0, cb }); return id; },
      remove: id => { for (const k in hooks) hooks[k] = hooks[k].filter(h => h.id !== id); },
    },
  };
  env.exec = (addr, a0 = 0, a1 = 0) => { env.cpu.pc = addr; env.cpu.gpr.a0 = a0 >>> 0; env.cpu.gpr.a1 = a1 >>> 0;
    hooks.exec.filter(h => h.addr === (addr >>> 0)).forEach(h => h.cb({ pc: addr })); };
  env.write8 = (addr, val, pc) => { // Project64 3.0.1 (observed): write callback gets no value and no PC.
    hooks.write.filter(h => h.addr === (addr >>> 0)).forEach(h => h.cb()); wr8(addr, val); };
  env.log = log; env.hooks = hooks;
  return env;
}
function run(file, env, patchSrc) {
  let src = fs.readFileSync(file, 'utf8'); if (patchSrc) src = patchSrc(src);
  const ctx = vm.createContext(env); vm.runInContext(src, ctx, { filename: file }); return ctx;
}
const TABLE = [0x801F65F0,0x803AF154,0x803AF1A0,0x803AF1F8,0x803AC000,0x803B3060,0x803B3760,0x803B2880,0x801BB640,0x801B77C0,0x801B7AE8,0x801B7B28];
function loadFrontEnd(env) { TABLE.forEach((v, i) => env.mem.u32[0x801E5340 + 4*i] = v); }
let fails = 0; const check = (c, m) => { console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };
const [watchFile] = process.argv.slice(2);

// ---- career_watch.js
{ const e = makeEnv(); const ctx = run(watchFile, e);
  check(e.log.some(l => l.includes('started')), 'watch: start message');
  ctx.dumpTable(); check(e.log.some(l => l.includes('NOT loaded')), 'watch: dumpTable detects overlay missing');
  loadFrontEnd(e); e.log.length = 0; ctx.dumpTable();
  check(e.log.some(l => l === '  [8] 0x801BB640') && e.log.some(l => l.includes('front-end overlay is loaded')), 'watch: dumpTable one line per slot, slot 8 = career entry');
  e.log.length = 0; e.write8(0x80130854, 3, 0x80007020);
  check(e.log.length === 1 && e.log[0].startsWith('mode byte written'), 'watch: mode write flagged without value');
  e.log.length = 0; e.exec(0x8000FC50, 0x803C2FB0, 0x801E5340);
  check(e.log[0] === 'scene manager: start=0x803C2FB0 arg=0x801E5340  mode=3 (was 0)', 'watch: scene manager args + mode: ' + e.log[0]);
  e.log.length = 0; e.exec(0x801B6714, 0x803C2FDC, 8);
  check(e.log[0] === 'scene set: next=0x803C2FDC n=8  mode=3', 'watch: scene set args + unchanged mode: ' + e.log[0]);
  e.log.length = 0; e.exec(0x801BB640); e.exec(0x801BB728); e.exec(0x80057710);
  check(e.log.length === 3 && e.log[0].includes('ENTRY A') && e.log[1].includes('ENTRY B') && e.log[2].includes('loader'), 'watch: entry/loader alerts');
  e.log.length = 0; e.exec(0x80001234); check(e.log.length === 0, 'watch: unrelated address is silent');
  e.log.length = 0; for (let i = 0; i < 50; i++) e.exec(0x801B6714, 0x8029DB18, 13); e.exec(0x801B6714, 0x803C2FDC, 8);
  check(e.log.length === 3 && e.log[1] === '  (previous line repeated 49 more times)', 'watch: per-frame repeats collapsed: ' + e.log.join(' / '));
}
// ---- career_watch.js with Project64 2.4-style API (global gpr, no cpu)
{ const e = makeEnv(); const g = e.cpu.gpr; delete e.cpu; e.gpr = g; run(watchFile, e);
  e.gpr.a0 = 0x803C2F84; e.gpr.a1 = 0x801E5340; e.hooks.exec.filter(h => h.addr === 0x8000FC50).forEach(h => h.cb({}));
  check(e.log.some(l => l.startsWith('scene manager: start=0x803C2F84 arg=0x801E5340')), 'watch: works with global gpr (2.4 API)');
}
// ---- redirect() inside career_watch.js
{ const e = makeEnv(); const ctx = run(watchFile, e);
  e.exec(0x8000FC50, 0x803C2FB0, 0x801E5340);
  check(e.cpu.gpr.a0 === 0x803C2FB0, 'redirect: inactive until armed');
  ctx.redirect(0x803C2FB0);
  check(e.log.some(l => l === 'redirect: armed, next start 0x803C2FB0 -> 0x801BB640'), 'redirect: armed message');
  e.log.length = 0; e.exec(0x8000FC50, 0x803BF984, 0x801FFA40);
  check(e.cpu.gpr.a0 === 0x803BF984, 'redirect: other start untouched');
  e.exec(0x8000FC50, 0x803C2FB0, 0x801E5340);
  check(e.cpu.gpr.a0 === 0x801BB640, 'redirect: Main Select start replaced by entry A');
  check(e.log.some(l => l === 'redirect: start 0x803C2FB0 -> 0x801BB640 (OK)'), 'redirect: OK log: ' + e.log.join(' / '));
  e.exec(0x8000FC50, 0x803C2FB0, 0x801E5340);
  check(e.cpu.gpr.a0 === 0x803C2FB0, 'redirect: one-shot');
  ctx.redirect(0x803C2FB0, 0x801BB728); ctx.unredirect(); e.exec(0x8000FC50, 0x803C2FB0, 0x801E5340);
  check(e.cpu.gpr.a0 === 0x803C2FB0, 'redirect: unredirect disarms');
  ctx.redirect(0x803C2FB0, 0x801BB728); e.exec(0x8000FC50, 0x803C2FB0, 0x801E5340);
  check(e.cpu.gpr.a0 === 0x801BB728, 'redirect: entry B variant');
}
{ const e = makeEnv(); const ctx = run(watchFile, e); ctx.redirect(0x803C2FB0);
  e.cpu.gpr.a1 = 0x801E5340;
  Object.defineProperty(e.cpu.gpr, 'a0', { get: () => 0x803C2FB0, set: () => {} });
  e.hooks.exec.filter(h => h.addr === 0x8000FC50).forEach(h => h.cb({}));
  check(e.log.some(l => l.endsWith('(register write NOT accepted)')), 'redirect: ignored register write is reported');
}
{ const e = makeEnv(); const ctx = run(watchFile, e); ctx.redirect(0x803C2FB0);
  e.cpu.gpr.a1 = 0x801E5340;
  Object.defineProperty(e.cpu.gpr, 'a0', { get: () => 0x803C2FB0, set: () => { throw new Error('read-only register'); } });
  e.hooks.exec.filter(h => h.addr === 0x8000FC50).forEach(h => h.cb({}));
  check(e.log.some(l => l.startsWith('watch: ERROR in scene manager hook: Error: read-only register')), 'redirect: register write error is printed');
}
console.log(fails ? `\n${fails} FAILED` : '\nALL PASSED');
process.exit(fails ? 1 : 0);
