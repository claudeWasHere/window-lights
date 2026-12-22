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
    NF = 150
    Rr = random.Random(29)
    # (launch frame, x mm, burst y mm, colour): full-window shows before and after, arch-only while "29" is up
    shows = [(0, -200, 1350, 0), (7, 210, 1100, 3), (14, -150, 750, 2), (22, 180, 1400, 4),
             (58, -190, 1480, 5), (70, 200, 1440, 1), (84, -160, 1500, 2),
             (108, 190, 1300, 4), (114, -210, 900, 1), (120, 150, 650, 0), (126, -120, 1350, 3), (133, 220, 1050, 5)]
    bursts = [(t0, x, y, ci, [(Rr.uniform(0, 2 * math.pi), Rr.uniform(0.55, 1.0)) for _ in range(22)]) for t0, x, y, ci in shows]
    BIG = []
    for g, x0, launch in ((D2, 1, 28), (D9, 13, 32)):
        tg = []
        for y, row in enumerate(g):
            for x, ch in enumerate(row):
                if ch == '#':
                    p = led_xy(x0 + x, 11 + y)
                    if p: tg.append((x0 + x, 11 + y, p[0], p[1]))
        cx = float(np.mean([t[2] for t in tg])); cy = 860.0
        seeds = [t for t in tg if Rr.random() < 0.3]
        appear = []
        for c, r, tx, ty in tg:                       # crystal growth: delay = distance to the nearest seed
            d = min(math.hypot(c - sc, (r - sr) * 1.3) for sc, sr, _, _ in seeds)
            appear.append((tx, ty, 0 if d == 0 else 1 + d * 1.6 + Rr.uniform(0, 1.5)))
        sparks = [(Rr.uniform(0, 2 * math.pi), Rr.uniform(0.5, 1.0), FW[Rr.randrange(6)]) for _ in range(34)]
        BIG.append((launch, cx, cy, appear, sparks))
    RISE = 8
    blow, after = 100, 112                                      # "29" bursts apart at 100
    fr = []
    for f in range(NF):
        a = frame_from(np.zeros((NC, 3)))
        def put(x, y, c, free_only=False):
            d2 = ((X - x) / 33.3) ** 2 + ((Y - y) / 42.9) ** 2
            i = int(np.argmin(d2))
            if d2[i] < 0.6 and not (free_only and a[RY[i], RX[i]].any()): a[RY[i], RX[i]] = c
        up = 30 <= f < after                                    # keep the middle clear for the "29"
        for t0, bx, by, ci, parts in bursts:
            t = f - t0
            if 0 <= t < 10:
                y = 200 + (by - 200) * t / 10
                if not up or y > 1250: put(bx, y, (255, 230, 160)); put(bx, y - 45, (255, 140, 40), True)
            elif 10 <= t < 26:
                s_ = t - 10
                Rs = random.Random(t0 * 100 + s_)
                for ang, sp in parts:
                    r = 260 * sp * (1 - math.exp(-s_ / 4))
                    x = bx + r * math.cos(ang); y = by + r * math.sin(ang) * 1.1 - 2.2 * s_ * s_
                    if s_ > 9 and Rs.random() < (s_ - 9) / 7: continue
                    if up and y < 1250: continue
                    put(x, y, (255, 255, 255) if s_ == 0 else FW[ci], True)
        for launch, cx, cy, appear, sparks in BIG:
            t = f - launch
            if 0 <= t < RISE:                                   # rocket climbs from the sill
                y = 200 + (cy - 200) * t / RISE
                put(cx, y, (255, 235, 170)); put(cx, y - 45, (255, 140, 40))
                continue
            s_ = t - RISE
            if 0 <= s_ < 14:                                    # sparks fly out and fade (never come back)
                Rs = random.Random(launch * 31 + s_)
                for ang, sp, c in sparks:
                    if s_ > 6 and Rs.random() < (s_ - 6) / 8: continue
                    r = 380 * sp * (1 - math.exp(-s_ / 3.5))
                    put(cx + r * math.cos(ang), cy + r * math.sin(ang) * 1.2 - 3 * s_ * s_, (255, 255, 255) if s_ < 1 else c)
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

JOBS = [('merry_christmas', merry_christmas, 100), ('happy_birthday_steph', happy_birthday_steph, 90),
        ('birthday_cake', birthday_cake, 120), ('fireworks_29', fireworks_29, 100)]
only = sys.argv[1:]
for name, fn, dur in JOBS:
    if only and name not in only: continue
    frs = fn()
    save(name, frs, dur=dur, colors=40)
    print(name, len(frs), 'frames', len(frs) * dur / 1000, 's', os.path.getsize(f'{OUT}/{name}.gif'), 'B')
