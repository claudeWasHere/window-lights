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

if __name__ == '__main__':
    frs = happy_new_year()
    save('happy_new_year_2027', frs, dur=100, colors=40)
    print(len(frs), 'frames', len(frs) / 10, 's', os.path.getsize(f'{OUT}/happy_new_year_2027.gif'), 'B')
