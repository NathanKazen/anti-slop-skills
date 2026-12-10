// kit.js - slide parts for pptx-anti-slop decks built with pptxgenjs (LAYOUT_WIDE, 13.333 x 7.5 in).
//
//   const kit = require("<this skill's directory>/scripts/kit.js");
//   const D = kit.newDeck({ title: "Ruang Siber", register: "civic", mode: "live", lang: "id" });
//   const s = D.slide("Anomali Trafik 2020-2024");
//   D.bar(s, { labels: ["2020", "2021"], values: [495, 1650], highlight: 1, unit: "juta", average: true });
//   D.blocks(s, [{ label: "Puncak 2021", body: "**1.650 juta** anomali, 3,3 kali angka 2020." }], { x: 8.4 });
//   D.source(s, "Laporan Tahunan Pusat Operasi 2024");
//   D.takeaway(s, "Respons naik dari 9% ke 58% dalam dua tahun.");
//   s.addNotes("...");
//   await D.save("deck.pptx");
//
// Run with NODE_PATH pointing at the working folder's node_modules (pptxgenjs installed there).
// Every title goes into the layout's title placeholder, so audit_slides.py, screen readers, and the
// outline view all see it. Numbers on charts are drawn as text in the deck's language (1.650 for id,
// 1,650 for en) because PowerPoint formats native data labels with the viewer's locale.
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
// Projector (live) and pre-read sizes in pt; source lines stay at 12 so audit FONT-SMALL passes.
const SIZES = {
  live: { title: 36, label: 20, body: 18, small: 16, source: 12, kpi: 44 },
  preread: { title: 30, label: 16, body: 14, small: 13, source: 12, kpi: 36 },
};
// Okabe-Ito data colors plus ink and card fills.
const C = { ink: "1A1A1A", muted: "595959", blue: "0072B2", vermillion: "D55E00", green: "009E73", orange: "E69F00",
  sky: "56B4E9", pink: "CC79A7", gray: "999999", card: "F2F2F2", white: "FFFFFF" };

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

function newDeck({ title = "", register = "civic", mode = "live", lang = "id", author = "" } = {}) {
  const [head, body] = REGISTERS[register] || REGISTERS.civic;
  const Z = SIZES[mode] || SIZES.live;
  const pres = new pptxgen();
  pres.layout = "LAYOUT_WIDE";
  pres.title = title;
  pres.author = author;
  pres.theme = { headFontFace: head, bodyFontFace: body };
  const THEME = { name: "Anti-slop " + register, colors: { dk1: C.ink, lt1: C.white, dk2: C.muted, lt2: C.card,
    accent1: C.blue, accent2: C.vermillion, accent3: C.green, accent4: C.orange, accent5: C.sky, accent6: C.pink,
    hlink: C.blue, folHlink: C.muted } };
  pres.defineSlideMaster({
    title: "CONTENT", background: { color: C.white },
    objects: [{ placeholder: { options: { name: "title", type: "title", x: M, y: 0.35, w: W - 2 * M, h: 0.9,
      fontFace: head, fontSize: Z.title, color: C.ink, align: "left", valign: "middle", fit: "none" }, text: "" } }],
    slideNumber: { x: W - M - 0.6, y: 6.95, w: 0.6, h: 0.3, fontFace: body, fontSize: 12, color: C.muted, align: "right" },
  });
  pres.defineSlideMaster({
    title: "TITLE", background: { color: C.white },
    objects: [{ placeholder: { options: { name: "title", type: "title", x: M, y: 2.1, w: W - 2 * M, h: 1.3,
      fontFace: head, fontSize: Z.title + 8, color: C.ink, align: "left", valign: "bottom", fit: "none" }, text: "" } }],
  });

  const D = { pres, C, Z, lang, fonts: { head, body }, W, H, M, fmt: (n, d) => fmtNumber(n, lang, d) };

  D.text = (slide, str, o = {}) => {
    const base = { fontFace: o.head ? head : body, fontSize: o.size || Z.body, color: o.color || C.ink,
      bold: !!o.bold, italic: !!o.italic };
    slide.addText(runs(str, base), { x: o.x, y: o.y, w: o.w, h: o.h, align: o.align || "left", valign: o.valign || "top",
      margin: o.margin == null ? 0 : o.margin, paraSpaceAfter: o.gap == null ? 6 : o.gap, isTextBox: true, fit: "none",
      objectName: o.name });
  };

  D.titleSlide = ({ title: t, lines = [] }) => {
    const s = pres.addSlide({ masterName: "TITLE" });
    s.addText(t, { placeholder: "title" });
    if (lines.length) D.text(s, lines.join("\n"), { x: M, y: 3.6, w: W - 2 * M, h: 1.6, size: Z.small + 2, color: C.muted });
    return s;
  };

  D.slide = (t) => {
    const s = pres.addSlide({ masterName: "CONTENT" });
    s.addText(t, { placeholder: "title" });
    return s;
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
      slide.addShape(pres.shapes.RECTANGLE, { x: bx, y: by, w: cw, h: ch, fill: { color: o.fill || C.card },
        line: { color: o.fill || C.card, width: 0 } });
      const label = { text: it.label, options: { fontFace: head, fontSize: Z.label, color: C.blue, breakLine: true } };
      slide.addText([label, ...runs(it.body, { fontFace: body, fontSize: Z.body, color: C.ink })], {
        x: bx + 0.25, y: by + 0.2, w: cw - 0.5, h: ch - 0.4, valign: "top", paraSpaceAfter: 6, isTextBox: true,
        margin: 0, fit: "none" });
    });
  };

  // Big number with its comparator; a KPI without a comparator is an orphan metric, so it throws.
  D.kpi = (slide, { value, label, comparator, x, y, w = 3.6, h = 2.2 }) => {
    if (!comparator) throw new Error(`kit.kpi("${label}"): add a comparator (baseline, period, target, or n)`);
    slide.addShape(pres.shapes.RECTANGLE, { x, y, w, h, fill: { color: C.card }, line: { color: C.card, width: 0 } });
    D.text(slide, value, { x: x + 0.25, y: y + 0.15, w: w - 0.5, h: h * 0.45, size: Z.kpi, head: true, color: C.blue, valign: "bottom" });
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
      chartColors: values.map((_, i) => (i === o.highlight ? C.blue : C.gray)),
      valAxisMinVal: 0, valAxisMaxVal: max, valAxisHidden: true, valGridLine: { style: "none" }, catGridLine: { style: "none" },
      catAxisLabelFontFace: body, catAxisLabelFontSize: Z.body, catAxisLabelColor: C.muted, catAxisLineShow: true,
      catAxisLineColor: C.gray, showValue: false, showLegend: false, showTitle: false,
    });
    const px = x + L.x * w, py = y + L.y * h, pw = L.w * w, ph = L.h * h, slot = pw / values.length;
    values.forEach((v, i) => {
      const top = py + ph * (1 - v / max);
      slide.addText(D.fmt(v), { x: px + slot * i, y: top - 0.45, w: slot, h: 0.4, align: "center", valign: "bottom",
        fontFace: i === o.highlight ? head : body, fontSize: Z.body, color: C.ink, isTextBox: true, margin: 0 });
    });
    if (o.unit) D.text(slide, o.unit, { x, y: y - 0.05, w, h: 0.35, size: Z.small, color: C.muted });
    if (o.average) {
      const avg = typeof o.average === "number" ? o.average : values.reduce((a, b) => a + b, 0) / values.length;
      const ay = py + ph * (1 - avg / max);
      slide.addShape(pres.shapes.LINE, { x: px, y: ay, w: pw, h: 0, line: { color: C.muted, width: 1.25, dashType: "dash" } });
      D.text(slide, `${o.averageLabel || (lang === "en" ? "average" : "rata-rata")} ${D.fmt(Math.round(avg))}`,
        { x: px + pw - 4.0, y: ay - 0.4, w: 4.0, h: 0.36, size: Z.small, color: C.muted, align: "right" });
    }
    (o.events || []).forEach((ev) => {
      const ex = px + slot * (ev.index + 0.5);
      slide.addShape(pres.shapes.LINE, { x: ex, y: py, w: 0, h: ph, line: { color: C.vermillion, width: 1.5, dashType: "dash" } });
      D.text(slide, ev.label, { x: ex - 1.6, y: y + h - 0.45, w: 3.2, h: 0.4, size: Z.small, color: C.vermillion, align: "center" });
    });
  };

  // Horizontal timeline: a rule, one dot and date per event, a labeled block under each.
  D.timeline = (slide, events, o = {}) => {
    const x = o.x == null ? M : o.x, y = o.y == null ? 1.6 : o.y, w = o.w || W - 2 * M, h = o.h || 4.9, gap = 0.25;
    const cw = (w - gap * (events.length - 1)) / events.length;
    // date above the rule, dot centered on it, block below: the rule never crosses text
    const ruleY = y + 0.7;
    slide.addShape(pres.shapes.LINE, { x, y: ruleY, w, h: 0, line: { color: C.gray, width: 2 } });
    events.forEach((ev, i) => {
      const bx = x + i * (cw + gap);
      D.text(slide, ev.when, { x: bx, y, w: cw, h: 0.5, size: Z.label + 4, head: true, color: C.blue, valign: "bottom" });
      slide.addShape(pres.shapes.OVAL, { x: bx, y: ruleY - 0.13, w: 0.26, h: 0.26, fill: { color: C.blue }, line: { color: C.blue, width: 0 } });
    });
    D.blocks(slide, events.map((e) => ({ label: e.label, body: e.body })), { x, y: y + 1.0, w, h: h - 1.0, cols: events.length, gap });
  };

  // Source line under the evidence, bottom left. Prefixed "Sumber:" / "Source:" when missing.
  D.source = (slide, str) => {
    const pre = lang === "en" ? "Source: " : "Sumber: ";
    const t = /^(sumber|source|data)\s*:/i.test(str) ? str : pre + str;
    D.text(slide, t, { x: M, y: 6.95, w: W - 2 * M - 0.8, h: 0.3, size: Z.source, color: C.muted, valign: "middle", name: "Source" });
  };

  // Optional bottom takeaway band: one checkable sentence, max 20 words, with a number or mechanism.
  D.takeaway = (slide, str, o = {}) => {
    const n = wordCount(str);
    if (n > 20) console.warn(`kit.takeaway: ${n} words (max 20): ${str}`);
    if (!/\d/.test(str)) console.warn(`kit.takeaway: no number; add the figure that makes it checkable: ${str}`);
    const y = o.y == null ? 6.05 : o.y;
    slide.addShape(pres.shapes.RECTANGLE, { x: M, y, w: W - 2 * M, h: 0.7, fill: { color: C.blue }, line: { color: C.blue, width: 0 } });
    D.text(slide, str, { x: M + 0.3, y, w: W - 2 * M - 0.6, h: 0.7, size: Z.body, bold: true, color: C.white,
      valign: "middle", name: "Takeaway" });
  };

  // Write, apply the theme colors, and drop ZIP folder entries (OneDrive and SharePoint reject them).
  D.save = async (file) => {
    await pres.writeFile({ fileName: file });
    await applyTheme(file, THEME);
    let JSZip;
    try { JSZip = require(require.resolve("jszip", { paths: [require.resolve("pptxgenjs")] })); } catch { return file; }
    const zip = await JSZip.loadAsync(fs.readFileSync(file));
    const dirs = Object.keys(zip.files).filter((n) => zip.files[n].dir);
    if (dirs.length) {
      // delete the folder entries only; zip.remove() on a folder would also drop the files inside it
      dirs.forEach((n) => { delete zip.files[n]; });
      fs.writeFileSync(file, await zip.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
    }
    return file;
  };
  return D;
}

module.exports = { newDeck, fmtNumber, REGISTERS, SIZES, COLORS: C };
