#!/usr/bin/env python3
"""Convert reMarkable SVG page exports into printable PDFs, one PDF per notebook folder.

Usage:
  python3 build_pdfs.py INPUT_DIR OUTPUT_DIR [options]

INPUT_DIR is either a folder of notebook subfolders (each holding "<name> - page N.svg"
files) or a single notebook folder of SVGs. Requires: pymupdf, numpy, pillow
(pip install pymupdf numpy pillow).
"""
import argparse, base64, glob, io, os, re, sys, tempfile
import numpy as np
import pymupdf
from PIL import Image

PAPER = {"letter": (612, 792), "a4": (595.28, 841.89)}  # points

def page_num(path):
    m = re.search(r"(\d+)\.svg$", path)
    return int(m.group(1)) if m else 0

def open_svg(path):
    """Open an SVG as a one-page PDF (vector strokes kept)."""
    return pymupdf.open("pdf", pymupdf.open(path).convert_to_pdf())

def ink_rows(svg_path):
    """Return (bool array of source rows that hold writing or typed text, source width).

    Renders the whole page, template included. Templates are light gray (about 225+),
    so only real ink (pen strokes, or typed text baked into the page image) is darker than 160.
    """
    pix = pymupdf.open(svg_path)[0].get_pixmap(alpha=False)  # white background
    g = np.array(Image.frombytes("RGB", (pix.width, pix.height), pix.samples).convert("L"))
    return (g < 160).any(1), g.shape[1]

def strip_template(svg_text):
    """Whiten the light template lines in the embedded page image; keep dark typed text."""
    def repl(m):
        im = Image.open(io.BytesIO(base64.b64decode(m.group(1)))).convert("L")
        a = np.array(im)
        a[a >= 200] = 255
        buf = io.BytesIO()
        Image.fromarray(a).save(buf, "PNG", optimize=True)
        return "base64," + base64.b64encode(buf.getvalue()).decode() + '"'
    return re.sub(r'base64,([^"]+)"', repl, svg_text, count=1)

def build_notebook(name, files, out_path, a, tmpdir):
    W, H = PAPER[a.paper]
    m = a.margin * 72
    cw, ch = W - 2 * m, H - 2 * m
    out = pymupdf.open()
    per_page = []
    for f in files:
        with open(f) as fh:
            svg = fh.read()
        ink, src_w = ink_rows(f)
        src_h = len(ink)
        rows = np.nonzero(ink)[0]
        if a.trim and len(rows) == 0:
            per_page.append(0)
            continue
        end = min(src_h, rows.max() + 30) if (a.trim and len(rows)) else src_h
        if not a.keep_template:
            svg_for_pdf = os.path.join(tmpdir, "page.svg")
            with open(svg_for_pdf, "w") as fh:
                fh.write(strip_template(svg))
        else:
            svg_for_pdf = f
        src = open_svg(svg_for_pdf)
        sc = src[0].rect.width / src_w  # source px -> source pt

        # Scale: source px per sheet of content height.
        if a.scale == "fit-width":
            chunk = src_w * ch / cw
        elif a.scale == "two-screens":
            chunk = 2 * src_w * 4 / 3  # two 1404x1872 screens tall
        else:  # whole-page
            chunk = max(end, 1)
        chunk = int(chunk)
        draw_w = min(cw, ch * src_w / chunk)  # pt width the source occupies
        k = draw_w / src_w                    # pt per source px
        x0 = m + (cw - draw_w) / 2

        y, n = 0, 0
        while y < end:
            t = y + chunk
            if t >= end:
                t = end
            elif a.breaks == "gaps":
                lo = max(y + chunk - 700, y + chunk // 4)
                for c in range(t, lo, -1):
                    if not ink[c - 8:c + 8].any():
                        t = c
                        break
            if not a.trim or ink[y:t].any():
                pg = out.new_page(width=W, height=H)
                pg.show_pdf_page(pymupdf.Rect(x0, m, x0 + draw_w, m + (t - y) * k), src, 0,
                                 clip=pymupdf.Rect(0, y * sc, src_w * sc, t * sc))
                n += 1
            y = t
        per_page.append(n)
    if out.page_count:
        out.save(out_path, garbage=4, deflate=True)
    return per_page, out.page_count

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input_dir")
    ap.add_argument("output_dir")
    ap.add_argument("--paper", choices=PAPER, default="letter")
    ap.add_argument("--margin", type=float, default=0.5, help="margin in inches (default 0.5)")
    ap.add_argument("--scale", choices=["fit-width", "two-screens", "whole-page"], default="fit-width")
    ap.add_argument("--breaks", choices=["gaps", "fixed"], default="gaps")
    ap.add_argument("--no-trim", dest="trim", action="store_false",
                    help="keep trailing blank space and blank sheets")
    ap.add_argument("--no-template", dest="keep_template", action="store_false",
                    help="drop the page template (ruled lines, grid) and print writing only")
    a = ap.parse_args()

    os.makedirs(a.output_dir, exist_ok=True)
    root = a.input_dir.rstrip("/")
    notebooks = []
    direct = glob.glob(os.path.join(root, "*.svg"))
    if direct:
        notebooks.append((os.path.basename(root), direct))
    for d in sorted(os.listdir(root)):
        p = os.path.join(root, d)
        if os.path.isdir(p) and os.path.abspath(p) != os.path.abspath(a.output_dir):
            svgs = glob.glob(os.path.join(p, "*.svg"))
            if svgs:
                notebooks.append((d, svgs))
    if not notebooks:
        sys.exit("No SVG files found.")
    with tempfile.TemporaryDirectory() as tmp:
        for name, files in notebooks:
            files.sort(key=page_num)
            out_path = os.path.join(a.output_dir, f"{name}.pdf")
            per, total = build_notebook(name, files, out_path, a, tmp)
            blank = [page_num(f) for f, n in zip(files, per) if n == 0]
            msg = f"{name}: {len(files)} pages -> {total} sheets"
            if blank:
                msg += f" (blank pages skipped: {', '.join(map(str, blank))})"
            if not total:
                msg += " (no PDF written)"
            print(msg)

if __name__ == "__main__":
    main()
