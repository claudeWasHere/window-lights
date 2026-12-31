"""New Year show animations: 'Happy New Year 2027' and 'Fireworks'. Both loop seamlessly.

Run from the repo root: python3 gif_scripts/newyear.py -> out/happy_new_year_2027.gif, out/fireworks.gif (+ previews)
"""
import numpy as np, colorsys
from PIL import Image, ImageDraw, ImageFont
_src = open(__file__.replace('newyear.py', 'scenes3.py')).read().split('def snow_pile')[0]
exec(_src)  # X, Y (mm per LED), frame_from(), save(), FONT

N = len(X)
ARCH = Y > 1150
LOW_TOP, LOW_BOT = 1110, 178
K = 0.25
WHITE = np.array([255, 255, 255.])


def hsv(h, s=1):
    return np.array(colorsys.hsv_to_rgb(h % 1, s, 1)) * 255


def mask_from(draw_fn):
    """White shapes drawn on a 1000x1800 mm canvas (x from -500, y up) -> per-LED coverage 0..1."""
    im = Image.new('L', (int(1000 * K), int(1800 * K)), 0)
    draw_fn(im)
    a = np.asarray(im, np.float32) / 255
    out = np.zeros(N)
    for ex, ey in ((0, 0), (-9, 0), (9, 0), (0, -11), (0, 11)):
        px = np.clip(((X + ex + 500) * K).round().astype(int), 0, a.shape[1] - 1)
        py = np.clip(((1800 - Y - ey) * K).round().astype(int), 0, a.shape[0] - 1)
        out += a[py, px]
    return np.clip(out / 3, 0, 1)


def glyphs(im, text, cx, cy, h_mm, max_w_mm):
    """Paste text whose ink box is h_mm tall (squeezed to max_w_mm), centred at (cx, cy) mm."""
    f = ImageFont.truetype(FONT, 400)
    l, t, r, b = f.getbbox(text)
    gl = Image.new('L', (r - l + 4, b - t + 4), 0)
    ImageDraw.Draw(gl).text((2 - l, 2 - t), text, font=f, fill=255)
    hh = h_mm * K
    ww = min(max_w_mm * K, gl.width * hh / gl.height)
    gl = gl.resize((max(1, int(ww)), max(1, int(hh))), Image.LANCZOS)
    im.paste(255, (int((cx + 500) * K - ww / 2), int((1800 - cy) * K - hh / 2)), gl)


class Fireworks:
    """Rockets + bursts on a fixed loop: events repeat every loop_s, simulated twice, second pass kept."""

    def __init__(self, loop_s, events, seed=7):
        self.loop_s, self.events, self.rng = loop_s, events, np.random.default_rng(seed)
        self.parts = []

    def step(self, tt, dt):
        rng = self.rng
        for (te, x, ty, h, size) in self.events:
            for cyc in (0, self.loop_s):
                if abs(tt - (te + cyc)) < dt / 2:
                    self.parts.append(dict(kind='rocket', x=x, x0=x, y=180.0, ty=ty, born=tt, c=hsv(h), size=size))
        nxt = []
        for p in self.parts:
            age = tt - p['born']
            if p['kind'] == 'rocket':
                p['y'] = 180 + (p['ty'] - 180) * min(1, age / .65) ** .6
                p['x'] = p['x0'] + 15 * np.sin(age * 9)
                if age >= .65:
                    c2 = WHITE if rng.random() < .5 else hsv(rng.random())
                    nxt.append(dict(kind='flash', x=p['x'], y=p['y'], born=tt, life=.16, c=WHITE, r=80))
                    for i in range(p['size']):
                        a = rng.uniform(0, 6.283); sp = rng.uniform(300, 850)
                        nxt.append(dict(kind='spark', x=p['x'], y=p['y'], vx=np.cos(a) * sp, vy=np.sin(a) * sp, born=tt,
                                        life=rng.uniform(1.1, 1.9), c=p['c'] if i % 5 else c2, r=17,
                                        crackle=rng.random() < .25))
                    continue
                nxt.append(p)
                nxt.append(dict(kind='trail', x=p['x'], y=p['y'] - 20, born=tt, life=.3, c=np.array([255, 190, 90.]), r=12))
            elif p['kind'] == 'spark':
                p['vy'] -= 420 * dt; k = .35 ** dt; p['vx'] *= k; p['vy'] *= k
                p['x'] += p['vx'] * dt; p['y'] += p['vy'] * dt
                if age < p['life']: nxt.append(p)
            elif age < p['life']:
                nxt.append(p)
        self.parts = nxt

    def render(self, tt, col):
        for p in self.parts:
            age = tt - p['born']
            if p['kind'] == 'rocket': a = 1
            elif p['kind'] == 'spark':
                a = min(1, (1 - age / p['life']) * 1.6)
                if p.get('crackle') and age > p['life'] * .55:   # glitter at the end of some sparks
                    a *= 1.0 if (int(tt / .08) + int(p['x'])) % 3 else 0.15
                    a = max(a, 0)
            else: a = 1 - age / p['life']
            r = p.get('r', 14) * 1.5
            d2 = (X - p['x']) ** 2 + (Y - p['y']) ** 2
            w = np.clip(1 - d2 / (r * r), 0, None) * a * 1.3
            col += w[:, None] * p['c']


def events_for(loop_s, rng, gap=(.45, .9), y_range=(1250, 1580), low_share=.25, size=30):
    ev, t = [], 0.0
    while t < loop_s - .2:
        x = rng.uniform(-370, 370)
        ty = rng.uniform(*y_range) if rng.random() > low_share else rng.uniform(700, 1100)
        ev.append((t, x, ty, rng.random(), size))
        t += rng.uniform(*gap)
    return ev


def happy_new_year(year=2027, loop_s=14.0, dt=0.08):
    """'2027' shimmering in the arch (20 | 27 either side of the bar); HAPPY NEW YEAR scrolls below."""
    nf = int(round(loop_s / dt))
    yr = str(year)
    ymask_l = mask_from(lambda im: glyphs(im, yr[:2], -185, 1375, 330, 300))
    ymask_r = mask_from(lambda im: glyphs(im, yr[2:], 185, 1375, 330, 300))
    ymask = np.clip(ymask_l + ymask_r, 0, 1)
    # scrolling greeting, exactly one strip width per loop
    text = 'HAPPY NEW YEAR   '
    f = ImageFont.truetype(FONT, 400)
    l, t, r, b = f.getbbox('H')
    fs = ImageFont.truetype(FONT, int(400 * (800 * K) / (b - t)))
    tw = int(fs.getlength(text)) + 1
    strip = Image.new('L', (tw, int(930 * K)), 0)
    ImageDraw.Draw(strip).text((0, int(930 * K / 2)), text, font=fs, fill=255, anchor='lm')
    S = np.asarray(strip, np.float32) / 255
    W_mm = tw / K
    low = Y < LOW_TOP
    rows = np.clip(((LOW_TOP - Y) / (LOW_TOP - LOW_BOT) * (S.shape[0] - 1)).round().astype(int), 0, S.shape[0] - 1)
    rng = np.random.default_rng(11)
    tw_ph = rng.uniform(0, 6.283, N)                 # sparkle phases for the arch
    frames = []
    for i in range(nf):
        tt = i * dt
        col = np.zeros((N, 3))
        off = tt / loop_s * W_mm
        px = (((X + 500 + off) * K).round().astype(int)) % S.shape[1]
        g = S[rows, px] * low
        col += g[:, None] * np.array([255, 200, 60.])
        # arch: year in shifting rainbow-gold, background of gentle white sparkles (loop-periodic)
        sh = .5 + .5 * np.sin(2 * np.pi * (tt / loop_s * 4 - (X + 450) / 900))   # shimmer sweeping across
        ycol = np.array([255, 190, 40.])[None, :] * (1 - sh[:, None] * .5) + WHITE[None, :] * (sh[:, None] * .5)
        col[ARCH] += (ymask[:, None] * ycol)[ARCH]
        sp = np.clip(np.sin(tw_ph + tt * 2 * np.pi * 3 / loop_s * 4), 0, 1) ** 12  # brief twinkles
        bg = (ARCH & (ymask < .2)) * sp * 200
        col += bg[:, None] * np.array([1, 1, 1.])
        frames.append(frame_from(col))
    save('happy_new_year_2027', frames, dur=int(dt * 1000), colors=40)


def fireworks(loop_s=12.0, dt=0.08):
    nf = int(round(loop_s / dt))
    rng = np.random.default_rng(31)
    ev = events_for(loop_s, rng, gap=(.35, .7), y_range=(950, 1600), low_share=.3, size=44)
    fw = Fireworks(loop_s, ev, seed=5)
    frames = []
    for step in range(nf * 2):
        tt = step * dt
        fw.step(tt, dt)
        if step < nf:
            continue
        col = np.zeros((N, 3))
        fw.render(tt, col)
        frames.append(frame_from(col))
    save('fireworks', frames, dur=int(dt * 1000), colors=48)


if __name__ == '__main__':
    happy_new_year()
    fireworks()
