"""Render a .pptx to one image per slide for visual QA (Windows, macOS, Linux).

Usage:
    python scripts/render_slides.py deck.pptx [outdir] [--dpi 150] [--format png|jpeg] [--gray]

Writes <outdir>/<deck>.pdf and <outdir>/slide-N.<ext>, deletes stale slide images from
an earlier run first, and prints the absolute path of every image (open each one).
Default outdir: render/ next to the deck. --gray also writes gray-N.<ext> for the
black-and-white check. Ends with a font report: fonts the deck asks for versus fonts
in the rendered PDF (pdffonts), with a WARNING for each substituted font.

Local addition (anti-slop pptx): replaces the bash-only rm/pdftoppm recipe so the same
command works in PowerShell.
"""

import argparse
import re
import subprocess
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from office.soffice import find_poppler, run_soffice  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("deck")
    ap.add_argument("outdir", nargs="?")
    ap.add_argument("--dpi", type=int, default=150)
    ap.add_argument("--format", choices=("png", "jpeg"), default="png")
    ap.add_argument("--gray", action="store_true")
    a = ap.parse_args()

    deck = Path(a.deck).resolve()
    if not deck.is_file():
        print(f"error: {deck} not found", file=sys.stderr)
        return 2
    out = Path(a.outdir).resolve() if a.outdir else deck.parent / "render"
    out.mkdir(parents=True, exist_ok=True)
    ext = "jpg" if a.format == "jpeg" else "png"
    for old in list(out.glob(f"slide-*.{ext}")) + list(out.glob(f"gray-*.{ext}")):
        old.unlink()

    pdf = out / f"{deck.stem}.pdf"
    r = run_soffice(["--headless", "--convert-to", "pdf", "--outdir", str(out), str(deck)],
                    capture_output=True, text=True)
    if r.returncode != 0 or not pdf.is_file():
        print("error: PDF conversion failed. " + (r.stderr or r.stdout or "").strip(), file=sys.stderr)
        print("hint: install LibreOffice or set SOFFICE_PATH to soffice(.com)", file=sys.stderr)
        return 1

    pdftoppm = find_poppler("pdftoppm")
    jobs = [("slide", [])] + ([("gray", ["-gray"])] if a.gray else [])
    for prefix, extra in jobs:
        r = subprocess.run([pdftoppm, f"-{a.format}", "-r", str(a.dpi), *extra, str(pdf), str(out / prefix)],
                           capture_output=True, text=True)
        if r.returncode != 0:
            print("error: pdftoppm failed. " + (r.stderr or "").strip(), file=sys.stderr)
            print("hint: install Poppler or set POPPLER_BIN to its bin folder", file=sys.stderr)
            return 1

    def slide_no(p: Path) -> int:
        return int(p.stem.rsplit("-", 1)[1])

    print(f"PDF: {pdf}")
    for prefix, _ in jobs:
        for img in sorted(out.glob(f"{prefix}-*.{ext}"), key=slide_no):
            print(img)
    report_fonts(deck, pdf)
    return 0


def _norm(name: str) -> str:
    return re.sub(r"[^a-z0-9]", "", name.lower())


def requested_fonts(deck: Path) -> set:
    """Latin typefaces the deck asks for: theme major/minor fonts and explicit run fonts."""
    found = set()
    with zipfile.ZipFile(deck) as z:
        for n in z.namelist():
            if re.match(r"ppt/(theme/theme\d+|slides/slide\d+|slideLayouts/slideLayout\d+|slideMasters/slideMaster\d+)\.xml$", n):
                xml = z.read(n).decode("utf-8", "replace")
                for face in re.findall(r'<a:latin\b[^>]*\btypeface="([^"]+)"', xml):
                    if face and not face.startswith("+"):
                        found.add(face)
    return found


def rendered_fonts(pdf: Path) -> set:
    r = subprocess.run([find_poppler("pdffonts"), str(pdf)], capture_output=True, text=True)
    names = set()
    for line in r.stdout.splitlines()[2:]:
        if line.strip():
            base = line.split()[0].split("+")[-1]          # drop the ABCDEF+ subset prefix
            names.add(re.split(r"[-,]", base)[0])           # drop -Bold, ,Italic suffixes
    return names


def report_fonts(deck: Path, pdf: Path) -> None:
    """Warn when a font the deck asks for is not the one LibreOffice rendered (substitution)."""
    try:
        asked, got = requested_fonts(deck), rendered_fonts(pdf)
    except (OSError, zipfile.BadZipFile) as e:
        print(f"font check skipped: {e}")
        return
    got_n = {_norm(g) for g in got}
    missing = sorted(a for a in asked if not any(g.startswith(_norm(a)) or _norm(a).startswith(g) for g in got_n))
    print("FONTS requested: " + (", ".join(sorted(asked)) or "-"))
    print("FONTS rendered : " + (", ".join(sorted(got)) or "-"))
    for m in missing:
        print(f"WARNING font '{m}' is not installed on this render machine and was substituted; "
              "the preview is unreliable for it. Install it, embed it, or pick a font from the PPTX column.")
    if not missing:
        print("FONTS ok: every requested font rendered as itself on this machine. The presenting "
              "computer must have them too (or embed them).")


if __name__ == "__main__":
    sys.exit(main())
