"""Original vector Christmas artwork drawn with reportlab primitives.

Every motif works in two modes:
  line=False -> full color (covers, decorations)
  line=True  -> black outline on white (kids' coloring pages)
Shapes made of several parts are drawn with a two-pass "union outline":
thick stroke first, then the fills on top, so only the outer silhouette shows.
"""
import math
import random
from reportlab.lib.colors import Color, HexColor, white, black

RED = HexColor("#B3202A")
DARK_RED = HexColor("#7A1219")
GREEN = HexColor("#1E6B3A")
DARK_GREEN = HexColor("#0F3D22")
GOLD = HexColor("#E0B33A")
CREAM = HexColor("#FBF4E4")
NAVY = HexColor("#0E1E3D")
ICE = HexColor("#DDEFFB")
BROWN = HexColor("#7B4A26")
ORANGE = HexColor("#E8772E")
SKY = HexColor("#2C5C9C")


def _p(c):
    return c.beginPath()


def circle(cx, cy, r):
    def f(c):
        p = _p(c)
        p.circle(cx, cy, r)
        return p
    return f


def ellipse(x1, y1, x2, y2):
    """Ellipse inside the box (x1,y1)-(x2,y2)."""
    def f(c):
        p = _p(c)
        p.ellipse(min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1))
        return p
    return f


def rect(x, y, w, h, r=0):
    def f(c):
        p = _p(c)
        if r:
            p.roundRect(x, y, w, h, r)
        else:
            p.rect(x, y, w, h)
        return p
    return f


def poly(pts):
    def f(c):
        p = _p(c)
        p.moveTo(*pts[0])
        for pt in pts[1:]:
            p.lineTo(*pt)
        p.close()
        return p
    return f


def rot_rect(cx, cy, w, h, ang):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for dx, dy in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]:
        pts.append((cx + dx * ca - dy * sa, cy + dx * sa + dy * ca))
    return poly(pts)


def draw_parts(c, parts, fill, line=False, lw=2.0, stroke=black):
    """Union-outline draw of several path-producing callables."""
    c.saveState()
    c.setLineJoin(1)
    c.setLineCap(1)
    if line or stroke is not None:
        c.setStrokeColor(black if line else stroke)
        c.setLineWidth(lw * 2)
        for f in parts:
            c.drawPath(f(c), stroke=1, fill=0)
    c.setFillColor(white if line else fill)
    for f in parts:
        c.drawPath(f(c), stroke=0, fill=1)
    c.restoreState()


def detail(c, line, color, lw=1.6):
    c.setStrokeColor(black if line else color)
    c.setFillColor(black if line else color)
    c.setLineWidth(lw)
    c.setLineCap(1)
    c.setLineJoin(1)


# ---------------------------------------------------------------- motifs
def snowflake(c, x, y, r, color=white, lw=None):
    c.saveState()
    c.setStrokeColor(color)
    c.setLineWidth(lw or max(0.6, r / 9))
    c.setLineCap(1)
    for i in range(6):
        a = math.radians(i * 60 + 90)
        ex, ey = x + r * math.cos(a), y + r * math.sin(a)
        c.line(x, y, ex, ey)
        for t, bl in ((0.55, 0.35), (0.8, 0.22)):
            bx, by = x + r * t * math.cos(a), y + r * t * math.sin(a)
            for s in (-1, 1):
                b = a + s * math.radians(45)
                c.line(bx, by, bx + r * bl * math.cos(b), by + r * bl * math.sin(b))
    c.restoreState()


def star_pts(x, y, r, points=5, inner=0.45, rot=90):
    pts = []
    for i in range(points * 2):
        rr = r if i % 2 == 0 else r * inner
        a = math.radians(rot + i * 180 / points)
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    return pts


def star(c, x, y, r, fill=GOLD, line=False, lw=2, stroke=None):
    draw_parts(c, [poly(star_pts(x, y, r))], fill, line, lw, stroke)


def tree(c, x, y, w, h, fill=GREEN, line=False, lw=2, stroke=None,
         ornaments=True, topper=True, seed=1):
    """x,y = bottom center of trunk."""
    trunk_h = h * 0.1
    tiers = 3
    parts = [rect(x - w * 0.08, y, w * 0.16, trunk_h + 2)]
    tops = []
    base = y + trunk_h
    th = (h - trunk_h) / tiers * 1.35
    for i in range(tiers):
        tw = w * (1 - i * 0.24)
        by = base + i * (h - trunk_h) / tiers * 0.82
        ty = by + th
        tops.append(ty)
        parts.append(poly([(x - tw / 2, by), (x + tw / 2, by), (x, ty)]))
    # trunk in brown, tiers in green (draw trunk separately for color)
    if line:
        draw_parts(c, parts, white, True, lw)
    else:
        draw_parts(c, parts[:1], BROWN, False, lw, stroke)
        draw_parts(c, parts[1:], fill, False, lw, stroke)
    peak = max(tops)
    if ornaments:
        rnd = random.Random(seed)
        cols = [RED, GOLD, white, HexColor("#3A7BD5")]
        for i in range(tiers):
            tw = w * (1 - i * 0.24)
            by = base + i * (h - trunk_h) / tiers * 0.82
            for k in range(3 - (i == 2)):
                fx = (k + 1) / (4 - (i == 2)) - 0.5
                ox = x + fx * tw * 0.7
                oy = by + th * 0.12 + rnd.uniform(0, th * 0.12)
                r = w * 0.045
                draw_parts(c, [circle(ox, oy, r)], rnd.choice(cols), line, lw * 0.6,
                           None if not line else black)
    if topper:
        star(c, x, peak, w * 0.11, GOLD, line, lw, stroke)
    return peak


def ornament(c, x, y, r, fill=RED, line=False, lw=2, stroke=None, band=GOLD):
    parts = [circle(x, y, r), rect(x - r * 0.25, y + r * 0.88, r * 0.5, r * 0.3, r * 0.05)]
    draw_parts(c, parts, fill, line, lw, stroke)
    c.saveState()
    detail(c, line, band, lw * 1.0 if line else r * 0.12)
    # zig-zag band
    p = c.beginPath()
    n = 8
    for i in range(n + 1):
        t = i / n
        xx = x - r * 0.97 + t * r * 1.94
        yy = y + (r * 0.12 if i % 2 else -r * 0.12)
        # keep inside circle
        lim = math.sqrt(max(r * r - (xx - x) ** 2, 0)) * 0.95
        yy = max(min(yy, y + lim), y - lim)
        (p.moveTo if i == 0 else p.lineTo)(xx, yy)
    c.drawPath(p, stroke=1, fill=0)
    # hook
    c.setFillColor(white)
    c.setStrokeColor(black if line else HexColor("#888888"))
    c.setLineWidth(lw * 0.7)
    c.circle(x, y + r * 1.32, r * 0.13, stroke=1, fill=0)
    if not line:  # highlight
        c.setFillColor(Color(1, 1, 1, alpha=0.35))
        c.circle(x - r * 0.38, y + r * 0.38, r * 0.2, stroke=0, fill=1)
    c.restoreState()


def gift(c, x, y, w, h, fill=RED, ribbon=GOLD, line=False, lw=2, stroke=None):
    lid_h = h * 0.18
    parts = [rect(x + w * 0.04, y, w * 0.92, h - lid_h), rect(x, y + h - lid_h, w, lid_h)]
    draw_parts(c, parts, fill, line, lw, stroke)
    rw = w * 0.14
    rparts = [rect(x + w / 2 - rw / 2, y, rw, h)]
    draw_parts(c, rparts, ribbon, line, lw * 0.8, stroke)
    # bow
    bow = [ellipse(x + w / 2 - w * 0.36, y + h - w * 0.02, x + w / 2, y + h + w * 0.2),
           ellipse(x + w / 2, y + h - w * 0.02, x + w / 2 + w * 0.36, y + h + w * 0.2),
           circle(x + w / 2, y + h + w * 0.04, w * 0.06)]
    draw_parts(c, bow, ribbon, line, lw * 0.8, stroke)
    if line:
        c.saveState()
        detail(c, True, black, lw)
        c.line(x, y + h - lid_h, x + w, y + h - lid_h)
        c.restoreState()


def snowman(c, x, y, s, line=False, lw=2, stroke=None, body=white):
    """x,y = bottom center; s ~ total height."""
    r1, r2, r3 = s * 0.2, s * 0.15, s * 0.11
    y1 = y + r1
    y2 = y1 + r1 + r2 * 0.75
    y3 = y2 + r2 + r3 * 0.75
    stroke = stroke if stroke is not None else HexColor("#9DB6CC")
    # arms behind
    c.saveState()
    detail(c, line, BROWN, s * 0.018)
    c.line(x - r2 * 0.9, y2 + r2 * 0.2, x - r2 * 2.0, y2 + r2 * 0.9)
    c.line(x - r2 * 1.7, y2 + r2 * 0.7, x - r2 * 1.85, y2 + r2 * 1.15)
    c.line(x + r2 * 0.9, y2 + r2 * 0.2, x + r2 * 2.0, y2 + r2 * 0.9)
    c.line(x + r2 * 1.7, y2 + r2 * 0.7, x + r2 * 1.95, y2 + r2 * 0.6)
    c.restoreState()
    draw_parts(c, [circle(x, y1, r1), circle(x, y2, r2), circle(x, y3, r3)], body, line, lw, stroke)
    # hat
    hat = [rect(x - r3 * 1.05, y3 + r3 * 0.7, r3 * 2.1, r3 * 0.22),
           rect(x - r3 * 0.7, y3 + r3 * 0.8, r3 * 1.4, r3 * 1.1)]
    draw_parts(c, hat, HexColor("#222222"), line, lw, None)
    if not line:
        c.setFillColor(RED)
        c.rect(x - r3 * 0.7, y3 + r3 * 0.95, r3 * 1.4, r3 * 0.22, stroke=0, fill=1)
    # scarf
    scarf = [rect(x - r3 * 1.0, y3 - r3 * 1.0, r3 * 2.0, r3 * 0.38, r3 * 0.15),
             rot_rect(x + r3 * 0.55, y3 - r3 * 1.6, r3 * 0.4, r3 * 1.1, -10)]
    draw_parts(c, scarf, RED, line, lw, None)
    # face
    c.saveState()
    detail(c, line, HexColor("#222222"))
    c.circle(x - r3 * 0.35, y3 + r3 * 0.25, r3 * 0.09, stroke=0, fill=1)
    c.circle(x + r3 * 0.35, y3 + r3 * 0.25, r3 * 0.09, stroke=0, fill=1)
    for i in range(5):
        a = math.radians(-150 + i * 30)
        c.circle(x + r3 * 0.5 * math.cos(a), y3 - r3 * 0.05 + r3 * 0.5 * math.sin(a) + r3 * 0.0,
                 r3 * 0.05, stroke=0, fill=1)
    for i in range(3):
        c.circle(x, y2 + r2 * 0.45 - i * r2 * 0.45, r2 * 0.08, stroke=0, fill=1)
    c.restoreState()
    nose = [poly([(x, y3 + r3 * 0.08), (x, y3 - r3 * 0.12), (x + r3 * 0.75, y3 - r3 * 0.06)])]
    draw_parts(c, nose, ORANGE, line, lw * 0.6, None)
    return y3 + r3 * 1.9


def stocking(c, x, y, s, fill=RED, line=False, lw=2, stroke=None):
    """x,y = bottom-left of the toe area; s = height."""
    w = s * 0.42

    def boot(cc):
        p = cc.beginPath()
        p.moveTo(x + w * 0.35, y + s * 0.85)
        p.lineTo(x + w * 0.35 + w, y + s * 0.85)
        p.lineTo(x + w * 0.35 + w, y + s * 0.3)
        p.curveTo(x + w * 1.35, y + s * 0.02, x + w * 0.9, y - s * 0.02, x + w * 0.45, y + s * 0.03)
        p.curveTo(x - w * 0.15, y + s * 0.06, x - w * 0.15, y + s * 0.35, x + w * 0.2, y + s * 0.4)
        p.lineTo(x + w * 0.35, y + s * 0.45)
        p.close()
        return p
    draw_parts(c, [boot], fill, line, lw, stroke)
    cuff = [rect(x + w * 0.22, y + s * 0.82, w * 1.26, s * 0.2, s * 0.04)]
    draw_parts(c, cuff, white, line, lw, stroke if stroke else HexColor("#CCCCCC"))
    heel = [ellipse(x + w * 0.0, y + s * 0.03, x + w * 0.42, y + s * 0.3)]
    draw_parts(c, heel, white if not line else white, line, lw * 0.7, None if not line else black)


def candy_cane(c, x, y, h, line=False, lw=2):
    """x,y = bottom of the straight part."""
    wd = h * 0.13
    r = h * 0.18

    def path(cc):
        p = cc.beginPath()
        p.moveTo(x, y)
        p.lineTo(x, y + h - r)
        p.arcTo(x, y + h - 2 * r, x + 2 * r, y + h, 180, -180)
        p.lineTo(x + 2 * r, y + h - r * 1.3)
        return p
    c.saveState()
    c.setLineCap(1)
    c.setLineJoin(1)
    c.setStrokeColor(black if line else HexColor("#BBBBBB"))
    c.setLineWidth(wd + lw * 2)
    c.drawPath(path(c), stroke=1, fill=0)
    c.setStrokeColor(white)
    c.setLineWidth(wd)
    c.drawPath(path(c), stroke=1, fill=0)
    # stripes along straight section
    c.setStrokeColor(black if line else RED)
    c.setLineWidth(lw if line else wd * 0.35)
    k = y + wd * 0.4
    while k < y + h - r - wd * 0.5:
        c.line(x - wd / 2 + 0.8, k, x + wd / 2 - 0.8, k + wd * 0.55)
        if line:
            c.line(x - wd / 2 + 0.8, k + wd * 0.35, x + wd / 2 - 0.8, k + wd * 0.9)
        k += wd * 1.1
    c.restoreState()


def holly(c, x, y, s, line=False, lw=1.5):
    def leaf(ang):
        def f(cc):
            a = math.radians(ang)
            L = s
            pts = []
            for i in range(7):
                t = i / 6
                pts.append((t * L, (0.28 * L) * math.sin(t * math.pi) * (1.12 if i % 2 else 0.85)))
            for i in range(6, -1, -1):
                t = i / 6
                pts.append((t * L, -(0.28 * L) * math.sin(t * math.pi) * (1.12 if i % 2 else 0.85)))
            p = cc.beginPath()
            for j, (px, py) in enumerate(pts):
                X = x + px * math.cos(a) - py * math.sin(a)
                Y = y + px * math.sin(a) + py * math.cos(a)
                (p.moveTo if j == 0 else p.lineTo)(X, Y)
            p.close()
            return p
        return f
    draw_parts(c, [leaf(20), leaf(160)], GREEN, line, lw, DARK_GREEN if not line else None)
    berries = [circle(x - s * 0.1, y + s * 0.1, s * 0.13), circle(x + s * 0.12, y + s * 0.12, s * 0.13),
               circle(x, y - s * 0.08, s * 0.13)]
    draw_parts(c, berries, RED, line, lw, DARK_RED if not line else None)


def bell(c, x, y, s, fill=GOLD, line=False, lw=2):
    def body(cc):
        p = cc.beginPath()
        p.moveTo(x - s * 0.5, y)
        p.curveTo(x - s * 0.38, y + s * 0.15, x - s * 0.4, y + s * 0.85, x, y + s * 0.9)
        p.curveTo(x + s * 0.4, y + s * 0.85, x + s * 0.38, y + s * 0.15, x + s * 0.5, y)
        p.close()
        return p
    draw_parts(c, [circle(x, y - s * 0.02, s * 0.11), body], fill, line, lw,
               None if line else HexColor("#9A7A1E"))
    draw_parts(c, [rect(x - s * 0.55, y - s * 0.04, s * 1.1, s * 0.1, s * 0.05)], fill, line, lw,
               None if line else HexColor("#9A7A1E"))


def gingerbread(c, x, y, s, line=False, lw=2):
    """x,y = bottom center, s = height."""
    hr = s * 0.17
    hy = y + s - hr
    parts = [circle(x, hy, hr),
             rect(x - s * 0.17, y + s * 0.25, s * 0.34, s * 0.45, s * 0.12),
             rot_rect(x - s * 0.27, y + s * 0.58, s * 0.3, s * 0.14, 20),
             rot_rect(x + s * 0.27, y + s * 0.58, s * 0.3, s * 0.14, -20),
             rot_rect(x - s * 0.13, y + s * 0.17, s * 0.15, s * 0.36, -15),
             rot_rect(x + s * 0.13, y + s * 0.17, s * 0.15, s * 0.36, 15)]
    # round the limb ends
    parts += [circle(x - s * 0.41, y + s * 0.63, s * 0.07), circle(x + s * 0.41, y + s * 0.63, s * 0.07),
              circle(x - s * 0.17, y + s * 0.02, s * 0.075), circle(x + s * 0.17, y + s * 0.02, s * 0.075)]
    draw_parts(c, parts, HexColor("#B0692E"), line, lw, None if line else HexColor("#7A4219"))
    c.saveState()
    detail(c, line, white, lw * 0.8)
    c.circle(x - hr * 0.35, hy + hr * 0.2, hr * 0.1, stroke=0, fill=1)
    c.circle(x + hr * 0.35, hy + hr * 0.2, hr * 0.1, stroke=0, fill=1)
    c.arc(x - hr * 0.45, hy - hr * 0.6, x + hr * 0.45, hy + hr * 0.05, 200, 140)
    for i in range(3):
        c.circle(x, y + s * 0.58 - i * s * 0.11, s * 0.03, stroke=0 if not line else 1, fill=1 if not line else 0)
    c.restoreState()


def house(c, x, y, w, line=False, lw=2):
    h = w * 0.6
    parts = [rect(x, y, w, h)]
    roof = [poly([(x - w * 0.08, y + h), (x + w * 1.08, y + h), (x + w / 2, y + h + w * 0.42)])]
    chim = [rect(x + w * 0.7, y + h + w * 0.1, w * 0.1, w * 0.3)]
    draw_parts(c, chim, RED, line, lw)
    draw_parts(c, parts, HexColor("#C98A4B"), line, lw)
    draw_parts(c, roof, DARK_RED, line, lw)
    # snow on roof
    def snow(cc):
        p = cc.beginPath()
        p.moveTo(x - w * 0.08, y + h)
        p.lineTo(x + w / 2, y + h + w * 0.42)
        p.lineTo(x + w * 1.08, y + h)
        for i in range(8, -1, -1):
            t = i / 8
            p.lineTo(x + w * 1.08 - (1 - t) * w * 1.16, y + h - (w * 0.03 if i % 2 else 0) + 0)
        p.close()
        return p
    draw_parts(c, [poly([(x - w * 0.08, y + h), (x + w / 2, y + h + w * 0.42), (x + w * 1.08, y + h),
                         (x + w * 1.0, y + h + w * 0.04), (x + w / 2, y + h + w * 0.34),
                         (x + 0, y + h + w * 0.04)])], white, line, lw, HexColor("#BBCCDD"))
    draw_parts(c, [rect(x + w * 0.42, y, w * 0.16, h * 0.55, w * 0.02)], GREEN, line, lw)
    for wx in (x + w * 0.1, x + w * 0.7):
        draw_parts(c, [rect(wx, y + h * 0.45, w * 0.2, w * 0.18)], HexColor("#FFE08A"), line, lw)
        c.saveState()
        detail(c, line, BROWN, lw * 0.8)
        c.line(wx + w * 0.1, y + h * 0.45, wx + w * 0.1, y + h * 0.45 + w * 0.18)
        c.line(wx, y + h * 0.45 + w * 0.09, wx + w * 0.2, y + h * 0.45 + w * 0.09)
        c.restoreState()
    ornament_like = [RED, GOLD, GREEN, HexColor("#3A7BD5")]
    c.saveState()
    detail(c, line, black, 0.8)
    c.line(x - w * 0.08, y + h, x + w * 1.08, y + h)
    for i in range(13):
        bx = x - w * 0.05 + i * w * 1.1 / 12
        c.setFillColor(white if line else ornament_like[i % 4])
        c.setStrokeColor(black)
        c.circle(bx, y + h - w * 0.03, w * 0.017, stroke=1, fill=1)
    c.restoreState()
    wreath(c, x + w / 2, y + h * 0.75, w * 0.07, line, lw * 0.7)


def wreath(c, x, y, r, line=False, lw=1.5):
    parts = []
    n = 14
    for i in range(n):
        a = 2 * math.pi * i / n
        px, py = x + r * math.cos(a), y + r * math.sin(a)
        parts.append(circle(px, py, r * 0.38))
    draw_parts(c, parts, GREEN, line, lw, DARK_GREEN if not line else None)
    c.saveState()
    c.setFillColor(white if line else CREAM)
    c.circle(x, y, r * 0.58, stroke=0, fill=1)
    if line:
        c.setStrokeColor(black)
        c.setLineWidth(lw)
        c.circle(x, y, r * 0.58, stroke=1, fill=0)
    c.restoreState()
    bow = [poly([(x, y - r), (x - r * 0.6, y - r * 0.7), (x - r * 0.6, y - r * 1.3)]),
           poly([(x, y - r), (x + r * 0.6, y - r * 0.7), (x + r * 0.6, y - r * 1.3)]),
           circle(x, y - r, r * 0.16)]
    draw_parts(c, bow, RED, line, lw, DARK_RED if not line else None)


def candle(c, x, y, w, h, fill=RED, line=False, lw=2):
    draw_parts(c, [rect(x - w / 2, y, w, h, w * 0.1)], fill, line, lw)
    def flame(cc):
        p = cc.beginPath()
        fy = y + h + w * 0.1
        p.moveTo(x, fy)
        p.curveTo(x - w * 0.45, fy + w * 0.2, x - w * 0.1, fy + w * 0.7, x, fy + w * 1.0)
        p.curveTo(x + w * 0.1, fy + w * 0.7, x + w * 0.45, fy + w * 0.2, x, fy)
        p.close()
        return p
    draw_parts(c, [flame], GOLD, line, lw * 0.8, None if line else ORANGE)


def scatter_snow(c, x0, y0, x1, y1, n, seed=3, color=white, rmin=4, rmax=14, avoid=None):
    rnd = random.Random(seed)
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if avoid and any(ax0 < x < ax1 and ay0 < y < ay1 for ax0, ay0, ax1, ay1 in avoid):
            continue
        snowflake(c, x, y, rnd.uniform(rmin, rmax), color)


def dots(c, x0, y0, x1, y1, n, seed=5, color=white, rmax=2.2, alpha=0.8, avoid=None):
    rnd = random.Random(seed)
    c.saveState()
    col = Color(color.red, color.green, color.blue, alpha=alpha)
    c.setFillColor(col)
    for _ in range(n):
        x, y, r = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(0.6, rmax)
        if avoid and any(ax0 < x < ax1 and ay0 < y < ay1 for ax0, ay0, ax1, ay1 in avoid):
            continue
        c.circle(x, y, r, stroke=0, fill=1)
    c.restoreState()


def corner_holly(c, book, size=22):
    """Small festive decoration in the top corners of an interior page (grayscale-safe)."""
    l, r, t, b = book.box()
    holly(c, l + size * 0.6, t + size * 0.15, size, line=True, lw=1)
    holly(c, r - size * 0.6, t + size * 0.15, size, line=True, lw=1)
