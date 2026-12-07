"""Book 1: Large Print Christmas Word Search for Adults & Seniors (8.5 x 11)."""
from reportlab.lib.units import inch
import art
from common import Book, copyright_page, IMPRINT
from themes import ADULT_THEMES
from wordsearch import WordSearch

TITLE = "Large Print Christmas Word Search for Adults & Seniors"
SUBTITLE = "50 Festive Holiday Puzzles with Big, Easy-to-Read Letters"


def title_page(b):
    c = b.c
    l, r, t, bt = b.box()
    art.holly(c, b.cx, t - 0.6 * inch, 40, line=True)
    b.title("Large Print", t - 1.9 * inch, 34)
    b.title("Christmas", t - 2.6 * inch, 52)
    b.title("Word Search", t - 3.3 * inch, 40)
    b.title("for Adults & Seniors", t - 3.95 * inch, 24, font="Serif-Italic")
    b.wrap(SUBTITLE, l, t - 4.8 * inch, r - l, size=16, center=True)
    art.tree(c, b.cx, bt + 1.3 * inch, 2.4 * inch, 3.0 * inch, line=True, lw=1.5)
    b.title(IMPRINT, bt + 0.4 * inch, 13, font="Serif")
    b.end_page(number=False)


def howto_page(b):
    l, r, t, bt = b.box()
    b.title("How to Play", t - 0.6 * inch, 30)
    text = (
        "Each puzzle hides a list of Christmas words inside a grid of letters. "
        "Words can run forwards, backwards, up, down, or diagonally, and some letters "
        "are shared between words.\n\n"
        "When a word appears with a space in the list (like SILENT NIGHT), the space is "
        "left out in the grid (SILENTNIGHT).\n\n"
        "Circle each word as you find it and cross it off the list. Take your time, "
        "pour a cup of cocoa, and enjoy the season.\n\n"
        "All answers are at the back of the book.\n\n"
        "Wishing you a very Merry Christmas!"
    )
    b.wrap(text, l + 0.4 * inch, t - 1.4 * inch, r - l - 0.8 * inch, size=17, leading=25)
    art.candy_cane(b.c, b.cx - 1.2 * inch, bt + 0.6 * inch, 2.0 * inch, line=True, lw=1.5)
    art.ornament(b.c, b.cx + 0.6 * inch, bt + 1.3 * inch, 0.7 * inch, line=True, lw=1.5)
    b.end_page()


def puzzle_page(b, n, ws):
    c = b.c
    l, r, t, bt = b.box()
    c.setFont("Sans-Bold", 13)
    c.setFillGray(0.35)
    c.drawCentredString(b.cx, t - 0.1 * inch, f"PUZZLE {n}")
    c.setFillGray(0)
    b.title(ws.title, t - 0.55 * inch, 28)
    art.snowflake(c, l + 0.3 * inch, t - 0.2 * inch, 13, color=art.black, lw=1.2)
    art.snowflake(c, r - 0.3 * inch, t - 0.2 * inch, 13, color=art.black, lw=1.2)
    cell = 0.44 * inch
    gw = cell * ws.size
    ws.draw_grid(c, b.cx - gw / 2, t - 0.95 * inch, cell, fsize=21)
    # word list
    y0 = t - 0.95 * inch - gw - 0.55 * inch
    words = ws.words
    cols = 3
    rows = (len(words) + cols - 1) // cols
    colw = (r - l) / cols
    c.setFont("Sans", 14.5)
    for i, w in enumerate(sorted(words)):
        col, row = i // rows, i % rows
        x = l + col * colw + 0.25 * inch
        y = y0 - row * 0.3 * inch
        c.rect(x - 0.2 * inch, y - 1, 9, 9, stroke=1, fill=0)
        c.drawString(x, y, w)
    b.end_page()


def solution_page(b, items):
    c = b.c
    l, r, t, bt = b.box()
    b.title("Solutions", t - 0.3 * inch, 22)
    cell = 0.205 * inch
    gw = cell * 15
    xs = [l + (r - l) / 4 - gw / 2, l + 3 * (r - l) / 4 - gw / 2]
    ys = [t - 0.9 * inch, t - 0.9 * inch - gw - 0.85 * inch]
    for k, (n, ws) in enumerate(items):
        x, y = xs[k % 2], ys[k // 2]
        c.setFont("Sans-Bold", 11)
        c.drawCentredString(x + gw / 2, y + 0.12 * inch, f"Puzzle {n}: {ws.title}")
        ws.draw_grid(c, x, y - 0.1 * inch, cell, fsize=9.5, solution=True)
    b.end_page()


def notes_filler(b):
    l, r, t, bt = b.box()
    b.title("Notes", t - 0.5 * inch, 24)
    c = b.c
    c.setStrokeGray(0.6)
    y = t - 1.2 * inch
    while y > bt + 0.3 * inch:
        c.line(l + 0.2 * inch, y, r - 0.2 * inch, y)
        y -= 0.4 * inch
    c.setStrokeGray(0)


def build(path):
    puzzles = [WordSearch(name, words, size=15, seed=100 + i,
                          weights=[6, 6, 4, 3, 2, 2, 1, 1])
               for i, (name, words) in enumerate(ADULT_THEMES)]
    b = Book(path, TITLE)
    title_page(b)
    copyright_page(b, "Puzzles and illustrations are original works created for this book.")
    howto_page(b)
    for i, ws in enumerate(puzzles, 1):
        puzzle_page(b, i, ws)
    numbered = list(enumerate(puzzles, 1))
    for k in range(0, len(numbered), 4):
        solution_page(b, numbered[k:k + 4])
    pages = b.finish(notes_filler)
    return pages, len(puzzles)


if __name__ == "__main__":
    print(build("../output/1-large-print-christmas-word-search/interior.pdf"))
