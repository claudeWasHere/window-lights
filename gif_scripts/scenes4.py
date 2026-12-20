"""Dec 2026 batch: ringing bells, night stars, and redrawn gingerbread / hohoho / snowman / ribbon / wreath.
Shapes are drawn with PIL on a millimetre canvas, then each LED takes the average over its own cell,
so proportions match the real window. Run: python3 gif_scripts/scenes4.py [name ...]"""
import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__)); ROOT = _os.path.dirname(HERE)
import math, random, sys, json
src = open(HERE + '/scenes3.py').read()
exec(src.split('# ---------------- 1. snow piling')[0])   # pack.py helpers + X, Y, RY, RX, sky(), blob(), frame_from()

# ---------- mm canvas ----------
S = 0.5                                   # canvas px per mm
CW, CH = int(800 * S), int(1800 * S)
PX = np.clip(((X + 400) * S).astype(int), 0, CW - 1)
PY = np.clip(((1800 - Y) * S).astype(int), 0, CH - 1)
HX, HY = int(15 * S), int(19 * S)        # half cell sampled per LED (cell is 33 x 43 mm)

def layer():
    im = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)

def P(x, y): return ((x + 400) * S, (1800 - y) * S)

def poly(d, pts, c): d.polygon([P(x, y) for x, y in pts], fill=tuple(int(v) for v in c) + (255,))

def ell(d, cx, cy, rx, ry, c): d.ellipse([P(cx - rx, cy + ry), P(cx + rx, cy - ry)], fill=tuple(int(v) for v in c) + (255,))

def comp(cols, im, sharp=True):
    """composite an RGBA mm-canvas over per-LED colours, averaging each LED's cell"""
    a = np.asarray(im, np.float32) / 255.0
    rgb = a[..., :3] * a[..., 3:4]; al = a[..., 3]
    def box(ch):
        ii = np.zeros((CH + 1, CW + 1) + ch.shape[2:], np.float32)
        ii[1:, 1:] = ch.cumsum(0).cumsum(1)
        y0 = np.clip(PY - HY, 0, CH); y1 = np.clip(PY + HY + 1, 0, CH)
        x0 = np.clip(PX - HX, 0, CW); x1 = np.clip(PX + HX + 1, 0, CW)
        n = ((y1 - y0) * (x1 - x0)).reshape((-1,) + (1,) * (ch.ndim - 2))
        return (ii[y1, x1] - ii[y0, x1] - ii[y1, x0] + ii[y0, x0]) / n
    m = box(al); c = box(rgb)
    col = c / np.maximum(m, 1e-6)[:, None]
    if sharp: m = np.clip((m - 0.3) / 0.35, 0, 1)
    cols[:] = cols * (1 - m[:, None]) + col * 255 * m[:, None]
    return cols

def dot(cols, x, y, c, maxd=40):
    """light the single LED nearest (x, y) mm - crisp details smaller than one LED"""
    d2 = ((X - x) / 33.3) ** 2 + ((Y - y) / 42.9) ** 2
    i = int(np.argmin(d2))
    if d2[i] * 1500 < maxd ** 2: cols[i] = c
    return cols

HX2, HY2 = int(16.6 * S), int(21.4 * S)     # whole cell, so neighbouring LEDs tile
def crisp(cols, im):
    """each LED takes the ONE colour covering most of its cell (no blending = sharp on the window)"""
    a = np.asarray(im)
    on = a[..., 3] > 127
    key = (a[..., 0].astype(np.int64) << 16) | (a[..., 1].astype(np.int64) << 8) | a[..., 2]
    labs = np.unique(key[on])
    y0 = np.clip(PY - HY2, 0, CH); y1 = np.clip(PY + HY2 + 1, 0, CH)
    x0 = np.clip(PX - HX2, 0, CW); x1 = np.clip(PX + HX2 + 1, 0, CW)
    def cnt(m):
        ii = np.zeros((CH + 1, CW + 1), np.int32); ii[1:, 1:] = m.cumsum(0).cumsum(1)
        return ii[y1, x1] - ii[y0, x1] - ii[y1, x0] + ii[y0, x0]
    best = cnt(~on).astype(float); pick = np.full(NC, -1)
    for j, k in enumerate(labs):
        c = cnt(on & (key == k))
        w = c > best; best[w] = c[w]; pick[w] = j
    for j, k in enumerate(labs):
        cols[pick == j] = ((k >> 16) & 255, (k >> 8) & 255, k & 255)
    return cols

def rot(pts, ang, ox, oy, sc=1.0, flip=False):
    """local (u right, v down) unit coords -> mm, rotated about pivot (ox, oy)"""
    ca, sa = math.cos(ang), math.sin(ang); out = []
    for u, v in pts:
        u, v = u * sc, -v * sc
        out.append((ox + u * ca - v * sa, oy + u * sa + v * ca))
    return out

def mix(a, b, k): return tuple(a[i] + (b[i] - a[i]) * k for i in range(3))

# ================= 1. ringing bells (new) =================
GOLD, GOLD_D, GOLD_HI = (255, 185, 20), (235, 130, 0), (255, 240, 160)
RED, RED_HI, HOLLY = (235, 15, 30), (255, 90, 100), (30, 200, 60)
PROFILE = [(0, 0), (.05, .12), (.12, .2), (.25, .25), (.45, .28), (.62, .32), (.75, .38), (.85, .45), (.93, .5), (1, .5)]

def bell(d, ox, oy, ang, h, clap):
    R_ = [(w, v) for v, w in PROFILE]; L_ = [(-w, v) for v, w in reversed(PROFILE)]
    cx, cy = rot([(clap, 1.08)], ang, ox, oy, h)[0]
    ell(d, cx, cy, .1 * h, .09 * h, GOLD_HI)                                                           # clapper
    poly(d, rot(R_ + L_, ang, ox, oy, h), GOLD)
    poly(d, rot([(.22, .55), (.5, .9), (.5, 1.0), (.25, 1.0), (.2, .62)], ang, ox, oy, h), GOLD_D)     # shade side
    poly(d, rot([(-.16, .4), (-.26, .4), (-.44, .88), (-.32, .88)], ang, ox, oy, h), GOLD_HI)          # highlight
    # bow over the crown of the bell
    poly(d, rot([(0, .14), (-.4, -.08), (-.42, .3)], ang, ox, oy, h), RED)
    poly(d, rot([(0, .14), (.4, -.08), (.42, .3)], ang, ox, oy, h), RED)
    poly(d, rot([(-.03, .14), (-.2, .5), (-.1, .54), (.03, .16)], ang, ox, oy, h), RED)
    poly(d, rot([(.03, .14), (.2, .5), (.1, .54), (-.03, .16)], ang, ox, oy, h), RED)
    cx, cy = rot([(0, .14)], ang, ox, oy, h)[0]
    ell(d, cx, cy, .09 * h, .08 * h, RED_HI)

# Hand-drawn on the LED grid: each bell fills one glazing-bar section (8 LEDs wide x 8 tall).
BELL_PX = ["RR....RR",
           "RRRKKRRR",
           "H.GGGG.H",
           "..WGGD..",
           ".WGGGGD.",
           ".WGGGGD.",
           "GGGGGGDD",
           "...CC..."]
BELL_PAL = {'R': RED, 'K': (255, 130, 140), 'H': HOLLY, 'G': GOLD, 'D': GOLD_D, 'W': GOLD_HI, 'C': GOLD_HI}
DING = ["..W..", "..W..", "WWOWW", "..W..", "..W.."]
SWING = [0, 16, 28, 16, 0, -16, -28, -16] * 2     # degrees per frame while ringing (pivot at the bow)

SUB = [(ox, oy) for ox in (-11, 0, 11) for oy in (-14, 0, 14)]
def draw_bell(a, px, py, deg):
    """rotate the hand-drawn bell about its bow knot (px, py in mm) - the mouth travels in an arc.
    Each LED samples 9 points of its cell and takes the majority, so the rotated bell stays solid."""
    th = math.radians(deg); ct, st = math.cos(th), math.sin(th)
    near = np.where((abs(X - px) < 330) & (Y < py + 120) & (Y > py - 400))[0]
    for i in near:
        votes = {}
        for ox, oy in SUB:
            dx, dy = X[i] + ox - px, py - (Y[i] + oy)
            u = dx * ct - dy * st; v = dx * st + dy * ct
            c = int(round(u / 33.3 + 3.5)); r = int(round(v / 42.9 + 1))
            ch = BELL_PX[r][c] if 0 <= r < 7 and 0 <= c < 8 else '.'
            votes[ch] = votes.get(ch, 0) + 1
        ink = {k: n for k, n in votes.items() if k != '.'}
        if ink and sum(ink.values()) >= 4:
            ch = max(ink, key=ink.get)
            a[RY[i], RX[i]] = BELL_PAL[ch]
    # clapper hangs below the mouth and lags behind the swing
    tc = math.radians(deg * 0.45)
    cx, cy = px + 6.1 * 42.9 * math.sin(tc), py - 6.1 * 42.9 * math.cos(tc)
    d2 = ((X - cx) / 33.3) ** 2 + ((Y - cy) / 42.9) ** 2
    for i in np.argsort(d2)[:2]:
        if d2[i] < 1.1 and not a[RY[i], RX[i]].any(): a[RY[i], RX[i]] = GOLD_HI

def ringing_bells():
    NF = 68
    # (pivot x mm, pivot y mm, col of the "ding" sparkle in the other pane): top right, middle left, lower right
    B = [(202, 1487, 5), (-202, 1067, 16), (202, 687, 5)]
    rows0 = [2, 11, 19]
    Rr = random.Random(2); tw = [(Rr.randrange(NC), Rr.random() * 6.28) for _ in range(12)]
    fr = []
    for f in range(NF):
        cols = np.zeros((NC, 3))
        for i, ph in tw:
            if math.sin(ph + f / NF * 2 * math.pi * 2) > 0.85: cols[i] = (255, 200, 90)
        a = frame_from(cols)
        for b, (px, py, dc) in enumerate(B):
            t = f - b * 12
            deg = SWING[t] if 0 <= t < 16 else 0
            draw_bell(a, px, py, deg)
            r0 = rows0[b]
            if 0 <= t < 16 and abs(deg) == 28:                       # ding!
                for y, row in enumerate(DING):
                    for x, ch in enumerate(row):
                        if ch != '.': a[r0 + 2 + y, dc - 1 + x] = (255, 255, 255) if ch == 'O' else (255, 220, 100)
            elif 0 <= t < 16 and abs(deg) == 16 and t and abs(SWING[t - 1]) == 28:
                a[r0 + 4, dc + 1] = (255, 220, 100)
        fr.append(a)
    return fr

# ================= 2. night stars (new) =================
NAVY, STAR_LO, STAR_HI = (14, 26, 128), (120, 165, 235), (235, 248, 255)
STARS = [(-190, 1420, 165), (225, 1335, 100), (180, 1010, 190), (-200, 880, 95), (215, 620, 100), (-170, 440, 150)]

def sparkle(d, cx, cy, r, c, aspect=0.62):
    pts = []
    for k in range(64):
        t = k / 64 * 2 * math.pi
        u, v = math.cos(t) ** 3, math.sin(t) ** 3            # astroid = 4-point sparkle
        pts.append((cx + u * r * aspect, cy + v * r))
    poly(d, pts, c)

# Hand-drawn sparkles: thin bright arms, white core, soft blue shoulders (reads as a 4-point star, not a blob).
SPR = [["O"],
       [".#.", "#O#", ".#."],
       [".#.", ".#.", "#O#", ".#.", ".#."],
       ["..#..", "..#..", ".+#+.", "##O##", ".+#+.", "..#..", "..#.."]]
# (grid col, grid row of centre, biggest level): one star per glazing-bar section, alternating sides
GSTARS = [(5, 6, 3), (16, 5, 2), (16, 14, 3), (4, 15, 2), (5, 22, 3), (16, 23, 2), (17, 29, 1), (3, 29, 1)]

def night_stars():
    NF = 96
    phase = [0.0, 0.5, 0.33, 0.85, 0.66, 0.15, 0.4, 0.9]
    speed = [3, 4, 3, 4, 3, 4, 3, 4]                                # pulses per loop
    Rr = random.Random(11)
    tiny = [(Rr.randrange(NC), Rr.random() * 6.28, Rr.choice([1, 2, 3])) for _ in range(18)]
    fr = []
    for f in range(NF):
        cols = np.tile(np.array(NAVY, float), (NC, 1))
        for i, ph, sp in tiny:
            if math.sin(ph + f / NF * 2 * math.pi * sp) > 0.8: cols[i] = (150, 175, 245)
        a = frame_from(cols)
        for (cx, cy, top), p0, sp in zip(GSTARS, phase, speed):
            p = 0.5 + 0.5 * math.sin(2 * math.pi * (f / NF * sp + p0))
            lv = min(top, int(p * (top + 1)))
            peak = lv == top and p > 0.85
            pal = {'O': (255, 255, 255), '#': (235, 245, 255) if peak else (165, 200, 250), '+': (200, 225, 255) if peak else (120, 160, 235)}
            spr = SPR[lv]; h, w = len(spr), len(spr[0])
            for y, row in enumerate(spr):
                for x, ch in enumerate(row):
                    yy, xx = cy - h // 2 + y, cx - w // 2 + x
                    if ch in pal and VIS[yy, xx]: a[yy, xx] = pal[ch]
        fr.append(a)
    return fr

# ================= 3. gingerbread (blue sky behind) =================
GB2 = ["..#####..", ".#######.", ".#.###.#.", ".#######.", "..#...#..", "...###...", "#########",
       "#########", "..#####..", "..#####..", "..##.##..", ".##...##.", "##.....##"]
def gingerbread():
    fr = []; NF = 48
    bgc = sky(top=(10, 45, 160), bot=(30, 90, 200))
    for f in range(NF):
        a = frame_from(bgc.copy())
        t = f / NF * 2 * math.pi * 3
        for gx, ph in ((0, 0), (13, math.pi)):
            jump = max(0, math.sin(t + ph)) * 6
            y0 = 17 - jump
            for y, row in enumerate(GB2):
                for x, ch in enumerate(row):
                    if ch == '#': put(a, gx + x, y0 + y, (255, 150, 45))
            put(a, gx + 2, y0 + 2, (255, 255, 255)); put(a, gx + 6, y0 + 2, (255, 255, 255))
            for x in (3, 4, 5): put(a, gx + x, y0 + 4, (255, 255, 255))
            put(a, gx + 4, y0 + 7, (255, 30, 50)); put(a, gx + 4, y0 + 9, (40, 230, 80))
            put(a, gx, y0 + 7, (255, 255, 255)); put(a, gx + 8, y0 + 7, (255, 255, 255))
            put(a, gx + 2, y0 + 12, (255, 255, 255)); put(a, gx + 6, y0 + 12, (255, 255, 255))
        rect(a, 0, 30, 21, 31, (235, 240, 255))
        fr.append(a)
    return fr

# ================= 4. hohoho (neater, soft green) =================
H7 = ["##...##"] * 3 + ["#######"] * 2 + ["##...##"] * 3
O7 = [".#####.", "##...##", "##...##", "##...##", "##...##", "##...##", "##...##", ".#####."]
SOFT_G = (25, 125, 65)
def hohoho():
    NF = 60
    rows = [(3, 7), (11, 8), (19, 8)]          # (top grid row, height) for arch, upper pane, lower pane
    def glyph_rows(g, h): return g if h == 8 else g[:3] + g[4:]
    lights = [(x, 29) for x in (1, 4, 7, 14, 17, 20)]
    bulb = [(255, 40, 40), (255, 210, 60), (90, 150, 255)]
    fr = []
    for f in range(NF):
        a = frame_from(np.tile(np.array(SOFT_G, float), (NC, 1)))
        # Ho ... Ho ... Ho! lights top to bottom, then all three flash
        step = f // 10
        for i, (y0, h) in enumerate(rows):
            if step < 3: k = 1.0 if i <= step else 0.0
            elif step == 3: k = 1.0 if (f // 3) % 2 == 0 else 0.0
            else: k = 0.0
            c = mix((225, 20, 35), (255, 255, 255), k)
            for g, x0 in ((H7, 1), (O7, 14)):
                for y, row in enumerate(glyph_rows(g, h)):
                    for x, ch in enumerate(row):
                        if ch == '#': a[y0 + y, x0 + x] = c
        # snowy sill with a little light string
        rect(a, 0, 30, 21, 31, (235, 240, 255))
        for j, (x, y) in enumerate(lights):
            on = (j + f // 6) % 3 != 0
            put(a, x, y, bulb[j % 3] if on else mix(bulb[j % 3], SOFT_G, 0.6))
        fr.append(a)
    return fr

# ================= 5. snowman (smaller, tree bigger and behind) =================
SNOW_W = (235, 242, 255)
def snowman():
    NF = 60
    Rr = random.Random(5)
    flakes = [(Rr.uniform(-380, 380), Rr.uniform(0, 1700), Rr.choice([1, 2]), Rr.random() * 6.28) for _ in range(26)]
    TX = 140
    tree_lights = [(TX + (1 if k % 2 else -1) * Rr.uniform(.3, .8) * (1470 - y) * 0.2, y) for k, y in enumerate(range(450, 1380, 85))]
    lc = [(255, 50, 50), (255, 210, 60), (80, 150, 255)]
    sx = -170
    fr = []
    for f in range(NF):
        cols = np.zeros((NC, 3))
        for x0, y0, sp, ph in flakes:
            y = (y0 - f * 1700 * sp / NF) % 1700 + 150
            x = x0 + 25 * math.sin(ph + f / NF * 2 * math.pi * 2)
            blob(cols, x, y, 16, (170, 180, 215), soft=0.5)
        im, d = layer()
        poly(d, [(-400, 0), (400, 0), (400, 300), (-400, 300)], SNOW_W)                 # ground
        # tree (behind)
        poly(d, [(140, 280), (210, 280), (210, 400), (140, 400)], (170, 95, 35))
        for yb, yt, hw in ((390, 860, 265), (700, 1180, 215), (1010, 1470, 160)):
            poly(d, [(TX - hw, yb), (TX + hw, yb), (TX, yt)], (20, 150, 50))
        sparkle_r = 70 + 10 * math.sin(f / NF * 2 * math.pi * 3)
        pts = []
        for k in range(10):
            r = sparkle_r if k % 2 == 0 else sparkle_r * 0.45
            t = math.pi / 2 + k * math.pi / 5
            pts.append((TX + r * math.cos(t), 1515 + r * math.sin(t)))
        # snowman (in front)
        ell(d, sx, 420, 150, 140, SNOW_W); ell(d, sx, 650, 112, 108, SNOW_W); ell(d, sx, 840, 86, 84, SNOW_W)
        poly(d, [(sx - 95, 920), (sx + 95, 920), (sx + 60, 1010), (sx - 10, 1070), (sx - 60, 1010)], (230, 20, 35))  # santa hat
        ell(d, sx + 70, 1050, 26, 24, SNOW_W); poly(d, [(sx - 100, 895), (sx + 100, 895), (sx + 100, 950), (sx - 100, 950)], SNOW_W)
        poly(d, [(sx - 5, 830), (sx - 5, 805), (sx + 85, 815)], (255, 120, 0))               # carrot
        poly(d, [(sx - 95, 775), (sx + 95, 775), (sx + 95, 725), (sx - 95, 725)], (230, 20, 35))   # scarf
        poly(d, [(sx + 35, 740), (sx + 75, 740), (sx + 85, 620), (sx + 45, 620)], (230, 20, 35))
        wave = 0.35 * math.sin(f / NF * 2 * math.pi * 3)
        poly(d, rot([(0, -.06), (1, -.06), (1, .06), (0, .06)], math.pi - 0.5 + wave, sx - 100, 660, 190), (170, 95, 35))
        poly(d, rot([(0, -.06), (1, -.06), (1, .06), (0, .06)], 0.45, sx + 100, 660, 170), (170, 95, 35))
        crisp(cols, im)
        for i, (x, y) in enumerate(tree_lights):
            if (i + f // 6) % 3: dot(cols, x, y, lc[i % 3])
        k = 0.75 + 0.25 * math.sin(f / NF * 2 * math.pi * 3)
        for x, y in ((TX, 1530), (TX - 33, 1530), (TX + 33, 1530), (TX, 1573), (TX, 1487)):
            dot(cols, x, y, (255, 215 * k + 20, 50))
        for ex in (-33, 33): dot(cols, sx + ex, 860, (0, 0, 0))
        for by in (650, 560, 450): dot(cols, sx, by, (0, 0, 0))
        fr.append(frame_from(cols))
    return fr

# ================= 6. ribbon (big gold bow) =================
def bow(d, cx, cy, sc, c1=(255, 195, 30), c2=(240, 130, 0), ck=(255, 245, 170), hole=None):
    for s_ in (-1, 1):
        P_ = lambda u, v: (cx + s_ * u * sc, cy + v * sc)
        poly(d, [P_(10, -20), P_(170, -300), P_(250, -260), P_(130, -10)], c2)                  # tail
        poly(d, [P_(0, 0), P_(230, 250), P_(340, 200), P_(330, 40), P_(160, -60)], c1)         # loop
        if hole: poly(d, [P_(120, 40), P_(240, 160), P_(270, 90)], hole)                        # loop opening
    ell(d, cx, cy, 75 * sc, 70 * sc, ck)

def ribbon():
    NF = 72
    stripe = ((X / 33.3 + Y / 42.9).round() % 6 == 0)
    base = np.tile(np.array((15, 110, 45), float), (NC, 1)); base[stripe] = (40, 150, 70)
    CYR = 665
    fr = []
    for f in range(NF):
        cols = base.copy()
        p = f / NF
        prog = min(1, p / .3) if p < .85 else max(0, 1 - (p - .85) / .15)
        im, d = layer()
        hx = -400 + prog * 800; vy = 1700 - prog * 1550
        poly(d, [(-400, CYR - 75), (hx, CYR - 75), (hx, CYR + 75), (-400, CYR + 75)], (225, 15, 30))
        poly(d, [(-400, CYR + 45), (hx, CYR + 45), (hx, CYR + 75), (-400, CYR + 75)], (255, 80, 95))
        poly(d, [(-125, 1700), (125, 1700), (125, vy), (-125, vy)], (225, 15, 30))
        poly(d, [(-125, 1700), (-85, 1700), (-85, vy), (-125, vy)], (255, 80, 95))
        # bow pops in with a bounce once the ribbon is tied
        b = (p - .32) / .08
        if b > 0 and p < .85:
            sc = min(1, b) * (1 + 0.18 * math.sin(min(1, b) * math.pi)) if b < 1.6 else 1
            bow(d, 0, CYR + 20, sc * 1.05, hole=(225, 15, 30))
        fr.append(frame_from(crisp(cols, im)))
        # sparkle burst when the bow lands
        if .4 < p < .55 or (.55 <= p < .85 and f % 8 < 2):
            k = f - int(.4 * NF)
            Rr = random.Random(f)
            for _ in range(10):
                i = Rr.randrange(NC)
                if abs(Y[i] - CYR) > 260 or abs(X[i]) > 380: fr[-1][RY[i], RX[i]] = (255, 250, 200)
    return fr

# ================= 7. wreath (centred, twinkles all round, bigger bow) =================
# Bow hand-drawn on the LED grid. Left half only (cols 0-9, col 9 is next to the centre bar),
# mirrored for the right half. Rows start at grid row 19 (just under the middle glazing bar).
BOW_L = ["...RRR....",     # copied LED-for-LED from Sam's paint-over (aligned to the screenshot)
         "..RRRRRR..",
         "..RRRRRRRK",     # pink knot: small diamond against the centre bar
         "..RRRRRRKK",
         "..RRRRRRRK",
         "...RRR..RR",     # rounded wing bottom; tails drop straight down from the knot...
         "........RR",
         ".......RR.",
         "......RRR.",     # ...then fan out below the bar
         ".....RRRR.",
         ".....RRR.."]
BOW_PAL = {'R': (230, 15, 35), 'D': (175, 0, 25), 'T': (230, 15, 35), 'K': (255, 95, 110)}
def draw_wreath_bow(a, r0=19):
    for r, row in enumerate(BOW_L):
        for c, ch in enumerate(row):
            if ch in BOW_PAL:
                for x in (c, 21 - c):
                    if VIS[r0 + r, x]: a[r0 + r, x] = BOW_PAL[ch]

def wreath():
    NF = 48
    CY = 900; RO, RI = 365, 200
    Rr = random.Random(5)
    r = np.hypot(X, Y - CY); ang = np.arctan2(Y - CY, X)
    ring = (r >= RI) & (r <= RO)
    berry = ring & (np.array([Rr.random() for _ in range(NC)]) < 0.09)
    lights = {i: Rr.uniform(0, 6.28) for i in np.where(ring & ~berry)[0] if Rr.random() < 0.2}
    stars = {i: (Rr.uniform(0, 6.28), Rr.choice([1, 2])) for i in np.where(~ring)[0] if Rr.random() < 0.2 and not (19 <= RY[i] and 1 <= RX[i] <= 20)}
    shade = 0.78 + 0.22 * np.cos(ang * 6 + (r - RI) / 40)
    fr = []
    for f in range(NF):
        ph = 2 * math.pi * f / NF
        cols = np.zeros((NC, 3))
        for i, (p, m) in stars.items():
            k = max(0, math.sin(m * ph + p))
            if k > 0.8: cols[i] = (255, 225, 130)
            elif k > 0.55: cols[i] = (200, 150, 50)
        cols[ring] = np.stack([np.zeros(NC), 130 * shade, 25 * shade], 1)[ring]
        cols[berry] = (230, 0, 10)
        for i, p in lights.items():
            k = 0.5 + 0.5 * math.sin(ph * 2 + p)
            cols[i] = mix((20, 130, 25), (255, 210, 70), k)
        im, d = layer()
        a = frame_from(crisp(cols, im))
        draw_wreath_bow(a)
        fr.append(a)
    return fr

JOBS = [('ringing_bells', ringing_bells, 90), ('night_stars', night_stars, 110), ('gingerbread', gingerbread, 130),
        ('hohoho', hohoho, 120), ('snowman', snowman, 120), ('ribbon', ribbon, 110), ('wreath', wreath, 130)]
if __name__ == '__main__' or True:
    only = sys.argv[1:]
    for name, fn, dur in JOBS:
        if only and name not in only: continue
        save(name, fn(), dur=dur, colors=40)
        print(name, os.path.getsize(f'{OUT}/{name}.gif'))
