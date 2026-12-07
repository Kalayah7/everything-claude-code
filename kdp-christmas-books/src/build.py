"""Build every book: interior PDF + full-wrap cover PDF + preview PNGs.

Usage:  cd kdp-christmas-books/src && python3 build.py
"""
import json
import os
import subprocess
from PIL import Image

import book_wordsearch, book_sudoku, book_kids, book_memory, covers

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output")

BOOKS = [
    ("1-large-print-christmas-word-search", book_wordsearch, covers.cover_wordsearch),
    ("2-christmas-sudoku-large-print", book_sudoku, covers.cover_sudoku),
    ("3-christmas-activity-book-kids-4-8", book_kids, covers.cover_kids),
    ("4-family-christmas-memory-book", book_memory, covers.cover_memory),
]


def render_preview(cover_pdf, folder, spine_in):
    """Render the full cover and crop the front panel to a PNG thumbnail."""
    base = os.path.join(folder, "_cover")
    subprocess.run(["pdftoppm", "-png", "-r", "100", "-singlefile", cover_pdf, base], check=True)
    im = Image.open(base + ".png")
    W, H = im.size
    dpi = 100
    bleed = int(0.125 * dpi)
    front_x = int((0.125 + 8.5 + spine_in) * dpi)
    front = im.crop((front_x, bleed, front_x + int(8.5 * dpi), H - bleed))
    front.save(os.path.join(folder, "preview-front-cover.png"))
    im.save(os.path.join(folder, "preview-full-wrap-cover.png"))
    os.remove(base + ".png")


def main():
    summary = []
    for slug, mod, cover_fn in BOOKS:
        folder = os.path.join(OUT, slug)
        os.makedirs(folder, exist_ok=True)
        interior = os.path.join(folder, "interior.pdf")
        res = mod.build(interior)
        pages = res[0] if isinstance(res, tuple) else res
        cover_pdf = os.path.join(folder, "cover.pdf")
        cover_fn(cover_pdf, pages, mod.TITLE)
        spine_in = pages * 0.002252
        render_preview(cover_pdf, folder, spine_in)
        info = {
            "book": slug, "title": mod.TITLE, "subtitle": mod.SUBTITLE, "pages": pages,
            "trim": "8.5 x 11 in", "bleed_interior": "No bleed", "paper": "White, black & white interior",
            "cover_finish": "Matte (or Glossy)",
            "spine_width_in": round(spine_in, 4),
            "cover_size_in": f"{round(0.25 + 17 + spine_in, 4)} x 11.25",
        }
        summary.append(info)
        print(json.dumps(info))
    with open(os.path.join(OUT, "build-summary.json"), "w") as f:
        json.dump(summary, f, indent=2)


if __name__ == "__main__":
    main()
