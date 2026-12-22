"""Dec 2026 batch 2: scrolling Merry Christmas, scrolling Happy Birthday Steph, birthday cake, "29" fireworks.
Everything is drawn LED-by-LED on the 22x32 grid (crisp on the window).
Run: python3 gif_scripts/scenes5.py [name ...]"""
import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__)); ROOT = _os.path.dirname(HERE)
import math, random, sys
src = open(HERE + '/scenes3.py').read()
exec(src.split('# ---------------- 1. snow piling')[0])   # pack.py helpers + X, Y, RY, RX, VIS, frame_from()

def px(a, x, y, c):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < 32 and VIS[y, x]: a[y, x] = c

# ---------- bold 8-row font (pixels are ~1.3x taller than wide, so 2-wide verticals) ----------
F = {
 'A': [".####.", "##..##", "##..##", "##..##", "######", "##..##", "##..##", "##..##"],
 'B': ["#####.", "##..##", "##..##", "#####.", "##..##", "##..##", "##..##", "#####."],
 'C': [".#####", "##....", "##....", "##....", "##....", "##....", "##....", ".#####"],
 'D': ["#####.", "##..##", "##..##", "##..##", "##..##", "##..##", "##..##", "#####."],
 'E': ["######", "##....", "##....", "#####.", "##....", "##....", "##....", "######"],
 'H': ["##..##", "##..##", "##..##", "######", "##..##", "##..##", "##..##", "##..##"],
 'I': ["##"] * 8,
 'M': ["##...##", "###.###", "#######", "##.#.##", "##...##", "##...##", "##...##", "##...##"],
 'P': ["#####.", "##..##", "##..##", "##..##", "#####.", "##....", "##....", "##...."],
 'R': ["#####.", "##..##", "##..##", "##..##", "#####.", "##.##.", "##..##", "##..##"],
 'S': [".#####", "##....", "##....", ".####.", "....##", "....##", "....##", "#####."],
 'T': ["######", "..##..", "..##..", "..##..", "..##..", "..##..", "..##..", "..##.."],
 'Y': ["##..##", "##..##", "##..##", ".####.", "..##..", "..##..", "..##..", "..##.."],
 ' ': ["...."] * 8,
}

def text_cols(msg, colours=None):
    """-> list of columns; each column = list of 8 colours or None"""
    cols = []
    k = 0
    for ch in msg:
        g = F[ch]
        c = colours[k % len(colours)] if colours else (255, 255, 255)
        if ch != ' ': k += 1
        for x in range(len(g[0])):
            cols.append([c if g[y][x] == '#' else None for y in range(8)])
        cols.append([None] * 8)
    return cols

def scroller(msg, bg_fn, colours, row0=11, step=1):
    tc = text_cols(msg, colours)
    NF = (len(tc) + W) // step
    fr = []
    for f in range(NF):
        a = bg_fn(f, NF)
        off = W - f * step
        for x in range(W):
            j = x - off
            if 0 <= j < len(tc):
                for y in range(8):
                    if tc[j][y]: px(a, x, row0 + y, tc[j][y])
        fr.append(a)
    return fr

def falling(nf, n, seed, rows=range(32), skip=()):
    """flakes that loop seamlessly: each falls a whole number of window heights per loop"""
    Rr = random.Random(seed)
    fl = [(Rr.randrange(W), Rr.uniform(0, 32), Rr.choice([1, 2])) for _ in range(n)]
    def at(f):
        out = []
        for x, y0, sp in fl:
            y = int((y0 + 32 * sp * f / nf) % 32)
            if y not in skip: out.append((x, y))
        return out
    return at

# ================= 1. scrolling Merry Christmas =================
XRED, XGREEN = (150, 0, 12), (40, 235, 70)
def merry_christmas():
    msg = "MERRY CHRISTMAS"
    snow = falling(len(text_cols(msg)) + W, 26, 3, skip=set(range(11, 19)))
    def bg(f, nf):
        a = frame_from(np.tile(np.array(XRED, float), (NC, 1)))
        for x, y in snow(f): px(a, x, y, (255, 255, 255))
        return a
    return scroller(msg, bg, [XGREEN])

# ================= 2. scrolling Happy Birthday Steph =================
PASTEL = [(255, 105, 150), (255, 165, 60), (240, 225, 80), (80, 215, 125), (80, 165, 255), (185, 115, 255)]
def happy_birthday_steph():
    Rr = random.Random(9)
    conf = [(Rr.randrange(NC), Rr.random() * 6.28, PASTEL[Rr.randrange(6)]) for _ in range(40)]
    conf = [(i, p, c) for i, p, c in conf if not (11 <= RY[i] <= 18)]
    def bg(f, nf):
        cols = np.zeros((NC, 3))
        for i, p, c in conf:
            if math.sin(p + f / nf * 2 * math.pi * 3) > 0.6: cols[i] = c
        return frame_from(cols)
    return scroller("HAPPY BIRTHDAY STEPH", bg, PASTEL)

# ================= 3. birthday cake =================
CAKE = [  # rows 13..31, 22 cols (cols 10-11 sit behind the centre bar)
 "......................",  # 13 flames
 "......................",  # 14 flames
 ".....c..c......c..c...",  # 15 candles
 ".....c..c......c..c...",  # 16
 ".....c..c......c..c...",  # 17
 ".....c..c......c..c...",  # 18
 "...IIIIIIIIIIIIIIIII..",  # 19 top tier icing
 "...IVIIVIIVIIVIIVIIV..",  # 20 drips
 "...VVsVVVVsVVVVVsVVV..",  # 21
 "...VVVVsVVVVVVsVVVVs..",  # 22
 "...VVVVVVVVVVVVVVVVV..",  # 23
 ".IIIIIIIIIIIIIIIIIIIII",  # 24 bottom tier icing
 ".IVIIVIIVIIVIIVIIVIIVI",  # 25 drips
 ".VVrVVVrVVVVVrVVVrVVVV",  # 26
 ".VVVVVVVVVVVVVVVVVVVVV",  # 27 (below the glazing bar)
 ".VVsVVVVVsVVVVVVsVVVsV",  # 28
 ".VVVVVVVVVVVVVVVVVVVVV",  # 29
 ".VVVVVVVVVVVVVVVVVVVVV",  # 30
 "PPPPPPPPPPPPPPPPPPPPPP",  # 31 plate
]
CAKE_PAL = {'I': (255, 90, 160), 'V': (255, 215, 150), 's': (90, 190, 255), 'r': (230, 20, 40),
            'P': (205, 215, 235), 'c': (110, 175, 255)}
def birthday_cake():
    NF = 60
    Rr = random.Random(4)
    conf = [(i, Rr.random() * 6.28, PASTEL[Rr.randrange(6)]) for i in range(NC) if RY[i] <= 9 and Rr.random() < 0.22]
    candle_x = [5, 8, 15, 18]
    fr = []
    for f in range(NF):
        cols = np.zeros((NC, 3))
        for i, p, c in conf:
            if math.sin(p + f / NF * 2 * math.pi * 2) > 0.5: cols[i] = c
        a = frame_from(cols)
        for r, row in enumerate(CAKE):
            for x, ch in enumerate(row):
                if ch in CAKE_PAL:
                    c = CAKE_PAL[ch]
                    if ch == 'c' and (r + x) % 2: c = (255, 255, 255)        # striped candles
                    px(a, x, 13 + r, c)
        for k, x in enumerate(candle_x):         # row 14 left dark (wick gap); flame = core + flickering halo
            fl = (f * 3 + k * 5) % 7
            px(a, x, 13, (255, 235, 140))                                       # bright core
            px(a, x, 12, (255, 150, 0) if fl not in (2, 5) else (255, 205, 60))  # tip
            if fl in (0, 3, 4): px(a, x - 1, 13, (255, 90, 0))                  # halo flickers side to side
            if fl in (1, 3, 6): px(a, x + 1, 13, (255, 90, 0))
            if fl in (4, 6): px(a, x, 11, (255, 110, 0))                        # flame stretches up
        fr.append(a)
    return fr

# ================= 4. "29" fireworks =================
# 16 rows tall: rows 0-7 sit above the small glazing bar, rows 8-15 below it
D2 = [".######.", "########", "##....##", "......##", "......##", ".....###", "....###.", "...###..",
      "..###...", ".###....", "###.....", "##......", "##......", "##......", "########", "########"]
D9 = [".######.", "########", "##....##", "##....##", "##....##", "##....##", "########", ".#######",
      "......##", "......##", "......##", "......##", "......##", "......##", "......##", "......##"]
FW = [(255, 60, 60), (255, 200, 50), (60, 230, 90), (80, 160, 255), (255, 100, 200), (255, 255, 255)]

def nearest(x, y):
    d2 = ((X - x) / 33.3) ** 2 + ((Y - y) / 42.9) ** 2
    i = int(np.argmin(d2))
    return i if d2[i] < 0.6 else None

def led_xy(c, r):
    j = np.where((RX == c) & (RY == r))[0]
    return (X[j[0]], Y[j[0]]) if len(j) else None

def fireworks_29():
    NF = 130
    Rr = random.Random(29)
    # (launch frame, x mm, burst y mm, colour)
    # two to open, then the rest go off behind the "29"
    shows = [(0, -190, 1250, 0), (7, 200, 1000, 3),
             (44, 180, 1400, 4), (52, -200, 800, 1), (60, 150, 600, 5), (68, -150, 1350, 2),
             (76, 210, 1000, 0), (84, -190, 550, 3), (92, 120, 1450, 1), (100, -170, 1100, 4)]
    bursts = [(t0, x, y, ci, [(Rr.uniform(0, 2 * math.pi), Rr.uniform(0.55, 1.0)) for _ in range(22)]) for t0, x, y, ci in shows]
    BIG = []
    for g, x0, launch in ((D2, 1, 22), (D9, 13, 26)):
        tg = []
        for y, row in enumerate(g):
            for x, ch in enumerate(row):
                if ch == '#':
                    p = led_xy(x0 + x, 11 + y)
                    if p: tg.append((x0 + x, 11 + y, p[0], p[1]))
        xs = [t[2] for t in tg]; ys = [t[3] for t in tg]
        cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2         # burst from the middle of the number
        ERX, ERY = 430, 760                                                  # ...out to almost the whole window
        reach = lambda ss: min(1.0, (1 - math.exp(-ss / 2.5)) / (1 - math.exp(-7 / 2.5)))
        # big burst: 28 sparks in two speeds; only every other spark plants the "29"
        sparks = [(i / 28 * 2 * math.pi + Rr.uniform(-0.08, 0.08), (Rr.uniform(0.9, 1.0) if i % 2 else Rr.uniform(0.5, 0.75)),
                   FW[Rr.randrange(6)]) for i in range(28)]
        # seeds: "29" pixels a spark passes over while flying outward stay lit from that moment
        seed_t = {}
        for ang, sp, c in sparks[::2]:
            for q in range(0, 7 * 8):
                s_ = q / 8
                k = sp * reach(s_)
                x = cx + ERX * k * math.cos(ang); y = cy + ERY * k * math.sin(ang)
                for col, row, tx, ty in tg:
                    if abs(tx - x) < 17 and abs(ty - y) < 22:
                        seed_t[(col, row)] = min(seed_t.get((col, row), 99), math.ceil(s_))
        appear = []
        for col, row, tx, ty in tg:               # crystal growth spreads out from the seeds
            if (col, row) in seed_t:
                appear.append((tx, ty, seed_t[(col, row)]))
            else:
                d = min(t0_ + 1 + math.hypot(col - sc, (row - sr) * 1.3) * 1.5 for (sc, sr), t0_ in seed_t.items())
                appear.append((tx, ty, d + Rr.uniform(0, 1.2)))
        BIG.append((launch, cx, cy, appear, sparks))
    RISE = 8
    blow = 118                                                  # "29" bursts apart near the end of the loop
    fr = []
    for f in range(NF):
        a = frame_from(np.zeros((NC, 3)))
        def put(x, y, c, free_only=False):
            d2 = ((X - x) / 33.3) ** 2 + ((Y - y) / 42.9) ** 2
            i = int(np.argmin(d2))
            if d2[i] < 0.6 and not (free_only and a[RY[i], RX[i]].any()): a[RY[i], RX[i]] = c
        for t0, bx, by, ci, parts in bursts:
            t = f - t0
            if 0 <= t < 10:
                y = 200 + (by - 200) * t / 10
                put(bx, y, (255, 230, 160)); put(bx, y - 45, (255, 140, 40), True)
            elif 10 <= t < 26:
                s_ = t - 10
                Rs = random.Random(t0 * 100 + s_)
                for ang, sp in parts:
                    r = 260 * sp * (1 - math.exp(-s_ / 4))
                    x = bx + r * math.cos(ang); y = by + r * math.sin(ang) * 1.1 - 2.2 * s_ * s_
                    if s_ > 9 and Rs.random() < (s_ - 9) / 7: continue
                    put(x, y, (255, 255, 255) if s_ == 0 else FW[ci], True)
        for launch, cx, cy, appear, sparks in BIG:     # drawn after, so the "29" sits in front
            t = f - launch
            if 0 <= t < RISE:                                   # rocket climbs from the sill
                y = 200 + (cy - 200) * t / RISE
                put(cx, y, (255, 235, 170)); put(cx, y - 45, (255, 140, 40))
                continue
            s_ = t - RISE
            if 0 <= s_ < 12:                                    # big burst: flash, then sparks with trails fly out and fade
                if s_ < 2:
                    for dx in (-33, 0, 33):
                        for dy in (-43, 0, 43): put(cx + dx, cy + dy, (255, 255, 255))
                Rs = random.Random(launch * 31 + s_)
                for ang, sp, c in sparks:
                    if s_ > 5 and Rs.random() < (s_ - 5) / 6: continue
                    for k, back in enumerate((0, 0.6, 1.2) if s_ < 6 else (0,)):
                        ss = max(0, s_ - back)
                        kk = sp * reach(ss)
                        put(cx + ERX * kk * math.cos(ang), cy + ERY * kk * math.sin(ang) - 1.5 * max(0, ss - 7) ** 2,
                            (255, 255, 255) if s_ < 1 else (c if k < 2 else (255, 200, 120)), k > 0)
            if 0 <= s_ and f < blow:                            # digit crystallises in from seed pixels
                Rd = random.Random(f * 7 + launch)
                for tx, ty, d in appear:
                    if s_ < d: continue
                    fresh = s_ - d < 1.5
                    put(tx, ty, (255, 255, 235) if fresh or Rd.random() < 0.08 else (255, 190, 40))
            elif f >= blow:                                     # "29" bursts apart and falls away
                b_ = f - blow
                Rd = random.Random(f * 13 + launch)
                for tx, ty, d in appear:
                    if Rd.random() < b_ / 12: continue
                    k = 1 + b_ * 0.22
                    put(cx + (tx - cx) * k, cy + (ty - cy) * k - 3 * b_ * b_, (255, 255, 255) if b_ < 2 else FW[int(tx + ty) % 6])
        fr.append(a)
    return fr

# ================= 5. grinning elf (original character) =================
SKIN, CHEEK, HAT, TRIM, GOLD = (255, 185, 135), (255, 110, 130), (40, 200, 70), (255, 255, 255), (255, 200, 40)
MOUTH, TEETH = (210, 10, 30), (255, 255, 255)
# mouth stages, rows 18..22, cols 4..17 (14 wide; cols 10-11 sit behind the centre bar)
#   M = lip, T = teeth, o = open mouth (dark)
GRIN = [   # rows 19..23, cols 4..17
 [".M..........M.", "..MM......MM..", "....MMMMMM....", "..............", ".............."],   # 0 gentle smile
 ["M............M", ".MM........MM.", "..MMMMMMMMMM..", "..............", ".............."],   # 1 wider
 ["M............M", "MMMMMMMMMMMMMM", ".MTTTTTTTTTTM.", "..MMMMMMMMMM..", ".............."],   # 2 opening
 ["M............M", "MMMMMMMMMMMMMM", ".MTTTTTTTTTTM.", "..MTTTTTTTTM..", "...MMMMMMMM..."],   # 3 big toothy grin
]
def grinning_elf():
    stage = [0] * 14 + [1, 1, 2, 2] + [3] * 34 + [2, 2, 1, 1] + [0] * 14
    NF = len(stage)
    snow = falling(NF, 22, 8)
    fr = []
    for f in range(NF):
        g = stage[f]
        big = g == 3
        wig = 1 if big and (f // 3) % 2 else 0                      # ears wiggle while grinning
        jing = (0, 1, 0, -1)[(f // 2) % 4] if big else 0              # bell jingles
        blink = f in (40, 41)
        a = frame_from(np.tile(np.array(XRED, float), (NC, 1)))
        for x, y in snow(f): px(a, x, y, (255, 255, 255))
        cols = np.full((NC, 3), -1.0)
        fy = 750.0
        face = ((X / 275) ** 2 + ((Y - fy) / 335) ** 2) <= 1
        # ears: pointed triangles, base on the side of the face, tip up and out
        def tri(px_, py_, A, B, C):
            def side(P, Q): return (px_ - Q[0]) * (P[1] - Q[1]) - (P[0] - Q[0]) * (py_ - Q[1])
            d1, d2, d3 = side(A, B), side(B, C), side(C, A)
            return ~(((d1 < 0) | (d2 < 0) | (d3 < 0)) & ((d1 > 0) | (d2 > 0) | (d3 > 0)))
        for sg in (-1, 1):
            cols[tri(X, Y, (sg * 230, 660), (sg * 240, 870), (sg * 395, 990 + wig * 45))] = SKIN
        cols[face] = SKIN
        # hat: centred cone, tip flops over to the right with a gold bell
        t = (Y - 1180) / (1640 - 1180)
        cols[(Y >= 1180) & (Y <= 1640) & (np.abs(X) <= 290 * (1 - t) + 12)] = HAT
        bx_, by_ = 175 + jing * 20, 1450 - abs(jing) * 10
        fl = (X > 0) & (X < bx_) & (np.abs(Y - (1600 + (by_ - 1600) * X / bx_)) < 40)
        cols[fl] = HAT
        cols[(Y > 1150) & (Y < 1260) & (np.abs(X) < 300)] = TRIM
        cols[((X - bx_) / 45) ** 2 + ((Y - by_) / 50) ** 2 <= 1] = GOLD
        # tunic + zigzag collar on the sill panes
        tun = (Y < 360) & ~face
        cols[tun] = HAT
        cols[tun & (Y > 300) & ((RX % 3) != 1)] = TRIM
        m = cols[:, 0] >= 0
        a2 = frame_from(np.where(m[:, None], cols, 0))
        for i in np.where(m)[0]: a[RY[i], RX[i]] = a2[RY[i], RX[i]]
        # eyes (2x2 with a glint), blink = a line
        for ex in (6, 14):
            if blink:
                px(a, ex, 15, (40, 20, 10)); px(a, ex + 1, 15, (40, 20, 10))
                px(a, ex, 14, SKIN); px(a, ex + 1, 14, SKIN)
            else:
                for dx in (0, 1):
                    for dy in (0, 1): px(a, ex + dx, 14 + dy, (0, 0, 0))
                px(a, ex + 1, 14, (255, 255, 255))
        for cx_ in (4, 17): px(a, cx_, 17, CHEEK)
        if big:
            for cx_ in (5, 16): px(a, cx_, 17, CHEEK)
        pal = {'M': MOUTH, 'T': TEETH, 'o': (0, 0, 0)}
        for r, row in enumerate(GRIN[g]):
            for c, ch in enumerate(row):
                if ch in pal: px(a, 4 + c, 19 + r, pal[ch])
        for bx in (9, 12): px(a, bx, 30, GOLD)
        fr.append(a)
    return fr

JOBS = [('merry_christmas', merry_christmas, 100), ('happy_birthday_steph', happy_birthday_steph, 90),
        ('birthday_cake', birthday_cake, 120), ('fireworks_29', fireworks_29, 100), ('grinning_elf', grinning_elf, 110)]
only = sys.argv[1:]
for name, fn, dur in JOBS:
    if only and name not in only: continue
    frs = fn()
    save(name, frs, dur=dur, colors=40)
    print(name, len(frs), 'frames', len(frs) * dur / 1000, 's', os.path.getsize(f'{OUT}/{name}.gif'), 'B')
