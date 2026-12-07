"""Word search generator + renderer (used by the adult and the kids books)."""
import random
import string

ALL_DIRS = [(0, 1), (1, 0), (1, 1), (-1, 1), (0, -1), (-1, 0), (-1, -1), (1, -1)]
EASY_DIRS = [(0, 1), (1, 0)]
# letters strings we never want to appear by accident in the random filler
BLOCK = ["SEX", "FUCK", "SHIT", "DAMN", "HELL", "CUNT", "DICK", "PISS", "COCK", "SLUT",
         "FAG", "NAZI", "KILL", "DIE", "ASS", "TIT", "CUM", "RAPE", "PORN", "BITCH"]


def clean(word):
    return "".join(ch for ch in word.upper() if ch in string.ascii_uppercase)


class WordSearch:
    def __init__(self, title, words, size=15, dirs=None, weights=None, seed=0, max_words=None):
        self.title = title
        self.size = size
        rnd = random.Random(seed)
        words = [w for w in words if 3 <= len(clean(w)) <= size]
        # drop duplicates and words hidden inside other words (keeps the answer key unambiguous)
        seen, keep = set(), []
        for w in words:
            cw = clean(w)
            if cw in seen:
                continue
            others = [clean(o) for o in words if clean(o) != cw]
            if any(cw in o or cw[::-1] in o for o in others):
                continue
            seen.add(cw)
            keep.append(w)
        words = keep
        if max_words:
            words = words[:max_words]
        self.words = words
        dirs = dirs or ALL_DIRS
        weights = weights or [1] * len(dirs)
        for attempt in range(400):
            grid = [[None] * size for _ in range(size)]
            placed = {}
            ok = True
            for w in sorted(words, key=lambda x: -len(clean(x))):
                cw = clean(w)
                spots = None
                for _ in range(600):
                    d = rnd.choices(dirs, weights)[0]
                    r0, c0 = rnd.randrange(size), rnd.randrange(size)
                    r1, c1 = r0 + d[0] * (len(cw) - 1), c0 + d[1] * (len(cw) - 1)
                    if not (0 <= r1 < size and 0 <= c1 < size):
                        continue
                    cells = [(r0 + d[0] * i, c0 + d[1] * i) for i in range(len(cw))]
                    if all(grid[r][c] in (None, cw[i]) for i, (r, c) in enumerate(cells)):
                        spots = cells
                        break
                if not spots:
                    ok = False
                    break
                for i, (r, c) in enumerate(spots):
                    grid[r][c] = cw[i]
                placed[w] = spots
            if not ok:
                continue
            # fill with letters weighted toward the puzzle's own letters (harder, more natural)
            pool = "".join(clean(w) for w in words) + string.ascii_uppercase
            for r in range(size):
                for c in range(size):
                    if grid[r][c] is None:
                        grid[r][c] = rnd.choice(pool)
            if self._has_blocked(grid, placed) or not self._unique(grid, placed):
                continue
            self.grid, self.placed = grid, placed
            return
        raise RuntimeError(f"could not build puzzle {title}")

    def _has_blocked(self, grid, placed):
        """True if random filler accidentally spells a blocked word.
        Matches lying entirely inside one real hidden word (e.g. MOLASSES) are fine."""
        n = self.size
        word_cells = [set(cells) for cells in placed.values()]
        for r in range(n):
            for c in range(n):
                for d in ALL_DIRS:
                    s, cells, rr, cc = "", [], r, c
                    while 0 <= rr < n and 0 <= cc < n and len(s) < 6:
                        s += grid[rr][cc]
                        cells.append((rr, cc))
                        if s in BLOCK and not any(set(cells) <= wc for wc in word_cells):
                            return True
                        rr += d[0]
                        cc += d[1]
        return False

    def _unique(self, grid, placed):
        """Every hidden word must appear exactly once (so the answer key is unambiguous)."""
        targets = {clean(w): 0 for w in placed}
        n = self.size
        for r in range(n):
            for c in range(n):
                for d in ALL_DIRS:
                    s, rr, cc = "", r, c
                    while 0 <= rr < n and 0 <= cc < n:
                        s += grid[rr][cc]
                        if s in targets:
                            targets[s] += 1
                        rr += d[0]
                        cc += d[1]
        # palindromes are counted twice (forwards + backwards from the other end)
        return all(v == (2 if k == k[::-1] else 1) for k, v in targets.items())

    # ------------------------------------------------------------ drawing
    def draw_grid(self, c, x, y_top, cell, font="Mono-Bold", fsize=None, solution=False,
                  frame=True):
        n = self.size
        fsize = fsize or cell * 0.62
        if frame:
            c.saveState()
            c.setLineWidth(max(0.6, cell * 0.04))
            c.roundRect(x - cell * 0.25, y_top - n * cell - cell * 0.25, n * cell + cell * 0.5,
                        n * cell + cell * 0.5, cell * 0.3, stroke=1, fill=0)
            c.restoreState()
        if solution:
            c.saveState()
            c.setLineCap(1)
            c.setStrokeGray(0.72)
            c.setLineWidth(cell * 0.62)
            for w, cells in self.placed.items():
                (r0, c0), (r1, c1) = cells[0], cells[-1]
                c.line(x + c0 * cell + cell / 2, y_top - r0 * cell - cell / 2,
                       x + c1 * cell + cell / 2, y_top - r1 * cell - cell / 2)
            c.restoreState()
        hit = set()
        for cells in self.placed.values():
            hit.update(cells)
        c.setFont(font, fsize)
        for r in range(n):
            for col in range(n):
                if solution and (r, col) not in hit:
                    c.setFillGray(0.7)
                else:
                    c.setFillGray(0)
                c.drawCentredString(x + col * cell + cell / 2, y_top - r * cell - cell / 2 - fsize * 0.36,
                                    self.grid[r][col])
        c.setFillGray(0)
