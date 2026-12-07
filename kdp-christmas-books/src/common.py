"""Shared page/canvas helpers for KDP print-ready interiors (no bleed)."""
import os
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

# Change this to your own pen name / imprint, then re-run build.py
IMPRINT = "Evergreen Hearth Books"
YEAR = 2026

FONTS = {
    "Sans": "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "Sans-Bold": "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "Serif": "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    "Serif-Bold": "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    "Serif-Italic": "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
    "Serif-BoldItalic": "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf",
    "Mono-Bold": "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
}
_registered = False


def register_fonts():
    global _registered
    if _registered:
        return
    for name, path in FONTS.items():
        pdfmetrics.registerFont(TTFont(name, path))  # TTFs are embedded (KDP requirement)
    _registered = True


class Book:
    """Wraps a reportlab canvas, tracks page numbers and mirrored KDP margins."""

    def __init__(self, path, title, w=8.5 * inch, h=11 * inch):
        register_fonts()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.path = path
        self.w, self.h = w, h
        self.c = canvas.Canvas(path, pagesize=(w, h), initialFontName="Sans", initialFontSize=12)
        self.c.setTitle(title)
        self.c.setAuthor(IMPRINT)
        self.page = 1  # page currently being drawn

    # KDP minimum: inside (gutter) 0.375in for 24-150 pages, outside 0.25in.
    # We use generous margins so nothing is ever near the trim.
    def box(self):
        inside, outside, top, bottom = 0.75 * inch, 0.55 * inch, 0.6 * inch, 0.65 * inch
        if self.page % 2 == 1:  # right-hand (recto) page: gutter on the left
            left, right = inside, self.w - outside
        else:
            left, right = outside, self.w - inside
        return left, right, self.h - top, bottom

    @property
    def cx(self):
        l, r, _, _ = self.box()
        return (l + r) / 2

    def end_page(self, number=True):
        if number:
            self.c.setFont("Sans", 10)
            self.c.setFillGray(0.35)
            self.c.drawCentredString(self.cx, 0.38 * inch, str(self.page))
            self.c.setFillGray(0)
        self.c.showPage()
        self.page += 1

    def finish(self, filler=None):
        """Pad to an even page count (KDP prefers even) and save. Returns page count."""
        if (self.page - 1) % 2 == 1:
            if filler:
                filler(self)
            self.end_page(number=False)
        self.c.save()
        return self.page - 1

    # ---------- text helpers ----------
    def title(self, text, y, size=28, font="Serif-Bold", gray=0):
        self.c.setFont(font, size)
        self.c.setFillGray(gray)
        self.c.drawCentredString(self.cx, y, text)
        self.c.setFillGray(0)

    def wrap(self, text, x, y, width, font="Serif", size=13, leading=None, center=False):
        """Simple word-wrap. Returns the y below the last line."""
        leading = leading or size * 1.35
        self.c.setFont(font, size)
        for para in text.split("\n"):
            words, line = para.split(), ""
            if not words:
                y -= leading
                continue
            for w in words:
                trial = (line + " " + w).strip()
                if pdfmetrics.stringWidth(trial, font, size) > width and line:
                    self._line(line, x, y, width, center)
                    y -= leading
                    line = w
                else:
                    line = trial
            if line:
                self._line(line, x, y, width, center)
                y -= leading
        return y

    def _line(self, s, x, y, width, center):
        if center:
            self.c.drawCentredString(x + width / 2, y, s)
        else:
            self.c.drawString(x, y, s)


def copyright_page(book, extra=""):
    l, r, t, b = book.box()
    c = book.c
    y = b + 2.6 * inch
    text = (
        f"Copyright © {YEAR} {IMPRINT}. All rights reserved.\n\n"
        "No part of this book may be reproduced, stored, or transmitted in any form "
        "without written permission from the publisher, except for personal, "
        "non-commercial use by the purchaser.\n\n" + extra
    )
    book.wrap(text, l + 0.5 * inch, y, r - l - inch, font="Serif", size=11)
    book.end_page(number=False)
