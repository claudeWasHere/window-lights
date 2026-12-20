import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__)); ROOT = _os.path.dirname(HERE)
import json, math, random, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 22, 32
MAP = json.load(open(ROOT + '/ledmap.json'))['map']
VIS = np.array([m >= 0 for m in MAP]).reshape(H, W)
OUT = ROOT + '/out'
os.makedirs(OUT, exist_ok=True)
FONT = next((p for p in ['/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'] if _os.path.exists(p)), None)

# ---------------- helpers ----------------
def blank(c=(0, 0, 0)):
    a = np.zeros((H, W, 3), np.float32); a[:] = c; return a

def put(a, x, y, c, alpha=1.0):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H:
        a[y, x] = a[y, x] * (1 - alpha) + np.array(c) * alpha

def add(a, x, y, c, k=1.0):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H:
        a[y, x] = np.minimum(255, a[y, x] + np.array(c) * k)

def rect(a, x0, y0, x1, y1, c):
    a[max(0, y0):min(H, y1 + 1), max(0, x0):min(W, x1 + 1)] = c

def disc(a, cx, cy, r, c, soft=0.0):
    for y in range(H):
        for x in range(W):
            d = math.hypot(x + .5 - cx, y + .5 - cy)
            if d < r:
                a[y, x] = c
            elif soft and d < r + soft:
                t = 1 - (d - r) / soft
                a[y, x] = a[y, x] * (1 - t) + np.array(c) * t

def sprite(a, rows, x0, y0, pal):
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch in pal:
                put(a, x0 + x, y0 + y, pal[ch])

def glyph(ch, w, h, size=None):
    """render a bold letter into a w x h boolean mask"""
    size = size or h * 1.45
    f = ImageFont.truetype(FONT, int(size))
    im = Image.new('L', (w * 8, h * 8)); d = ImageDraw.Draw(im)
    bb = d.textbbox((0, 0), ch, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    big = Image.new('L', (tw + 4, th + 4)); ImageDraw.Draw(big).text((2 - bb[0], 2 - bb[1]), ch, font=f, fill=255)
    sm = big.resize((w, h), Image.LANCZOS)
    return np.array(sm) > 110

def text_mask(s, h=5):
    """tiny 3x5 font for scrolling text"""
    F = {
        'A': '010101111101101', 'B': '110101110101110', 'C': '011100100100011', 'D': '110101101101110',
        'E': '111100110100111', 'F': '111100110100100', 'G': '011100101101011', 'H': '101101111101101',
        'I': '111010010010111', 'J': '001001001101010', 'K': '101101110101101', 'L': '100100100100111',
        'M': '101111111101101', 'N': '110101101101101', 'O': '010101101101010', 'P': '110101110100100',
        'R': '110101110101101', 'S': '011100010001110', 'T': '111010010010010', 'U': '101101101101111',
        'W': '101101111111101', 'Y': '101101010010010', ' ': '000000000000000', '!': '010010010000010',
        '0': '111101101101111', '1': '010110010010111', '2': '110001010100111', '3': '110001010001110',
        '4': '101101111001001', '5': '111100110001110', '6': '011100110101010', '7': '111001010010010',
        '8': '010101010101010', '9': '010101011001110'}
    cols = []
    for ch in s:
        g = F.get(ch, F[' '])
        for x in range(3):
            cols.append([g[y * 3 + x] == '1' for y in range(5)])
        cols.append([False] * 5)
    return np.array(cols).T  # 5 x n

def save(name, frames, dur=120, colors=40):
    frames = [np.clip(f, 0, 255).astype(np.uint8) for f in frames]
    for f in frames:
        f[~VIS] = 0
    ims = [Image.fromarray(f) for f in frames]
    strip = Image.new('RGB', (W, H * len(ims)))
    for i, im in enumerate(ims):
        strip.paste(im, (0, i * H))
    pal = strip.quantize(colors=colors, method=Image.Quantize.MEDIANCUT)
    q = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in ims]
    durs = dur if isinstance(dur, list) else [dur] * len(q)
    q[0].save(f'{OUT}/{name}.gif', save_all=True, append_images=q[1:], duration=durs, loop=0, optimize=True)
    # window-dot preview
    pv = []
    CELLS = json.load(open(ROOT + '/app/cells.json'))['cells']
    def led(v, bri=0.4):
        out = round(255 * (v / 255) ** 2.8 * bri)          # what the LED actually emits
        return int(255 * (out / (255 * bri)) ** (1 / 2.8)) if out > 0 else 0
    LUT = [led(v) for v in range(256)]
    for im in ims:
        o = Image.new('RGB', (240, 440), (8, 9, 16)); d = ImageDraw.Draw(o)
        S = 0.22; ox, oy = 120, 425
        for gi, x, y in CELLS:
            c = im.getpixel((gi % W, gi // W)); c = tuple(LUT[v] for v in c)
            X, Y = ox + x * S, oy - y * S
            r = 3.4 if sum(c) > 12 else 1.2
            d.ellipse([X - r, Y - r, X + r, Y + r], fill=c if sum(c) > 12 else (28, 30, 46))
        pv.append(o)
    pv[0].save(f'{OUT}/preview/{name}.gif', save_all=True, append_images=pv[1:], duration=durs, loop=0)
    return pv

os.makedirs(OUT + '/preview', exist_ok=True)
N = 60
R = random.Random(7)
NIGHT = (0, 6, 30)

# ---------------- 1. candle ----------------
def candle():
    fr = []
    for f in range(N):
        a = blank((4, 2, 10))
        t = f / N * 2 * math.pi
        # warm glow behind
        for y in range(H):
            for x in range(W):
                d = min(math.hypot(x + .5 - 5, y + .5 - 9), math.hypot(x + .5 - 17, y + .5 - 13))
                g = max(0, 1 - d / 9) ** 2 * (0.85 + 0.15 * math.sin(t * 3 + R.random() * .3))
                a[y, x] += np.array((120, 50, 5)) * g
        for cxx, top, ph in ((5, 15, 0), (17, 19, 2.1)):
          rect(a, cxx - 3, top, cxx + 2, 30, (210, 20, 25))
          rect(a, cxx - 3, top, cxx - 3, 30, (255, 80, 80))
          rect(a, cxx + 2, top, cxx + 2, 30, (140, 10, 15))
          rect(a, cxx - 4, 30, cxx + 3, 31, (200, 160, 40))
          put(a, cxx - 1, top - 1, (40, 30, 20)); put(a, cxx, top - 1, (40, 30, 20))
          sway = math.sin(t * 2 + ph) * 0.7 + math.sin(t * 5 + ph) * 0.35
          for y in range(top - 11, top - 1):
            k = (top - 1 - y) / 10
            wdt = 2.6 * math.sin(k * math.pi) ** 0.8
            cx = cxx + sway * (1 - k)
            for x in range(W):
                d = abs(x + .5 - cx)
                if d < wdt:
                    c = (255, 250, 200) if (d < wdt * .45 and k < .6) else (255, int(140 + 80 * k), 20)
                    a[y, x] = c
        fr.append(a)
    return fr

# ---------------- 2. present unwrapping ----------------
def present():
    fr = []
    sparks = [(R.uniform(2, 20), R.uniform(-1.2, -0.3), R.uniform(-.6, .6)) for _ in range(30)]
    for f in range(N):
        a = blank(NIGHT)
        lid = 0
        if 18 <= f < 26: lid = (f - 18) * 1.5
        elif f >= 26: lid = 12
        rect(a, 2, 18, 19, 31, (200, 20, 30))
        rect(a, 9, 18, 12, 31, (240, 200, 40))       # ribbon vertical
        rect(a, 2, 23, 19, 24, (240, 200, 40))
        ly = int(13 - lid)
        if lid < 12:
            rect(a, 1, ly, 20, ly + 4, (230, 30, 40))
            rect(a, 9, ly, 12, ly + 4, (255, 215, 50))
            sprite(a, ["##....##", ".##..##.", "..####.."], 7, ly - 3, {'#': (255, 215, 50)})
        if f >= 20:
            k = f - 20
            for sx, vy, vx in sparks:
                x = sx + vx * k; y = 17 + vy * k * 1.6 + 0.04 * k * k
                c = [(255, 230, 80), (255, 255, 255), (80, 255, 120), (255, 80, 200)][int(sx * 7) % 4]
                if y < 18: put(a, x, y, c)
        if f < 18 and f % 6 < 3:  # little shake
            a = np.roll(a, 1 if f % 2 else -1, axis=1)
        fr.append(a)
    return fr

# ---------------- 3. bauble swing ----------------
def bauble():
    fr = []
    for f in range(N):
        a = blank(NIGHT)
        t = f / N * 2 * math.pi
        ang = math.sin(t) * 0.22
        px, py = 11, -6
        L = 22
        cx, cy = px + L * math.sin(ang), py + L * math.cos(ang)
        for s in range(0, 14):
            put(a, px + s / 14 * (cx - px) * 0.75 + 0, py + s / 14 * (cy - 7 - py) + 6, (200, 170, 60))
        rect(a, int(cx) - 2, int(cy) - 8, int(cx) + 1, int(cy) - 7, (230, 190, 60))
        disc(a, cx, cy, 7.6, (190, 10, 25), soft=.7)
        disc(a, cx - 2.2, cy - 2.4, 3.2, (235, 40, 55))
        # glint travelling
        gx = cx - 3 + 2 * math.sin(t * 2)
        disc(a, gx, cy - 3.5, 1.1, (255, 230, 230))
        # band
        for x in range(W):
            for y in (int(cy), int(cy) + 1):
                if math.hypot(x + .5 - cx, y + .5 - cy) < 7.5: a[y, x] = (240, 200, 60)
        for _ in range(5):
            add(a, R.randrange(W), R.randrange(H), (80, 80, 110))
        fr.append(a)
    return fr

# ---------------- 4. star of Bethlehem ----------------
def star():
    fr = []
    for f in range(N):
        a = blank((0, 3, 22))
        t = f / N * 2 * math.pi
        sx, sy = 16.5, 5
        for y in range(H):
            for x in range(W):
                dx, dy = x + .5 - sx, y + .5 - sy
                d = math.hypot(dx, dy) + 1e-3
                ang = math.atan2(dy, dx)
                rays = max(0, math.cos(ang * 4)) ** 6 + 0.6 * max(0, math.cos(ang * 4 + math.pi / 4)) ** 10
                tail = 0
                if dy > 0:  # long tail downward
                    tail = math.exp(-abs(dx + dy * 0.25) * 0.9) * max(0, 1 - dy / 26) * (0.7 + 0.3 * math.sin(dy * .6 - t * 3))
                g = rays * max(0, 1 - d / 12) * 1.6 * (0.75 + 0.25 * math.sin(t * 2)) + tail + max(0, 1 - d / 4) * 1.5
                a[y, x] += np.array((255, 210, 90)) * min(1, g)
        # village silhouette
        for x in range(W):
            h = 28 + (1 if x % 7 < 3 else 0)
            for y in range(h, H): a[y, x] = (2, 2, 8)
        for x, y in ((3, 29), (16, 30), (18, 29)):
            put(a, x, y, (255, 170, 40))
        fr.append(a)
    return fr

# ---------------- 5. bells ----------------
BELL = ["...##...",
        "..####..",
        ".######.",
        ".######.",
        ".######.",
        "########",
        "########",
        "...##..."]
def bells():
    fr = []
    for f in range(N):
        a = blank((0, 18, 8))
        t = f / N * 2 * math.pi * 2
        sw = math.sin(t)
        for side, bx in ((-1, 1), (1, 13)):
            off = int(round(sw * 2 * side))
            for y, row in enumerate(BELL):
                sh = int(round(off * y / 8))
                for x, ch in enumerate(row):
                    if ch == '#':
                        c = (255, 205, 50) if x < 4 else (210, 150, 30)
                        put(a, bx + x + sh, 16 + y, c)
            put(a, bx + 3 + off, 25, (200, 30, 30)); put(a, bx + 4 + off, 25, (200, 30, 30))
        # bow on top
        sprite(a, ["##.##..##.##", ".###.##.###.", "..##....##.."], 5, 11, {'#': (220, 20, 30)})
        rect(a, 10, 4, 11, 12, (220, 20, 30))
        if abs(sw) > 0.92:  # ring flash
            for k in range(8):
                ang = k / 8 * 2 * math.pi
                for r in (8, 9):
                    add(a, 11 + r * math.cos(ang), 20 + r * math.sin(ang) * 1.2, (255, 255, 200))
        holly = [(1, 2), (2, 1), (19, 2), (20, 1)]
        for x, y in holly: put(a, x, y + 3, (30, 200, 60))
        fr.append(a)
    return fr

# ---------------- 6. gingerbread man ----------------
GB2 = ["..#####..",
       ".#######.",
       ".#.###.#.",
       ".#######.",
       "..#...#..",
       "...###...",
       "#########",
       "#########",
       "..#####..",
       "..#####..",
       "..##.##..",
       ".##...##.",
       "##.....##"]
GB = ["....######....",
      "...########...",
      "...#.####.#...",
      "...########...",
      "...##....##...",
      "....######....",
      "..##########..",
      "##############",
      "##############",
      "....######....",
      "....######....",
      "....######....",
      "...###..###...",
      "..###....###..",
      "..###....###..",
      ".###......###."]
def ginger():
    fr = []
    for f in range(N):
        a = blank((170, 70, 15))
        t = f / N * 2 * math.pi * 3
        for gx, ph in ((0, 0), (12, math.pi)):
            jump = max(0, math.sin(t + ph)) * 6
            y0 = 17 - jump
            for y, row in enumerate(GB2):
                for x, ch in enumerate(row):
                    if ch == '#': put(a, gx + x, y0 + y, (255, 175, 90))
            put(a, gx + 2, y0 + 2, (255, 255, 255)); put(a, gx + 6, y0 + 2, (255, 255, 255))
            for x in (3, 4, 5): put(a, gx + x, y0 + 4, (255, 255, 255))
            put(a, gx + 4, y0 + 7, (255, 40, 60)); put(a, gx + 4, y0 + 9, (40, 220, 80))
            put(a, gx, y0 + 7, (255, 255, 255)); put(a, gx + 8, y0 + 7, (255, 255, 255))
        # snow floor
        rect(a, 0, 30, 21, 31, (230, 235, 255))
        fr.append(a)
    return fr

# ---------------- 7. snowman ----------------
def snowman():
    flakes = [(R.uniform(0, W), R.uniform(0, H), R.uniform(.25, .5)) for _ in range(22)]
    fr = []
    for f in range(N):
        a = blank((0, 10, 40))
        for x, y0, v in flakes:
            y = (y0 + f * v * (H / (N * v)) * v * 2) % H
            yy = (y0 + f * (H / N)) % H if v > .4 else (y0 + f * (H / N) * 1) % H
            add(a, x + math.sin((f + y0) / 6) * .6, yy, (170, 170, 190))
        rect(a, 0, 29, 21, 31, (235, 240, 255))
        cx = 5
        disc(a, cx, 25, 4.9, (240, 245, 255))
        disc(a, cx, 17.5, 3.7, (240, 245, 255))
        disc(a, cx, 11.5, 2.9, (240, 245, 255))
        rect(a, cx - 2, 5, cx + 1, 8, (25, 25, 25)); rect(a, cx - 4, 8, cx + 3, 8, (25, 25, 25))
        rect(a, cx - 2, 7, cx + 1, 7, (200, 20, 30))
        put(a, cx - 2, 11, (0, 0, 0)); put(a, cx + 1, 11, (0, 0, 0))
        put(a, cx, 12, (255, 130, 0)); put(a, cx + 1, 12, (255, 130, 0)); put(a, cx + 2, 12, (255, 110, 0))
        rect(a, cx - 3, 14, cx + 2, 14, (220, 20, 30)); rect(a, cx + 1, 15, cx + 2, 17, (220, 20, 30))
        for y in (17, 19, 24, 26): put(a, cx - 1, y, (20, 20, 20))
        wave = int(round(math.sin(f / N * 2 * math.pi * 3) * 1.2))
        for k in range(3):
            put(a, cx - 4 - k, 17 - k + (wave if k == 2 else 0), (110, 60, 20))
            put(a, cx + 4 + k, 17 - k, (110, 60, 20))
        # little pine tree in the right pane, lights twinkling
        for y in range(13, 29):
            hw = (y - 13) * 0.32 + 0.6
            for x in range(W):
                if abs(x + .5 - 17) < hw: a[y, x] = (10, 110, 35)
        rect(a, 16, 29, 17, 30, (90, 50, 20))
        for i, (x, y) in enumerate(((17, 16), (15, 20), (19, 22), (16, 25), (14, 27), (20, 27), (18, 19))):
            if (i + f // 6) % 3: put(a, x, y, [(255, 50, 50), (255, 210, 60), (80, 140, 255)][i % 3])
        put(a, 17, 12, (255, 220, 80)); put(a, 16, 12, (255, 220, 80))
        fr.append(a)
    return fr

# ---------------- 8. light string chase ----------------
def lights():
    cols = [(255, 0, 0), (0, 220, 40), (0, 80, 255), (255, 170, 0), (255, 0, 160)]
    fr = []
    for f in range(N):
        a = blank((0, 0, 0))
        for r, y in enumerate(range(1, H, 4)):
            sag = lambda x: int(round(1.4 * math.sin(math.pi * ((x % 11) / 10))))
            for x in range(W):
                put(a, x, y + sag(x), (25, 45, 25))
            for i, x in enumerate(range(r % 2, W, 3)):
                c = cols[(i + r) % 5]
                on = ((i + f // 3 + r) % 4) != 0
                k = 1.0 if on else 0.15
                put(a, x, y + sag(x) + 1, tuple(v * k for v in c))
                if on: put(a, x, y + sag(x) + 2, tuple(v * .35 for v in c))
        fr.append(a)
    return fr

# ---------------- 9. falling presents stacking ----------------
def tetris():
    pal = [(220, 20, 30), (20, 170, 50), (30, 90, 230), (240, 190, 30), (200, 40, 200)]
    boxes = []  # x, w, h, col
    xs = [0, 12, 5, 15, 2, 12, 7, 0, 16, 12, 4]
    ws = [6, 5, 5, 6, 6, 4, 6, 5, 6, 5, 6]
    hs = [5, 6, 4, 5, 5, 4, 6, 4, 5, 5, 4]
    height = np.zeros(W, int)
    plan = []
    for i, (x, w, h) in enumerate(zip(xs, ws, hs)):
        top = H - max(height[x:x + w]) - h
        plan.append((x, w, h, top, pal[i % 5]))
        height[x:x + w] = H - top
    fr = []
    per = 5
    for f in range(N):
        a = blank(NIGHT)
        if f >= len(plan) * per:  # flash then clear
            k = f - len(plan) * per
            for x, w, h, top, c in plan:
                cc = (255, 255, 255) if k % 2 == 0 else c
                if k < 4: rect(a, x, top, x + w - 1, top + h - 1, cc)
            fr.append(a); continue
        idx = f // per; ph = (f % per + 1) / per
        for i, (x, w, h, top, c) in enumerate(plan[:idx + 1]):
            y = top if i < idx else int(-h + (top + h) * ph)
            rect(a, x, y, x + w - 1, y + h - 1, c)
            rect(a, x + w // 2, y, x + w // 2, y + h - 1, (255, 230, 120))
            rect(a, x, y + h // 2, x + w - 1, y + h // 2, (255, 230, 120))
        fr.append(a)
    return fr

# ---------------- 10. ribbon wipe ----------------
def ribbon():
    fr = []
    for f in range(N):
        a = blank((0, 60, 20))
        for y in range(H):
            for x in range(W):
                if (x + y) % 6 == 0: a[y, x] = (0, 90, 30)
        p = f / N
        prog = min(1, p / .4) if p < .5 else max(0, 1 - (p - .55) / .4)
        # horizontal ribbon grows from left, vertical from top
        hx = int(prog * W)
        vy = int(prog * H)
        rect(a, 0, 19, hx - 1, 22, (220, 15, 30))
        rect(a, 0, 19, hx - 1, 19, (255, 70, 80))
        rect(a, 8, 0, 13, vy - 1, (220, 15, 30))
        rect(a, 8, 0, 8, vy - 1, (255, 70, 80))
        if prog >= 1:
            sprite(a, ["##......##", "####..####", "##########", "####..####", "##......##"], 6, 18,
                   {'#': (240, 30, 45)})
            put(a, 10, 20, (255, 220, 60)); put(a, 11, 20, (255, 220, 60))
        fr.append(a)
    return fr

# ---------------- 11. gold glitter rain ----------------
def glitter():
    parts = [(R.uniform(0, W), R.uniform(0, H), R.choice([1, 2])) for _ in range(45)]
    fr = []
    for f in range(N):
        a = blank((0, 35, 12))
        for x, y0, sp in parts:
            y = (y0 + f * sp * H / N) % H
            tw = 0.5 + 0.5 * math.sin(f * 1.3 + x * 3)
            put(a, x, y, (255, 200 + 40 * tw, 60 + 120 * tw), 0.6 + .4 * tw)
            put(a, x, y - 1, (120, 90, 20), .5)
        fr.append(a)
    return fr

# ---------------- 12. stained glass ----------------
def stained():
    cells = []
    R2 = random.Random(11)
    pts = [(R2.uniform(0, W), R2.uniform(0, H)) for _ in range(26)]
    jewels = [(170, 10, 30), (10, 60, 170), (20, 130, 50), (200, 140, 10), (110, 20, 140), (0, 120, 140)]
    own = np.zeros((H, W), int); edge = np.zeros((H, W), bool)
    for y in range(H):
        for x in range(W):
            d = sorted((math.hypot(x - px, y - py), i) for i, (px, py) in enumerate(pts))
            own[y, x] = d[0][1]
            edge[y, x] = d[1][0] - d[0][0] < 0.9
    fr = []
    for f in range(N):
        a = blank()
        t = f / N * 2 * math.pi
        sweep = (f / N) * (W + H) - 6
        for y in range(H):
            for x in range(W):
                i = own[y, x]
                c = np.array(jewels[i % 6], np.float32)
                k = 0.75 + 0.25 * math.sin(t + i * 1.7)
                light = max(0, 1 - abs((x + y) - sweep) / 4) * 0.6
                a[y, x] = c * k + 255 * light * np.array((1, .9, .6))
                if edge[y, x]: a[y, x] = (12, 8, 4)
        fr.append(a)
    return fr

# ---------------- 13. door with wreath ----------------
def door():
    fr = []
    for f in range(N):
        a = blank((0, 6, 25))
        # arch = sky with wreath
        t = f / N * 2 * math.pi
        for y in range(10):
            for x in range(W):
                d = math.hypot(x + .5 - 11, (y + .5 - 5.3) * 1.15)
                if 2.6 < d < 4.9:
                    a[y, x] = (10, 120, 30) if (x + y) % 3 else (30, 160, 50)
        for k in range(8):
            ang = k / 8 * 2 * math.pi + t / 4
            put(a, 11 + 3.8 * math.cos(ang), 5.3 + 3.3 * math.sin(ang),
                (255, 40, 40) if k % 2 else (255, 220, 80) if math.sin(t * 3 + k) > 0 else (120, 90, 20))
        sprite(a, ["##.##", ".###.", "#.#.#"], 9, 8, {'#': (220, 20, 30)})
        # door
        rect(a, 0, 11, 21, 31, (150, 15, 20))
        for x0 in (1, 12):
            rect(a, x0, 12, x0 + 8, 20, (120, 10, 15)); rect(a, x0 + 1, 13, x0 + 7, 19, (165, 20, 25))
            rect(a, x0, 22, x0 + 8, 30, (120, 10, 15)); rect(a, x0 + 1, 23, x0 + 7, 29, (165, 20, 25))
        # glowing window panes in top panels flick on
        on = (f // 15) % 2
        if on:
            rect(a, 3, 14, 7, 18, (255, 190, 80)); rect(a, 14, 14, 18, 18, (255, 190, 80))
        put(a, 8, 25, (255, 210, 60)); put(a, 13, 25, (255, 210, 60))
        fr.append(a)
    return fr

# ---------------- 14. fireplace with stockings ----------------
def fireplace():
    fr = []
    heat = np.zeros((H + 2, W))
    R3 = random.Random(5)
    hist = []
    for f in range(N + 30):
        heat[-1] = [R3.random() * 1.0 + .2 for _ in range(W)]
        heat[-2] = [R3.random() * .9 for _ in range(W)]
        new = heat.copy()
        for y in range(0, H):
            for x in range(W):
                s = heat[y + 1, x] + heat[y + 1, (x - 1) % W] + heat[y + 1, (x + 1) % W] + heat[min(H + 1, y + 2), x]
                new[y, x] = s / 4.15
        heat = new
        hist.append(heat[:H].copy())
    frames = hist[30:]
    # blend end into start for a smooth loop
    for i in range(10):
        k = (i + 1) / 11
        frames[N - 10 + i] = frames[N - 10 + i] * (1 - k) + frames[i] * k
    for hm in frames:
        a = blank((25, 8, 4))
        # brick surround (arch + sides)
        for y in range(H):
            for x in range(W):
                brick = ((y % 3 == 0) or ((x + (y // 3) * 2) % 5 == 0))
                a[y, x] = (215, 70, 30) if not brick else (40, 10, 5)
        # mantel
        rect(a, 0, 11, 21, 13, (210, 140, 60))
        # stockings hanging from mantel (in front of bricks)
        for sx, c in ((2, (220, 20, 30)), (15, (20, 160, 50))):
            rect(a, sx, 14, sx + 3, 19, c); rect(a, sx, 14, sx + 3, 14, (255, 255, 255))
            rect(a, sx - 1, 18, sx + 3, 19, c)
        # firebox
        rect(a, 3, 21, 18, 31, (5, 2, 2))
        for y in range(21, 31):
            for x in range(3, 19):
                v = min(1, hm[y + 1, x] * (0.7 + (y - 21) / 8))
                if v > .15:
                    a[y, x] = (255 * min(1, v * 1.6), 200 * max(0, v - .35) ** 1.2 * 1.6, 40 * max(0, v - .7))
        rect(a, 5, 30, 16, 31, (160, 80, 25))  # logs
        # garland on mantel with lights
        for x in range(W):
            put(a, x, 10, (20, 110, 30))
            if x % 3 == 0: put(a, x, 10, [(255, 50, 50), (255, 210, 60), (60, 120, 255)][x % 9 // 3])
        fr.append(a)
    return fr

# ---------------- 15. sleeps countdown (1..7) ----------------
def sleeps(n):
    word = text_mask(' SLEEPS TO GO  ')
    digit = glyph(str(n), 9, 17)
    fr = []
    L = word.shape[1]
    steps = L - 0
    for f in range(steps):
        a = blank((0, 4, 25))
        # digit, glowing red, in rectangle
        pulse = 0.85 + 0.15 * math.sin(f / 8)
        for y in range(17):
            for x in range(9):
                if digit[y, x]:
                    a[13 + y, x] = (255 * pulse, 30, 40)
        rect(a, 13, 20, 20, 29, (30, 160, 60)); rect(a, 16, 20, 17, 29, (255, 210, 60)); rect(a, 13, 24, 20, 24, (255, 210, 60))
        sprite(a, ["##..##", ".####."], 14, 18, {'#': (255, 210, 60)})
        # scrolling text in arch rows 3..7
        for y in range(5):
            for x in range(W):
                c = (f + x) % L
                if word[y, c]: a[3 + y, x] = (255, 230, 150)
        # twinkles
        for k in range(4):
            x, y = (k * 7 + f // 4) % W, 11 + (k * 5) % 2 * 19
            add(a, x, y, (90, 90, 120))
        fr.append(a)
    return fr

# ---------------- 16. words ----------------
def big_words(rows, col_fn, bg=(0, 0, 0)):
    """rows: list of (left_letter, right_letter, y0, h)"""
    fr = []
    masks = [(glyph(l, 9, h) if l else None, glyph(r, 9, h) if r else None, y0, h) for l, r, y0, h in rows]
    for f in range(N):
        a = blank(bg)
        for i, (ml, mr, y0, h) in enumerate(masks):
            for m, x0 in ((ml, 0), (mr, 12)):
                if m is None: continue
                for y in range(h):
                    for x in range(9):
                        if m[y, x]: a[y0 + y, x0 + x] = col_fn(f, i, x0 + x, y0 + y)
        fr.append(a)
    return fr

def noel():
    def col(f, i, x, y):
        s = (x + y - f * .7) % 12
        return (255, 215, 70) if s > 2 else (255, 255, 230)
    fr = big_words([('N', 'O', 1, 9), ('E', 'L', 16, 12)], col, (40, 0, 10))
    for f, a in enumerate(fr):
        for k in range(5):
            x, y = (k * 9 + f) % W, (k * 7 + f // 2) % H
            if not a[y, x].any(): add(a, x, y, (120, 100, 60))
    return fr

def hohoho():
    def col(f, i, x, y):
        on = (f // 8) % 4
        return (255, 255, 255) if (on == i or on == 3) else (200, 10, 25)
    fr = big_words([('H', 'O', 1, 8), ('H', 'O', 12, 8), ('H', 'O', 22, 9)], col, (0, 20, 8))
    return fr

def joy():
    fr = []
    J, O = glyph('J', 9, 9), glyph('O', 9, 9)
    Y = glyph('Y', 9, 15)
    for f in range(N):
        a = blank((0, 12, 40))
        t = f / N * 2 * math.pi
        for m, x0, y0, c in ((J, 0, 1, (255, 60, 70)), (O, 12, 1, (60, 230, 90))):
            for y in range(9):
                for x in range(9):
                    if m[y, x]: a[y0 + y, x0 + x] = c
        k = 0.7 + 0.3 * math.sin(t * 2)
        for y in range(15):
            for x in range(9):
                if Y[y, x]: a[14 + y, x] = (255 * k, 215 * k, 60 * k)
        rect(a, 15, 14, 17, 24, (255, 215 * k, 60)); rect(a, 15, 27, 17, 29, (255, 215 * k, 60))
        fr.append(a)
    return fr

# ---------------- 17. new year countdown + fireworks ----------------
def newyear():
    fr, durs = [], []
    for n in (3, 2, 1):
        m = glyph(str(n), 9, 17)
        for s in range(4):
            a = blank((0, 0, 15))
            k = 1 - s * 0.18
            for y in range(17):
                for x in range(9):
                    if m[y, x]:
                        a[13 + y, x] = (255 * k, 220 * k, 120 * k)
                        a[13 + y, 12 + x] = (255 * k, 220 * k, 120 * k)
            fr.append(a); durs.append(250)
    yr = text_mask('2027')
    R4 = random.Random(9)
    bursts = []
    for b in range(12):
        bursts.append((b * 3 + R4.randrange(0, 2), [4.5, 16.5][b % 2] + R4.uniform(-1.5, 1.5), R4.uniform(15, 24),
                       [(255, 60, 60), (60, 255, 120), (80, 140, 255), (255, 220, 60), (255, 80, 255)][b % 5]))
    for f in range(48):
        a = blank((0, 0, 8))
        for st, bx, by, c in bursts:
            k = f - st
            if 0 <= k < 14:
                r = k * 0.6
                fade = max(0, 1 - k / 14) ** 0.7
                for i in range(16):
                    ang = i / 14 * 2 * math.pi
                    add(a, bx + r * math.cos(ang), by + r * math.sin(ang) + k * k * 0.02, c, fade)
                if k < 3: disc_add = [add(a, bx + dx, by + dy, (255, 255, 255)) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if abs(dx) + abs(dy) < 2]
            elif -4 <= k < 0:
                add(a, bx, by + (-k) * 2.5, (255, 220, 150), 1)
        # 2027 in arch
        for ci, x0 in enumerate((1, 5, 13, 17)):
            for y in range(5):
                for x in range(3):
                    if yr[y, ci * 4 + x]: a[4 + y, x0 + x] = (255, 230, 120) if (f // 3) % 2 else (255, 255, 255)
        fr.append(a); durs.append(100)
    return fr, durs

# ---------------- build all ----------------
JOBS = [('candle', candle), ('present', present), ('bauble', bauble), ('star', star), ('bells', bells),
        ('gingerbread', ginger), ('snowman', snowman), ('light_string', lights), ('falling_presents', tetris),
        ('ribbon', ribbon), ('glitter', glitter), ('stained_glass', stained), ('door_wreath', door),
        ('fireplace', fireplace), ('noel', noel), ('hohoho', hohoho), ('joy', joy)]
import sys
only = sys.argv[1:]
sheet = []
for name, fn in JOBS:
    if only and name not in only: continue
    pv = save(name, fn())
    sheet.append((name, pv[len(pv) // 2]))
if not only or 'sleeps' in only:
    for n in range(1, 8):
        pv = save(f'sleeps_{n}', sleeps(n))
    sheet.append(('sleeps_3', pv[10]))
if not only or 'newyear' in only:
    fr, d = newyear()
    pv = save('new_year', fr, d)
    sheet.append(('new_year', pv[30]))
cols = 7
rows = (len(sheet) + cols - 1) // cols
img = Image.new('RGB', (cols * 240, rows * 350), (40, 40, 40))
d = ImageDraw.Draw(img)
for i, (n, p) in enumerate(sheet):
    img.paste(p, ((i % cols) * 240, (i // cols) * 350))
    d.text(((i % cols) * 240 + 5, (i // cols) * 350 + 332), n, fill=(255, 255, 0))
img.save(ROOT + '/out/pack_sheet.png')
print('ok', len(sheet))
