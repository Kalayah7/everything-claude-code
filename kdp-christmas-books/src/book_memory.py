"""Book 4: Our Family Christmas Memory Book - a 10-year keepsake journal (8.5 x 11)."""
from reportlab.lib.units import inch
import art
from common import Book, copyright_page, IMPRINT

TITLE = "Our Family Christmas Memory Book"
SUBTITLE = "A 10-Year Keepsake Journal to Record Traditions, Gifts, Recipes & Memories"
YEARS = 10


def lines(b, x0, x1, y_top, y_bot, gap=0.36 * inch):
    c = b.c
    c.saveState()
    c.setStrokeGray(0.6)
    c.setLineWidth(0.8)
    y = y_top
    while y >= y_bot:
        c.line(x0, y, x1, y)
        y -= gap
    c.restoreState()
    return y


def field(b, label, x0, x1, y):
    c = b.c
    c.setFont("Serif-Bold", 13)
    c.drawString(x0, y, label)
    from reportlab.pdfbase.pdfmetrics import stringWidth
    lx = x0 + stringWidth(label, "Serif-Bold", 13) + 6
    c.saveState()
    c.setStrokeGray(0.6)
    c.line(lx, y - 2, x1, y - 2)
    c.restoreState()


def frame_title(b, kicker, title):
    c = b.c
    l, r, t, bt = b.box()
    c.saveState()
    c.setLineWidth(1.2)
    c.roundRect(l, bt, r - l, t - bt, 12)
    c.setLineWidth(0.5)
    c.roundRect(l + 5, bt + 5, r - l - 10, t - bt - 10, 9)
    c.restoreState()
    art.holly(c, l + 0.45 * inch, t - 0.4 * inch, 22, line=True, lw=1)
    art.holly(c, r - 0.45 * inch, t - 0.4 * inch, 22, line=True, lw=1)
    c.setFont("Serif-Italic", 13)
    c.setFillGray(0.4)
    c.drawCentredString(b.cx, t - 0.42 * inch, kicker)
    c.setFillGray(0)
    b.title(title, t - 0.95 * inch, 26, font="Serif-Bold")


def year_pages(b, n):
    c = b.c
    # page A: photo + who/where
    l, r, t, bt = b.box()
    frame_title(b, f"Year {n} of {YEARS}", "Christmas 20____")
    c.saveState()
    c.setDash(5, 4)
    c.setLineWidth(1)
    c.rect(l + 0.8 * inch, t - 5.9 * inch, r - l - 1.6 * inch, 4.5 * inch)
    c.restoreState()
    c.setFont("Serif-Italic", 13)
    c.setFillGray(0.5)
    c.drawCentredString(b.cx, t - 3.7 * inch, "Our Christmas photo")
    c.setFillGray(0)
    y = t - 6.5 * inch
    for label in ("Where we celebrated:", "Who was with us:", "", "The weather was:", "Our tree this year:"):
        if label:
            field(b, label, l + 0.5 * inch, r - 0.5 * inch, y)
        else:
            c.saveState(); c.setStrokeGray(0.6); c.line(l + 0.5 * inch, y - 2, r - 0.5 * inch, y - 2); c.restoreState()
        y -= 0.5 * inch
    b.end_page()
    # page B: memories
    l, r, t, bt = b.box()
    frame_title(b, "Christmas 20____", "This Year's Memories")
    y = t - 1.6 * inch
    for prompt in ("The best gift given:", "The best gift received:", "Our Christmas dinner menu:",
                   "The funniest moment:", "Our favorite song or movie this year:", "Something new we tried:"):
        c.setFont("Serif-Bold", 13)
        c.drawString(l + 0.5 * inch, y, prompt)
        lines(b, l + 0.5 * inch, r - 0.5 * inch, y - 0.38 * inch, y - 0.75 * inch)
        y -= 1.28 * inch
    b.end_page()
    # page C: kids' corner / wish lists table
    l, r, t, bt = b.box()
    frame_title(b, "Christmas 20____", "Wish Lists & Little Ones")
    c.setFont("Serif-Italic", 12)
    c.drawCentredString(b.cx, t - 1.4 * inch, "Record what everyone wished for, and how tall the little ones are this year.")
    cols = ["Name", "Age", "Height", "Wished for...", "Favorite gift"]
    widths = [1.2, 0.55, 0.75, 2.2, 1.8]
    tw = sum(widths) * inch
    x0 = b.cx - tw / 2
    y = t - 1.9 * inch
    rowh = 0.62 * inch
    c.setLineWidth(0.8)
    c.setFont("Serif-Bold", 12)
    x = x0
    for name, w in zip(cols, widths):
        c.drawCentredString(x + w * inch / 2, y - 0.25 * inch, name)
        x += w * inch
    for k in range(12):
        c.line(x0, y - 0.38 * inch - k * rowh, x0 + tw, y - 0.38 * inch - k * rowh)
    x = x0
    for w in widths[:-1]:
        x += w * inch
        c.line(x, y, x, y - 0.38 * inch - 11 * rowh)
    c.roundRect(x0, y - 0.38 * inch - 11 * rowh, tw, 0.38 * inch + 11 * rowh, 6)
    b.end_page()
    # page D: letter to the future
    l, r, t, bt = b.box()
    frame_title(b, "Christmas 20____", "A Note to Our Future Selves")
    lines(b, l + 0.5 * inch, r - 0.5 * inch, t - 1.7 * inch, bt + 2.2 * inch, gap=0.4 * inch)
    field(b, "Ornament of the year:", l + 0.5 * inch, r - 0.5 * inch, bt + 1.55 * inch)
    field(b, "In one word, this Christmas was:", l + 0.5 * inch, r - 0.5 * inch, bt + 1.0 * inch)
    art.star(b.c, b.cx, bt + 0.45 * inch, 11, line=True, lw=1)
    b.end_page()


def build(path):
    b = Book(path, TITLE)
    c = b.c
    l, r, t, bt = b.box()
    art.wreath(c, b.cx, t - 1.6 * inch, 1.0 * inch, line=True, lw=1.6)
    b.title("Our Family", t - 4.4 * inch, 44, font="Serif-Bold")
    b.title("Christmas", t - 5.15 * inch, 56, font="Serif-BoldItalic")
    b.title("Memory Book", t - 5.9 * inch, 44, font="Serif-Bold")
    b.wrap(SUBTITLE, l + 0.6 * inch, t - 6.7 * inch, r - l - 1.2 * inch, size=15, center=True)
    c.setFont("Serif-Italic", 15)
    c.drawCentredString(b.cx, bt + 1.3 * inch, "The ____________________ Family")
    b.title(IMPRINT, bt + 0.4 * inch, 12, font="Serif")
    b.end_page(number=False)
    copyright_page(b, "Designed to be filled in by hand, one Christmas at a time.")
    # how to use
    l, r, t, bt = b.box()
    frame_title(b, "Welcome", "How to Use This Book")
    b.wrap("Every Christmas, set aside a quiet moment (perhaps on Christmas night, or over "
           "leftovers the next morning) to fill in that year's four pages together.\n\n"
           "Tape in a photo, write down who was there and what made everyone laugh, record "
           "the wish lists, and leave a note for your future selves.\n\n"
           "Year after year, this little book will become one of your family's most treasured "
           "traditions, and a gift to the generations who read it after you.\n\n"
           "Merry Christmas, and happy remembering.",
           l + 0.7 * inch, t - 1.8 * inch, r - l - 1.4 * inch, size=16, leading=24)
    art.tree(c, b.cx, bt + 0.5 * inch, 2.0 * inch, 2.6 * inch, line=True, lw=1.4)
    b.end_page()
    # our family
    l, r, t, bt = b.box()
    frame_title(b, "All About Us", "Our Family")
    y = t - 1.7 * inch
    for k in range(10):
        field(b, "Name:", l + 0.5 * inch, b.cx + 0.6 * inch, y)
        field(b, "Birthday:", b.cx + 0.8 * inch, r - 0.5 * inch, y)
        y -= 0.55 * inch
    c.setFont("Serif-Bold", 13)
    c.drawString(l + 0.5 * inch, y - 0.1 * inch, "Our pets:")
    lines(b, l + 0.5 * inch, r - 0.5 * inch, y - 0.55 * inch, bt + 0.4 * inch)
    b.end_page()
    # traditions
    l, r, t, bt = b.box()
    frame_title(b, "Passed Down & Started New", "Our Christmas Traditions")
    lines(b, l + 0.5 * inch, r - 0.5 * inch, t - 1.6 * inch, bt + 0.4 * inch, gap=0.4 * inch)
    b.end_page()
    # recipes
    for k in range(2):
        l, r, t, bt = b.box()
        frame_title(b, "From Our Kitchen", "Family Christmas Recipes")
        for j in range(2):
            y = t - 1.55 * inch - j * 4.2 * inch
            field(b, "Recipe:", l + 0.5 * inch, r - 0.5 * inch, y)
            field(b, "From the kitchen of:", l + 0.5 * inch, r - 0.5 * inch, y - 0.45 * inch)
            c.setFont("Serif-Bold", 12)
            c.drawString(l + 0.5 * inch, y - 0.95 * inch, "Ingredients")
            c.drawString(b.cx + 0.1 * inch, y - 0.95 * inch, "Directions")
            lines(b, l + 0.5 * inch, b.cx - 0.15 * inch, y - 1.3 * inch, y - 3.7 * inch, gap=0.33 * inch)
            lines(b, b.cx + 0.1 * inch, r - 0.5 * inch, y - 1.3 * inch, y - 3.7 * inch, gap=0.33 * inch)
        b.end_page()
    for n in range(1, YEARS + 1):
        year_pages(b, n)

    def last(bb):
        frame_title(bb, "One More Thing", "Notes & Keepsakes")
        l, r, t, bt = bb.box()
        lines(bb, l + 0.5 * inch, r - 0.5 * inch, t - 1.6 * inch, bt + 0.4 * inch, gap=0.4 * inch)
    if (b.page - 1) % 2 == 1:
        last(b)
        b.end_page()
    pages = b.finish()
    return pages


if __name__ == "__main__":
    print(build("../output/4-family-christmas-memory-book/interior.pdf"))
