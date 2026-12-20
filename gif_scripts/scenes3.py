"""Animations drawn in real millimetres (true LED positions), so shapes keep their proportions
on the window. Colours chosen so they survive WLED's gamma at ~25-50% brightness."""
import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__)); ROOT = _os.path.dirname(HERE)
import math, random, sys, json
src = open(HERE + '/pack.py').read()
exec(src.split('# ---------------- 1. candle')[0])   # helpers incl. save() with LED-realistic preview

CELLS = json.load(open(ROOT + '/app/cells.json'))['cells']
GI = np.array([c[0] for c in CELLS]); X = np.array([c[1] for c in CELLS], float); Y = np.array([c[2] for c in CELLS], float)
RY, RX = GI // W, GI % W
NC = len(CELLS)

# window geometry (mm): rect panel y 0..1150 (from bottom), arch 1190..1730; centre bar |x|<35
SILL, BAR2, BAR1, ARCHB = 150, 405, 790, 1200          # ledges where snow can settle
PANES = [  # (x0,x1,y0,y1)
    (-450, -35, 0, 400), (35, 450, 0, 400), (-450, -35, 400, 780), (35, 450, 400, 780),
    (-450, -35, 780, 1150), (35, 450, 780, 1150), (-450, -35, 1190, 1730), (35, 450, 1190, 1730)]

def frame_from(cols):
    a = blank()
    a[RY, RX] = np.clip(cols, 0, 255)
    return a

def sky(top=(0, 22, 105), bot=(15, 55, 175)):
    t = np.clip((Y - 180) / 1450, 0, 1)[:, None]
    return np.array(bot, float) * (1 - t) + np.array(top, float) * t

def blob(cols, cx, cy, r, c, soft=0.6, add_=False):
    d = np.hypot(X - cx, Y - cy)
    k = np.clip((r - d) / (r * soft) + 1, 0, 1) if soft else (d < r).astype(float)
    k = np.clip(k, 0, 1)[:, None]
    if add_:
        cols += np.array(c, float) * k
    else:
        cols[:] = cols * (1 - k) + np.array(c, float) * k
    return cols

def twinkle_stars(cols, f, n_frames, seed=1, n=26, ymin=0):
    R = random.Random(seed)
    for _ in range(n):
        i = R.randrange(NC)
        if Y[i] < ymin: continue
        ph = R.random() * 6.28; sp = R.choice([1, 2, 3])
        b = 0.5 + 0.5 * math.sin(ph + f / n_frames * 2 * math.pi * sp)
        if b > 0.3: cols[i] = np.maximum(cols[i], np.array((255, 245, 210)) * b)
    return cols

# ---------------- 1. snow piling on the bars ----------------
def snow_pile():
    NF = 96; T = NF
    R = random.Random(3)
    flakes = [(R.uniform(-360, 360), R.uniform(0, 1700), R.uniform(0, 6.28), R.choice([1, 2])) for _ in range(46)]
    ledges = [SILL, BAR2, BAR1, ARCHB]
    bump = [(R.uniform(0, 6), R.uniform(0, 6)) for _ in ledges]
    fr = []
    for f in range(NF):
        cols = sky()
        cols = twinkle_stars(cols, f, NF, seed=4, n=10, ymin=1250)
        # pile height grows then melts (seamless loop)
        p = f / NF
        g = min(1, p / 0.72) if p < 0.78 else max(0, 1 - (p - 0.78) / 0.22)
        for (lb, (b1, b2)) in zip(ledges, bump):
            h = 95 * g * (0.75 + 0.25 * np.sin(X / 70 + b1) + 0.12 * np.sin(X / 23 + b2))
            m = (Y >= lb - 30) & (Y < lb + h)
            cols[m] = (235, 242, 255)
        for x0, y0, ph, sp in flakes:
            y = (y0 - f * 1700 * sp / T) % 1700 + 60
            x = x0 + 25 * math.sin(ph + f / NF * 2 * math.pi * 3)
            cols = blob(cols, x, y, 17, (225, 232, 255), soft=0.5)
        fr.append(frame_from(cols))
    return fr

# ---------------- 2. aurora ----------------
def aurora():
    NF = 84
    fr = []
    for f in range(NF):
        t = f / NF * 2 * math.pi
        cols = np.zeros((NC, 3))
        cols = twinkle_stars(cols, f, NF, seed=9, n=30)
        # two curtains drifting sideways, rays shimmering
        inten = np.zeros(NC)
        for k, (yc, amp, ph, w) in enumerate(((1350, 170, 0, 1.0), (900, 140, 2.1, 0.8))):
            centre = yc + amp * np.sin(X / 230 + t + ph) + 60 * np.sin(X / 90 - 2 * t)
            depth = np.clip(1 - np.abs(Y - centre) / 330, 0, 1) ** 1.5
            rays = 0.55 + 0.45 * np.sin(X / 38 + 3 * t + k * 2) * np.sin(X / 17 - 2 * t)
            inten = np.maximum(inten, depth * rays * w)
        # colour: green core, teal below, purple top
        rel = np.clip((Y - 500) / 1200, 0, 1)
        green = np.array((30, 255, 120)); teal = np.array((0, 200, 210)); purple = np.array((170, 60, 255))
        c = np.where(rel[:, None] < 0.5, teal * (1 - rel[:, None] * 2) + green * (rel[:, None] * 2),
                     green * (1 - (rel[:, None] - .5) * 2) + purple * ((rel[:, None] - .5) * 2))
        cols = np.maximum(cols, c * np.clip(inten, 0, 1)[:, None])
        # dark hills
        hill = 230 + 60 * np.sin(X / 160 + 1)
        cols[Y < hill] = (0, 0, 0)
        fr.append(frame_from(cols))
    return fr

# ---------------- 3. cottage candlelight ----------------
def candlelight():
    NF = 60
    R = random.Random(12)
    ph = [(R.uniform(0, 6.28), R.uniform(0, 6.28)) for _ in PANES]
    fr = []
    for f in range(NF):
        t = f / NF * 2 * math.pi
        cols = np.zeros((NC, 3))
        for (x0, x1, y0, y1), (a, b) in zip(PANES, ph):
            m = (X > x0) & (X < x1) & (Y > y0) & (Y < y1)
            cx, cy = (x0 + x1) / 2, y0 + (y1 - y0) * 0.35
            d = np.hypot((X - cx) / 1.0, (Y - cy) / 1.2)
            flick = 0.82 + 0.1 * math.sin(3 * t + a) + 0.08 * math.sin(7 * t + b)
            glow = np.clip(1 - d / 430, 0.18, 1) * flick
            col = np.array((255, 135, 30))[None, :] * glow[:, None]
            col[:, 1] += 60 * np.clip(glow - .75, 0, 1)[:] * 3
            cols[m] = col[m]
        # candles standing in the two bottom panes
        for cx, k in ((-200, 0), (200, 1.7)):
            body = (np.abs(X - cx) < 36) & (Y > 150) & (Y < 300)
            cols[body] = (255, 235, 190)
            fy = 345 + 12 * math.sin(4 * t + k)
            sway = 8 * math.sin(3 * t + k)
            cols = blob(cols, cx + sway, fy, 30, (255, 245, 170), soft=0.4)
        # window frame "mullions" glow off: nothing to draw, the real bars do it
        fr.append(frame_from(cols))
    return fr

# ---------------- 4. shooting star ----------------
def shooting_star():
    NF = 72
    fr = []
    trail_pts = []
    for f in range(NF):
        cols = sky(top=(0, 12, 70), bot=(0, 30, 120))
        cols = twinkle_stars(cols, f, NF, seed=21, n=40)
        # star path across the upper window
        if 8 <= f < 30:
            p = (f - 8) / 22
            sx, sy = -420 + 860 * p, 1650 - 650 * p
            for k in range(10):
                q = max(0, p - k * 0.025)
                tx, ty = -420 + 860 * q, 1650 - 650 * q
                cols = blob(cols, tx, ty, 34 - k * 2, (255, 230 - k * 12, 150 - k * 10), soft=0.6, add_=True)
            cols = blob(cols, sx, sy, 40, (255, 255, 255), soft=0.5)
            trail_pts.append((sx, sy, f))
        for (tx, ty, f0) in trail_pts:      # glitter left behind
            age = f - f0
            if 0 < age < 26:
                k = (1 - age / 26)
                for j in range(2):
                    jx = tx + 40 * math.sin(f0 * 3.1 + j * 2 + age * .3)
                    jy = ty - age * 6 + 30 * math.cos(f0 * 1.7 + j)
                    cols = blob(cols, jx, jy, 16, (255 * k, 215 * k, 120 * k), soft=0.4, add_=True)
        cols[Y < 220 + 40 * np.sin(X / 120)] = (0, 0, 0)       # rooftops
        fr.append(frame_from(np.clip(cols, 0, 255)))
    return fr

# ---------------- 5. snow globe ----------------
def snow_globe():
    NF = 100
    R = random.Random(30)
    parts = [(R.uniform(0, 6.28), R.uniform(80, 420), R.uniform(-330, 330), R.uniform(330, 420), R.uniform(1.5, 3)) for _ in range(44)]
    fr = []
    for f in range(NF):
        cols = sky(top=(0, 20, 110), bot=(20, 60, 170))
        # scene: snowy ground, house with lit window, tree
        cols[Y < 300 + 25 * np.sin(X / 140)] = (235, 240, 255)
        house = (X > -330) & (X < -90) & (Y > 300) & (Y < 520)
        cols[house] = (200, 60, 30)
        roof = (Y >= 520) & (Y < 520 + 140 - np.abs(X + 210) * 1.1) & (np.abs(X + 210) < 140)
        cols[roof] = (240, 245, 255)
        win = (X > -250) & (X < -170) & (Y > 360) & (Y < 450)
        cols[win] = (255, 200, 70)
        tree = (np.abs(X - 220) < (720 - Y) * 0.32) & (Y > 300) & (Y < 720)
        cols[tree] = (20, 150, 55)
        cols = blob(cols, 220, 735, 26, (255, 220, 60), soft=0.3)
        # particles: swirl (shake) then settle onto the ground
        p = f / NF
        for a0, r, rx, ry, w in parts:
            if p < 0.3:
                k = p / 0.3
                ang = a0 + k * w * 6
                x, y = r * math.cos(ang) * 0.9, 900 + r * 1.6 * math.sin(ang)
                if p < 0.05:   # blend in from resting position for a seamless loop
                    b = p / 0.05
                    x, y = rx * (1 - b) + x * b, ry * (1 - b) + y * b
            else:
                k = min(1, (p - 0.3) / 0.6)
                ang = a0 + w * 6
                sx, sy = r * math.cos(ang) * 0.9, 900 + r * 1.6 * math.sin(ang)
                e = 1 - (1 - k) ** 2
                x = sx + (rx - sx) * e + 30 * math.sin(a0 + p * 20) * (1 - k)
                y = sy + (ry - sy) * e
            cols = blob(cols, x, y, 17, (255, 255, 255), soft=0.5)
        fr.append(frame_from(cols))
    return fr

# ---------------- 6. bauble drop ----------------
def bauble_drop():
    NF = 80
    slots = [(-270, 250), (270, 250), (-110, 250), (110, 250), (-190, 390), (190, 390), (0, 520)]
    colours = [(230, 20, 30), (30, 180, 60), (255, 190, 30), (40, 100, 255), (220, 40, 200), (255, 120, 20), (255, 255, 255)]
    per = 9
    fr = []
    for f in range(NF):
        cols = np.zeros((NC, 3))
        cols = twinkle_stars(cols, f, NF, seed=40, n=18, ymin=800)
        fade = 1.0
        if f >= len(slots) * per + 10:
            fade = max(0, 1 - (f - len(slots) * per - 10) / 8)
        for i, ((sx, sy), c) in enumerate(zip(slots, colours)):
            k = f - i * per
            if k < 0: continue
            if k < per:
                p = k / per
                y = 1800 - (1800 - sy) * min(1, (p / 0.75) ** 2)
                if p > 0.75: y = sy + 70 * math.sin((p - .75) / .25 * math.pi)   # little bounce
            else:
                y = sy
            col = np.array(c) * fade
            cols = blob(cols, sx, y, 72, col, soft=0.25)
            cols = blob(cols, sx - 24, y + 26, 22, np.minimum(255, col * 0.5 + 140 * fade), soft=0.5)
            cap = (np.abs(X - sx) < 22) & (Y > y + 70) & (Y < y + 105)
            cols[cap] = np.array((255, 210, 60)) * fade
        fr.append(frame_from(cols))
    return fr

# ---------------- 7. advent panes ----------------
def icon_mask(kind, x0, x1, y0, y1):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    u, v = (X - cx), (Y - cy)
    s = min(x1 - x0, y1 - y0)
    if kind == 'star':
        ang = np.arctan2(v, u); r = np.hypot(u, v)
        return r < s * 0.36 * (0.55 + 0.45 * np.cos(5 * (ang - math.pi / 2)) ** 2)
    if kind == 'tree':
        return ((np.abs(u) < (s * 0.42 - (v + s * 0.3)) * 0.55) & (v > -s * 0.3) & (v < s * 0.42)) | ((np.abs(u) < 25) & (v <= -s * 0.3) & (v > -s * 0.45))
    if kind == 'bell':
        return ((np.abs(u) < s * 0.18 + np.clip(-v, 0, None) * 0.45) & (v > -s * 0.3) & (v < s * 0.3)) | (np.hypot(u, v + s * 0.36) < 25)
    if kind == 'present':
        return (np.abs(u) < s * 0.34) & (np.abs(v + s * 0.05) < s * 0.3)
    if kind == 'heart':
        return ((u / (s * 0.4)) ** 2 + ((v - s * 0.05) / (s * 0.4) - np.sqrt(np.abs(u / (s * 0.4)))) ** 2) < 1
    if kind == 'bauble':
        return np.hypot(u, v * 1.0) < s * 0.32
    if kind == 'snowflake':
        r = np.hypot(u, v); ang = np.arctan2(v, u)
        arm = np.abs(np.sin(3 * ang)) * r < 20
        return arm & (r < s * 0.4)
    if kind == 'candy':
        return ((np.abs(u - s * 0.1) < 24) & (v < s * 0.2) & (v > -s * 0.4)) | ((np.abs(np.hypot(u + s * 0.02, v - s * 0.2) - s * 0.12) < 24) & (v > s * 0.2))
    return np.zeros(NC, bool)

def advent():
    order = [0, 1, 2, 3, 4, 5, 6, 7]
    kinds = ['present', 'candy', 'bell', 'bauble', 'tree', 'heart', 'snowflake', 'star']
    bgs = [(200, 20, 30), (20, 140, 50), (20, 140, 50), (200, 20, 30), (200, 20, 30), (20, 140, 50), (30, 70, 200), (30, 70, 200)]
    per, NF = 9, 96
    fr = []
    for f in range(NF):
        cols = np.zeros((NC, 3))
        for n, pi in enumerate(order):
            k = f - n * per
            if k < 0: continue
            x0, x1, y0, y1 = PANES[pi]
            m = (X > x0) & (X < x1) & (Y > y0) & (Y < y1)
            pop = min(1, k / 3)
            fade = 1.0 if f < NF - 8 else max(0, (NF - f) / 8)
            cols[m] = np.array(bgs[pi]) * pop * fade
            ic = m & icon_mask(kinds[pi], x0 + 20, x1 - 20, y0 + 10, y1 - 10)
            tw = 0.85 + 0.15 * math.sin(f * 0.6 + n)
            cols[ic] = np.array((255, 235, 140) if kinds[pi] in ('star', 'bell') else (255, 255, 255)) * pop * fade * tw
        fr.append(frame_from(cols))
    return fr

# ================= effect-style loops (ambient patterns for the show) =================
def fx_twinkle():
    NF = 72; R = random.Random(50)
    pts = [(R.randrange(NC), R.random(), R.choice([1, 2, 3]), R.choice([(255, 20, 30), (30, 220, 70), (255, 190, 40), (255, 230, 190)])) for _ in range(150)]
    fr = []
    for f in range(NF):
        cols = np.zeros((NC, 3))
        for i, ph, sp, c in pts:
            b = max(0, math.sin((ph + f / NF * sp) * 2 * math.pi)) ** 3
            cols[i] = np.maximum(cols[i], np.array(c) * b)
        fr.append(frame_from(cols))
    return fr

def fx_candy_spiral():
    NF = 48; fr = []
    for f in range(NF):
        s = ((X + Y) / 90 - f / NF * 2) % 2           # 45° in real mm, two stripes per period
        cols = np.where((s < 1)[:, None], np.array((230, 15, 25)), np.array((255, 250, 245))).astype(float)
        cols[(s > 0.92) & (s < 1.08)] = (20, 170, 60)
        fr.append(frame_from(cols))
    return fr

def fx_meteors():
    NF = 60; R = random.Random(60)
    mets = [(R.uniform(-500, 500), R.random(), R.choice([(255, 220, 120), (255, 255, 255), (255, 150, 60)])) for _ in range(15)]
    fr = []
    for f in range(NF):
        cols = np.zeros((NC, 3))
        for x0, ph, c in mets:
            p = (f / NF + ph) % 1
            hx, hy = x0 + 500 * p, 1850 - 1900 * p
            for k in range(9):
                cols = blob(cols, hx - k * 24, hy + k * 46, 40 - k * 3, np.array(c) * (1 - k / 9) ** 1.4, soft=0.6, add_=True)
        fr.append(frame_from(np.clip(cols, 0, 255)))
    return fr

def fx_colour_wave():
    NF = 72; fr = []
    pal = np.array([(230, 20, 30), (255, 180, 30), (30, 200, 70), (255, 240, 220)], float)
    for f in range(NF):
        pos = (Y / 420 + X / 1400 - f / NF * 2) % 4
        i0 = np.floor(pos).astype(int) % 4; i1 = (i0 + 1) % 4; k = (pos - np.floor(pos))[:, None]
        k = k * k * (3 - 2 * k)
        cols = pal[i0] * (1 - k) + pal[i1] * k
        fr.append(frame_from(cols))
    return fr

def fx_glow_pulse():
    NF = 60; fr = []
    for f in range(NF):
        t = f / NF * 2 * math.pi
        d = np.hypot(X, (Y - 900) / 1.1)
        ring = (d / 140 - f / NF * 4) % 4
        c1, c2 = np.array((240, 20, 30)), np.array((30, 210, 70))
        sel = (ring < 2)[:, None]
        b = (0.45 + 0.55 * np.abs(np.sin(ring * math.pi / 2)))[:, None]
        cols = np.where(sel, c1, c2) * b
        fr.append(frame_from(cols))
    return fr

def fx_starfield():
    NF = 72; R = random.Random(70)
    pts = [(R.randrange(NC), R.random(), R.choice([1, 2])) for _ in range(90)]
    fr = []
    for f in range(NF):
        cols = sky(top=(0, 14, 85), bot=(0, 35, 140))
        for i, ph, sp in pts:
            b = max(0, math.sin((ph + f / NF * sp) * 2 * math.pi)) ** 4
            cols[i] = np.maximum(cols[i], np.array((255, 250, 230)) * b)
        fr.append(frame_from(cols))
    return fr

JOBS = [('snow_pile', snow_pile), ('aurora', aurora), ('candlelight', candlelight), ('shooting_star', shooting_star),
        ('snow_globe', snow_globe), ('bauble_drop', bauble_drop), ('advent_panes', advent),
        ('fx_twinkle', fx_twinkle), ('fx_candy_spiral', fx_candy_spiral), ('fx_meteors', fx_meteors),
        ('fx_colour_wave', fx_colour_wave), ('fx_glow_pulse', fx_glow_pulse), ('fx_starfield', fx_starfield)]
only = sys.argv[1:]
sheet = []
for name, fn in JOBS:
    if only and name not in only: continue
    pv = save(name, fn())
    sheet.append((name, [pv[int(i)] for i in np.linspace(0, len(pv) - 1, 5)[1:4]]))
    print(name, len(pv))
img = Image.new('RGB', (len(sheet) * 3 * 120, 240), (40, 40, 40))
for j, (n, ps) in enumerate(sheet):
    for k, p in enumerate(ps):
        img.paste(p.resize((120, 220)), ((j * 3 + k) * 120, 0))
    ImageDraw.Draw(img).text((j * 360 + 4, 224), n, fill=(255, 255, 0))
img.save('/tmp/s3_sheet.png')
