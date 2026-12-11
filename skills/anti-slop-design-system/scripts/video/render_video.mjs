// render_video.mjs - render a seekable HTML page (runtime.js contract) to MP4 with local headless Chrome and ffmpeg.
// No npm packages: Node 22+ (global WebSocket and fetch), Chrome/Chromium/Edge, ffmpeg. See references/10-motion-video.md.
//
//   node render_video.mjs page.html --stills 1.5,6,12           write still-<t>.jpg next to the page
//   node render_video.mjs page.html --out video.mp4              silent MP4 (default)
//   node render_video.mjs page.html --out video.mp4 --sfx        add effects synthesized from window.CUES (sfx.py, NumPy)
//   node render_video.mjs page.html --out video.mp4 --audio vo.wav   mux a recorded voice-over or mix
//   options: --fps 30  --workers 6  --keep-frames
//
// Page contract: window.DURATION, window.seek(t) (stateless), optional window.SIZE [w, h], window.CUES,
// window.textBoxes(t) for the safe-zone check, window.SAFE {x0, x1, y0, y1}, window.FONTS ['104px "Face"'].
import { spawn, spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { pathToFileURL, fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const argv = process.argv.slice(2);
const flags = new Set(["--sfx", "--keep-frames"]);
const args = {};
const positional = [];
for (let i = 0; i < argv.length; i++) {
  if (flags.has(argv[i])) args[argv[i].slice(2)] = true;
  else if (argv[i].startsWith("--")) args[argv[i].slice(2)] = argv[++i];
  else positional.push(argv[i]);
}
const PAGE = path.resolve(positional[0] || "index.html");
const FPS = Number(args.fps || 30);
const WORKERS = Math.max(1, Number(args.workers || Math.min(6, Math.floor(os.cpus().length / 2) || 1)));
const OUT = path.resolve(args.out || PAGE.replace(/\.html?$/i, "") + ".mp4");
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

function findChrome() {
  if (process.env.CHROME_PATH) return process.env.CHROME_PATH;
  const local = process.env.LOCALAPPDATA || "";
  const candidates = [
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
    "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe",
    path.join(local, "Google/Chrome/Application/chrome.exe"),
    "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
  ];
  for (const c of candidates) if (c && fs.existsSync(c)) return c;
  for (const name of ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser"]) {
    const r = spawnSync(process.platform === "win32" ? "where" : "which", [name], { encoding: "utf8" });
    if (r.status === 0 && r.stdout.trim()) return r.stdout.trim().split(/\r?\n/)[0];
  }
  throw new Error("Chrome, Chromium, or Edge not found; set CHROME_PATH");
}
const CHROME = findChrome();

async function openPage(port) {
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), "render-video-chrome-"));
  const proc = spawn(CHROME, ["--headless=new", `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`,
    "--hide-scrollbars", "--force-device-scale-factor=1", "--mute-audio", "--no-first-run", "--no-default-browser-check",
    "--allow-file-access-from-files", ...(process.platform === "linux" ? ["--no-sandbox"] : []), "about:blank"], { stdio: "ignore" });
  let wsUrl;
  for (let i = 0; i < 150 && !wsUrl; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
      wsUrl = list.find((t) => t.type === "page")?.webSocketDebuggerUrl;
    } catch { /* not up yet */ }
    if (!wsUrl) await sleep(150);
  }
  if (!wsUrl) throw new Error(`Chrome on port ${port} did not start`);
  const ws = new WebSocket(wsUrl);
  await new Promise((r) => ws.addEventListener("open", r, { once: true }));
  let seq = 0;
  const pending = new Map(), waiters = [];
  ws.addEventListener("message", (ev) => {
    const msg = JSON.parse(ev.data);
    if (msg.id && pending.has(msg.id)) {
      const { resolve, reject } = pending.get(msg.id);
      pending.delete(msg.id);
      msg.error ? reject(new Error(msg.error.message)) : resolve(msg.result);
    } else if (msg.method) {
      for (const w of waiters.filter((x) => x.method === msg.method)) { waiters.splice(waiters.indexOf(w), 1); w.resolve(msg.params); }
    }
  });
  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const id = ++seq; pending.set(id, { resolve, reject }); ws.send(JSON.stringify({ id, method, params }));
  });
  const once = (method) => new Promise((resolve) => waiters.push({ method, resolve }));
  const evaluate = async (expr) => {
    const r = await send("Runtime.evaluate", { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
    return r.result.value;
  };
  await send("Page.enable");
  await send("Runtime.enable");
  await send("Emulation.setDeviceMetricsOverride", { width: 1080, height: 1920, deviceScaleFactor: 1, mobile: false });
  const loaded = once("Page.loadEventFired");
  await send("Page.navigate", { url: pathToFileURL(PAGE).href });
  await loaded;
  const [w, h] = (await evaluate("window.SIZE || [1080, 1920]")).map(Number);
  await send("Emulation.setDeviceMetricsOverride", { width: w, height: h, deviceScaleFactor: 1, mobile: false });
  await evaluate("Promise.all((window.FONTS || []).map((f) => document.fonts.load(f))).then(() => document.fonts.ready).then(() => true)");
  const frame = async (t) => {
    await evaluate(`window.seek(${t})`);
    const shot = await send("Page.captureScreenshot", { format: "jpeg", quality: 94, optimizeForSpeed: true,
      clip: { x: 0, y: 0, width: w, height: h, scale: 1 } });
    return Buffer.from(shot.data, "base64");
  };
  const close = async () => {
    ws.close(); proc.kill(); await sleep(300);
    try { fs.rmSync(profile, { recursive: true, force: true }); } catch { /* Chrome may still hold files */ }
  };
  return { evaluate, frame, close, size: [w, h] };
}

const basePort = 9300 + Math.floor(Math.random() * 400);
const first = await openPage(basePort);
const [W, H] = first.size;
const duration = Number(await first.evaluate("window.DURATION"));
if (!(duration > 0)) throw new Error("page must set window.DURATION");
const missingFonts = await first.evaluate("(window.FONTS || []).filter((f) => !document.fonts.check(f))");
if (missingFonts.length) console.log(`warning: fonts not loaded: ${missingFonts.join(", ")}`);
const SAFE = await first.evaluate(`window.SAFE || (${W} < ${H}
  ? { x0: ${Math.round(W * 0.056)}, x1: ${Math.round(W * 0.87)}, y0: ${Math.round(H * 0.146)}, y1: ${Math.round(H * 0.802)} }
  : { x0: ${Math.round(W * 0.05)}, x1: ${Math.round(W * 0.95)}, y0: ${Math.round(H * 0.05)}, y1: ${Math.round(H * 0.95)} })`);

if (args.stills) {
  for (const s of String(args.stills).split(",").map(Number)) {
    const file = path.join(path.dirname(PAGE), `still-${String(s).replace(".", "_")}.jpg`);
    fs.writeFileSync(file, await first.frame(s));
    console.log(`wrote ${file}`);
  }
  await first.close();
  process.exit(0);
}

const started = Date.now();
const pages = [first, ...(await Promise.all(Array.from({ length: WORKERS - 1 }, (_, i) => openPage(basePort + 1 + i))))];
const cues = (await first.evaluate("window.CUES || []")) || [];
const N = Math.round(duration * FPS);
const frameDir = fs.mkdtempSync(path.join(os.tmpdir(), "render-video-frames-"));
console.log(`${path.basename(PAGE)}: ${W}x${H}, ${duration}s, ${N} frames at ${FPS} fps, ${pages.length} Chrome workers`);

let next = 0, done = 0;
const violations = [];
await Promise.all(pages.map(async (pg) => {
  while (next < N) {
    const i = next++;
    const t = i / FPS;
    fs.writeFileSync(path.join(frameDir, `f${String(i).padStart(5, "0")}.jpg`), await pg.frame(t));
    if (i % 5 === 0) {
      const boxes = await pg.evaluate(`window.textBoxes ? window.textBoxes(${t}) : []`);
      for (const b of boxes || []) {
        if (b.x < SAFE.x0 || b.x + b.w > SAFE.x1 || b.y < SAFE.y0 || b.y + b.h > SAFE.y1) violations.push({ t: +t.toFixed(2), ...b });
      }
    }
    if (++done % 150 === 0) console.log(`  ${done}/${N} frames, ${((Date.now() - started) / 1000).toFixed(0)} s`);
  }
}));
await Promise.all(pages.map((p) => p.close()));

let audio = args.audio ? path.resolve(args.audio) : null;
if (args.sfx) {
  const cueFile = path.join(frameDir, "cues.json");
  audio = path.join(frameDir, "sfx.wav");
  fs.writeFileSync(cueFile, JSON.stringify(cues));
  const py = spawnSync(process.platform === "win32" ? "python" : "python3",
    [path.join(HERE, "sfx.py"), cueFile, audio, String(duration)], { encoding: "utf8" });
  process.stdout.write(py.stdout + py.stderr);
  if (py.status !== 0) throw new Error("sfx.py failed (it needs NumPy)");
}
const ffArgs = ["-y", "-loglevel", "error", "-framerate", String(FPS), "-i", path.join(frameDir, "f%05d.jpg")];
if (audio) ffArgs.push("-i", audio);
ffArgs.push("-vf", "scale=in_range=full:out_range=limited,format=yuv420p", "-color_range", "tv",
  "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-movflags", "+faststart");
if (audio) ffArgs.push("-c:a", "aac", "-b:a", "192k", "-shortest");
ffArgs.push(OUT);
const ff = spawnSync("ffmpeg", ffArgs, { encoding: "utf8" });
if (ff.status !== 0) { console.error(ff.stderr); process.exit(1); }
if (!args["keep-frames"]) fs.rmSync(frameDir, { recursive: true, force: true });
else console.log(`frames kept in ${frameDir}`);

const seen = new Set();
const uniq = violations.filter((v) => (seen.has(v.text) ? false : seen.add(v.text)));
const report = OUT.replace(/\.mp4$/i, "") + ".safe-zone.json";
fs.writeFileSync(report, JSON.stringify({ safe: SAFE, violations: uniq }, null, 2));
console.log(`wrote ${OUT} in ${((Date.now() - started) / 1000).toFixed(0)} s (${audio ? "with audio" : "silent"})`);
console.log(`safe-zone violations: ${uniq.length} (report: ${path.basename(report)})`);
for (const v of uniq.slice(0, 15)) console.log(`  t=${v.t} "${v.text}" box ${Math.round(v.x)},${Math.round(v.y)} ${Math.round(v.w)}x${Math.round(v.h)}`);
process.exit(uniq.length ? 2 : 0);
