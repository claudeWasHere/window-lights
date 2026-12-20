import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__)); ROOT = _os.path.dirname(HERE)
import math, random
src = open(HERE + '/pack.py').read()
exec(src.split('# ---------------- 1. candle')[0])   # helpers: blank, put, add, rect, disc, sprite, save, VIS, W, H, N

CX = 11.0  # window centre line (the bar covers columns 10-11)

# ---------------- Christmas tree ----------------
def tree():
    R = random.Random(21)
    tiers = [(1.5, 11, 4.6), (8, 19, 7.6), (15, 27, 10.6)]
    def hw(y):
        best = -1
        for t, b, w in tiers:
            if t <= y <= b:
                best = max(best, 0.8 + w * (y - t) / (b - t))
        return best
    inside = np.zeros((H, W), bool)
    edge = np.zeros((H, W), bool)
    for y in range(H):
        h = hw(y)
        for x in range(W):
            d = abs(x + .5 - CX)
            if h > 0 and d < h:
                inside[y, x] = True
                if d > h - 1.1: edge[y, x] = True
    # tier bottoms (scalloped, lighter)
    lips = set()
    for t, b, w in tiers:
        for x in range(W):
            if inside[int(b), x] and (x % 3 != 1): lips.add((x, int(b)))
    # light positions spread over visible tree cells
    cand = [(x, y) for y in range(3, 27) for x in range(W) if inside[y, x] and VIS[y, x] and not edge[y, x]]
    R.shuffle(cand)
    lights = []
    for x, y in cand:
        if all(abs(x - a) + abs(y - b) >= 3 for a, b, *_ in lights):
            lights.append((x, y, R.random() * 6.28, R.choice([0, 0, 1, 2, 3, 4]), R.choice([1, 2])))
        if len(lights) >= 34: break
    LC = [(255, 190, 90), (255, 30, 40), (255, 200, 30), (40, 110, 255), (230, 40, 200)]
    flakes = [(R.uniform(0, W), R.uniform(0, H)) for _ in range(14)]
    fr = []
    for f in range(N):
        t = f / N * 2 * math.pi
        a = blank((0, 4, 22))
        for x0, y0 in flakes:
            yy = (y0 + f * H / N) % H
            xx = x0 + math.sin(t * 2 + y0) * .7
            if 0 <= int(xx) < W and not inside[int(yy), int(xx) % W]:
                add(a, xx, yy, (110, 110, 140))
        # snow ground
        for x in range(W):
            g = 29 + (1 if (x // 4) % 2 else 0)
            for y in range(g, H): a[y, x] = (200, 210, 235)
        # trunk
        rect(a, 8, 27, 13, 29, (95, 50, 20))
        # tree body with shading
        for y in range(H):
            for x in range(W):
                if inside[y, x]:
                    side = (x + .5 - CX) / 11  # -1 left .. +1 right
                    base = np.array((14, 105, 40)) * (1.15 - 0.35 * (side + 1) / 2)
                    if (x * 7 + y * 3) % 5 == 0: base = base * 0.8
                    if edge[y, x]: base = np.array((30, 140, 55)) if side < 0 else np.array((10, 80, 30))
                    a[y, x] = base
        for x, y in lips: a[y, x] = (40, 150, 60)
        # garland: two gold swags that shimmer along their length
        for k, (y0, y1) in enumerate(((7, 11), (13, 18), (20, 26))):
            for x in range(W):
                yy = y0 + (y1 - y0) * (x / (W - 1)) + 1.2 * math.sin(x / 3.5)
                yi = int(round(yy))
                if 0 <= yi < H and inside[yi, x]:
                    s = 0.55 + 0.45 * math.sin(x * 1.1 - t * 4 + k)
                    a[yi, x] = (255 * s, 200 * s, 60 * s)
        # twinkling lights
        for x, y, ph, ci, sp in lights:
            b = 0.5 + 0.5 * math.sin(ph + t * sp * 2)
            b = b ** 1.6
            if b > 0.08:
                c = np.array(LC[ci], np.float32)
                a[y, x] = c * (0.25 + 0.75 * b)
                if b > 0.85: a[y, x] = np.minimum(255, c * 0.6 + 120)
        # star with pulsing halo (wide enough to show both sides of the bar)
        sb = 0.8 + 0.2 * math.sin(t * 3)
        for y in range(0, 6):
            for x in range(6, 16):
                d = math.hypot(x + .5 - CX, (y + .5 - 2.2) * 1.2)
                if d < 4.5 and not inside[y, x]:
                    a[y, x] = np.maximum(a[y, x], np.array((255, 190, 60)) * max(0, 1 - d / 4.5) * 0.7 * sb)
        for y in range(0, 6):
            for x in range(7, 15):
                dx, dy = x + .5 - CX, y + .5 - 2.0
                star = abs(dx) * 0.9 + abs(dy) < 2.6 or (abs(dy) < .8 and abs(dx) < 3.6) or (abs(dx) < .9 and abs(dy) < 2.8)
                if star: a[y, x] = (255, int(230 * sb), int(110 * sb))
        # presents
        rect(a, 1, 26, 6, 30, (200, 20, 30)); rect(a, 3, 26, 4, 30, (255, 210, 60)); rect(a, 1, 28, 6, 28, (255, 210, 60))
        rect(a, 15, 27, 20, 30, (30, 80, 220)); rect(a, 17, 27, 18, 30, (255, 255, 255)); rect(a, 15, 28, 20, 28, (255, 255, 255))
        sprite(a, ["#..#", ".##."], 2, 24, {'#': (255, 210, 60)})
        sprite(a, ["#..#", ".##."], 16, 25, {'#': (255, 255, 255)})
        fr.append(a)
    return fr

# ---------------- Santa down the chimney ----------------
SANTA = ["....RW.",
         "...RRR.",
         "..WWWWW",
         "..SSSSS",
         "..WWWWW",
         "BBRWWWR",
         "BBRRRRR",
         "BBKKYKK",
         "..RRRRR",
         "..KK.KK"]
SANTA_B = SANTA[:9] + ["...KKK."]
SPAL = {'R': (220, 15, 25), 'W': (255, 255, 255), 'S': (255, 190, 150), 'K': (15, 10, 10),
        'Y': (255, 210, 40), 'B': (120, 70, 30)}

def roof_y(x):
    return 31 - x * 6 / 21

def santa_chimney():
    R = random.Random(4)
    stars = [(R.randrange(W), R.randrange(0, 18), R.random() * 6.28) for _ in range(14)]
    CH0, CH1, CAP = 13, 19, 20          # chimney columns and cap row
    # timeline
    walk = list(range(-8, 7))           # x positions walking up the roof (15 frames)
    HOP, STAND, SINK, PUFF, REST = 6, 7, 12, 10, 6
    total = len(walk) + HOP + STAND + SINK + PUFF + REST
    fr = []
    for f in range(total):
        t = f / total * 2 * math.pi
        a = blank((0, 0, 0))
        for y in range(H):
            for x in range(W):
                a[y, x] = (int(y * 0.8), int(30 + y * 1.6), int(125 + y * 2.6))
        disc(a, 4.5, 4.5, 3.3, (250, 235, 180))
        disc(a, 5.8, 3.6, 2.6, (0, 33, 135))   # crescent
        for sx, sy, ph in stars:
            b = 0.5 + 0.5 * math.sin(ph + t * 3)
            if b > .3 and not (sx < 9 and sy < 9): add(a, sx, sy, (200 * b, 200 * b, 170 * b))
        # roof
        for x in range(W):
            ry = roof_y(x + .5)
            for y in range(H):
                if y + .5 > ry:
                    a[y, x] = (200, 40, 25) if (y + (x // 2)) % 3 else (60, 10, 5)
            yi = int(math.ceil(ry - .5))
            if 0 <= yi < H: a[yi, x] = (235, 240, 255)       # snow along the ridge
        # santa
        sx = sy = None; legs = SANTA
        i = f
        if i < len(walk):
            sx = walk[i]; legs = SANTA if i % 2 else SANTA_B
            sy = int(round(roof_y(sx + 4.5))) - 10
        else:
            i -= len(walk)
            if i < HOP:
                p = (i + 1) / HOP
                x0, y0 = walk[-1], int(round(roof_y(walk[-1] + 4.5))) - 10
                x1, y1 = CH0, CAP - 10
                sx = round(x0 + (x1 - x0) * p); sy = round(y0 + (y1 - y0) * p - 4 * math.sin(math.pi * p))
            else:
                i -= HOP
                if i < STAND:
                    sx, sy = CH0, CAP - 10
                    if i in (2, 3, 4):          # wave
                        put(a, sx + 7, sy + 4 - (i % 2), (220, 15, 25)); put(a, sx + 7, sy + 3 - (i % 2), (255, 255, 255))
                else:
                    i -= STAND
                    if i < SINK:
                        sx, sy = CH0, CAP - 10 + round((i + 1) * 11 / SINK)
        if sx is not None:
            sprite(a, legs, sx, sy, SPAL)
        # chimney drawn over santa so he disappears inside it
        rect(a, CH0, CAP + 1, CH1, 31, (225, 75, 40))
        for y in range(CAP + 1, H):
            for x in range(CH0, CH1 + 1):
                if (y % 2 == 0) or ((x + (y // 2)) % 3 == 0): a[y, x] = (45, 10, 5)
        for x in range(W):   # roof in front of chimney base
            ry = roof_y(x + .5)
            for y in range(H):
                if y + .5 > ry + 1.5 and CH0 <= x <= CH1:
                    a[y, x] = (200, 40, 25) if (y + (x // 2)) % 3 else (60, 10, 5)
        rect(a, CH0 - 1, CAP, CH1 + 1, CAP, (235, 240, 255))   # snowy cap
        # puff of soot and golden sparkles after he lands
        k = f - (len(walk) + HOP + STAND + SINK)
        if 0 <= k < PUFF:
            for j in range(10):
                ang = j / 10 * math.pi + math.pi
                r = 1 + k * 0.7
                c = (90, 90, 100) if j % 2 else (255, 210, 80)
                add(a, (CH0 + CH1) / 2 + .5 + r * math.cos(ang), CAP - 1 + r * math.sin(ang) * .9, c, max(0, 1 - k / PUFF))
        fr.append(a)
    return fr

import sys
for name, fn in [j for j in (('xmas_tree_twinkle', tree), ('santa_chimney', santa_chimney)) if len(sys.argv)<2 or j[0] in sys.argv]:
    pv = save(name, fn())
    sheet = Image.new('RGB', (4 * 230, 330))
    for k, i in enumerate(np.linspace(0, len(pv) - 1, 4).astype(int)):
        sheet.paste(pv[i], (k * 230, 0))
    sheet.save(f'/tmp/{name}_sheet.png')
    print(name, len(pv))
