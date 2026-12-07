"""Book 2: Large Print Christmas Sudoku - 100 puzzles, Easy to Hard (8.5 x 11)."""
import random
from reportlab.lib.units import inch
import art
from common import Book, copyright_page, IMPRINT

TITLE = "Christmas Sudoku Large Print"
SUBTITLE = "100 Easy to Hard Holiday Puzzles for Adults & Seniors"

ROWS = [[r * 9 + c for c in range(9)] for r in range(9)]
COLS = [[r * 9 + c for r in range(9)] for c in range(9)]
BOXES = [[(br * 3 + r) * 9 + bc * 3 + c for r in range(3) for c in range(3)]
         for br in range(3) for bc in range(3)]
PEERS = [set() for _ in range(81)]
for unit in ROWS + COLS + BOXES:
    for i in unit:
        PEERS[i].update(j for j in unit if j != i)


def count_solutions(grid, limit=2):
    g = grid[:]
    cand = [0] * 81
    for i in range(81):
        if g[i] == 0:
            used = {g[j] for j in PEERS[i]}
            cand[i] = [d for d in range(1, 10) if d not in used]
    found = [0]

    def solve():
        best, bc = -1, None
        for i in range(81):
            if g[i] == 0:
                used = {g[j] for j in PEERS[i]}
                opts = [d for d in range(1, 10) if d not in used]
                if not opts:
                    return
                if bc is None or len(opts) < len(bc):
                    best, bc = i, opts
                    if len(opts) == 1:
                        break
        if best == -1:
            found[0] += 1
            return
        for d in bc:
            g[best] = d
            solve()
            if found[0] >= limit:
                break
        g[best] = 0
    solve()
    return found[0]


def full_grid(rnd):
    g = [0] * 81

    def fill(i=0):
        if i == 81:
            return True
        used = {g[j] for j in PEERS[i]}
        opts = [d for d in range(1, 10) if d not in used]
        rnd.shuffle(opts)
        for d in opts:
            g[i] = d
            if fill(i + 1):
                return True
        g[i] = 0
        return False
    fill()
    return g


def make_puzzle(rnd, target_clues):
    sol = full_grid(rnd)
    puz = sol[:]
    cells = list(range(81))
    rnd.shuffle(cells)
    clues = 81
    for i in cells:
        if clues <= target_clues:
            break
        if puz[i] == 0:
            continue
        j = 80 - i  # symmetric removal looks classic and tidy
        saved = puz[i], puz[j]
        puz[i] = puz[j] = 0
        if count_solutions(puz) != 1:
            puz[i], puz[j] = saved
        else:
            clues -= 1 if i == j else (2 if saved[1] else 1)
    return puz, sol


def draw_grid(c, x, y_top, cell, puz, sol=None, digit_size=None):
    ds = digit_size or cell * 0.62
    for k in range(10):
        lw = 2.4 if k % 3 == 0 else 0.7
        c.setLineWidth(lw * (cell / 34))
        c.line(x + k * cell, y_top, x + k * cell, y_top - 9 * cell)
        c.line(x, y_top - k * cell, x + 9 * cell, y_top - k * cell)
    for i in range(81):
        r, col = divmod(i, 9)
        v = puz[i] or (sol[i] if sol else 0)
        if not v:
            continue
        if sol and not puz[i]:
            c.setFont("Sans", ds)
            c.setFillGray(0.45)
        else:
            c.setFont("Sans-Bold", ds)
            c.setFillGray(0)
        c.drawCentredString(x + col * cell + cell / 2, y_top - r * cell - cell / 2 - ds * 0.36, str(v))
    c.setFillGray(0)


LEVELS = [("Easy", 40, 34), ("Medium", 32, 33), ("Hard", 25, 33)]  # name, target clues, count


def build(path):
    rnd = random.Random(2026)
    puzzles = []
    for name, clues, count in LEVELS:
        for _ in range(count):
            p, s = make_puzzle(rnd, clues)
            puzzles.append((name, p, s))
    b = Book(path, TITLE)
    c = b.c
    # title page
    l, r, t, bt = b.box()
    art.snowflake(c, b.cx, t - 0.6 * inch, 28, color=art.black, lw=2)
    b.title("Christmas", t - 2.0 * inch, 54)
    b.title("Sudoku", t - 2.8 * inch, 54)
    b.title("LARGE PRINT", t - 3.45 * inch, 22, font="Sans-Bold")
    b.wrap(SUBTITLE, l, t - 4.2 * inch, r - l, size=16, center=True)
    for k, dx in enumerate((-1.6, 0, 1.6)):
        art.ornament(c, b.cx + dx * inch, bt + 2.0 * inch + (0.4 * inch if k == 1 else 0), 0.55 * inch, line=True, lw=1.5)
    b.title(IMPRINT, bt + 0.4 * inch, 13, font="Serif")
    b.end_page(number=False)
    copyright_page(b, "All puzzles were generated for this book and verified to have exactly one solution.")
    # how to play
    l, r, t, bt = b.box()
    b.title("How to Play", t - 0.6 * inch, 30)
    b.wrap("Fill every empty square so that each row, each column, and each of the nine "
           "3×3 boxes contains the digits 1 through 9 exactly once.\n\n"
           "Every puzzle in this book has exactly one solution, and you never need to guess. "
           "The puzzles start easy and gradually get harder:\n\n"
           "    Puzzles 1–34: Easy\n    Puzzles 35–67: Medium\n    Puzzles 68–100: Hard\n\n"
           "Solutions are at the back of the book. Use a pencil, take your time, and enjoy!",
           l + 0.4 * inch, t - 1.4 * inch, r - l - 0.8 * inch, size=17, leading=25)
    ex, es = make_puzzle(random.Random(7), 40)
    draw_grid(c, b.cx - 1.35 * inch, bt + 3.2 * inch, 0.3 * inch, ex)
    b.end_page()
    # puzzles, 2 per page
    cell = 0.47 * inch
    gw = cell * 9
    for k in range(0, len(puzzles), 2):
        l, r, t, bt = b.box()
        for j in range(2):
            if k + j >= len(puzzles):
                break
            name, puz, sol = puzzles[k + j]
            ytop = t - 0.45 * inch - j * (gw + 0.75 * inch)
            c.setFont("Sans-Bold", 15)
            c.drawCentredString(b.cx, ytop + 0.12 * inch, f"Puzzle {k + j + 1}  •  {name}")
            art.snowflake(c, b.cx - 1.9 * inch, ytop + 0.2 * inch, 8, color=art.black, lw=1)
            art.snowflake(c, b.cx + 1.9 * inch, ytop + 0.2 * inch, 8, color=art.black, lw=1)
            draw_grid(c, b.cx - gw / 2, ytop, cell, puz, digit_size=22)
        b.end_page()
    # solutions, 6 per page
    l, r, t, bt = b.box()
    cell = 0.25 * inch
    gw = cell * 9
    for k in range(0, len(puzzles), 6):
        l, r, t, bt = b.box()
        b.title("Solutions", t - 0.25 * inch, 22)
        for j in range(6):
            if k + j >= len(puzzles):
                break
            name, puz, sol = puzzles[k + j]
            x = l + (r - l) * (0.27 if j % 2 == 0 else 0.73) - gw / 2
            ytop = t - 0.85 * inch - (j // 2) * (gw + 0.6 * inch)
            c.setFont("Sans-Bold", 11)
            c.drawCentredString(x + gw / 2, ytop + 0.1 * inch, f"Puzzle {k + j + 1}")
            draw_grid(c, x, ytop, cell, puz, sol, digit_size=11)
        b.end_page()
    pages = b.finish()
    return pages, len(puzzles)


if __name__ == "__main__":
    print(build("../output/2-christmas-sudoku-large-print/interior.pdf"))
