"""Full-wrap KDP paperback covers (back + spine + front, with 0.125in bleed).

KDP spec used:
  width  = bleed + trim_w + spine + trim_w + bleed
  height = bleed + trim_h + bleed
  spine  = page_count * 0.002252in (white paper, black ink)
  Spine text only allowed for 79+ pages -> our books keep the spine plain.
  Barcode: KDP prints it bottom-right of the back cover; we keep a 2.0 x 1.2in area clear.
"""
import random
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, white, Color
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas
import art
from common import register_fonts, IMPRINT

BLEED = 0.125 * inch
TW, TH = 8.5 * inch, 11 * inch
SAFE = 0.375 * inch  # keep text this far inside the trim


def spine_width(pages):
    return pages * 0.002252 * inch


class Cover:
    def __init__(self, path, pages, title):
        register_fonts()
        self.spine = spine_width(pages)
        self.W = 2 * BLEED + 2 * TW + self.spine
        self.H = 2 * BLEED + TH
        self.c = canvas.Canvas(path, pagesize=(self.W, self.H), initialFontName="Sans", initialFontSize=12)
        self.c.setTitle(title + " - Cover")
        self.c.setAuthor(IMPRINT)
        self.back_x0 = BLEED
        self.front_x0 = BLEED + TW + self.spine
        self.y0 = BLEED
        self.pages = pages

    @property
    def fcx(self):
        return self.front_x0 + TW / 2

    @property
    def bcx(self):
        return self.back_x0 + TW / 2

    def fit_text(self, text, cx, y, font, max_size, max_w, color=white, min_size=10):
        size = max_size
        while stringWidth(text, font, size) > max_w and size > min_size:
            size -= 1
        self.c.setFont(font, size)
        self.c.setFillColor(color)
        self.c.drawCentredString(cx, y, text)
        return size

    def shadow_text(self, text, cx, y, font, size, max_w, color=white, shadow=Color(0, 0, 0, alpha=0.35)):
        c = self.c
        s = size
        while stringWidth(text, font, s) > max_w and s > 10:
            s -= 1
        c.setFont(font, s)
        c.setFillColor(shadow)
        c.drawCentredString(cx + s * 0.04, y - s * 0.05, text)
        c.setFillColor(color)
        c.drawCentredString(cx, y, text)
        return s

    def wrap(self, text, x, y, width, font, size, color=white, leading=None, center=False):
        c = self.c
        leading = leading or size * 1.35
        c.setFont(font, size)
        c.setFillColor(color)
        for para in text.split("\n"):
            words, line = para.split(), ""
            if not words:
                y -= leading * 0.6
                continue
            for w in words:
                trial = (line + " " + w).strip()
                if stringWidth(trial, font, size) > width and line:
                    (c.drawCentredString(x + width / 2, y, line) if center else c.drawString(x, y, line))
                    y -= leading
                    line = w
                else:
                    line = trial
            if line:
                (c.drawCentredString(x + width / 2, y, line) if center else c.drawString(x, y, line))
                y -= leading
        return y

    def bullets(self, items, x, y, width, font, size, color=white, bullet_color=art.GOLD):
        c = self.c
        for it in items:
            c.setFillColor(bullet_color)
            art.star(c, x + 6, y + size * 0.33, size * 0.45, bullet_color, False, 0.5, None)
            y = self.wrap(it, x + 20, y, width - 20, font, size, color)
            y -= size * 0.35
        return y

    def badge(self, cx, cy, r, lines, fill=art.GOLD, color=art.DARK_RED):
        c = self.c
        art.draw_parts(c, [art.poly(art.star_pts(cx, cy, r, points=18, inner=0.88))], fill, False, 1, None)
        c.setStrokeColor(color)
        c.setLineWidth(1.2)
        c.circle(cx, cy, r * 0.78, stroke=1, fill=0)
        n = len(lines)
        for i, (txt, font, size) in enumerate(lines):
            c.setFont(font, size)
            c.setFillColor(color)
            c.drawCentredString(cx, cy + (n / 2 - i - 0.75) * size * 1.1, txt)

    def barcode_zone_check(self):
        """Barcode area (bottom right of back cover). Draw a white box so it is always clean."""
        x = self.back_x0 + TW - 0.25 * inch - 2.0 * inch
        y = self.y0 + 0.25 * inch
        self.c.setFillColor(white)
        self.c.rect(x, y, 2.0 * inch, 1.2 * inch, stroke=0, fill=1)

    def bg(self, color):
        self.c.setFillColor(color)
        self.c.rect(0, 0, self.W, self.H, stroke=0, fill=1)

    def gradient(self, top, bottom, x0=0, x1=None, steps=120):
        c = self.c
        x1 = x1 if x1 is not None else self.W
        for i in range(steps):
            t = i / (steps - 1)
            col = Color(top.red + (bottom.red - top.red) * t, top.green + (bottom.green - top.green) * t,
                        top.blue + (bottom.blue - top.blue) * t)
            c.setFillColor(col)
            h = self.H / steps
            c.rect(x0, self.H - (i + 1) * h, x1 - x0, h + 1, stroke=0, fill=1)

    def snow_ground(self, height, seed=1, color=white):
        c = self.c
        rnd = random.Random(seed)
        p = c.beginPath()
        p.moveTo(0, 0)
        p.lineTo(0, height)
        x = 0
        while x < self.W:
            nx = x + rnd.uniform(1.5, 3) * inch
            p.curveTo(x + (nx - x) * 0.3, height + rnd.uniform(-0.25, 0.35) * inch,
                      x + (nx - x) * 0.7, height + rnd.uniform(-0.25, 0.35) * inch, nx, height + rnd.uniform(-0.1, 0.1) * inch)
            x = nx
        p.lineTo(self.W, 0)
        p.close()
        c.setFillColor(color)
        c.drawPath(p, stroke=0, fill=1)

    @property
    def back_text_zone(self):
        return [(0, BLEED + TH - 5.9 * inch, BLEED + TW, self.H)]

    def save(self):
        self.c.save()


# ======================================================================
def mini_wordsearch(c, x, ytop, cell, rnd):
    letters = "QWERTYUIOPASDFGHJKLZXCVBNM"
    grid = [[rnd.choice(letters) for _ in range(9)] for _ in range(7)]
    for i, ch in enumerate("MERRY"):
        grid[1][2 + i] = ch
    for i, ch in enumerate("SNOW"):
        grid[2 + i][1] = ch
    for i, ch in enumerate("JOY"):
        grid[3 + i][4 + i] = ch
    c.setLineCap(1)
    c.setStrokeColor(HexColor("#F2C94C"))
    c.setLineWidth(cell * 0.75)
    for (r0, c0, r1, c1) in ((1, 2, 1, 6), (2, 1, 5, 1), (3, 4, 5, 6)):
        c.line(x + c0 * cell + cell / 2, ytop - r0 * cell - cell / 2, x + c1 * cell + cell / 2, ytop - r1 * cell - cell / 2)
    c.setFillColor(HexColor("#3A2A1A"))
    c.setFont("Mono-Bold", cell * 0.62)
    for r in range(7):
        for k in range(9):
            c.drawCentredString(x + k * cell + cell / 2, ytop - r * cell - cell / 2 - cell * 0.22, grid[r][k])


def cover_wordsearch(path, pages, title):
    cv = Cover(path, pages, title)
    c = cv.c
    cv.gradient(HexColor("#9E1B24"), HexColor("#5E0D14"))
    art.scatter_snow(c, 0, 0, cv.W, cv.H, 70, seed=4, color=Color(1, 1, 1, alpha=0.25), rmin=5, rmax=16, avoid=cv.back_text_zone)
    cv.snow_ground(1.5 * inch, seed=2)
    fx, fcx, y0 = cv.front_x0, cv.fcx, cv.y0
    # front
    cv.shadow_text("LARGE PRINT", fcx, y0 + TH - 1.05 * inch, "Sans-Bold", 30, TW - 2 * SAFE, art.GOLD)
    cv.shadow_text("Christmas", fcx, y0 + TH - 2.15 * inch, "Serif-BoldItalic", 92, TW - 2 * SAFE)
    cv.shadow_text("WORD SEARCH", fcx, y0 + TH - 3.0 * inch, "Sans-Bold", 60, TW - 2 * SAFE)
    cv.fit_text("for Adults & Seniors", fcx, y0 + TH - 3.6 * inch, "Serif-Italic", 30, TW - 2 * SAFE)
    # panel with a peek at a puzzle
    pw, ph = 4.6 * inch, 3.7 * inch
    px, py = fcx - pw / 2, y0 + 2.75 * inch
    c.setFillColor(Color(0, 0, 0, alpha=0.25))
    c.roundRect(px + 6, py - 6, pw, ph, 16, stroke=0, fill=1)
    c.setFillColor(art.CREAM)
    c.setStrokeColor(art.GOLD)
    c.setLineWidth(4)
    c.roundRect(px, py, pw, ph, 16, stroke=1, fill=1)
    cell = 0.46 * inch
    mini_wordsearch(c, fcx - cell * 4.5, py + ph - 0.25 * inch, cell, random.Random(3))
    cv.badge(fx + TW - 1.35 * inch, py + ph + 0.05 * inch, 0.95 * inch,
             [("50", "Sans-Bold", 34), ("PUZZLES", "Sans-Bold", 13)])
    art.tree(c, fx + 1.0 * inch, y0 + 0.55 * inch, 1.1 * inch, 1.55 * inch, seed=2)
    art.tree(c, fx + TW - 1.0 * inch, y0 + 0.55 * inch, 1.0 * inch, 1.45 * inch, seed=5)
    art.gift(c, fx + 1.75 * inch, y0 + 0.5 * inch, 0.8 * inch, 0.6 * inch, art.GREEN, art.GOLD)
    art.gift(c, fx + TW - 2.3 * inch, y0 + 0.5 * inch, 0.7 * inch, 0.55 * inch, art.RED, white)
    cv.fit_text("Big, easy-to-read letters  •  Festive holiday themes  •  Answers included",
                fcx, y0 + 2.42 * inch, "Sans-Bold", 16, TW - 3.4 * inch, art.GOLD)
    # back
    bx, bcx = cv.back_x0, cv.bcx
    cv.shadow_text("Relax by the fire this Christmas", bcx, y0 + TH - 1.2 * inch, "Serif-BoldItalic", 30, TW - 2 * SAFE)
    y = cv.wrap("Pour a cup of cocoa and settle in with 50 cheerful holiday word searches, printed in "
                "big, bold letters that are easy on the eyes. A thoughtful stocking stuffer for "
                "grandparents, parents, and puzzle lovers of every age.",
                bx + SAFE + 0.4 * inch, y0 + TH - 1.9 * inch, TW - 2 * SAFE - 0.8 * inch, "Serif", 17, leading=24)
    y = cv.bullets(["50 large print puzzles with 15 × 15 grids",
                    "One puzzle per page, with plenty of room to circle",
                    "Themes like Christmas Morning, Baking Day, Carols, and Snow Day",
                    "Full answer key in the back",
                    "Big 8.5 × 11 inch pages that lie open easily"],
                   bx + SAFE + 0.5 * inch, y - 0.35 * inch, TW - 2 * SAFE - 1.0 * inch, "Sans", 15)
    art.holly(c, bcx, y - 0.4 * inch, 34)
    cv.barcode_zone_check()
    cv.save()


# ======================================================================
def cover_sudoku(path, pages, title):
    cv = Cover(path, pages, title)
    c = cv.c
    cv.gradient(HexColor("#0B1733"), HexColor("#24477E"))
    art.dots(c, 0, cv.H * 0.35, cv.W, cv.H, 260, seed=9, avoid=cv.back_text_zone)
    art.scatter_snow(c, 0, cv.H * 0.2, cv.W, cv.H, 40, seed=8, color=Color(1, 1, 1, alpha=0.3), rmin=4, rmax=12, avoid=cv.back_text_zone)
    cv.snow_ground(1.7 * inch, seed=6, color=HexColor("#EAF4FB"))
    fx, fcx, y0 = cv.front_x0, cv.fcx, cv.y0
    c.setFillColor(HexColor("#FFF3C4"))
    c.circle(fx + TW - 0.95 * inch, y0 + TH - 0.85 * inch, 0.36 * inch, stroke=0, fill=1)
    cv.shadow_text("Christmas", fcx, y0 + TH - 1.65 * inch, "Serif-BoldItalic", 84, TW - 2 * SAFE - 2.3 * inch)
    cv.shadow_text("SUDOKU", fcx, y0 + TH - 2.75 * inch, "Sans-Bold", 96, TW - 2 * SAFE)
    cv.shadow_text("LARGE PRINT", fcx, y0 + TH - 3.35 * inch, "Sans-Bold", 30, TW - 2 * SAFE, art.GOLD)
    # grid preview
    cell = 0.42 * inch
    gx, gy = fcx - cell * 4.5, y0 + 2.4 * inch + cell * 9
    c.setFillColor(Color(0, 0, 0, alpha=0.3))
    c.rect(gx + 7, gy - cell * 9 - 7, cell * 9, cell * 9, stroke=0, fill=1)
    c.setFillColor(art.CREAM)
    c.rect(gx, gy - cell * 9, cell * 9, cell * 9, stroke=0, fill=1)
    sample = "5 3 0 0 7 0 0 0 0 6 0 0 1 9 5 0 0 0 0 9 8 0 0 0 0 6 0 8 0 0 0 6 0 0 0 3 4 0 0 8 0 3 0 0 1 7 0 0 0 2 0 0 0 6 0 6 0 0 0 0 2 8 0 0 0 0 4 1 9 0 0 5 0 0 0 0 8 0 0 7 9".split()
    c.setStrokeColor(art.NAVY)
    for k in range(10):
        c.setLineWidth(2.6 if k % 3 == 0 else 0.8)
        c.line(gx + k * cell, gy, gx + k * cell, gy - 9 * cell)
        c.line(gx, gy - k * cell, gx + 9 * cell, gy - k * cell)
    c.setFont("Sans-Bold", cell * 0.6)
    for i, v in enumerate(sample):
        if v != "0":
            r, k = divmod(i, 9)
            c.setFillColor(art.RED if (r + k) % 7 == 0 else art.NAVY)
            c.drawCentredString(gx + k * cell + cell / 2, gy - r * cell - cell / 2 - cell * 0.21, v)
    cv.badge(fx + 1.3 * inch, y0 + 6.3 * inch, 0.95 * inch,
             [("100", "Sans-Bold", 30), ("PUZZLES", "Sans-Bold", 12)])
    cv.badge(fx + TW - 1.3 * inch, y0 + 3.4 * inch, 0.9 * inch,
             [("EASY", "Sans-Bold", 13), ("to", "Serif-Italic", 12), ("HARD", "Sans-Bold", 13)],
             fill=white, color=art.NAVY)
    art.tree(c, fx + 0.85 * inch, y0 + 0.65 * inch, 1.2 * inch, 1.9 * inch, seed=3)
    art.tree(c, fx + TW - 0.9 * inch, y0 + 0.65 * inch, 1.0 * inch, 1.6 * inch, seed=7)
    art.snowman(c, fx + TW - 2.0 * inch, y0 + 0.6 * inch, 1.6 * inch)
    cv.fit_text("Holiday puzzles for adults & seniors  •  Solutions included", fcx - 0.4 * inch,
                y0 + 1.15 * inch, "Sans-Bold", 15, TW - 2 * SAFE - 3.2 * inch, art.NAVY)
    # back
    bx, bcx = cv.back_x0, cv.bcx
    cv.shadow_text("A merry little brain workout", bcx, y0 + TH - 1.2 * inch, "Serif-BoldItalic", 30, TW - 2 * SAFE)
    y = cv.wrap("100 brand-new sudoku puzzles with big, clear numbers, perfect for snowy afternoons, "
                "holiday travel, and quiet mornings with coffee. They start gentle and build to a real "
                "challenge, so everyone from beginners to seasoned solvers will have fun.",
                bx + SAFE + 0.4 * inch, y0 + TH - 1.9 * inch, TW - 2 * SAFE - 0.8 * inch, "Serif", 17, leading=24)
    y = cv.bullets(["100 puzzles: 34 Easy, 33 Medium, 33 Hard",
                    "Large print: two big grids per page",
                    "Every puzzle has exactly one solution, and no guessing is needed",
                    "Complete solutions in the back",
                    "A cozy stocking stuffer for Mom, Dad, Grandma & Grandpa"],
                   bx + SAFE + 0.5 * inch, y - 0.35 * inch, TW - 2 * SAFE - 1.0 * inch, "Sans", 15)
    art.snowflake(c, bcx, y - 0.6 * inch, 26, white, 2)
    cv.barcode_zone_check()
    cv.save()


# ======================================================================
def cover_kids(path, pages, title):
    cv = Cover(path, pages, title)
    c = cv.c
    cv.gradient(HexColor("#2E8B57"), HexColor("#17603A"))
    art.scatter_snow(c, 0, 0, cv.W, cv.H, 80, seed=12, color=Color(1, 1, 1, alpha=0.3), rmin=5, rmax=15, avoid=cv.back_text_zone)
    cv.snow_ground(2.0 * inch, seed=14)
    fx, fcx, y0 = cv.front_x0, cv.fcx, cv.y0
    # red banner
    c.setFillColor(art.RED)
    c.roundRect(fx + SAFE, y0 + TH - 3.75 * inch, TW - 2 * SAFE, 2.9 * inch, 24, stroke=0, fill=1)
    c.setStrokeColor(white)
    c.setLineWidth(3)
    c.setDash(10, 8)
    c.roundRect(fx + SAFE + 10, y0 + TH - 3.75 * inch + 10, TW - 2 * SAFE - 20, 2.9 * inch - 20, 18, stroke=1, fill=0)
    c.setDash()
    cv.shadow_text("My Christmas", fcx, y0 + TH - 1.75 * inch, "Sans-Bold", 64, TW - 2 * SAFE - 0.6 * inch)
    cv.shadow_text("Activity Book", fcx, y0 + TH - 2.65 * inch, "Sans-Bold", 64, TW - 2 * SAFE - 0.6 * inch)
    cv.fit_text("Mazes • Coloring • Word Search • Counting • Tracing • Games",
                fcx, y0 + TH - 3.3 * inch, "Sans-Bold", 17, TW - 2 * SAFE - 0.6 * inch, art.GOLD)
    cv.badge(fx + TW - 1.25 * inch, y0 + TH - 4.55 * inch, 0.85 * inch,
             [("AGES", "Sans-Bold", 14), ("4-8", "Sans-Bold", 30)])
    # characters on the snow
    art.snowman(c, fcx - 1.9 * inch, y0 + 1.3 * inch, 4.2 * inch)
    art.tree(c, fcx + 1.6 * inch, y0 + 1.35 * inch, 2.8 * inch, 4.3 * inch, seed=11)
    art.gingerbread(c, fcx + 0.05 * inch, y0 + 1.25 * inch, 2.0 * inch)
    art.gift(c, fcx + 2.7 * inch, y0 + 1.25 * inch, 0.9 * inch, 0.75 * inch, art.RED, art.GOLD)
    art.gift(c, fcx + 0.6 * inch, y0 + 1.25 * inch, 0.8 * inch, 0.6 * inch, HexColor("#3A7BD5"), white)
    art.candy_cane(c, fx + 0.75 * inch, y0 + 1.2 * inch, 1.6 * inch)
    cv.fit_text("Over 50 pages of holiday fun!", fcx, y0 + 0.6 * inch, "Sans-Bold", 24,
                TW - 2 * SAFE, art.RED)
    # back
    bx, bcx = cv.back_x0, cv.bcx
    cv.shadow_text("Hours of Christmas fun!", bcx, y0 + TH - 1.2 * inch, "Sans-Bold", 34, TW - 2 * SAFE)
    y = cv.wrap("Keep little hands happily busy all season long! This jolly activity book is packed "
                "with puzzles, coloring pages, and creative challenges made just for kids ages 4 to 8. "
                "It's the perfect stocking stuffer, holiday road-trip helper, and screen-free treat.",
                bx + SAFE + 0.4 * inch, y0 + TH - 1.95 * inch, TW - 2 * SAFE - 0.8 * inch, "Sans", 16, leading=23)
    y = cv.bullets(["10 Christmas mazes that go from easy to tricky",
                    "10 big coloring pages: trees, snowmen, gingerbread & more",
                    "12 easy word searches (across and down only)",
                    "Counting, letter tracing, tic-tac-toe & dots and boxes",
                    "Draw-your-own pages, a wish list & a letter to Santa",
                    "Answer key included"],
                   bx + SAFE + 0.5 * inch, y - 0.3 * inch, TW - 2 * SAFE - 1.0 * inch, "Sans", 15)
    art.gift(c, bx + 1.0 * inch, y0 + 0.7 * inch, 1.0 * inch, 0.8 * inch, art.RED, art.GOLD)
    art.tree(c, bx + 2.6 * inch, y0 + 0.65 * inch, 1.0 * inch, 1.6 * inch, seed=9)
    cv.barcode_zone_check()
    cv.save()


# ======================================================================
def cover_memory(path, pages, title):
    cv = Cover(path, pages, title)
    c = cv.c
    cv.bg(art.CREAM)
    # plaid-ish stripes on spine area and a red frame on each side
    fx, fcx, y0 = cv.front_x0, cv.fcx, cv.y0
    for x0 in (cv.back_x0, fx):
        c.setStrokeColor(art.DARK_RED)
        c.setLineWidth(10)
        c.rect(x0 + 0.45 * inch, y0 + 0.45 * inch, TW - 0.9 * inch, TH - 0.9 * inch, stroke=1, fill=0)
        c.setStrokeColor(art.GOLD)
        c.setLineWidth(2)
        c.rect(x0 + 0.62 * inch, y0 + 0.62 * inch, TW - 1.24 * inch, TH - 1.24 * inch, stroke=1, fill=0)
    c.setFillColor(art.DARK_RED)
    c.rect(BLEED + TW - 0.02 * inch, 0, cv.spine + 0.04 * inch, cv.H, stroke=0, fill=1)
    art.scatter_snow(c, fx + 0.8 * inch, y0 + 0.8 * inch, fx + TW - 0.8 * inch, y0 + TH - 0.8 * inch, 30, seed=21,
                     color=HexColor("#E7D9BC"), rmin=6, rmax=14,
                     avoid=[(fx + 1.0 * inch, y0 + 2.4 * inch, fx + TW - 1.0 * inch, y0 + TH - 1.0 * inch)])
    art.wreath(c, fcx, y0 + TH - 3.05 * inch, 1.45 * inch)
    c.setFillColor(art.DARK_RED)
    c.setFont("Serif-Italic", 26)
    c.drawCentredString(fcx, y0 + TH - 3.2 * inch, "est.")
    c.setFont("Serif-Bold", 22)
    c.drawCentredString(fcx, y0 + TH - 3.6 * inch, "20____")
    cv.fit_text("Our Family", fcx, y0 + TH - 5.9 * inch, "Serif-Bold", 60, TW - 2 * SAFE - 1.0 * inch, art.DARK_GREEN)
    cv.fit_text("Christmas", fcx, y0 + TH - 7.05 * inch, "Serif-BoldItalic", 96, TW - 2 * SAFE - 1.0 * inch, art.RED)
    cv.fit_text("Memory Book", fcx, y0 + TH - 8.0 * inch, "Serif-Bold", 60, TW - 2 * SAFE - 1.0 * inch, art.DARK_GREEN)
    c.setStrokeColor(art.GOLD)
    c.setLineWidth(1.5)
    c.line(fcx - 2.0 * inch, y0 + TH - 8.4 * inch, fcx + 2.0 * inch, y0 + TH - 8.4 * inch)
    cv.fit_text("A 10-Year Keepsake Journal", fcx, y0 + TH - 8.9 * inch, "Serif-Italic", 26,
                TW - 2 * SAFE - 1.2 * inch, art.DARK_RED)
    cv.fit_text("Traditions • Photos • Wish Lists • Recipes • Memories", fcx,
                y0 + 1.15 * inch, "Serif-Bold", 16, TW - 2 * SAFE - 1.2 * inch, art.DARK_GREEN)
    art.holly(c, fx + 1.05 * inch, y0 + TH - 1.05 * inch, 26)
    art.holly(c, fx + TW - 1.05 * inch, y0 + TH - 1.05 * inch, 26)
    # back
    bx, bcx = cv.back_x0, cv.bcx
    cv.fit_text("Every Christmas, remembered.", bcx, y0 + TH - 1.6 * inch, "Serif-BoldItalic", 32,
                TW - 2 * SAFE - 1.2 * inch, art.RED)
    y = cv.wrap("The wish lists, the burnt cookies, the year it snowed, the year Grandpa wore the "
                "reindeer sweater... the little moments that make Christmas yours slip away so quickly. "
                "This keepsake gives your family a place to save them, one Christmas at a time, for ten years.",
                bx + 1.0 * inch, y0 + TH - 2.3 * inch, TW - 2.0 * inch, "Serif", 16, art.DARK_GREEN, leading=23)
    y = cv.bullets(["Four guided pages for each year: photo, memories, wish lists & heights, and a note to the future",
                    "Pages for family members, traditions, and favorite holiday recipes",
                    "A meaningful gift for new parents, newlyweds, and grandparents",
                    "Large 8.5 × 11 inch pages with room to write"],
                   bx + 1.0 * inch, y - 0.3 * inch, TW - 2.0 * inch, "Serif", 15, art.DARK_GREEN, art.RED)
    art.holly(c, bcx, y - 0.5 * inch, 30)
    cv.barcode_zone_check()
    cv.save()
