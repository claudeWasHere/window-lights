"""New Year: scrolling HAPPY NEW YEAR 2027 in the Merry Christmas pixel-font style, with small fireworks.
Run: python3 gif_scripts/scenes6.py"""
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


# extra glyphs in the same bold 8-row style
F.update({
 'N': ["##..##", "###.##", "###.##", "######", "##.###", "##.###", "##..##", "##..##"],
 'W': ["##...##", "##...##", "##...##", "##.#.##", "#######", "###.###", "##...##", "##...##"],
 '0': [".####.", "##..##", "##..##", "##..##", "##..##", "##..##", "##..##", ".####."],
 '2': [".####.", "##..##", "....##", "...##.", "..##..", ".##...", "##....", "######"],
 '7': ["######", "....##", "...##.", "...##.", "..##..", "..##..", "..##..", "..##.."],
})

# ================= scrolling Happy New Year =================
NBLUE, NGOLD = (20, 40, 175), (255, 190, 30)
CONF = [(255, 255, 255), (255, 200, 60), (255, 90, 200), (90, 255, 140)]
def happy_new_year():
    msg = "HAPPY NEW YEAR 2027"
    nf = len(text_cols(msg)) + W
    # small pixel fireworks above and below the text band (rows 11-18 stay clear); loop-seamless
    Rr = random.Random(5)
    FW = [(255, 200, 60), (255, 80, 200), (90, 255, 140), (255, 255, 255), (255, 60, 60), (120, 230, 255)]
    bursts, f0 = [], 0
    while f0 < nf:
        cy = Rr.choice([Rr.randint(1, 7), Rr.randint(22, 29)])
        cx = Rr.randint(2, 19)
        bursts.append((f0, cx, cy, FW[Rr.randrange(len(FW))]))
        f0 += Rr.randint(1, 3)
    def burst(a, age, cx, cy, c):
        dim = lambda k: tuple(int(v * k) for v in c)
        if age == 0: px(a, cx, cy, (255, 255, 255)); return
        r = age                      # ring grows 1 px per frame (x stretched: pixels are taller than wide)
        if r > 4: return
        k = 1.0 if r <= 2 else (0.8 if r == 3 else 0.55)
        for ang in range(0, 360, 90 if r == 1 else 45):
            dx = round(r * 1.25 * math.cos(math.radians(ang))); dy = round(r * math.sin(math.radians(ang)))
            y = cy + dy
            if not 10 <= y <= 19: px(a, cx + dx, y, dim(k))
        if r <= 2: px(a, cx, cy, dim(0.6))
    def bg(f, nf):
        a = frame_from(np.tile(np.array(NBLUE, float), (NC, 1)))
        for b0, cx, cy, c in bursts:
            age = (f - b0) % nf
            if age <= 4: burst(a, age, cx, cy, c)
        return a
    return scroller(msg, bg, [NGOLD])

# ================= pixel fireworks shooting up from the bottom =================
def fireworks_px(nf=160, seed=12, rows=lambda R: R.randint(2, 15), gap=(5, 11), frames_out=True):
    """Rockets rise from the bottom row with a trail, burst into a ring of sparks that droop and glitter out.
    Every element is a pure function of its age, wrapped modulo nf, so the loop is seamless."""
    Rr = random.Random(seed)
    PAL = [(255, 200, 60), (255, 70, 190), (80, 255, 130), (255, 255, 255), (255, 60, 50), (110, 220, 255), (190, 110, 255)]
    events, f0 = [], 0
    while f0 < nf:
        x0 = Rr.randint(2, 19)
        ty = rows(Rr)                                # burst row (0 = top)
        c = PAL[Rr.randrange(len(PAL))]
        c2 = PAL[Rr.randrange(len(PAL))] if Rr.random() < .35 else c
        R = Rr.choice([4, 5, 5, 6])
        drift = Rr.choice([-1, 0, 0, 1])
        events.append((f0, x0, ty, c, c2, R, drift))
        f0 += Rr.randint(*gap)
    def put_max(a, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < W and 0 <= y < 32 and VIS[y, x]:
            a[y, x] = np.maximum(a[y, x], c)
    def scale(c, k):
        return np.array(c, float) * max(0.0, min(1.0, k))
    def draw(a, f):
        for (s0, x0, ty, c, c2, R, drift) in events:
            age = (f - s0) % nf
            rise = 31 - ty
            rise_frames = int(rise * 0.75) + 4       # fast off the ground, slowing near the top
            if age < rise_frames:                    # ---- rocket
                t = age / rise_frames
                y = 31 - rise * (1 - (1 - t) ** 1.8)
                x = x0 + drift * t * 2
                put_max(a, x, y, (255, 235, 190))
                for k, kk in ((1, .55), (2, .3), (3, .15)):
                    tp = max(0, (age - k * 0.8)) / rise_frames
                    yp = 31 - rise * (1 - (1 - tp) ** 1.8)
                    put_max(a, x0 + drift * tp * 2, yp + .4, scale((255, 150, 40), kk * 1.6))
                continue
            b = age - rise_frames                    # ---- burst
            if b > 20: continue
            cx, cy = x0 + drift * 2, ty
            if b == 0:
                put_max(a, cx, cy, (255, 255, 255))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): put_max(a, cx + dx, cy + dy, scale((255, 255, 255), .6))
                continue
            n = 12
            for k in range(n):
                ang = 2 * math.pi * k / n + (0.26 if R % 2 else 0)
                sp = R / 5.0
                r = sp * (5 * (1 - math.exp(-b / 3.0)))   # fast then slowing
                gy = 0.035 * b * b                        # gravity droop
                x = cx + math.cos(ang) * r * 1.25
                y = cy + math.sin(ang) * r + gy
                col = c if k % 2 == 0 else c2
                if b < 8: k_ = 1.0
                elif b < 14: k_ = 0.85
                else: k_ = 0.75 if (f + k) % 2 == 0 else 0.0       # glitter out
                put_max(a, x, y, scale(col, k_))
                if 1 <= b < 9:                                         # short streak behind each spark
                    rp = sp * (5 * (1 - math.exp(-(b - 1) / 3.0)))
                    put_max(a, cx + math.cos(ang) * rp * 1.25, cy + math.sin(ang) * rp + 0.035 * (b - 1) ** 2, scale(col, .45))
    if not frames_out:
        return draw
    fr = []
    for f in range(nf):
        a = blank(); draw(a, f); fr.append(a)
    return fr

# ================= NYE: 30 s countdown and midnight finale =================
F.update({
 '1': ["..##..", ".###..", "####..", "..##..", "..##..", "..##..", "..##..", "######"],
 '3': [".####.", "##..##", "....##", "..###.", "....##", "....##", "##..##", ".####."],
 '4': ["...##.", "..###.", ".####.", "##.##.", "######", "...##.", "...##.", "...##."],
 '5': ["######", "##....", "##....", "#####.", "....##", "....##", "##..##", ".####."],
 '6': [".####.", "##....", "##....", "#####.", "##..##", "##..##", "##..##", ".####."],
 '8': [".####.", "##..##", "##..##", ".####.", "##..##", "##..##", "##..##", ".####."],
 '9': [".####.", "##..##", "##..##", "##..##", ".#####", "....##", "....##", ".####."],
})
ARCH_ROWS = range(0, 10)
def big_digit(a, ch, x0, y0, c):
    """6 wide x 16 tall: the 8-row font with every row doubled."""
    g = F[ch]
    for r in range(8):
        for x in range(6):
            if g[r][x] == '#':
                px(a, x0 + x, y0 + 2 * r, c); px(a, x0 + x, y0 + 2 * r + 1, c)
def nye_countdown(fps=5):
    fr = []
    for n in range(30, 0, -1):
        s = '%02d' % n
        col = np.array((255, 60 + n * 12, 40) if n <= 10 else (255, 185, 40), float)
        acol = np.array((255, 255, 255) if n <= 5 else (255, 170, 30), float)
        for k in range(fps):
            frac = k / fps
            a = blank()
            ap = max(0.0, 1 - frac * 3) * (1 if n <= 5 else .6)
            if ap > 0:
                for i in range(NC):
                    if RY[i] in ARCH_ROWS: a[RY[i], RX[i]] = acol * ap
            c = tuple((col * (1 - .3 * frac)).astype(int))
            big_digit(a, s[0], 2, 11, c); big_digit(a, s[1], 14, 11, c)   # each side of the centre bar; glyph halves split exactly at the glazing bar
            fr.append(a)
    return fr
def nye_finale():
    msg = "HAPPY NEW YEAR 2027"
    tc = text_cols(msg, [NGOLD]); nf = len(tc) + W
    fw = fireworks_px(nf=nf, seed=27, rows=lambda R: R.choice([R.randint(1, 7), R.randint(21, 27)]), gap=(3, 7), frames_out=False)
    def bg(f, _nf):
        a = blank(); fw(a, f)
        for y in range(11, 19): a[y, :] = 0       # keep the text band clean
        return a
    return scroller(msg, bg, [NGOLD])

if __name__ == '__main__':
    only = sys.argv[1:]
    if 'nye' in only:
        frs = nye_countdown(); save('nye_countdown', frs, dur=200, colors=32)
        print('nye_countdown', len(frs), len(frs) * .2, 's', os.path.getsize(f'{OUT}/nye_countdown.gif'), 'B')
        frs = nye_finale(); save('nye_finale', frs, dur=100, colors=48)
        print('nye_finale', len(frs), len(frs) * .1, 's', os.path.getsize(f'{OUT}/nye_finale.gif'), 'B')
        raise SystemExit
    if not only or 'fireworks' in only:
        frs = fireworks_px()
        save('fireworks', frs, dur=70, colors=48)
        print('fireworks', len(frs), 'frames', len(frs) * .07, 's', os.path.getsize(f'{OUT}/fireworks.gif'), 'B')
    if only and 'happy_new_year_2027' not in only: raise SystemExit
if __name__ == '__main__':
    frs = happy_new_year()
    save('happy_new_year_2027', frs, dur=100, colors=40)
    print(len(frs), 'frames', len(frs) / 10, 's', os.path.getsize(f'{OUT}/happy_new_year_2027.gif'), 'B')
