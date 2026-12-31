"""New Year: scrolling HAPPY NEW YEAR 2027 in the same pixel-font style as Merry Christmas (scenes5.py).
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
    Rr = random.Random(5)   # confetti: each piece keeps its colour, falls whole window-heights per loop (seamless)
    fl = [(Rr.randrange(W), Rr.uniform(0, 32), Rr.choice([1, 2]), CONF[Rr.randrange(len(CONF))]) for _ in range(30)]
    def bg(f, nf):
        a = frame_from(np.tile(np.array(NBLUE, float), (NC, 1)))
        for x, y0, sp, c in fl:
            y = int((y0 + 32 * sp * f / nf) % 32)
            if not 11 <= y <= 18: px(a, x, y, c)
        return a
    return scroller(msg, bg, [NGOLD])

if __name__ == '__main__':
    frs = happy_new_year()
    save('happy_new_year_2027', frs, dur=100, colors=40)
    print(len(frs), 'frames', len(frs) / 10, 's', os.path.getsize(f'{OUT}/happy_new_year_2027.gif'), 'B')
