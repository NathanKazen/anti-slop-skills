// kit.js - slide parts for pptx-anti-slop decks built with pptxgenjs (LAYOUT_WIDE, 13.333 x 7.5 in).
//
//   const kit = require("<this skill's directory>/scripts/kit.js");
//   const D = kit.newDeck({ title: "Ruang Siber", tokens: "design-tokens.json", mode: "live" });
//   D.cover({ title: "Ruang Siber Indonesia", lines: ["Kuliah Tamu", "Mei 2025"] });
//   D.section("Ancaman 2020-2024", { number: 1 });
//   const s = D.slide("Anomali Trafik 2020-2024");
//   D.bar(s, { labels: ["2020", "2021"], values: [495, 1650], highlight: 1, unit: "juta", average: true });
//   D.blocks(s, [{ label: "Puncak 2021", body: "**1.650 juta** anomali, 3,3 kali angka 2020." }], { x: 8.4 });
//   D.source(s, "Laporan Tahunan Pusat Operasi 2024");
//   D.takeaway(s, "Respons naik dari 9% ke 58% dalam dua tahun.");
//   s.addNotes("...");
//   await D.save("deck.pptx");
//
// Visual direction comes from one token file (anti-slop-design-system scaffold_design.py --format tokens,
// references/08-visual-direction.md): light palette for content slides, dark palette for anchor slides
// (cover, section dividers, big numbers, photo slides), slide fonts, motif, and illustration stroke.
// Without tokens the deck uses a neutral palette and the register's font pair.
//
// Run with NODE_PATH pointing at the working folder's node_modules (pptxgenjs installed there; sharp
// optional, used to write PNG fallbacks for SVG art). Every title goes into the layout's title placeholder,
// so audit_slides.py, screen readers, and the outline view all see it. Numbers on charts are drawn as
// text in the deck's language (1.650 for id, 1,650 for en) because PowerPoint formats native data labels
// with the viewer's locale.
"use strict";
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");
const { applyTheme } = require(path.join(__dirname, "apply_theme.js"));

const W = 13.333, H = 7.5, M = 0.6;
// Third-party-PC-safe pairs from SKILL.md's register table (title / body).
const REGISTERS = {
  civic: ["Franklin Gothic Demi", "Franklin Gothic Book"],
  technical: ["Franklin Gothic Demi", "Franklin Gothic Book"],
  scholarly: ["Cambria", "Calibri"],
  friendly: ["Trebuchet MS", "Trebuchet MS"],
  editorial: ["Georgia", "Gill Sans MT"],
  data: ["Calibri", "Calibri"],
  legible: ["Verdana", "Verdana"],
  expressive: ["Rockwell", "Trebuchet MS"],
};
// Full register names used by the design-system tokens.
const ALIASES = { "civic-institutional": "civic", "technical-precision": "technical", "calm-scholarly": "scholarly",
  "friendly-product": "friendly", "warm-editorial": "editorial", "data-dense": "data", "high-legibility": "legible",
  "expressive-event": "expressive" };
// Projector (live) and pre-read sizes in pt; source lines stay at 12 so audit FONT-SMALL passes.
const SIZES = {
  live: { title: 36, label: 20, body: 18, small: 16, source: 12, kpi: 44, big: 120 },
  preread: { title: 30, label: 16, body: 14, small: 13, source: 12, kpi: 36, big: 96 },
};
const OKABE_ITO = ["0072B2", "D55E00", "009E73", "E69F00", "56B4E9", "CC79A7"];
// Neutral palette when no tokens are given; ink and card fills plus Okabe-Ito data colors.
const C = { ink: "1A1A1A", muted: "595959", blue: "0072B2", vermillion: "D55E00", green: "009E73", orange: "E69F00",
  sky: "56B4E9", pink: "CC79A7", gray: "999999", card: "F2F2F2", white: "FFFFFF" };
const NEUTRAL_DARK = { bg: "1A1A1A", surface: "262626", ink: "F2F2F2", muted: "A6A6A6", border: "303030",
  accent: "56B4E9", onAccent: "1A1A1A" };
const MOTIFS = ["none", "grid", "dots", "contour", "circuit", "rules", "waves"];

function hex(v, fallback) { return v ? String(v).replace(/^#/, "").toUpperCase() : fallback; }
function wordCount(t) { return (String(t).replace(/\*/g, "").match(/\S+/g) || []).length; }

// "**bold**" for 2-5 key phrases per block, "*italic*" for foreign terms (EYD V). Nothing else.
function runs(str, base) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*)/g;
  const lines = String(str).split("\n");
  lines.forEach((line, li) => {
    let last = 0, m;
    const push = (text, extra) => { if (text) out.push({ text, options: { ...base, ...extra } }); };
    while ((m = re.exec(line))) {
      push(line.slice(last, m.index), {});
      const bold = m[0].startsWith("**");
      push(m[0].slice(bold ? 2 : 1, bold ? -2 : -1), bold ? { bold: true } : { italic: true });
      last = m.index + m[0].length;
    }
    push(line.slice(last), {});
    if (out.length && li < lines.length - 1) out[out.length - 1].options.breakLine = true;
  });
  return out.length ? out : [{ text: "", options: base }];
}

function fmtNumber(n, lang, decimals) {
  const d = decimals == null ? (Number.isInteger(n) ? 0 : 1) : decimals;
  const [int, frac] = Math.abs(n).toFixed(d).split(".");
  const group = lang === "en" ? "," : ".", dec = lang === "en" ? "." : ",";
  const body = int.replace(/\B(?=(\d{3})+(?!\d))/g, group) + (frac ? dec + frac : "");
  return (n < 0 ? "-" : "") + body;
}

function niceMax(v) {
  const p = Math.pow(10, Math.floor(Math.log10(v)));
  for (const k of [1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10]) if (k * p >= v * 1.12) return k * p;
  return 10 * p;
}

// ------------------------------------------------------------------ tokens
function loadTokens(t) {
  if (!t) return null;
  const data = typeof t === "string" ? JSON.parse(fs.readFileSync(t, "utf8")) : t;
  if (data.format !== "anti-slop-tokens/1") throw new Error("kit: tokens must be anti-slop-tokens/1 (scaffold_design.py --format tokens)");
  return data;
}

function paletteFrom(tok) {
  if (!tok) return { ...C, accent: C.blue, onAccent: C.white, bg: C.white, border: "D9D9D9", data: OKABE_ITO, dark: NEUTRAL_DARK };
  const l = tok.color.light, d = tok.color.dark, data = (tok.color.data || OKABE_ITO).map((c) => hex(c));
  const accent = hex(l.brand);
  return { ink: hex(l.text), muted: hex(l.text_muted), accent, blue: accent, onAccent: hex(l.on_brand, "FFFFFF"),
    card: hex(l.surface), white: hex(l.bg), bg: hex(l.bg), border: hex(l.border), gray: "999999",
    vermillion: data[1], green: data[2], orange: data[3], sky: data[4], pink: data[5], data,
    dark: { bg: hex(d.bg), surface: hex(d.surface), ink: hex(d.text), muted: hex(d.text_muted), border: hex(d.border),
      accent: hex(d.brand), onAccent: hex(d.on_brand) } };
}

// ------------------------------------------------------------------ motifs (08 §5)
function prng(seed) { // mulberry32
  let a = seed >>> 0;
  return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
function hashSeed(s) { let h = 2166136261; for (const ch of String(s)) h = Math.imul(h ^ ch.charCodeAt(0), 16777619); return h >>> 0; }
const r1 = (v) => Math.round(v * 10) / 10;

function smoothClosed(pts) { // Catmull-Rom through closed points -> cubic Bezier path
  const n = pts.length, P = (i) => pts[(i + n) % n];
  let d = `M${r1(pts[0][0])} ${r1(pts[0][1])}`;
  for (let i = 0; i < n; i++) {
    const p0 = P(i - 1), p1 = P(i), p2 = P(i + 1), p3 = P(i + 2);
    d += `C${r1(p1[0] + (p2[0] - p0[0]) / 6)} ${r1(p1[1] + (p2[1] - p0[1]) / 6)} ${r1(p2[0] - (p3[0] - p1[0]) / 6)} ` +
      `${r1(p2[1] - (p3[1] - p1[1]) / 6)} ${r1(p2[0])} ${r1(p2[1])}`;
  }
  return d + "Z";
}

function svgDoc(wIn, hIn, body) {
  const w = r1(wIn * 72), h = r1(hIn * 72);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}">${body}</svg>`;
}
const svgData = (svg) => "image/svg+xml;base64," + Buffer.from(svg, "utf8").toString("base64");

// Returns an SVG string of a low-contrast line pattern, drawn in points (1 in = 72 pt).
function motifSvg(kind, wIn, hIn, color, seed, sw = 0.75) {
  const w = wIn * 72, h = hIn * 72, rnd = prng(seed), out = [];
  const line = `fill="none" stroke="#${color}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round"`;
  if (kind === "grid") {
    for (let x = 18; x < w; x += 18) out.push(`<path d="M${x} 0V${r1(h)}" ${line.replace(`"${sw}"`, `"${x % 72 ? sw * 0.6 : sw}"`)}/>`);
    for (let y = 18; y < h; y += 18) out.push(`<path d="M0 ${y}H${r1(w)}" ${line.replace(`"${sw}"`, `"${y % 72 ? sw * 0.6 : sw}"`)}/>`);
  } else if (kind === "dots") {
    for (let y = 12; y < h; y += 16) for (let x = 12; x < w; x += 16) out.push(`<circle cx="${x}" cy="${y}" r="1.2" fill="#${color}"/>`);
  } else if (kind === "rules") {
    for (let y = 30; y < h; y += 22) out.push(`<path d="M0 ${y}H${r1(w)}" ${line}/>`);
    out.push(`<path d="M54 0V${r1(h)}M58 0V${r1(h)}" ${line}/>`);
  } else if (kind === "contour") {
    const centers = [[w * (0.35 + 0.3 * rnd()), h * (0.3 + 0.4 * rnd())], [w * rnd(), h * rnd()]];
    centers.forEach(([cx, cy], ci) => {
      const ph = [rnd() * 6.28, rnd() * 6.28, rnd() * 6.28];
      for (let k = 1; k <= (ci ? 7 : 14); k++) {
        const r = k * 20, pts = [];
        for (let i = 0; i < 48; i++) {
          const a = (i / 48) * Math.PI * 2;
          const f = 1 + 0.16 * Math.sin(2 * a + ph[0] + k * 0.15) + 0.09 * Math.sin(3 * a + ph[1]) + 0.05 * Math.sin(5 * a + ph[2] - k * 0.2);
          pts.push([cx + Math.cos(a) * r * f * 1.25, cy + Math.sin(a) * r * f]);
        }
        out.push(`<path d="${smoothClosed(pts)}" ${line}/>`);
      }
    });
  } else if (kind === "circuit") {
    const g = 24, cols = Math.floor(w / g), rows = Math.floor(h / g), used = new Set(), key = (c, r) => c + "," + r;
    const dirs = [[1, 0], [0, 1], [-1, 0], [0, -1]];
    const traces = Math.round((cols * rows) / 14);
    for (let t = 0; t < traces; t++) {
      let c = 1 + Math.floor(rnd() * (cols - 1)), r = 1 + Math.floor(rnd() * (rows - 1));
      if (used.has(key(c, r))) continue;
      let dir = Math.floor(rnd() * 4);
      const pts = [[c, r]]; used.add(key(c, r));
      const segs = 2 + Math.floor(rnd() * 4);
      for (let s = 0; s < segs; s++) {
        const len = 1 + Math.floor(rnd() * 4);
        let moved = 0;
        for (let i = 0; i < len; i++) {
          const nc = c + dirs[dir][0], nr = r + dirs[dir][1];
          if (nc < 1 || nr < 1 || nc >= cols || nr >= rows || used.has(key(nc, nr))) break;
          c = nc; r = nr; used.add(key(c, r)); moved++;
        }
        if (moved) pts.push([c, r]);
        dir = (dir + (rnd() < 0.5 ? 1 : 3)) % 4;
      }
      if (pts.length < 2) continue;
      // orthogonal path with 45-degree chamfers at each corner, as on a circuit board
      let d = `M${pts[0][0] * g} ${pts[0][1] * g}`;
      for (let i = 1; i < pts.length; i++) {
        const [x0, y0] = pts[i - 1], [x1, y1] = pts[i];
        const last = i === pts.length - 1, ch = last ? 0 : 6;
        const dx = Math.sign(x1 - x0), dy = Math.sign(y1 - y0);
        d += `L${x1 * g - dx * ch} ${y1 * g - dy * ch}`;
        if (!last) { const [x2, y2] = pts[i + 1]; d += `L${x1 * g + Math.sign(x2 - x1) * ch} ${y1 * g + Math.sign(y2 - y1) * ch}`; }
      }
      out.push(`<path d="${d}" ${line}/>`);
      const [ex, ey] = pts[pts.length - 1];
      out.push(`<circle cx="${pts[0][0] * g}" cy="${pts[0][1] * g}" r="2" fill="#${color}"/>`);
      out.push(`<circle cx="${ex * g}" cy="${ey * g}" r="3.5" ${line}/>`);
    }
  } else if (kind === "waves") {
    for (let y = 24; y < h; y += 28) {
      const lam = 60 + rnd() * 60, ph = rnd() * 6.28, amp = 3 + rnd() * 8, c0 = rnd() * w;
      let d = "";
      for (let x = 0; x <= w; x += 4) {
        const env = 0.3 + Math.exp(-Math.pow((x - c0) / (w * 0.18), 2));
        d += (x ? "L" : "M") + `${x} ${r1(y + amp * env * Math.sin((x / lam) * 6.28 + ph))}`;
      }
      out.push(`<path d="${d}" ${line}/>`);
    }
  }
  return svgDoc(wIn, hIn, out.join(""));
}

// Map every hex color in imported art to the deck palette by lightness and saturation (08 §6).
function recolorSvg(svg, P) {
  const hsl = (h6) => {
    const n = parseInt(h6, 16), r = (n >> 16) / 255, g = ((n >> 8) & 255) / 255, b = (n & 255) / 255;
    const mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2;
    const s = mx === mn ? 0 : (mx - mn) / (1 - Math.abs(2 * l - 1));
    return [s, l];
  };
  const map = (h) => {
    const h6 = h.length === 3 ? h.split("").map((c) => c + c).join("") : h;
    const [s, l] = hsl(h6);
    if (s > 0.25 && l > 0.15 && l < 0.85) return P.accent;
    if (l < 0.4) return P.ink;
    if (l > 0.85) return P.card;
    return P.muted;
  };
  return svg.replace(/#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b/g, (_, h) => "#" + map(h))
    .replace(/(fill|stroke)="(black|white)"/g, (_, a, c) => `${a}="#${c === "black" ? P.ink : P.card}"`);
}

// Rewrite the PNG fallback of every SVG picture with a real rasterization (pptxgenjs writes a broken-image
// placeholder under Node). PowerPoint 2016+ draws the SVG; LibreOffice and older viewers draw the PNG.
async function rasterizeSvgFallbacks(zip) {
  let sharp;
  try { sharp = require("sharp"); } catch { return -1; }
  let n = 0;
  const parts = Object.keys(zip.files).filter((f) => /^ppt\/(slides|slideLayouts|slideMasters)\/[^/]+\.xml$/.test(f));
  for (const part of parts) {
    const xml = await zip.file(part).async("string");
    if (!xml.includes("svgBlip")) continue;
    const dir = path.posix.dirname(part), relPath = `${dir}/_rels/${path.posix.basename(part)}.rels`;
    if (!zip.file(relPath)) continue;
    const rels = {};
    for (const tag of (await zip.file(relPath).async("string")).match(/<Relationship\b[^>]*>/g) || []) {
      const id = /Id="([^"]+)"/.exec(tag), tgt = /Target="([^"]+)"/.exec(tag);
      if (id && tgt) rels[id[1]] = path.posix.normalize(path.posix.join(dir, tgt[1]));
    }
    const re = /<a:blip r:embed="(rId\d+)">((?:(?!<\/a:blip>)[\s\S])*?)<\/a:blip>/g;
    let m;
    while ((m = re.exec(xml))) {
      const svgId = /svgBlip[^>]*r:embed="(rId\d+)"/.exec(m[2]);
      if (!svgId) continue;
      const pngFile = rels[m[1]], svgFile = rels[svgId[1]];
      if (!pngFile || !svgFile || !zip.file(svgFile)) continue;
      const svg = await zip.file(svgFile).async("nodebuffer");
      const vb = /viewBox="\S+\s+\S+\s+([\d.]+)\s+([\d.]+)"/.exec(svg.toString("utf8"));
      const vbw = vb ? parseFloat(vb[1]) : 960;
      const density = Math.max(72, Math.min(300, Math.round((72 * 2400) / vbw)));
      zip.file(pngFile, await sharp(svg, { density }).png().toBuffer());
      n++;
    }
  }
  return n;
}

// ------------------------------------------------------------------ deck
function newDeck({ title = "", register, tokens, mode = "live", lang, author = "", motif } = {}) {
  const tok = loadTokens(tokens);
  const regKey = ALIASES[register] || register || (tok && ALIASES[tok.register]) || "civic";
  const fallbackFonts = REGISTERS[regKey] || REGISTERS.civic;
  const head = tok ? tok.type.slides.heading : fallbackFonts[0];
  const body = tok ? tok.type.slides.body : fallbackFonts[1];
  const mono = tok ? tok.type.slides.mono || "Consolas" : "Consolas";
  const language = lang || (tok && /^en/i.test(tok.lang) ? "en" : "id");
  const motifKind = motif || (tok && tok.motif) || "none";
  if (!MOTIFS.includes(motifKind)) throw new Error(`kit: motif must be one of ${MOTIFS.join(", ")}`);
  const ill = (tok && tok.illustration) || { style: "outline", stroke_pt: 1.5, corner: "round" };
  const P = paletteFrom(tok), K = P.dark;
  const Z = SIZES[mode] || SIZES.live;
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE";
  pres.title = title;
  pres.author = author;
  pres.theme = { headFontFace: head, bodyFontFace: body };
  const THEME = { name: "Anti-slop " + regKey, colors: { dk1: P.ink, lt1: P.bg, dk2: K.bg, lt2: P.card,
    accent1: P.accent, accent2: P.data[1], accent3: P.data[2], accent4: P.data[3], accent5: P.data[4], accent6: P.data[5],
    hlink: P.accent, folHlink: P.muted } };
  const seed = hashSeed(title + regKey);
  const motifImage = (x, w, h = H) => (motifKind === "none" ? [] :
    [{ image: { x, y: 0, w, h, data: svgData(motifSvg(motifKind, w, h, K.border, seed)) } }]);

  pres.defineSlideMaster({
    title: "CONTENT", background: { color: P.bg },
    objects: [{ placeholder: { options: { name: "title", type: "title", x: M, y: 0.35, w: W - 2 * M, h: 0.9,
      fontFace: head, fontSize: Z.title, color: P.ink, align: "left", valign: "middle", fit: "none" }, text: "" } }],
    slideNumber: { x: W - M - 0.6, y: 6.95, w: 0.6, h: 0.3, fontFace: body, fontSize: 12, color: P.muted, align: "right" },
  });
  pres.defineSlideMaster({
    title: "TITLE", background: { color: P.bg },
    objects: [{ placeholder: { options: { name: "title", type: "title", x: M, y: 2.1, w: W - 2 * M, h: 1.3,
      fontFace: head, fontSize: Z.title + 8, color: P.ink, align: "left", valign: "bottom", fit: "none" }, text: "" } }],
  });
  // Dark anchors (08 §4): same layout every time, motif only here.
  pres.defineSlideMaster({
    title: "COVER", background: { color: K.bg },
    objects: [...motifImage(W * 0.52, W * 0.48),
      { placeholder: { options: { name: "title", type: "title", x: M, y: 1.7, w: W * 0.52 - M, h: 2.4,
        fontFace: head, fontSize: Z.title + 10, color: K.ink, align: "left", valign: "bottom", fit: "none" }, text: "" } }],
  });
  pres.defineSlideMaster({
    title: "SECTION", background: { color: K.bg },
    objects: [...motifImage(W * 0.67, W * 0.33),
      { placeholder: { options: { name: "title", type: "title", x: M, y: 3.05, w: W * 0.62 - M, h: 1.6,
        fontFace: head, fontSize: Z.title + 6, color: K.ink, align: "left", valign: "top", fit: "none" }, text: "" } }],
    slideNumber: { x: M, y: 6.95, w: 0.6, h: 0.3, fontFace: body, fontSize: 12, color: K.muted, align: "left" },
  });
  pres.defineSlideMaster({
    title: "ANCHOR", background: { color: K.bg },
    objects: [...motifImage(W * 0.67, W * 0.33), { placeholder: { options: { name: "title", type: "title", x: M, y: 0.35, w: W - 2 * M, h: 0.9,
      fontFace: head, fontSize: Z.title, color: K.ink, align: "left", valign: "middle", fit: "none" }, text: "" } }],
    slideNumber: { x: W - M - 0.6, y: 6.95, w: 0.6, h: 0.3, fontFace: body, fontSize: 12, color: K.muted, align: "right" },
  });

  const kinds = [];
  const D = { pres, C: P, K, Z, lang: language, fonts: { head, body, mono }, W, H, M, motif: motifKind,
    fmt: (n, d) => fmtNumber(n, language, d) };

  D.text = (slide, str, o = {}) => {
    const base = { fontFace: o.mono ? mono : o.head ? head : body, fontSize: o.size || Z.body, color: o.color || P.ink,
      bold: !!o.bold, italic: !!o.italic };
    slide.addText(runs(str, base), { x: o.x, y: o.y, w: o.w, h: o.h, align: o.align || "left", valign: o.valign || "top",
      margin: o.margin == null ? 0 : o.margin, paraSpaceAfter: o.gap == null ? 6 : o.gap, isTextBox: true, fit: "none",
      objectName: o.name });
  };

  D.titleSlide = ({ title: t, lines = [] }) => {
    const s = pres.addSlide({ masterName: "TITLE" });
    kinds.push("anchor");
    s.addText(t, { placeholder: "title" });
    if (lines.length) D.text(s, lines.join("\n"), { x: M, y: 3.6, w: W - 2 * M, h: 1.6, size: Z.small + 2, color: P.muted });
    return s;
  };

  // Dark cover with the motif on the right half; lines = event and speaker; stamp = date, time, place in
  // the mono face (a signature detail, 08 §2).
  D.cover = ({ title: t, lines = [], stamp }) => {
    const s = pres.addSlide({ masterName: "COVER" });
    kinds.push("anchor");
    s.addText(t, { placeholder: "title" });
    if (lines.length) D.text(s, lines.join("\n"), { x: M, y: 4.35, w: W * 0.52 - M, h: 1.5, size: Z.small + 2, color: K.muted });
    if (stamp) D.text(s, stamp, { x: M, y: 6.0, w: W * 0.52 - M, h: 0.45, size: Z.small, mono: true, color: K.accent });
    return s;
  };

  // Section divider: the number in the mono face and accent, the section name in the title placeholder.
  D.section = (t, o = {}) => {
    const s = pres.addSlide({ masterName: "SECTION" });
    kinds.push("anchor");
    if (o.number != null) D.text(s, String(o.number).padStart(2, "0"), { x: M, y: 2.2, w: 3, h: 0.8, size: Z.title, mono: true,
      color: K.accent, valign: "bottom" });
    s.addText(t, { placeholder: "title" });
    if (o.line) D.text(s, o.line, { x: M, y: 4.75, w: W * 0.62 - M, h: 1.2, size: Z.small + 2, color: K.muted });
    return s;
  };

  // One number with its comparator on a dark anchor; the title states what the number means.
  D.bigNumber = (t, { value, label, comparator, source }) => {
    if (!comparator) throw new Error(`kit.bigNumber("${t}"): add a comparator (baseline, period, target, or n)`);
    const s = pres.addSlide({ masterName: "ANCHOR" });
    kinds.push("anchor");
    s.addText(t, { placeholder: "title" });
    D.text(s, value, { x: M, y: 1.7, w: W - 2 * M, h: 2.6, size: Z.big, head: true, color: K.accent, valign: "bottom" });
    D.text(s, `**${label}**\n${comparator}`, { x: M, y: 4.5, w: W * 0.6, h: 1.5, size: Z.body + 2, color: K.ink });
    if (source) D.source(s, source, { dark: true });
    return s;
  };

  // Full-bleed photo with a dark scrim, for covers, dividers, and evidence (08 §4, §7). Credit is required.
  D.photo = (t, { path: p, data, credit, alt, scrim = 0.5, lines = [] }) => {
    if (!credit) throw new Error(`kit.photo("${t}"): add a credit line (photographer or owner, year, license)`);
    if (scrim < 0.4 || scrim > 0.6) console.warn(`kit.photo: scrim ${scrim} outside 0.4-0.6 (08 §4)`);
    const s = pres.addSlide({ masterName: "ANCHOR" });
    kinds.push("evidence");
    s.addImage({ path: p, data, x: 0, y: 0, w: W, h: H, sizing: { type: "cover", w: W, h: H }, altText: alt || t });
    s.addShape(pres.shapes.RECTANGLE, { x: 0, y: 0, w: W, h: H, fill: { color: K.bg, transparency: Math.round((1 - scrim) * 100) },
      line: { color: K.bg, width: 0 } });
    s.addText(t, { placeholder: "title" });
    if (lines.length) D.text(s, lines.join("\n"), { x: M, y: 4.6, w: W * 0.55, h: 1.8, size: Z.body + 2, color: K.ink });
    D.text(s, credit, { x: W * 0.45, y: 6.95, w: W * 0.55 - M - 0.8, h: 0.3, size: Z.source, color: K.ink, align: "right",
      valign: "middle", name: "Source" });
    return s;
  };

  D.slide = (t) => {
    const s = pres.addSlide({ masterName: "CONTENT" });
    kinds.push("content");
    s.addText(t, { placeholder: "title" });
    return s;
  };
  // Mark a content slide that is evidence (a full-width chart, diagram, or illustration) for the rhythm check.
  D.evidence = (t) => { const s = D.slide(t); kinds[kinds.length - 1] = "evidence"; return s; };

  // Vector art in slide points with the deck's single stroke weight and token colors (08 §6).
  //   D.art.stroke()            -> fill="none" stroke="#ink" stroke-width="1.5" ...
  //   D.art.stroke(D.art.accent) / D.art.fill(D.art.surface)
  const cap = ill.corner === "square" ? "square" : "round", join = ill.corner === "square" ? "miter" : "round";
  D.art = { ink: P.ink, accent: P.accent, muted: P.muted, surface: P.card, bg: P.bg, sw: ill.stroke_pt, style: ill.style,
    stroke: (color = P.ink, sw = ill.stroke_pt) =>
      `fill="none" stroke="#${color}" stroke-width="${sw}" stroke-linecap="${cap}" stroke-linejoin="${join}"`,
    fill: (color = P.card) => `fill="#${color}" stroke="none"`,
    text: (color = P.ink, size = Z.small) => `fill="#${color}" font-family="${body}" font-size="${size}"` };

  // Add vector art: `body` is SVG markup drawn in points inside a w x h inch box; `svg` is a whole SVG
  // (string or file path), recolored to the palette unless recolor is false. Alt text is required.
  D.illustration = (slide, { body: b, svg, x, y, w, h, alt, recolor = true }) => {
    if (!alt) throw new Error("kit.illustration: add alt text naming the object and what it shows");
    let doc = b != null ? svgDoc(w, h, b) : svg;
    if (doc && !/^\s*</.test(doc)) doc = fs.readFileSync(doc, "utf8");
    if (svg && recolor) doc = recolorSvg(doc, P);
    slide.addImage({ data: svgData(doc), x, y, w, h, altText: alt });
  };

  // Labeled blocks: equal cards, label + 1-3 sentences (15-35 words). Laid out in a grid inside the zone.
  D.blocks = (slide, items, o = {}) => {
    const x = o.x == null ? M : o.x, y = o.y == null ? 1.5 : o.y, w = o.w == null ? W - M - x : o.w;
    const h = o.h == null ? 5.1 : o.h, cols = o.cols || items.length, gap = o.gap == null ? 0.25 : o.gap;
    const rows = Math.ceil(items.length / cols);
    const cw = (w - gap * (cols - 1)) / cols, ch = (h - gap * (rows - 1)) / rows;
    // rough text height: average glyph ~0.45 em, line ~1.2 em; good enough to catch half-empty cards
    const perLine = Math.max(8, Math.floor((cw - 0.5) / (0.45 * Z.body / 72)));
    const used = (t) => 0.4 + (Z.label * 1.2) / 72 + String(t).replace(/\*/g, "").split("\n")
      .reduce((a, p) => a + Math.max(1, Math.ceil(p.length / perLine)), 0) * (Z.body * 1.2) / 72;
    items.forEach((it, i) => {
      const bx = x + (i % cols) * (cw + gap), by = y + Math.floor(i / cols) * (ch + gap);
      const n = wordCount(it.body);
      if (n > 35) console.warn(`kit.blocks: "${it.label}" has ${n} words (max 35)`);
      if (used(it.body) < 0.5 * ch) console.warn(`kit.blocks: "${it.label}" fills under half its card; lower h or add the evidence it lacks`);
      slide.addShape(pres.shapes.RECTANGLE, { x: bx, y: by, w: cw, h: ch, fill: { color: o.fill || P.card },
        line: { color: o.fill || P.card, width: 0 } });
      const label = { text: it.label, options: { fontFace: head, fontSize: Z.label, color: P.accent, breakLine: true } };
      slide.addText([label, ...runs(it.body, { fontFace: body, fontSize: Z.body, color: P.ink })], {
        x: bx + 0.25, y: by + 0.2, w: cw - 0.5, h: ch - 0.4, valign: "top", paraSpaceAfter: 6, isTextBox: true,
        margin: 0, fit: "none" });
    });
  };

  // Big number with its comparator; a KPI without a comparator is an orphan metric, so it throws.
  D.kpi = (slide, { value, label, comparator, x, y, w = 3.6, h = 2.2 }) => {
    if (!comparator) throw new Error(`kit.kpi("${label}"): add a comparator (baseline, period, target, or n)`);
    slide.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: P.card }, line: { color: P.card, width: 0 } });
    D.text(slide, value, { x: x + 0.25, y: y + 0.15, w: w - 0.5, h: h * 0.45, size: Z.kpi, head: true, color: P.accent, valign: "bottom" });
    D.text(slide, `**${label}**\n${comparator}`, { x: x + 0.25, y: y + h * 0.5, w: w - 0.5, h: h * 0.48, size: Z.small });
  };

  // Native column chart with one highlighted bar, labels drawn as text in the deck language,
  // an optional dashed average line, and optional event notes under a category.
  D.bar = (slide, o) => {
    const { labels, values } = o;
    const x = o.x == null ? M : o.x, y = o.y == null ? 1.5 : o.y, w = o.w || 7.4, h = o.h || 5.1;
    const max = o.max || niceMax(Math.max(...values));
    const L = { x: 0.02, y: 0.12, w: 0.96, h: 0.72 }; // inner plot area, fractions of the chart frame
    const gapPct = 60;
    slide.addChart(pres.charts.BAR, [{ name: o.name || "data", labels, values }], {
      x, y, w, h, barDir: "col", barGapWidthPct: gapPct, layout: L,
      chartColors: values.map((_, i) => (i === o.highlight ? P.accent : P.gray)),
      valAxisMinVal: 0, valAxisMaxVal: max, valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" },
      catAxisLabelFontFace: body, catAxisLabelFontSize: Z.body, catAxisLabelColor: P.muted, catAxisLineShow: true,
      catAxisLineColor: P.gray, showValue: false, showLegend: false, showTitle: false,
    });
    const px = x + L.x * w, py = y + L.y * h, pw = L.w * w, ph = L.h * h, slot = pw / values.length;
    values.forEach((v, i) => {
      const top = py + ph * (1 - v / max);
      slide.addText(D.fmt(v), { x: px + slot * i, y: top - 0.45, w: slot, h: 0.4, align: "center", valign: "bottom",
        fontFace: i === o.highlight ? head : body, fontSize: Z.body, color: P.ink, isTextBox: true, margin: 0 });
    });
    if (o.unit) D.text(slide, o.unit, { x, y: y - 0.05, w, h: 0.35, size: Z.small, color: P.muted });
    if (o.average) {
      const avg = typeof o.average === "number" ? o.average : values.reduce((a, b) => a + b, 0) / values.length;
      const ay = py + ph * (1 - avg / max);
      slide.addShape(pres.shapes.LINE, { x: px, y: ay, w: pw, h: 0, line: { color: P.muted, width: 1.25, dashType: "dash" } });
      D.text(slide, `${o.averageLabel || (language === "en" ? "average" : "rata-rata")} ${D.fmt(Math.round(avg))}`,
        { x: px + pw - 4.0, y: ay - 0.4, w: 4.0, h: 0.36, size: Z.small, color: P.muted, align: "right" });
    }
    (o.events || []).forEach((ev) => {
      const ex = px + slot * (ev.index + 0.5);
      slide.addShape(pres.shapes.LINE, { x: ex, y: py, w: 0, h: ph, line: { color: P.vermillion, width: 1.5, dashType: "dash" } });
      D.text(slide, ev.label, { x: ex - 1.6, y: y + h - 0.45, w: 3.2, h: 0.4, size: Z.small, color: P.vermillion, align: "center" });
    });
  };

  // Horizontal timeline: a rule, one dot and date per event, a labeled block under each.
  D.timeline = (slide, events, o = {}) => {
    const x = o.x == null ? M : o.x, y = o.y == null ? 1.6 : o.y, w = o.w || W - 2 * M, h = o.h || 4.9, gap = 0.25;
    const cw = (w - gap * (events.length - 1)) / events.length;
    // date above the rule, dot centered on it, block below: the rule never crosses text
    const ruleY = y + 0.7;
    slide.addShape(pres.shapes.LINE, { x, y: ruleY, w, h: 0, line: { color: P.gray, width: 2 } });
    events.forEach((ev, i) => {
      const bx = x + i * (cw + gap);
      D.text(slide, ev.when, { x: bx, y, w: cw, h: 0.5, size: Z.label + 4, head: true, mono: !!o.mono, color: P.accent, valign: "bottom" });
      slide.addShape(pres.shapes.OVAL, { x: bx, y: ruleY - 0.13, w: 0.26, h: 0.26, fill: { color: P.accent }, line: { color: P.accent, width: 0 } });
    });
    D.blocks(slide, events.map((e) => ({ label: e.label, body: e.body })), { x, y: y + 1.0, w, h: h - 1.0, cols: events.length, gap });
  };

  // Source line under the evidence, bottom left. Prefixed "Sumber:" / "Source:" when missing.
  D.source = (slide, str, o = {}) => {
    const pre = language === "en" ? "Source: " : "Sumber: ";
    const t = /^(sumber|source|data|foto|photo)\s*:/i.test(str) ? str : pre + str;
    D.text(slide, t, { x: M, y: 6.95, w: W - 2 * M - 0.8, h: 0.3, size: Z.source, color: o.dark ? K.muted : P.muted,
      valign: "middle", name: "Source" });
  };

  // Optional bottom takeaway band: one checkable sentence, max 20 words, with a number or mechanism.
  D.takeaway = (slide, str, o = {}) => {
    const n = wordCount(str);
    if (n > 20) console.warn(`kit.takeaway: ${n} words (max 20): ${str}`);
    if (!/\d/.test(str)) console.warn(`kit.takeaway: no number; add the figure that makes it checkable: ${str}`);
    const y = o.y == null ? 6.05 : o.y;
    slide.addShape(pres.shapes.RECTANGLE, { x: M, y, w: W - 2 * M, h: 0.7, fill: { color: P.accent }, line: { color: P.accent, width: 0 } });
    D.text(slide, str, { x: M + 0.3, y, w: W - 2 * M - 0.6, h: 0.7, size: Z.body, bold: true, color: P.onAccent,
      valign: "middle", name: "Takeaway" });
  };

  // Write, apply the theme colors, rasterize SVG fallbacks, and drop ZIP folder entries
  // (OneDrive and SharePoint reject them). Warns when the rhythm reads as a template (08 §8).
  D.save = async (file) => {
    let run = 0;
    kinds.forEach((k) => {
      run = k === "content" ? run + 1 : 0;
      if (run === 6) console.warn("kit: more than five content slides in a row; add a section divider or an evidence slide (08 §8)");
    });
    await pres.writeFile({ fileName: file });
    await applyTheme(file, THEME);
    let JSZip;
    try { JSZip = require(require.resolve("jszip", { paths: [require.resolve("pptxgenjs")] })); } catch { return file; }
    const zip = await JSZip.loadAsync(fs.readFileSync(file));
    // Name the anchor layouts' types so PowerPoint, screen readers, and audit_slides.py treat cover and
    // section slides as structure, not content.
    for (const f of Object.keys(zip.files).filter((n) => /^ppt\/slideLayouts\/slideLayout\d+\.xml$/.test(n))) {
      const x = await zip.file(f).async("string");
      const type = { TITLE: "title", COVER: "title", SECTION: "secHead" }[(/<p:cSld name="([^"]+)"/.exec(x) || [])[1]];
      if (type && !/<p:sldLayout\b[^>]*\stype=/.test(x)) zip.file(f, x.replace(/<p:sldLayout\b/, `<p:sldLayout type="${type}"`));
    }
    const hasSvg = Object.keys(zip.files).some((n) => n.endsWith(".svg"));
    const raster = hasSvg ? await rasterizeSvgFallbacks(zip) : 0;
    if (raster < 0) console.warn("kit: install sharp (npm i sharp) to write PNG fallbacks for SVG art; PowerPoint 2016+ still draws the SVG");
    // after rewriting media (JSZip recreates parent folders): delete the folder entries only;
    // zip.remove() on a folder would also drop the files inside it
    const dirs = Object.keys(zip.files).filter((n) => zip.files[n].dir);
    dirs.forEach((n) => { delete zip.files[n]; });
    fs.writeFileSync(file, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
    return file;
  };
  return D;
}

module.exports = { newDeck, fmtNumber, motifSvg, recolorSvg, REGISTERS, ALIASES, SIZES, MOTIFS, COLORS: C };
