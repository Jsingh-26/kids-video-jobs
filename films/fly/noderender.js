// Renders this film without a browser: the engine's canvas code runs in Node on Skia (@napi-rs/canvas).
// Usage: node noderender.js frames OUTDIR [F0 F1 STEP SCALE SHARD/N]   -> OUTDIR/f00000.png ...
//        node noderender.js stills OUTDIR t1 t2 ...                     -> OUTDIR/t<sec>.png
// The draw code is identical to the Chrome path (engine/render.js); only the host objects are shimmed.
const fs = require('fs'), path = require('path'), vm = require('vm');
const ROOT = __dirname;
const NC = require(process.env.NAPI_CANVAS || '/home/user/nodecanvas/node_modules/@napi-rs/canvas');
const { createCanvas, GlobalFonts, Image } = NC;

const mainCanvas = createCanvas(1080, 1920);
if (process.env.DEBUG) globalThis.DEBUG_ANCH = 1;
mainCanvas.id = 'c';
globalThis.window = globalThis;
globalThis.devicePixelRatio = 1;
globalThis.CanvasRenderingContext2D = NC.SKRSContext2D || Object.getPrototypeOf(mainCanvas.getContext('2d')).constructor;
globalThis.document = {
  getElementById: (id) => (id === 'c' ? mainCanvas : null),
  createElement: (tag) => { if (tag !== 'canvas') throw new Error('createElement ' + tag); return createCanvas(300, 150); },
  fonts: { add() {} },
  head: { insertAdjacentHTML() {} }, body: { appendChild() {} },
};
globalThis.FontFace = class {
  constructor(fam, src) { this.fam = fam; this.file = /url\((.*)\)/.exec(src)[1]; }
  async load() { GlobalFonts.registerFromPath(path.join(ROOT, this.file), this.fam); return this; }
};
globalThis.Image = class extends Image {
  set src(s) { try { super.src = fs.readFileSync(path.join(ROOT, s)); setTimeout(() => this.onload && this.onload(), 0); } catch (e) { setTimeout(() => this.onerror && this.onerror(e), 0); } }
};
globalThis.fetch = async (src) => {
  const p = path.join(ROOT, String(src).split('?')[0]);
  if (!fs.existsSync(p)) return { ok: false, json: async () => null };
  const b = fs.readFileSync(p);
  return { ok: true, json: async () => JSON.parse(b.toString()), arrayBuffer: async () => b };
};

const html = fs.readFileSync(path.join(ROOT, process.env.HTML || 'index.html'), 'utf8');
const scripts = [...html.matchAll(/<script src="([^"]+)"/g)].map((m) => m[1]).filter((s) => !s.includes('player.js'));
for (const s of scripts) vm.runInThisContext(fs.readFileSync(path.join(ROOT, s), 'utf8'), { filename: s });

async function main() {
  for (let i = 0; i < 400 && !globalThis.READY; i++) await new Promise((r) => setTimeout(r, 25));
  if (!globalThis.READY) throw new Error('film did not boot');
  const [mode, out, ...rest] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const FPS = globalThis.SCORE.FPS || 30, DUR = globalThis.SCORE.DURATION;
  const save = (file) => fs.writeFileSync(file, mainCanvas.toBuffer('image/png'));
  if (mode === 'stills') {
    const scale = +(process.env.SCALE || 0.5);
    for (const t of rest.map(Number)) { globalThis.renderAt(t, 'none', scale); save(path.join(out, `t${t.toFixed(2)}.png`)); }
    return;
  }
  const f0 = +(rest[0] || 0), f1 = +(rest[1] || Math.round(DUR * FPS)), step = +(rest[2] || 1), scale = +(rest[3] || 1);
  const [k, n] = (rest[4] || '0/1').split('/').map(Number);
  let i = 0;
  for (let f = f0; f < f1; f += step, i++) {
    if (i % n !== k) continue;
    const file = path.join(out, `f${String(f).padStart(5, '0')}.png`);
    if (fs.existsSync(file)) continue;
    globalThis.renderAt(f / FPS, 'none', scale);
    save(file);
  }
}
main().then(() => process.exit(0), (e) => { console.error(e && e.stack || e); process.exit(1); });
