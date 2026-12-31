"""New Year: scrolling HAPPY NEW YEAR 2027 in the Merry Christmas pixel-font style, with small fireworks.
Run: python3 gif_scripts/scenes6.py"""
import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__)); ROOT = _os.path.dirname(HERE)
import math, random, sys, colorsys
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
_YR = random.Random(21); _YPH = {(x, y): _YR.random() for x in range(22) for y in range(19, 27)}
def year_twinkle(f, nf):
    """Rainbow sweeping across the digits with random white twinkles (as in NYE finale), skipping the blues
    so the digits never vanish into the blue background. Periodic in nf, so the loop stays seamless."""
    def col(x, y):
        if math.sin(2 * math.pi * (_YPH[(x, y)] + 5 * f / nf)) > 0.93: return (255, 255, 255)
        t = (x / 26 + 2 * f / nf) % 1
        h = (0.78 + 0.72 * t) % 1          # magenta, red, orange, yellow, green, cyan - no blue
        r_, g_, b_ = colorsys.hsv_to_rgb(h, 0.9, 1)
        return (int(r_ * 255), int(g_ * 255), int(b_ * 255))
    return col
def happy_new_year():
    msg = "HAPPY NEW YEAR  "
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
            if not 10 <= y <= 18: px(a, cx + dx, y, dim(k))   # clear of the text band; 2027 is drawn on top
        if r <= 2: px(a, cx, cy, dim(0.6))
    def bg(f, nf):
        a = frame_from(np.tile(np.array(NBLUE, float), (NC, 1)))
        for b0, cx, cy, c in bursts:
            age = (f - b0) % nf
            if age <= 4: burst(a, age, cx, cy, c)
        yc = year_twinkle(f, nf); small_text(a, '20', 1, 19, yc); small_text(a, '27', 12, 19, yc)   # static year, rainbow + twinkles
        return a
    return scroller(msg, bg, [NGOLD])

# ================= pixel fireworks shooting up from the bottom =================
def fireworks_px(nf=160, seed=12, rows=lambda R: R.randint(2, 15), gap=(5, 11), frames_out=True, launch=31, sizes=(4, 5, 5, 6)):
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
        R = Rr.choice(sizes)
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
            rise = launch - ty
            rise_frames = int(rise * 0.75) + 4       # fast off the ground, slowing near the top
            if age < rise_frames:                    # ---- rocket
                t = age / rise_frames
                y = launch - rise * (1 - (1 - t) ** 1.8)
                x = x0 + drift * t * 2
                put_max(a, x, y, (255, 235, 190))
                for k, kk in ((1, .55), (2, .3), (3, .15)):
                    tp = max(0, (age - k * 0.8)) / rise_frames
                    yp = launch - rise * (1 - (1 - tp) ** 1.8)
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
# arch LEDs in fill order: bottom row first, left to right, so the arch fills up like a level rising
ARCH_ORDER = sorted([i for i in range(NC) if RY[i] in ARCH_ROWS], key=lambda i: (-RY[i], RX[i]))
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
        for k in range(fps):
            frac = k / fps
            a = blank()
            prog = ((30 - n) + frac) / 30                      # 0 -> 1 over the 30 s
            filled = int(round(prog * len(ARCH_ORDER)))
            for j, i in enumerate(ARCH_ORDER[:filled]):
                t = j / len(ARCH_ORDER)                         # gold at the bottom, through orange, red at the top
                a[RY[i], RX[i]] = (255, int(190 - 150 * t), int(40 - 20 * t))
            if filled < len(ARCH_ORDER):                        # bright leading pixel
                i = ARCH_ORDER[filled]; a[RY[i], RX[i]] = (255, 255, 255) if k % 2 == 0 else (255, 220, 150)
            c = tuple((col * (1 - .3 * frac)).astype(int))
            big_digit(a, s[0], 2, 11, c); big_digit(a, s[1], 14, 11, c)   # each side of the centre bar; glyph halves split exactly at the glazing bar
            fr.append(a)
    return fr
SMALL = {  # 4-wide digits (1 px strokes) so "20" and "27" each fit in one pane
 '0': [".##.", "#..#", "#..#", "#..#", "#..#", "#..#", "#..#", ".##."],
 '2': [".##.", "#..#", "...#", "..#.", ".#..", "#...", "#...", "####"],
 '7': ["####", "...#", "...#", "..#.", "..#.", ".#..", ".#..", ".#.."],
}
BOLD5 = {  # 5-wide digits with 2 px strokes; two fill a 10-column pane exactly
 '0': [".###.", "##.##", "##.##", "##.##", "##.##", "##.##", "##.##", ".###."],
 '2': [".###.", "##.##", "...##", "..##.", ".##..", "##...", "##...", "#####"],
 '7': ["#####", "...##", "...##", "..##.", "..##.", ".##..", ".##..", ".##.."],
}
def bold_text(a, s, x0, y0, c):
    x = x0
    for ch in s:
        g = BOLD5[ch]
        for r in range(8):
            for dx in range(5):
                if g[r][dx] == '#': px(a, x + dx, y0 + r, c)
        x += 5
def small_text(a, s, x0, y0, c):
    """c: a colour, or a function (x, y) -> colour"""
    x = x0
    for ch in s:
        g = SMALL[ch]
        for r in range(8):
            for dx in range(4):
                if g[r][dx] == '#': px(a, x + dx, y0 + r, c(x + dx, y0 + r) if callable(c) else c)
        x += 5
def nye_finale():
    msg = "HAPPY NEW YEAR  "
    tc = text_cols(msg, [NGOLD]); nf = len(tc) + W
    fw = fireworks_px(nf=nf, seed=27, rows=lambda R: R.randint(1, 27), gap=(3, 7), frames_out=False)
    Rr = random.Random(20)
    ph = {(x, y): (Rr.random(), Rr.random()) for x in range(W) for y in range(19, 27)}
    def twinkle(f):
        def col(x, y):        # a rainbow sweeping across the digits, with random pixels twinkling white (loop-periodic)
            h0, p0 = ph[(x, y)]
            if math.sin(2 * math.pi * (p0 + 5 * f / nf)) > 0.93: return (255, 255, 255)
            h = (x / 26 + 2 * f / nf) % 1
            r_, g_, b_ = colorsys.hsv_to_rgb(h, 0.9, 1)
            return (int(r_ * 255), int(g_ * 255), int(b_ * 255))
        return col
    def bg(f, _nf):
        a = blank(); fw(a, f)                        # fireworks burst anywhere, behind the text
        for y in range(19, 27):                      # dark backing so 2027 stays readable
            for x in range(W):
                if a[y, x].max() > 0: a[y, x] *= 0.35
        small_text(a, '20', 1, 19, twinkle(f)); small_text(a, '27', 12, 19, twinkle(f))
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
