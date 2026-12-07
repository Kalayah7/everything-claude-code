"""Book 3: Christmas Activity Book for Kids Ages 4-8 (8.5 x 11)."""
import random
from collections import deque
from reportlab.lib.units import inch
from reportlab.lib.colors import black
import art
from common import Book, copyright_page, IMPRINT
from themes import KIDS_THEMES
from wordsearch import WordSearch, EASY_DIRS

TITLE = "Christmas Activity Book for Kids Ages 4-8"
SUBTITLE = "Mazes, Coloring, Word Search, Counting, Tracing & More"


# ------------------------------------------------------------------ mazes
class Maze:
    def __init__(self, cols, rows, seed):
        rnd = random.Random(seed)
        self.cols, self.rows = cols, rows
        # walls[(c, r)] = set of open directions
        self.open = {(c, r): set() for c in range(cols) for r in range(rows)}
        stack, seen = [(0, 0)], {(0, 0)}
        while stack:
            cc, rr = stack[-1]
            nbrs = [(d, (cc + dx, rr + dy)) for d, dx, dy in (("E", 1, 0), ("W", -1, 0), ("N", 0, -1), ("S", 0, 1))
                    if 0 <= cc + dx < cols and 0 <= rr + dy < rows and (cc + dx, rr + dy) not in seen]
            if not nbrs:
                stack.pop()
                continue
            d, n = rnd.choice(nbrs)
            opp = {"E": "W", "W": "E", "N": "S", "S": "N"}[d]
            self.open[(cc, rr)].add(d)
            self.open[n].add(opp)
            seen.add(n)
            stack.append(n)
        self.path = self._solve()

    def _solve(self):
        start, goal = (0, 0), (self.cols - 1, self.rows - 1)
        prev = {start: None}
        q = deque([start])
        step = {"E": (1, 0), "W": (-1, 0), "N": (0, -1), "S": (0, 1)}
        while q:
            cur = q.popleft()
            if cur == goal:
                break
            for d in self.open[cur]:
                n = (cur[0] + step[d][0], cur[1] + step[d][1])
                if n not in prev:
                    prev[n] = cur
                    q.append(n)
        path, cur = [], goal
        while cur:
            path.append(cur)
            cur = prev[cur]
        return path[::-1]

    def draw(self, c, x, y_top, cell, lw=3, solution=False):
        c.saveState()
        c.setLineCap(1)
        c.setLineWidth(lw)
        for (cc, rr), opens in self.open.items():
            x0, y0 = x + cc * cell, y_top - rr * cell
            if "N" not in opens and not (cc == 0 and rr == 0):
                c.line(x0, y0, x0 + cell, y0)
            if "W" not in opens:
                c.line(x0, y0, x0, y0 - cell)
            if rr == self.rows - 1 and "S" not in opens and not (cc == self.cols - 1):
                c.line(x0, y0 - cell, x0 + cell, y0 - cell)
            if cc == self.cols - 1 and "E" not in opens:
                c.line(x0 + cell, y0, x0 + cell, y0 - cell)
        if solution:
            c.setStrokeGray(0.45)
            c.setLineWidth(max(1.2, cell * 0.3))
            p = c.beginPath()
            p.moveTo(x + cell / 2, y_top + cell * 0.2)
            for cc, rr in self.path:
                p.lineTo(x + cc * cell + cell / 2, y_top - rr * cell - cell / 2)
            p.lineTo(x + (self.cols - 1) * cell + cell / 2, y_top - self.rows * cell - cell * 0.2)
            c.drawPath(p, stroke=1, fill=0)
        c.restoreState()


MAZE_STORIES = [
    ("Help the elf find the present!", "gift"), ("Help the snowman find his hat!", "snowman"),
    ("Lead the way to the Christmas tree!", "tree"), ("Find the path to the star!", "star"),
    ("Help Santa reach the stocking!", "stocking"), ("Find the way to the gingerbread house!", "house"),
    ("Get to the candy cane!", "cane"), ("Ring the Christmas bell!", "bell"),
    ("Find the shiny ornament!", "ornament"), ("Help the gingerbread friend get home!", "ginger"),
]


def icon(c, kind, x, y, s):
    """Small outline icon centered horizontally at x, bottom at y, about s tall."""
    if kind == "gift":
        art.gift(c, x - s * 0.4, y, s * 0.8, s * 0.65, line=True, lw=1.4)
    elif kind == "snowman":
        art.snowman(c, x, y, s * 0.75, line=True, lw=1.2)
    elif kind == "tree":
        art.tree(c, x, y, s * 0.7, s * 0.85, line=True, lw=1.2, ornaments=False)
    elif kind == "star":
        art.star(c, x, y + s * 0.45, s * 0.45, line=True, lw=1.4)
    elif kind == "stocking":
        art.stocking(c, x - s * 0.3, y, s * 0.9, line=True, lw=1.4)
    elif kind == "house":
        art.house(c, x - s * 0.45, y, s * 0.9, line=True, lw=1.0)
    elif kind == "cane":
        art.candy_cane(c, x - s * 0.15, y, s * 0.9, line=True, lw=1.2)
    elif kind == "bell":
        art.bell(c, x, y + s * 0.08, s * 0.8, line=True, lw=1.4)
    elif kind == "ornament":
        art.ornament(c, x, y + s * 0.35, s * 0.33, line=True, lw=1.4)
    elif kind == "ginger":
        art.gingerbread(c, x, y, s * 0.9, line=True, lw=1.2)


def header(b, kicker, title):
    c = b.c
    l, r, t, bt = b.box()
    c.setFont("Sans-Bold", 13)
    c.setFillGray(0.4)
    c.drawCentredString(b.cx, t - 0.05 * inch, kicker.upper())
    c.setFillGray(0)
    from reportlab.pdfbase.pdfmetrics import stringWidth
    size = 26
    while stringWidth(title, "Sans-Bold", size) > (r - l) - 1.0 * inch and size > 14:
        size -= 1
    b.title(title, t - 0.5 * inch, size, font="Sans-Bold")
    art.star(c, l + 0.3 * inch, t - 0.35 * inch, 13, line=True, lw=1.2)
    art.star(c, r - 0.3 * inch, t - 0.35 * inch, 13, line=True, lw=1.2)


def maze_page(b, n, mz, story):
    c = b.c
    l, r, t, bt = b.box()
    header(b, f"Maze {n}", story[0])
    cell = min((r - l - 0.4 * inch) / mz.cols, (t - bt - 3.0 * inch) / mz.rows)
    w, h = cell * mz.cols, cell * mz.rows
    x = b.cx - w / 2
    ytop = t - 1.55 * inch
    mz.draw(c, x, ytop, cell, lw=max(2.2, cell * 0.12))
    c.setFont("Sans-Bold", 14)
    c.drawString(x - 0.05 * inch, ytop + 0.12 * inch, "START ↓")
    c.drawRightString(x + w + 0.05 * inch, ytop - h - 0.3 * inch, "FINISH ↓")
    icon(c, story[1], x + w - cell / 2, bt + 0.05 * inch, min(1.1 * inch, ytop - h - 0.4 * inch - bt))
    b.end_page()


# -------------------------------------------------------------- coloring
def coloring_page(b, n):
    c = b.c
    l, r, t, bt = b.box()
    cx = b.cx
    titles = ["Color the Christmas Tree!", "Color the Snowman!", "Color the Gingerbread Friend!",
              "Color the Presents!", "Color the Cozy House!", "Color the Ornaments!",
              "Color the Stockings!", "Color the Candy Canes and Bells!", "Color the Winter Night!",
              "Color the Christmas Candles!"]
    header(b, "Coloring Page", titles[n])
    base = bt + 0.4 * inch
    c.setLineWidth(2.5)
    c.line(l + 0.2 * inch, base, r - 0.2 * inch, base)  # ground line
    if n == 0:
        art.tree(c, cx, base, 5.0 * inch, 6.6 * inch, line=True, lw=2.2, seed=4)
        art.gift(c, cx - 2.9 * inch, base, 1.3 * inch, 1.0 * inch, line=True, lw=2)
        art.gift(c, cx + 1.7 * inch, base, 1.1 * inch, 0.8 * inch, line=True, lw=2)
    elif n == 1:
        art.snowman(c, cx, base, 7.2 * inch, line=True, lw=2.4)
        for (sx, sy) in ((l + 0.7 * inch, t - 1.6 * inch), (r - 0.8 * inch, t - 2.2 * inch),
                         (l + 0.9 * inch, t - 4.6 * inch), (r - 0.7 * inch, t - 5.4 * inch)):
            art.snowflake(c, sx, sy, 22, color=black, lw=2)
    elif n == 2:
        art.gingerbread(c, cx, base + 0.1 * inch, 7.0 * inch, line=True, lw=2.4)
    elif n == 3:
        art.gift(c, cx - 2.9 * inch, base, 2.6 * inch, 2.2 * inch, line=True, lw=2.2)
        art.gift(c, cx + 0.2 * inch, base, 2.8 * inch, 2.9 * inch, line=True, lw=2.2)
        art.gift(c, cx - 1.9 * inch, base + 2.2 * inch, 1.9 * inch, 1.6 * inch, line=True, lw=2.2)
        art.gift(c, cx + 0.8 * inch, base + 2.9 * inch, 1.5 * inch, 1.3 * inch, line=True, lw=2.2)
    elif n == 4:
        art.house(c, cx - 2.9 * inch, base, 5.8 * inch, line=True, lw=2.2)
        art.tree(c, r - 0.5 * inch, base, 1.0 * inch, 1.6 * inch, line=True, lw=1.8, ornaments=False, topper=False)
        art.tree(c, l + 0.5 * inch, base, 1.0 * inch, 1.6 * inch, line=True, lw=1.8, ornaments=False, topper=False)
        art.star(c, cx + 2.4 * inch, t - 1.6 * inch, 20, line=True, lw=2)
        art.star(c, cx - 2.4 * inch, t - 1.9 * inch, 14, line=True, lw=2)
    elif n == 5:
        for (ox, oy, rr) in ((-1.6, 5.2, 1.3), (1.5, 5.4, 1.15), (-1.3, 1.6, 1.05), (1.6, 2.0, 1.3), (0.1, 3.4, 0.7)):
            art.ornament(c, cx + ox * inch, base + oy * inch - 1.2 * inch, rr * inch, line=True, lw=2.2)
    elif n == 6:
        c.line(l + 0.2 * inch, t - 1.4 * inch, r - 0.2 * inch, t - 1.4 * inch)  # mantel
        for k, dx in enumerate((-2.6, -0.6, 1.4)):
            art.stocking(c, cx + dx * inch, t - 5.2 * inch, 3.6 * inch, line=True, lw=2.2)
        art.holly(c, cx, t - 1.25 * inch, 40, line=True, lw=2)
    elif n == 7:
        art.candy_cane(c, cx - 2.4 * inch, base, 4.5 * inch, line=True, lw=2.2)
        art.candy_cane(c, cx - 0.7 * inch, base, 3.6 * inch, line=True, lw=2.2)
        art.bell(c, cx + 2.0 * inch, base + 3.6 * inch, 2.0 * inch, line=True, lw=2.2)
        art.bell(c, cx + 2.1 * inch, base + 0.6 * inch, 1.6 * inch, line=True, lw=2.2)
        art.holly(c, cx + 2.0 * inch, base + 5.8 * inch, 45, line=True, lw=2)
    elif n == 8:
        art.tree(c, cx - 2.2 * inch, base, 2.2 * inch, 3.4 * inch, line=True, lw=2, ornaments=False, topper=False)
        art.tree(c, cx + 2.3 * inch, base, 1.8 * inch, 2.8 * inch, line=True, lw=2, ornaments=False, topper=False)
        art.snowman(c, cx + 0.1 * inch, base, 3.4 * inch, line=True, lw=2)
        c.setLineWidth(2.2)
        c.circle(r - 1.0 * inch, t - 1.7 * inch, 0.55 * inch)  # moon
        for (sx, sy) in ((-2.5, 1.7), (-1.2, 2.5), (0.6, 1.5), (-2.2, 3.4), (0.9, 3.6), (2.5, 3.0)):
            art.star(c, cx + sx * inch, t - sy * inch, 14, line=True, lw=1.8)
    elif n == 9:
        for k, (dx, hh) in enumerate(((-2.2, 2.8), (0, 4.0), (2.2, 2.8))):
            art.candle(c, cx + dx * inch, base, 1.1 * inch, hh * inch, line=True, lw=2.2)
        art.holly(c, cx - 1.1 * inch, base + 0.3 * inch, 40, line=True, lw=2)
        art.holly(c, cx + 1.1 * inch, base + 0.3 * inch, 40, line=True, lw=2)
    b.end_page()


# -------------------------------------------------------------- counting
COUNT_KINDS = [("stars", lambda c, x, y, s: art.star(c, x, y, s * 0.5, line=True, lw=1.4)),
               ("presents", lambda c, x, y, s: art.gift(c, x - s * 0.4, y - s * 0.35, s * 0.8, s * 0.6, line=True, lw=1.4)),
               ("ornaments", lambda c, x, y, s: art.ornament(c, x, y - s * 0.1, s * 0.35, line=True, lw=1.4)),
               ("bells", lambda c, x, y, s: art.bell(c, x, y - s * 0.4, s * 0.8, line=True, lw=1.4)),
               ("trees", lambda c, x, y, s: art.tree(c, x, y - s * 0.5, s * 0.75, s, line=True, lw=1.2, ornaments=False, topper=False))]


def counting_page(b, n, seed):
    c = b.c
    l, r, t, bt = b.box()
    header(b, f"Counting Fun {n}", "Count and write the number!")
    rnd = random.Random(seed)
    kinds = rnd.sample(COUNT_KINDS, 3)
    counts = [rnd.randint(3, 9) for _ in kinds]
    items = [k for k, cnt in zip(kinds, counts) for _ in range(cnt)]
    rnd.shuffle(items)
    # place on a jittered grid inside the play area
    area_top, area_bot = t - 1.2 * inch, bt + 2.6 * inch
    s = 0.75 * inch
    slots = []
    cols = int((r - l - 0.4 * inch) // (s * 1.25))
    rows = int((area_top - area_bot) // (s * 1.25))
    for rr in range(rows):
        for cc in range(cols):
            slots.append((l + 0.2 * inch + (cc + 0.5) * (r - l - 0.4 * inch) / cols,
                          area_top - (rr + 0.5) * (area_top - area_bot) / rows))
    rnd.shuffle(slots)
    for (name, fn), (x, y) in zip(items, slots):
        fn(c, x + rnd.uniform(-6, 6), y + rnd.uniform(-6, 6), s)
    c.setLineWidth(2)
    for k, (name, fn) in enumerate(kinds):
        y = bt + 1.9 * inch - k * 0.75 * inch
        fn(c, l + 0.6 * inch, y + 0.2 * inch, 0.55 * inch)
        c.setFont("Sans-Bold", 18)
        c.drawString(l + 1.1 * inch, y + 0.1 * inch, f"How many {name}?")
        c.roundRect(r - 1.4 * inch, y - 0.12 * inch, 0.9 * inch, 0.55 * inch, 6)
    b.end_page()
    return [(name, cnt) for (name, _), cnt in zip(kinds, counts)]


# -------------------------------------------------------------- tracing
def tracing_page(b, n, words):
    c = b.c
    l, r, t, bt = b.box()
    header(b, f"Tracing {n}", "Trace the Christmas words!")
    from reportlab.pdfbase.pdfmetrics import stringWidth
    y = t - 1.6 * inch
    avail = y - (bt + 0.25 * inch)
    size = avail / (len(words) * 2 * 1.3 + 0.2)
    widest = max(stringWidth(w, "Sans", 1) for w in words)
    size = min(size, (r - l - 0.7 * inch) / widest)
    for w in words:
        for k in range(2):
            c.saveState()
            c.setLineWidth(0.8)
            c.setStrokeGray(0.75)
            c.line(l + 0.2 * inch, y, r - 0.2 * inch, y)
            c.line(l + 0.2 * inch, y + size * 0.72, r - 0.2 * inch, y + size * 0.72)
            c.setDash(3, 3)
            c.line(l + 0.2 * inch, y + size * 0.36, r - 0.2 * inch, y + size * 0.36)
            c.restoreState()
            c.saveState()
            if k == 0:
                c.setFillGray(0.82)
                c.setFont("Sans", size)
                c.drawString(l + 0.35 * inch, y, w)
            else:
                t_ = c.beginText(l + 0.35 * inch, y)
                t_.setFont("Sans", size)
                t_.setTextRenderMode(1)  # outline only
                c.setDash(2, 2.5)
                c.setLineWidth(1.3)
                c.setStrokeGray(0.35)
                t_.textOut(w)
                c.drawText(t_)
            c.restoreState()
            y -= size * 1.3
        y -= 0.05 * inch
    b.end_page()


# -------------------------------------------------------------- games & drawing
def tictactoe_page(b):
    c = b.c
    l, r, t, bt = b.box()
    header(b, "Games", "Tic-Tac-Toe: Snowflakes vs. Stars")
    s = 2.0 * inch
    for k in range(4):
        x = l + 0.4 * inch + (k % 2) * ((r - l) / 2)
        y = t - 1.5 * inch - (k // 2) * (s + 1.1 * inch)
        c.setLineWidth(3)
        for i in (1, 2):
            c.line(x + i * s / 3, y, x + i * s / 3, y - s)
            c.line(x, y - i * s / 3, x + s, y - i * s / 3)
    c.setFont("Sans", 13)
    c.drawCentredString(b.cx, bt + 0.4 * inch, "Draw a snowflake or a star instead of X and O. Three in a row wins!")
    b.end_page()


def dots_page(b):
    c = b.c
    l, r, t, bt = b.box()
    header(b, "Games", "Dots and Boxes")
    c.setFont("Sans", 14)
    b.wrap("Take turns joining two dots next to each other. If you finish a box, write your "
           "initial inside and go again. Most boxes wins!", l + 0.3 * inch, t - 1.15 * inch, r - l - 0.6 * inch,
           font="Sans", size=14)
    n = 12
    gap = (r - l - 0.8 * inch) / (n - 1)
    y0 = t - 2.1 * inch
    for i in range(n):
        for j in range(n):
            c.circle(l + 0.4 * inch + i * gap, y0 - j * gap, 2.6, stroke=0, fill=1)
    b.end_page()


def draw_page(b, title, kind):
    c = b.c
    l, r, t, bt = b.box()
    header(b, "Draw It!", title)
    c.setLineWidth(2.5)
    cx = b.cx
    if kind == "frame":
        c.roundRect(l + 0.2 * inch, bt + 0.3 * inch, r - l - 0.4 * inch, t - bt - 1.6 * inch, 14)
    elif kind == "tree":
        art.tree(c, cx, bt + 0.5 * inch, 5.6 * inch, 7.6 * inch, line=True, lw=2.2, ornaments=False)
    elif kind == "sweater":
        p = c.beginPath()
        w, top = 3.2 * inch, t - 1.6 * inch
        p.moveTo(cx - w / 2, bt + 0.8 * inch)
        p.lineTo(cx - w / 2, top - 2.2 * inch)
        p.lineTo(cx - w / 2 - 1.1 * inch, top - 3.4 * inch)
        p.lineTo(cx - w / 2 - 1.55 * inch, top - 2.9 * inch)
        p.lineTo(cx - w / 2 - 0.4 * inch, top - 0.4 * inch)
        p.lineTo(cx - 0.8 * inch, top)
        p.curveTo(cx - 0.5 * inch, top - 0.6 * inch, cx + 0.5 * inch, top - 0.6 * inch, cx + 0.8 * inch, top)
        p.lineTo(cx + w / 2 + 0.4 * inch, top - 0.4 * inch)
        p.lineTo(cx + w / 2 + 1.55 * inch, top - 2.9 * inch)
        p.lineTo(cx + w / 2 + 1.1 * inch, top - 3.4 * inch)
        p.lineTo(cx + w / 2, top - 2.2 * inch)
        p.lineTo(cx + w / 2, bt + 0.8 * inch)
        p.close()
        c.drawPath(p, stroke=1, fill=0)
        c.setLineWidth(1.5)
        c.line(cx - w / 2, bt + 1.2 * inch, cx + w / 2, bt + 1.2 * inch)
    elif kind == "globe":
        c.circle(cx, bt + 4.3 * inch, 2.9 * inch)
        c.roundRect(cx - 2.2 * inch, bt + 0.5 * inch, 4.4 * inch, 1.1 * inch, 10)
    b.end_page()


def lines_page(b, title, kicker, prompt, numbered=False):
    c = b.c
    l, r, t, bt = b.box()
    header(b, kicker, title)
    c.setFont("Sans", 15)
    c.drawString(l + 0.3 * inch, t - 1.25 * inch, prompt)
    y = t - 1.95 * inch
    k = 1
    while y > bt + 1.6 * inch:
        c.setStrokeGray(0.55)
        c.setLineWidth(1)
        c.line(l + 0.3 * inch + (0.4 * inch if numbered else 0), y, r - 0.3 * inch, y)
        if numbered:
            c.setFillGray(0)
            c.setFont("Sans-Bold", 15)
            c.drawString(l + 0.3 * inch, y + 4, f"{k}.")
            k += 1
        y -= 0.55 * inch
    c.setStrokeGray(0)
    art.candy_cane(c, l + 0.6 * inch, bt + 0.2 * inch, 1.2 * inch, line=True, lw=1.4)
    art.gift(c, r - 1.4 * inch, bt + 0.2 * inch, 1.0 * inch, 0.8 * inch, line=True, lw=1.4)
    b.end_page()


# -------------------------------------------------------------- word search
def kids_ws_page(b, n, ws):
    c = b.c
    l, r, t, bt = b.box()
    header(b, f"Word Search {n}", ws.title)
    c.setFont("Sans", 13)
    c.drawCentredString(b.cx, t - 1.0 * inch, "Words go across → and down ↓ only.")
    cell = 0.62 * inch
    gw = cell * ws.size
    ws.draw_grid(c, b.cx - gw / 2, t - 1.4 * inch, cell, fsize=26)
    y = t - 1.4 * inch - gw - 0.65 * inch
    cols = 4
    colw = (r - l) / cols
    c.setFont("Sans-Bold", 17)
    for i, w in enumerate(ws.words):
        x = l + (i % cols) * colw + 0.35 * inch
        yy = y - (i // cols) * 0.45 * inch
        c.rect(x - 0.27 * inch, yy - 1, 12, 12)
        c.drawString(x, yy, w)
    b.end_page()


# -------------------------------------------------------------- build
def build(path):
    rnd = random.Random(11)
    b = Book(path, TITLE)
    c = b.c
    # title
    l, r, t, bt = b.box()
    b.title("My Christmas", t - 1.2 * inch, 46, font="Sans-Bold")
    b.title("Activity Book", t - 1.95 * inch, 46, font="Sans-Bold")
    b.title("for Kids Ages 4–8", t - 2.6 * inch, 22, font="Sans")
    art.snowman(c, b.cx - 1.6 * inch, bt + 1.0 * inch, 4.0 * inch, line=True, lw=2)
    art.tree(c, b.cx + 1.6 * inch, bt + 1.0 * inch, 2.6 * inch, 3.9 * inch, line=True, lw=2)
    b.title(IMPRINT, bt + 0.4 * inch, 13, font="Serif")
    b.end_page(number=False)
    copyright_page(b, "Activities and illustrations are original works created for this book. "
                      "Pages are printed on both sides; we recommend crayons or colored pencils.")
    # belongs to
    l, r, t, bt = b.box()
    b.title("This Book Belongs To:", t - 2.0 * inch, 34, font="Sans-Bold")
    c.setLineWidth(2)
    c.line(l + 0.5 * inch, t - 3.4 * inch, r - 0.5 * inch, t - 3.4 * inch)
    art.wreath(c, b.cx, bt + 2.6 * inch, 1.6 * inch, line=True, lw=2)
    b.end_page()

    mazes = [Maze(6 + k // 2, 7 + k // 2, 500 + k) for k in range(10)]
    wss = [WordSearch(name, words, size=8, dirs=EASY_DIRS, seed=900 + i)
           for i, (name, words) in enumerate(KIDS_THEMES)]
    count_answers = []
    trace_sets = [["SANTA", "SNOW", "STAR", "TREE"], ["GIFT", "BELL", "ELF", "JOY"],
                  ["MERRY", "SLEIGH", "COOKIE"], ["CHRISTMAS", "REINDEER", "SNOWMAN"]]

    # interleave activities so every spread feels fresh
    sequence = []
    for k in range(10):
        sequence.append(("maze", k))
        sequence.append(("color", k))
        if k < len(wss):
            sequence.append(("ws", k))
        if k % 3 == 0 and k // 3 < 4:
            sequence.append(("trace", k // 3))
        if k % 3 == 1:
            sequence.append(("count", k // 3))
    sequence += [("ws", 10), ("ws", 11), ("ttt", 0), ("dots", 0), ("draw", ("Decorate your own tree!", "tree")),
                 ("draw", ("Design a silly Christmas sweater!", "sweater")),
                 ("draw", ("What is inside the snow globe?", "globe")),
                 ("draw", ("Draw your family at Christmas!", "frame")),
                 ("lines", ("My Christmas Wish List", "Wish List", "Things I am hoping for:", True)),
                 ("lines", ("My Letter to Santa", "Letter", "Dear Santa,", False))]
    mi = wi = ci = ti = ki = 0
    for kind, arg in sequence:
        if kind == "maze":
            mi += 1
            maze_page(b, mi, mazes[arg], MAZE_STORIES[arg])
        elif kind == "color":
            coloring_page(b, arg)
        elif kind == "ws":
            wi += 1
            kids_ws_page(b, wi, wss[arg])
        elif kind == "trace":
            ti += 1
            tracing_page(b, ti, trace_sets[arg])
        elif kind == "count":
            ki += 1
            count_answers.append(counting_page(b, ki, 70 + ki))
        elif kind == "ttt":
            tictactoe_page(b)
        elif kind == "dots":
            dots_page(b)
        elif kind == "draw":
            draw_page(b, *arg)
        elif kind == "lines":
            lines_page(b, *arg)

    # answer keys
    for k in range(0, 10, 6):
        l, r, t, bt = b.box()
        b.title("Answers: Mazes", t - 0.3 * inch, 22, font="Sans-Bold")
        for j in range(6):
            if k + j >= 10:
                break
            mz = mazes[k + j]
            cell = 2.6 * inch / max(mz.cols, mz.rows)
            x = l + (r - l) * (0.27 if j % 2 == 0 else 0.73) - cell * mz.cols / 2
            ytop = t - 1.0 * inch - (j // 2) * 3.2 * inch
            c.setFont("Sans-Bold", 11)
            c.drawCentredString(x + cell * mz.cols / 2, ytop + 0.2 * inch, f"Maze {k + j + 1}")
            mz.draw(c, x, ytop, cell, lw=1.3, solution=True)
        if k + 6 >= 10:
            y = bt + 2.4 * inch
            c.setFont("Sans-Bold", 14)
            c.drawString(l + 0.3 * inch, y + 0.35 * inch, "Answers: Counting Fun")
            c.setFont("Sans", 12)
            for i, ans in enumerate(count_answers):
                c.drawString(l + 0.3 * inch, y - i * 0.22 * inch + 0.05 * inch,
                             f"Page {i + 1}:  " + ",  ".join(f"{cnt} {name}" for name, cnt in ans))
        b.end_page()
    for k in range(0, len(wss), 6):
        l, r, t, bt = b.box()
        b.title("Answers: Word Search", t - 0.3 * inch, 22, font="Sans-Bold")
        for j in range(6):
            if k + j >= len(wss):
                break
            ws = wss[k + j]
            cell = 0.3 * inch
            x = l + (r - l) * (0.27 if j % 2 == 0 else 0.73) - cell * ws.size / 2
            ytop = t - 1.0 * inch - (j // 2) * 3.1 * inch
            c.setFont("Sans-Bold", 11)
            c.drawCentredString(x + cell * ws.size / 2, ytop + 0.2 * inch, f"Word Search {k + j + 1}: {ws.title}")
            ws.draw_grid(c, x, ytop, cell, fsize=13, solution=True)
        b.end_page()
    if (b.page - 1) % 2 == 1:
        draw_page(b, "Draw your favorite Christmas memory!", "frame")
    pages = b.finish()
    return pages


if __name__ == "__main__":
    print(build("../output/3-christmas-activity-book-kids-4-8/interior.pdf"))
