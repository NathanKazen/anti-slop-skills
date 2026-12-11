// runtime.js - seekable motion runtime for render_video.mjs. No dependencies. See references/10-motion-video.md.
//
// The page builds every animated item with A(); timeline(DUR) then installs window.seek(t), which sets every
// property from t alone. Frames can therefore render in any order and in parallel.
(function () {
  // Eases from measured professional motion: arrivals decelerate, exits accelerate, slams arrive from oversize.
  const E = {
    land: (t) => 1 - Math.pow(1 - t, 3),
    crash: (t) => 1 - Math.pow(1 - t, 5),
    exit: (t) => t * t * t,
    inout: (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
  };
  const cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, p) => a + (b - a) * p;
  const P = (t, t0, d) => cl((t - t0) / d);
  const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

  const items = [], CUES = [], KICKS = [];
  window.CUES = CUES;
  const cam = () => document.getElementById("cam");

  const cue = (t, type, gain = 1) => CUES.push({ t: +Math.max(0, t).toFixed(3), type, gain });
  const kick = (t, a = 8) => KICKS.push({ t, a });
  // Highlighter signature: needs the .mk CSS from template.html.
  const mk = (s) => `<span class="mk" data-t="${esc(s)}"><i>${s}</i></span>`;
  const stroke = (w, k) => `fill="none" stroke="${k}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"`;

  function el(cls, html, x, y, extra = {}) {
    const e = document.createElement("div");
    e.className = "el " + cls;
    e.innerHTML = html;
    Object.assign(e.style, { left: x + "px", top: y + "px" }, extra);
    cam().appendChild(e);
    return e;
  }
  // SVG drawing; paths with class "d" get a dash setup so A(..., {draw}) can draw them in.
  function art(x, y, w, h, inner) {
    const e = el("", `<svg width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" overflow="visible">${inner}</svg>`, x, y,
      { width: w + "px", height: h + "px", transformOrigin: "50% 50%" });
    e.querySelectorAll(".d").forEach((p) => { const L = p.getTotalLength(); p.style.strokeDasharray = L; p.dataset.len = L; });
    return e;
  }
  const txt = (e) => (e.classList.add("txt"), e);

  // A(el, spec): t0 entry start, t1 hard cut, win = earliest visible time (for pre-roll), from = start pose
  // {x, y, s, r, o}, d = entry seconds, ease = land | crash | inout, out = exit pose (null: stays until t1),
  // od = exit seconds (exit is still moving at the cut), draw = [start, seconds, stagger] for .d paths,
  // mk = seconds after t0 when the highlighter sweeps, sfx/sfxAt/gain = sound cue, fx(el, t) = custom per-frame work.
  function A(e, s) {
    const it = Object.assign({ el: e, d: 0.37, ease: "land", from: { y: 60 }, out: { y: -90 }, od: 0.27 }, s);
    items.push(it);
    if (it.sfx) cue(it.t0 + (it.sfxAt ?? 0.05), it.sfx, it.gain ?? 1);
    if (it.mk != null) cue(it.t0 + it.mk, "swipe", 0.7);
    return e;
  }
  function pose(it, t) {
    const st = { x: 0, y: 0, s: 1, r: 0, o: 1 };
    const p = E[it.ease](P(t, it.t0, it.d));
    for (const k in it.from) st[k] = lerp(it.from[k], k === "s" || k === "o" ? 1 : 0, p);
    if (!("o" in it.from)) st.o = cl((t - it.t0) / 0.12);   // opacity only ramps inside a moving entrance
    if (it.out && t >= it.t1 - it.od) {
      const q = E.exit(P(t, it.t1 - it.od, it.od));
      for (const k in it.out) st[k] = lerp(st[k], it.out[k], q);
    }
    return st;
  }
  function apply(it, t) {
    const vis = t >= Math.max(it.t0, it.win ?? it.t0) && t < it.t1;
    it.el.style.display = vis ? "block" : "none";
    if (!vis) return;
    const st = pose(it, t);
    it.el.style.transform = `translate(${st.x}px,${st.y}px) scale(${st.s}) rotate(${st.r}deg)`;
    it.el.style.opacity = st.o;
    if (it.mk != null) {
      const v = E.land(P(t, it.t0 + it.mk, 0.3)).toFixed(4);
      it.el.querySelectorAll(".mk").forEach((m) => m.style.setProperty("--m", v));
    }
    if (it.draw) it.el.querySelectorAll(".d").forEach((p, i) => {
      const q = E.land(P(t, it.draw[0] + i * (it.draw[2] || 0), it.draw[1]));
      p.style.strokeDashoffset = p.dataset.len * (1 - q);
    });
    if (it.fx) it.fx(it.el, t);
  }

  // Stacked headline lines that enter 0.07 s apart; per(i) adds options to line i (for example { mk: 0.5 }).
  function lines(arr, t0, t1, { x = 90, y = 330, step = 104, cls = "h", pre = 0.1, per = () => ({}) } = {}) {
    return arr.map((l, i) => A(txt(el(cls, l, x, y + i * step)),
      Object.assign({ t0: t0 - pre + i * 0.07, t1, win: t0, from: { y: 70 } }, per(i))));
  }

  // timeline(DUR): beat starts T; installs window.DURATION, seek, textBoxes. Camera: slow push inside each beat
  // plus a short shake after kick(); the motif element drifts so no frame is dead.
  function timeline(DUR, { push = 0.028, rise = 14, drift = 14, motif = "motif-layer", period = 64 } = {}) {
    const T = DUR.reduce((a, d) => [...a, a[a.length - 1] + d], [0]);
    window.DURATION = +T[T.length - 1].toFixed(3);
    window.seek = (t) => {
      for (const it of items) apply(it, t);
      const i = Math.max(0, T.findIndex((s, k) => t >= s && t < T[k + 1]));
      const u = P(t, T[i], T[i + 1] - T[i]);
      let kx = 0, ky = 0;
      for (const k of KICKS) {
        const v = t - k.t;
        if (v >= 0 && v < 0.22) { const env = Math.pow(1 - v / 0.22, 2); ky += k.a * env * Math.sin(v * 95); kx += k.a * 0.5 * env * Math.sin(v * 71 + 1); }
      }
      cam().style.transform = `translate(${kx}px,${-rise * u + ky}px) scale(${1 + push * u})`;
      const m = document.getElementById(motif);
      if (m) m.setAttribute("transform", `translate(0 ${-((t * drift) % period)})`);
    };
    // Safe-zone probe: text items that have landed and are not leaving yet, measured by glyph extents.
    window.textBoxes = (t) => items.filter((it) => it.el.classList.contains("txt") && it.el.style.display === "block"
        && t >= it.t0 + it.d && !(it.out && t >= it.t1 - it.od))
      .map((it) => {
        const r = document.createRange(); r.selectNodeContents(it.el); const b = r.getBoundingClientRect();
        return { text: it.el.textContent.trim().slice(0, 40), x: b.x, y: b.y, w: b.width, h: b.height };
      });
    return T;
  }

  window.Motion = { E, cl, lerp, P, esc, el, art, txt, A, lines, cue, kick, mk, stroke, timeline, items, CUES };
})();
