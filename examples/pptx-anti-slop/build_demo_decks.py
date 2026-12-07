#!/usr/bin/env python3
"""Generate paired before-slop.pptx and after-antislop.pptx demonstration decks."""
from pathlib import Path
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_AUTO_SIZE, PP_ALIGN
from pptx.util import Inches, Pt

OUT_DIR = Path(__file__).resolve().parent


INK = RGBColor(0x1A, 0x1A, 0x1A)


def _style_box(box, text: str, size: int, bold: bool = False, color: RGBColor = INK,
               font_name: str = "Calibri") -> None:
    tf = box.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.text = text
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    for run in p.runs:
        run.font.name = font_name
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color


def build_before_slop(out_path: Path) -> None:
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]

    # Cover slide (structural slide 1)
    s0 = prs.slides.add_slide(blank)
    bg0 = s0.background.fill
    bg0.solid()
    bg0.fore_color.rgb = RGBColor(0x1E, 0x10, 0x4E)
    _style_box(s0.shapes.add_textbox(Inches(0.8), Inches(2.5), Inches(11.5), Inches(1.2)),
               "Next-Gen AI Security Platform ✨", 44, bold=True, color=RGBColor(0xF0, 0xAB, 0xFC))
    _style_box(s0.shapes.add_textbox(Inches(0.8), Inches(3.8), Inches(11.5), Inches(0.8)),
               "A Comprehensive Deep Dive Into Our Cutting-Edge Solution", 20, color=RGBColor(0xC4, 0xB5, 0xFD))

    # Core slide 2: classic AI-slop deck
    s1 = prs.slides.add_slide(prs.slide_layouts[1])
    bg1 = s1.background.fill
    bg1.solid()
    bg1.fore_color.rgb = RGBColor(0xF5, 0xF5, 0xDC)  # generic cream default

    title_shape = s1.shapes.title
    title_shape.left, title_shape.top = Inches(0.6), Inches(0.35)
    title_shape.width, title_shape.height = Inches(12.1), Inches(1.0)
    _style_box(title_shape,
               "Our automated encryption pipeline delivers 97.1% faster performance across every endpoint.",
               28, bold=True, color=RGBColor(0x4C, 0x1D, 0x95))

    # Subtitle kicker (explicitly forbidden)
    sub = s1.shapes.add_textbox(Inches(0.6), Inches(1.45), Inches(12.1), Inches(0.55))
    _style_box(sub,
               "It is not just encryption, it is a holistic paradigm shift that seamlessly empowers teams.",
               18, color=RGBColor(0x6D, 0x28, 0xD9))

    # Bullet wall in body placeholder
    body = s1.placeholders[1]
    body.left, body.top = Inches(0.6), Inches(2.15)
    body.width, body.height = Inches(12.1), Inches(4.5)
    tf = body.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    bullets = [
        "🚀 Fast, secure, and scalable architecture built for the modern digital landscape.",
        "✨ Seamlessly unlocks full potential across cloud and edge environments.",
        "🔒 Robust end-to-end cryptographic safeguards keep latency low.",
        "💡 Plays a crucial role in optimizing operational efficiency.",
        "🔥 Delivers 97.1% reliability without compromising developer ergonomics!",
    ]
    tf.text = bullets[0]
    for b in bullets[1:]:
        p = tf.add_paragraph()
        p.text = b
    for p in tf.paragraphs:
        p.space_after = Pt(10)
        for run in p.runs:
            run.font.name = "Calibri"
            run.font.size = Pt(18)
            run.font.color.rgb = RGBColor(0x2E, 0x10, 0x65)

    prs.save(str(out_path))


def build_after_antislop(out_path: Path) -> None:
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    title_only = prs.slide_layouts[5]
    blank = prs.slide_layouts[6]

    ink = RGBColor(0x1A, 0x1A, 0x1A)
    muted = RGBColor(0x59, 0x59, 0x59)
    blue = RGBColor(0x00, 0x72, 0xB2)
    tint = RGBColor(0xF3, 0xF6, 0xFA)
    line_gray = RGBColor(0xD9, 0xDD, 0xE3)

    # Cover slide (structural slide 1)
    s0 = prs.slides.add_slide(blank)
    _style_box(s0.shapes.add_textbox(Inches(0.6), Inches(0.6), Inches(12.1), Inches(0.4)),
               "Gateway Cryptography Benchmark", 16, bold=True, color=blue)
    _style_box(s0.shapes.add_textbox(Inches(0.6), Inches(2.4), Inches(12.1), Inches(1.4)),
               "Authenticated Encryption Latency on Edge Nodes", 40, bold=True, color=ink)
    _style_box(s0.shapes.add_textbox(Inches(0.6), Inches(3.9), Inches(12.1), Inches(0.6)),
               "1 MB payload comparison across three OpenSSL 3.0 modes", 20, color=muted)

    # Core slide 2: clean anti-slop slide (no subtitle, native highlighted chart, labeled blocks, full notes)
    s1 = prs.slides.add_slide(title_only)
    _style_box(s1.shapes.add_textbox(Inches(0.6), Inches(0.22), Inches(12.1), Inches(0.3)),
               "Experimental Results", 14, bold=True, color=blue)

    t = s1.shapes.title
    t.left, t.top = Inches(0.6), Inches(0.55)
    t.width, t.height = Inches(12.1), Inches(0.8)
    _style_box(t, "Encryption Latency: AES-GCM vs. AES-CBC", 34, bold=True, color=ink)

    # Native horizontal bar chart (highlighted series last -> sits at top of bar chart)
    chart_data = CategoryChartData()
    chart_data.categories = ["ChaCha20-Poly1305", "AES-256-CBC + HMAC", "AES-256-GCM (ARMv8)"]
    chart_data.add_series("Mean time (ms)", (64.2, 99.3, 38.0))
    chart_frame = s1.shapes.add_chart(
        XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.6), Inches(1.65), Inches(7.3), Inches(4.8), chart_data
    )
    chart = chart_frame.chart
    chart.has_legend = False
    chart.has_title = False
    plot = chart.plots[0]
    plot.has_data_labels = True
    plot.gap_width = 75
    dl = plot.data_labels
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.number_format = '0.0" ms"'
    dl.font.name = "Calibri"
    dl.font.size = Pt(18)
    dl.font.bold = True
    dl.font.color.rgb = ink

    series = plot.series[0]
    for idx, color in enumerate((RGBColor(0x99, 0x99, 0x99), RGBColor(0x99, 0x99, 0x99), blue)):
        pt = series.points[idx]
        pt.format.fill.solid()
        pt.format.fill.fore_color.rgb = color

    cat_ax = chart.category_axis
    cat_ax.tick_labels.font.name = "Calibri"
    cat_ax.tick_labels.font.size = Pt(18)
    cat_ax.tick_labels.font.color.rgb = ink
    cat_ax.has_major_gridlines = False
    val_ax = chart.value_axis
    val_ax.maximum_scale = 120.0
    val_ax.minimum_scale = 0.0
    val_ax.tick_labels.font.name = "Calibri"
    val_ax.tick_labels.font.size = Pt(16)
    val_ax.tick_labels.font.color.rgb = muted
    val_ax.has_major_gridlines = True
    val_ax.major_gridlines.format.line.color.rgb = line_gray

    # Right column: 2 concise labeled explanation blocks (spacing + subtle tint, no bullet wall)
    blocks = [
        ("Primary Finding",
         "AES-256-GCM finishes 1 MB in 38.0 ms (95% CI 36.5-39.5), running 2.6x faster than AES-CBC at 99.3 ms (Welch t(40) = 34.0, p < 0.001).",
         Inches(1.70), Inches(2.20)),
        ("Boundary Condition",
         "Speedup requires hardware crypto extensions. Without ARMv8 CE instructions, ChaCha20-Poly1305 leads at 64.2 ms across all payload sizes.",
         Inches(4.15), Inches(2.20)),
    ]
    for label, desc, top, height in blocks:
        panel = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.25), top, Inches(4.45), height)
        panel.shadow.inherit = False
        for el in panel._element.iter():
            if el.tag.endswith("effectRef"):
                el.set("idx", "0")
        panel.fill.solid()
        panel.fill.fore_color.rgb = tint
        panel.line.color.rgb = line_gray
        panel.line.width = Pt(0.75)
        panel.adjustments[0] = 0.04
        _style_box(s1.shapes.add_textbox(Inches(8.5), top + Inches(0.22), Inches(3.95), Inches(0.4)),
                   label, 20, bold=True, color=blue)
        _style_box(s1.shapes.add_textbox(Inches(8.5), top + Inches(0.70), Inches(3.95), height - Inches(0.85)),
                   desc, 18, color=ink)

    # Footer source + slide number
    _style_box(s1.shapes.add_textbox(Inches(0.6), Inches(6.92), Inches(10.5), Inches(0.35)),
               "Source: Raspberry Pi 4 (1.5 GHz, OpenSSL 3.0), n = 30 runs per mode", 13, color=muted)
    num_box = s1.shapes.add_textbox(Inches(11.9), Inches(6.92), Inches(0.8), Inches(0.35))
    _style_box(num_box, "2", 13, color=muted)
    num_box.text_frame.paragraphs[0].alignment = PP_ALIGN.RIGHT

    notes = (
        "AES-256-GCM cuts one-megabyte gateway encryption latency by more than half compared with AES-CBC. "
        "Look at the top blue bar on the horizontal chart: GCM completes in 38.0 milliseconds with a tight "
        "95 percent confidence interval from 36.5 to 39.5 milliseconds, whereas AES-CBC paired with HMAC-SHA256 "
        "requires 99.3 milliseconds across 30 repeated benchmark runs on the Raspberry Pi 4 testbed at 1.5 GHz. "
        "Welch t-testing confirms that this 2.6x speedup is statistically significant with p below 0.001 and "
        "a large effect size of d equals 8.8. That gain comes directly from ARMv8 cryptographic extensions: "
        "hardware AES and polynomial multiplication execute both confidentiality and GHASH tag computation in "
        "pipelined instructions instead of two sequential passes over the memory buffer. "
        "Before choosing GCM as the cluster default, check the boundary condition in the bottom card. "
        "Hardware acceleration is mandatory for this advantage. On legacy edge nodes lacking ARMv8 crypto "
        "instructions, software GHASH becomes a bottleneck and ChaCha20-Poly1305 at 64.2 milliseconds becomes "
        "the faster, more predictable fallback across all payload sizes. Notice also that all measurements here "
        "used single-thread OpenSSL 3.0 buffers without concurrent TLS handshakes. Next, we examine how payload "
        "fragmentation below 256 bytes changes per-packet overhead and framing efficiency on microcontrollers."
    )
    s1.notes_slide.notes_text_frame.text = notes
    prs.save(str(out_path))


if __name__ == "__main__":
    build_before_slop(OUT_DIR / "before-slop.pptx")
    build_after_antislop(OUT_DIR / "after-antislop.pptx")
    print("Generated demo decks in", OUT_DIR)
