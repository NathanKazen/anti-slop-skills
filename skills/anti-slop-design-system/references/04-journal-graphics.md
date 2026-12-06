# 04 · Journal Figures, Academic Manuscripts & Technical Diagrams

Read after `00` for print or PDF manuscript graphics: IEEE/Springer/Elsevier journal figures, thesis diagrams, architecture schematics, PRISMA/CONSORT flowcharts, and statistical evaluation plots.

## Contents

1. Publication specifications
2. Choosing chart encoding from data shape
3. Direct annotations, colorblind-safe palettes & grayscale resilience
4. Technical diagrams, PRISMA, and CONSORT math checks
5. Statistics and uncertainty reporting
6. Self-contained captions (Gopen-Swan)
7. Stack templates (Matplotlib, TikZ, draw.io, Mermaid)
8. Verification and checklist

---

## 1. Publication Specifications

| Aspect | Rule |
|---|---|
| Format | Vector PDF, SVG, or EPS. Raster strictly for photos/screenshots (`>= 300 dpi`; `>= 600 dpi` for unavoidable line art). |
| Width | Measure target template: IEEE 1-col `88.9 mm` (`3.5 in`), 2-col `181 mm`; Elsevier `90 / 140 / 190 mm`; Springer `84 / 174 mm`. Or print `\the\columnwidth` in LaTeX. |
| Font size | `>= 10 pt` **at final print dimensions**. Generate figures at target column width so LaTeX scaling does not shrink labels. |
| Font family | Match manuscript class (`06` §3): Times-like for IEEE, Linux Libertine/Biolinum for ACM `acmart`. Embed fonts (`Type 42` / TrueType). |
| Strokes | Data lines `1.0 pt`; axis spines `0.6 pt`; avoid strokes `< 0.5 pt`. |
| Background | Pure white (`#FFFFFF`); black ink (`#000000`) for axes and text. |
| Fills & Palette | Low saturation (`12-20%` tint in TikZ; `alpha 0.15-0.25` in Matplotlib). Okabe-Ito or ColorBrewer plus distinct dash/marker patterns. |

Okabe-Ito hex palette: orange `#E69F00`, sky `#56B4E9`, bluish green `#009E73`, yellow `#F0E442`, blue `#0072B2`, vermillion `#D55E00`, reddish purple `#CC79A7`, black `#000000`. Keep yellow and orange off text labels over white.

## 2. Choosing Chart Form From Data Shape

Select the highest-accuracy perceptual encoding (`00` §1.3):

| Analytical Question | Primary Chart | Avoid |
|---|---|---|
| Compare values across categories | Dot plot, bar chart starting at zero | Pie chart, 3D bars |
| Compare distributions across groups | Raw points + mean/median + 95% CI; box/violin + jitter if large `n` | Bar + error bar alone (hides distribution shape) |
| Two-condition shift (before -> after) | Slope chart, paired dot plot | Side-by-side pies |
| Trend over time | Line chart + CI ribbon | Stacked area for > 3 series |
| Two-variable correlation | Scatter + regression fit + CI band | Unmotivated bubble charts |
| Part-to-whole | Stacked bar (<= 5 parts), or single proportional bar | Multi-segment pie/donut |
| Matrix (confusion / correlation) | Annotated heatmap with sequential colormap (`viridis`/`cividis`) | Rainbow / `jet` colormaps |
| Multi-metric x multi-model | Structured table or small multiples | Radar / spider charts |

Prohibited without explicit written justification: pie charts, multi-segment donuts, radar charts, 3D effects, dual y-axes, `jet`/rainbow maps, and non-zero-baseline bar charts.

## 3. Direct Annotations & Grayscale Resilience

- Anchor series labels and key metrics directly at line ends or above bar groups; omit separate legends for <= 3 series.
- Include units on every axis (`1 MB Encryption Time (ms)`).
- Report `n` on category labels or in captions.
- Distinguish series with **both color AND line dash or marker shape** so black-and-white printouts remain unambiguous.
- Use minimal or y-only light gray gridlines; drop top and right spines.

## 4. Technical Diagrams, PRISMA & CONSORT

**Architecture & flow diagrams:**
- Consistent reading direction: left -> right or top -> bottom.
- Consistent semantic shapes: rectangle = process, cylinder = storage, diamond = decision, rounded box = external actor.
- Label every arrow with what flows (`packet + MAC tag`, `key`, `rejected`).
- Orthogonal routing with zero crossing lines; max ~12 nodes per 1-column figure; <= 6 words inside boxes.

**PRISMA 2020 & CONSORT arithmetic check:** Every split/exclusion must sum strictly back to its parent total before rendering (`identified - duplicates = screened`; `screened - excluded = sought`; `assessed - excluded_reasons_sum = included`).

## 5. Statistics & Uncertainty

- Pair every mean with spread and label the error bar type (`SD` for sample spread, `SE` for mean precision, `95% CI` preferred for comparisons).
- Plot raw data points when `n <= 30` per group.
- Report complete tests (`Welch t(40) = 34.0, p < 0.001, d = 8.8`; exact `p` to 3 decimals, or `p < 0.001`). Note multiple-comparison corrections (Holm, Bonferroni, FDR).

## 6. Self-Contained Captions (Gopen-Swan)

Readers must grasp the figure from its caption without hunting through body prose:
- **Sentence 1 (finding):** `<subject> <verb> <quantified finding> (<test, p, effect size>).`
- **Sentence 2 (protocol):** `<what was measured, units, hardware/dataset, n>.`
- **Sentence 3 (visual key):** `<meaning of markers, colors, and error bars>.`

Example:
> **Fig. 3.** AES-GCM cut 1 MB encryption time to 38.0 ms, down from 99.3 ms with AES-CBC (Welch t(40) = 34.0, p < 0.001, d = 8.8). Measured on Raspberry Pi 4 (1.5 GHz, OpenSSL 3.0) across 30 runs per mode. Points show individual runs; diamonds and vertical bars show means and 95% CIs.

Place figure captions below figures and table captions above tables (IEEE/standard convention).

## 7. Stack Templates

Default to `scientific-visualization` (Matplotlib/Seaborn) and `tikz-academic` (TikZ) or `drawio` MCP. Skip paid AI diagram generators (`scientific-schematics`) unless explicitly requested.

### 7.1 Matplotlib Tested Template

```python
import math
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt

MM = 1 / 25.4
WIDTH_MM = {"ieee_1col": 88.9, "ieee_2col": 181.0, "elsevier_1col": 90.0, "springer_1col": 84.0}
OKABE_ITO = {"blue": "#0072B2", "vermillion": "#D55E00", "green": "#009E73", "gray": "#7F7F7F"}

mpl.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Nimbus Roman", "TeX Gyre Termes", "STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 10, "axes.labelsize": 10, "xtick.labelsize": 10, "ytick.labelsize": 10,
    "axes.linewidth": 0.6, "lines.linewidth": 1.0,
    "axes.spines.top": False, "axes.spines.right": False,
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
    "figure.constrained_layout.use": True,
})

def mean_ci95(x):
    x = np.asarray(x, dtype=float)
    n = x.size
    try:
        from scipy import stats
        t = stats.t.ppf(0.975, n - 1)
    except ImportError:
        t = 2.045 if n == 30 else 1.96
    return x.mean(), t * x.std(ddof=1) / math.sqrt(n)

rng = np.random.default_rng(7)
groups = {"AES-CBC": rng.normal(103, 9, 30), "AES-GCM": rng.normal(38, 4, 30)}
fig, ax = plt.subplots(figsize=(WIDTH_MM["ieee_1col"] * MM, 62 * MM))
for i, (name, vals) in enumerate(groups.items()):
    hl = name == "AES-GCM"
    c = OKABE_ITO["blue"] if hl else OKABE_ITO["gray"]
    ax.scatter(np.full(len(vals), i) + rng.uniform(-0.12, 0.12, len(vals)), vals,
               s=7, color=c, alpha=0.45, linewidths=0, marker="o" if hl else "s")
    m, h = mean_ci95(vals)
    ax.errorbar(i + 0.28, m, yerr=h, fmt="D", color=c, ms=4, capsize=2.5, elinewidth=1.0)
    ax.annotate(f"{m:.1f} ms", xy=(i + 0.28, m), xytext=(6, 0), textcoords="offset points", va="center", color=c)

ax.set_xticks(range(len(groups)))
ax.set_xticklabels([f"{k}\n(n = {len(v)})" for k, v in groups.items()])
ax.set_xlim(-0.5, len(groups) - 0.15)
ax.set_ylabel("1 MB Encryption Time (ms)")
top = max(v.max() for v in groups.values()) * 1.06
ax.plot([0, 0, 1, 1], [top * 0.98, top, top, top * 0.98], color="black", lw=0.6)
ax.text(0.5, top * 1.015, "Welch t(40) = 34.0, p < 0.001, d = 8.8", ha="center", va="bottom")
ax.set_ylim(0, top * 1.14)
fig.savefig("fig_latency.pdf")
fig.savefig("fig_latency.svg")
```

### 7.2 TikZ / 7.3 draw.io & Mermaid

- **TikZ (`standalone` 10 pt):** Match manuscript font (`\usepackage{newtxtext,newtxmath}`), Okabe-Ito low fills (`fill=okBlue!15`), `0.6pt` rules, no `\footnotesize`/`\scriptsize`. Insert at natural scale (`\includegraphics{fig.pdf}`).
- **draw.io:** Export cropped PDF (`drawio --export --format pdf --crop`), matching manuscript font and light fills.
- **Mermaid:** Rapid drafts only (`mmdc --pdfFit`); override default styling via `%%{init: {"theme": "base"}}%%` or redraw final paper diagrams in TikZ/draw.io.

## 8. Verification & Checklist

```bash
pdfinfo fig.pdf
pdffonts fig.pdf
pdftoppm -png -r 150 fig.pdf render/fig
pdftoppm -png -gray -r 150 fig.pdf render/fig-gray
```

Checklist:
- [ ] Chart encoding matches data shape (§2); no prohibited 3D/pie/rainbow charts.
- [ ] Vector PDF/SVG at exact target column width, `>= 10 pt` font, all fonts embedded (`emb = yes`).
- [ ] Direct series labels; axes carry units; `n`, spread type, and test stats reported.
- [ ] Okabe-Ito palette + redundant marker/dash pattern; verified on `-gray` render.
- [ ] Self-contained 3-part caption; passes `audit_slides.py --doc` and Skeptic Pass.
