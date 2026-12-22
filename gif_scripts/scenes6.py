"""Dec 2026 batch 3: Christmas puppy (Santa hat, snowflake lands on its nose, licks it off).
Hand-drawn LED by LED on the 22x32 grid. Run: python3 gif_scripts/scenes6.py [name ...]"""
import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__))
exec(open(HERE + '/scenes5.py').read().split('# ================= 1. scrolling')[0])   # px(), falling(), pack helpers

PAL = {'E': (165, 75, 0), 'F': (240, 140, 45), 'C': (255, 225, 165), 'K': (0, 0, 0), 'W': (255, 255, 255),
       'T': (255, 85, 120), 'R': (225, 0, 15), 'G': (255, 190, 0), 'N': (130, 45, 0)}
# left half of the dog (cols 0-9, mirrored); rows 11-31
DOG = ["..EEFFFFFF", ".EEEFFFFFF", ".EEFFFFFFC", "EEEFFFFFFC", "EEEFFFFFFC", "EEEFFFFFCC", "EEEFFFFFCC", "EEEFFFFCCC",
       "EEEFFFCCKK", "EEEFFCCCKK", ".EEFFCCCCK", ".EEFCCCCCK", "..EFCKCCKC", "...FCCKKCC", "....FCCCCC", ".....FFCCC",
       "...RRRRRRR", "..FRRRRRGG", "..FFFFFCGG", ".FFFFFCCCC", ".FFFFFCCCC"]
EAR_UP = {11: "EEEEFFFFFF", 12: "EEEEFFFFFF", 18: "EE.FFFFCCC", 19: "E..FFFCCKK", 20: "...FFCCCKK",
          21: "...FFCCCCK", 22: "...FCCCCCK", 23: "...FCKCCKC"}
HAT = {1: (8, 13), 2: (7, 15), 3: (6, 17), 4: (5, 17), 5: (5, 16), 6: (4, 16), 7: (3, 17)}
EYES = {'open': ["KK.", "WK.", "KK."], 'up': ["WKK", "WKK", "WWW"], 'cross': ["WWW", "WKK", "WKK"],
        'blink': ["...", "...", "KKK"], 'happy': [".K.", "K.K", "..."]}

def christmas_dog():
    NF, fr = 90, []
    snow = falling(NF, 14, 5)
    for f in range(NF):
        happy, lick = 64 <= f < 83, 57 <= f < 64
        a = np.zeros((32, W, 3)); a[:] = (15, 55, 175)
        for x, y in snow(f): px(a, x, y, PAL['W'])
        def sym(x, y, ch):
            if ch in PAL: px(a, x, y, PAL[ch]); px(a, 21 - x, y, PAL[ch])
        flap = happy and (f // 3) % 2 == 0
        for i, row in enumerate(DOG):
            y = 11 + i
            for x, ch in enumerate(EAR_UP.get(y, row) if flap else row): sym(x, y, ch)
        # brown nose (black would vanish into the centre bar)
        for y, xs in ((19, (8, 9)), (20, (8, 9)), (21, (9,))):
            for x in xs: sym(x, y, 'N')
        # hat, brim, bobbing pom-pom
        for y, (x0, x1) in HAT.items():
            for x in range(x0, x1 + 1): px(a, x, y, PAL['R'])
        for y in (8, 9):
            for x in range(2, 20): px(a, x, y, PAL['W'])
        b = (f // 3) % 2 if happy else 0
        for dx in range(3):
            for dy in range(3): px(a, 18 + dx, 4 - b + dy, PAL['W'])
        # eyes
        e = ('blink' if f in (13, 14, 86, 87) else 'up' if 26 <= f < 37 else 'cross' if 37 <= f < 64
             else 'happy' if happy else 'open')
        for r, row in enumerate(EYES[e]):
            for c, ch in enumerate(row): sym(4 + c, 15 + r, ch)
        # tongue: panting, or licking the nose
        if lick:
            top = {57: 22, 58: 20, 62: 20, 63: 22}.get(f, 19)
            for y in range(top, 25): sym(8, y, 'T'); sym(9, y, 'T')
        elif f < 38 or f >= 64:
            for y in range(23, 26 + (f // 3) % 2): sym(8, y, 'T'); sym(9, y, 'T')
        # the snowflake
        if 26 <= f < 59:
            y = min(1 + (f - 26), 19)
            for x in (8, 9): px(a, x, y, PAL['W'])
            if y < 19: px(a, 9, y - 1, PAL['W'])
        fr.append(a)
    return fr

# ================= Santa and his dog playing fetch =================
SANTA = ["...RRRR...", "..RRRRRRW.", ".WWWWWWWW.", "..SSSSSS..", "..SKSSKS..", "..PSPPSP..", ".WWWWWWWW.", ".WWWWWWWW.",   # 11-18
         "..WWWWWW..", ".RRWWWWRR.", "RRRRWWRRR.", "RRRRWWRRR.", "MRRRWWRRR.", "MKKKGGKKK.", ".RRRWWRRR.", ".WWWWWWWW.",   # 19-26
         "..RR..RR..", "..BBB.BBB."]                                                                                       # 27-28
SIDE = ["...FFFF...", "..FKFEE...", "NFFFFEE...", "FCCFFEE...", "...MMMFFFF", "...FRRRRRF", "...CRRRRRF", "...FWWWWWF",      # 19-26
        "...FF..FF.", "...CC..CC."]                                                                                        # 27-28
PAL2 = {**PAL, 'S': (255, 190, 135), 'P': (255, 95, 100), 'M': (30, 210, 70), 'B': (165, 75, 0), 'Y': (255, 235, 0), 'N': (130, 45, 0)}
TAILS = ([(9, 20), (9, 21), (9, 22)], [(7, 20), (8, 21), (9, 22)])

def santas_dog():
    NF, fr = 80, []
    snow = falling(NF, 12, 8)
    jump = {29: 1, 30: 2, 31: 4, 32: 5, 33: 6, 34: 6, 35: 5, 36: 4, 37: 2, 4: 1, 5: 1, 10: 1, 11: 1, 72: 1, 73: 1}
    for f in range(NF):
        a = np.zeros((32, W, 3)); a[:] = (15, 55, 175)
        def put(x, y, ch): px(a, x, y, PAL2[ch])
        for i, (x, y) in enumerate([(1, 5), (8, 3), (14, 3), (19, 6), (16, 8)]):       # stars
            if (f // 5 + i) % 4: put(x, y, 'C')
        for y, x0, x1 in ((3, 4, 6), (4, 3, 7), (5, 3, 7), (6, 3, 7), (7, 4, 6)):         # moon
            for x in range(x0, x1 + 1): put(x, y, 'C')
        for x, y in snow(f): put(x, y, 'W')
        for y in (29, 30, 31):
            for x in range(W): put(x, y, 'W')
        # Santa
        laugh = 39 <= f < 54
        for i, row in enumerate(SANTA):
            for x, ch in enumerate(row):
                if ch != '.': put(x, 11 + i, ch)
        if laugh and (f // 2) % 2 == 0:
            for x in (4, 5): put(x, 18, 'R')
        if f in (24, 25, 70, 71):
            for x in (3, 6): put(x, 15, 'S')
        if f < 16 or 19 <= f < 24 or f >= 60:      # arm up
            for y in range(17, 22): put(9, y, 'R')
            put(9, 16, 'W'); put(9, 15, 'M'); put(8, 15, 'M'); hand = (8, 13)
        elif f < 19:                               # wind up
            for y in (20, 21): put(9, y, 'R')
            put(9, 22, 'M'); hand = (8, 23)
        else:                                      # arm down
            for y in (21, 22): put(9, y, 'R')
            put(9, 23, 'M'); hand = None
        # dog
        up = jump.get(f, 0)
        for i, row in enumerate(SIDE):
            for x, ch in enumerate(row):
                if ch != '.': put(12 + x, 19 + i - up, ch)
        for x, y in TAILS[(f // 2) % 2]: put(12 + x, y - up, 'F')
        # ball
        if f < 20 or f >= 66: bx, by = hand
        elif f < 33:
            t = (f - 20) / 13; bx = min(13, 8 + 20 * t) if t < .9 else 12; by = 13 + 3 * t - 40 * t * (1 - t)
        elif f < 55: bx, by = 12, 22 - up
        else:
            t = (f - 55) / 11; bx = 12 if t < .5 else 8; by = 22 - 9 * t - 36 * t * (1 - t)
        for dx in (0, 1):
            for dy in (0, 1): put(int(round(bx)) + dx, int(round(by)) + dy, 'Y')
        fr.append(a)
    return fr

# ================= Cheeky elf on a shelf freezes while someone walks past =================
ELF = {5: "....YY....", 6: "....YY....", 7: "....TT....", 8: "...TTTT...", 9: "..TTTTTT..", 11: ".YYYYYYYY.", 12: ".SSSSSSSS.",
       13: "SSSSSSSSSS", 14: ".PSSSSSSP.", 15: "..OOOOOO..", 16: "..TOOOOT..", 17: ".TTTOOTTT.", 18: ".TTYYYYTT."}
WALKER = ["..HHHHHH..", ".HHHHHHHH.", ".HHHSSSSS.", ".HHHSSKSS.", ".HHSSSSSSS", "..HSSSSS..", "...JJJJJ..", "..JJJJJJJ.", ".JJJJJJJJ.", ".JJJJJJJJ."]
LOOKER = ["..HHHHHH..", ".HHHHHHHH.", ".HSSKSSKH.", ".HSSSSSSH.", ".HSSKKSSH.", "..SSSSSS..", "...JJJJ...", ".JJJJJJJJ.", "JJJJJJJJJJ", "JJJJJJJJJJ"]
PAL3 = {'T': (215, 0, 190), 'Y': (255, 210, 0), 'S': (255, 190, 135), 'P': (255, 95, 100), 'O': (255, 120, 0), 'K': (0, 0, 0),
        'W': (255, 255, 255), 'H': (165, 75, 0), 'J': (30, 210, 70), 'D': (240, 0, 20), 'B': (235, 130, 20)}

def shelf_elf():
    NF, fr = 90, []
    for f in range(NF):
        a = np.zeros((32, W, 3)); a[:] = (15, 55, 175)
        def put(x, y, ch): px(a, x, y, PAL3[ch])
        # fairy lights across the arch
        for i, (x, y) in enumerate([(0, 4), (2, 5), (4, 5), (6, 4), (8, 3), (13, 3), (19, 4), (21, 5)]):
            put(x, y, 'DYJW'[(i + f // 6) % 4])
        # shelf, books, candle
        for x in range(W): put(x, 19, 'B')
        for x0, top, ch in ((0, 13, 'D'), (2, 12, 'Y'), (4, 14, 'J')):
            for y in range(top, 19):
                for x in (x0, x0 + 1): put(x, y, ch)
            for x in (x0, x0 + 1): put(x, top + 1, 'W')
        for y in range(15, 19):
            for x in (7, 8): put(x, y, 'W')
        put(7 + (f // 3) % 2, 13, 'Y'); put(7, 14, 'O'); put(8, 14, 'O')
        # elf: plays up when alone (f >= 74 or f < 18), frozen otherwise
        play = f >= 74 or f < 18
        beat = (f // 3) % 2
        for y, row in ELF.items():
            for x, ch in enumerate(row):
                if ch != '.': put(12 + x + ((1 if beat else -1) if play and y < 7 else 0), y, ch)
        look = 'happy' if play else 'L' if f < 30 else 'stare' if f < 51 else 'R'
        for ex in (14, 18):
            if look == 'happy': put(ex + (ex == 14), 12, 'K'); put(ex + (ex == 14), 13, 'K')
            else:
                for dx in (0, 1):
                    for y in (12, 13): put(ex + dx, y, 'W')
                for dx in {'L': (0,), 'R': (1,), 'stare': (0, 1)}[look]: put(ex + dx, 13, 'K')
        if play:
            for x in (15, 16, 17, 18): put(x, 15, 'W')
        elif f >= 58:
            for x in (16, 17, 18): put(x, 15, 'D')          # smirk as they leave
        else:
            for x in (16, 17): put(x, 15, 'K')
        if play:                                             # arms wave in turn
            x, x2 = (12, 21) if beat else (21, 12)
            for y in (15, 16, 17): put(x, y, 'T')
            put(x, 14, 'Y'); put(x2, 18, 'Y')
        else:
            put(12, 18, 'Y'); put(21, 18, 'Y')
        for k, lx in enumerate((14, 18)):                    # stripy legs dangle over the shelf
            n = 2 if play and beat == k else 3
            for j in range(n):
                for dx in (0, 1): put(lx + dx, 19 + j, 'T' if j == n - 1 else 'YW'[j % 2])
            put(lx + (-1 if k == 0 else 2), 19 + n - 1, 'T')
        # passer-by
        if 18 <= f < 74:
            stop = 30 <= f < 51
            wx = -12 + (f - 18) if f < 30 else 0 if stop else f - 51
            bob = 0 if stop else (f // 3) % 2
            for i, row in enumerate(LOOKER if stop else WALKER):
                for x, ch in enumerate(row):
                    if ch != '.': put(wx + x, 22 + i + bob, ch)
            if stop:
                if f in (38, 39):
                    for x in (4, 7): put(x, 24, 'S')
                for x in range(0, 10): put(x, 30, 'W')
            else:
                for x in range(1, 9): put(wx + x, 30 + bob, 'W')
                sw = (0, 1, 2, 1)[(f // 3) % 4]
                put(wx + 4, 29 + bob, 'D'); put(wx + 3 + sw, 30 + bob, 'D'); put(wx + 2 + 2 * sw, 31, 'S')
        fr.append(a)
    return fr

# ================= Pink ballerina and a nutcracker on stage =================
NUT = ["..YYYYYY..", "..JJJJJJ..", "..YYYYYY..", ".WSKSSKSW.", ".WSSPPSSW.", ".WHHHHHHW.", "..WWWWWW..", "..WWWWWW..",      # 11-18
       ".YDDYYDDY.", "DDDDYYDDDD", "DDDDYYDDDD", "D.DDYYDD.D", "S.KKYYKK.S"]                                                # 19-23
HEAD = {'front': ["....HH....", "...HHHH...", "...KSSK...", "...SDDS..."], 'right': ["...HH.....", "...HHHH...", "...HHSK...", "...HSSS..."],
        'back': ["....HH....", "...HHHH...", "...HHHH...", "...HHHH..."], 'left': [".....HH...", "...HHHH...", "...KSHH...", "...SSSH..."]}  # 12-15
TUTU = ["....QQ....", "...QQQQ...", ".QQQQQQQQ.", "QQQQQQQQQQ"]                                                              # 18-21

def nutcracker_ballet():
    NF, fr = 84, []
    pal = {**PAL3, 'Q': (255, 70, 160), 'L': (255, 190, 220)}
    snow = falling(NF, 9, 21)
    for f in range(NF):
        a = np.zeros((32, W, 3)); a[:] = (15, 55, 175)
        def put(x, y, ch): px(a, x, y, pal[ch])
        for x, y in snow(f): put(x, y, 'W')
        # curtains: deep at the sides, parted in the middle, gold fringe
        for x in range(W):
            d = (8, 8, 7, 7, 6, 5, 5, 4, 4, 3, 3)[min(x, 21 - x)]
            for y in range(d): put(x, y, 'D')
            put(x, d, 'Y')
        for y in (29, 30, 31):
            for x in range(W): put(x, y, 'B')
        spin, leap, bow = 22 <= f < 54, 56 <= f < 66, f >= 70
        # nutcracker: chomps, marches on the spot, salutes at the end
        for i, row in enumerate(NUT):
            for x, ch in enumerate(row):
                if ch != '.': put(x, 11 + i, ch)
        if (f // 3) % 2:
            for x in range(3, 7): put(x, 17, 'K')
        step = (f // 4) % 2 if not bow else None
        for k, lx in enumerate((2, 6)):
            up = 1 if step == k else 0
            for y in range(24, 27 - up): put(lx, y, 'W'); put(lx + 1, y, 'W')
            for y in (27 - up, 28 - up): put(lx, y, 'H'); put(lx + 1, y, 'H')
        if bow:
            for y in (21, 22, 23): a[y, 9] = (15, 55, 175)
            for y in (16, 17, 18, 19): put(9, y, 'D')
            put(9, 15, 'S'); put(8, 14, 'S')
        # ballerina
        k = ((f - 22) // 2) % 4
        face = ('front', 'right', 'back', 'left')[k] if spin else 'front'
        dy = -1 if leap else 1 if bow and 72 <= f < 81 else 0
        def b(x, y, ch): put(12 + x, y + dy, ch)
        for i, row in enumerate(HEAD[face]):
            for x, ch in enumerate(row):
                if ch != '.': b(x, 12 + i, ch)
        if f in (10, 11):
            for x in (3, 6): b(x, 14, 'S')
        for x in (4, 5): b(x, 16, 'S'); b(x, 17, 'Q')
        if spin:                                   # arms overhead
            for x, y in ((3, 17), (2, 16), (1, 15), (1, 14), (1, 13), (2, 12), (3, 11)): b(x, y, 'S'); b(9 - x, y, 'S')
        else:                                              # arms out, gently waving
            w = (f // 5) % 2 if not bow else 0
            for sg, u in ((0, w), (1, 1 - w)):
                for x, y in ((3, 17), (2, 17), (1, 17 - u), (0, 17 - u)): b(9 - x if sg else x, y, 'S')
        for i, row in enumerate(TUTU):
            for x, ch in enumerate(row):
                if ch != '.': b(x, 18 + i, ch)
        for x in range(10):                                # frilly hem ripples as she turns
            if (x + (k if spin else f // 6)) % 2: b(x, 22, 'L')
            else: b(x, 21, 'L')
        if leap:                                           # split leap
            for x in range(0, 4): b(x, 23 + (x < 2), 'L'); b(9 - x, 23 + (x < 2), 'L')
            b(0, 24, 'Q'); b(9, 24, 'Q')
        elif spin:                                         # on pointe, other foot at the knee
            for y in range(23, 28): b(4, y, 'L'); b(5, y, 'L')
            b(4, 28, 'Q'); b(5, 28, 'Q')
            side = k in (0, 1)
            for x, y in ((6, 23), (7, 24), (6, 25)): b(x if side else 9 - x, y, 'L')
        else:
            for y in range(23, 28 - max(dy, 0)): b(3, y, 'L'); b(6, y, 'L')
            for x in (3, 6): put(12 + x, 28, 'Q')
            put(14, 28, 'Q'); put(19, 28, 'Q')
        fr.append(a)
    return fr

# ================= Santa puts presents under the tree =================
SIDE_SANTA = ["...DDD....", "..DDDDD...", ".WDDDDDD..", ".WWWWWWW..", "...SSKSS..", "...SSSSSP.", "...WWWWW..", "...WWWWW..",   # 11-18
              "..DDWWWW..", ".DDDDWWDD.", ".DDDDDDDD.", ".DDDDDDDD.", ".KKKKKYYK.", ".DDDDDDDD.", ".WWWWWWWW."]                  # 19-25
# tree centred on col 14, so it spreads across the centre bar into the left panes: row -> half width
TREE = {3: 0, 4: 1, 5: 2, 6: 3, 7: 2, 8: 4, 9: 5, 11: 4, 12: 5, 13: 6, 14: 7, 15: 5, 16: 6, 17: 7, 18: 8, 19: 6, 20: 7, 21: 8, 22: 9, 23: 9}
BULBS = [(13, 5), (15, 6), (12, 8), (16, 9), (14, 8), (9, 9), (13, 11), (16, 12), (9, 13), (12, 13), (19, 13), (15, 14), (8, 14), (17, 16), (13, 16),
         (9, 16), (20, 17), (7, 18), (12, 18), (15, 18), (18, 18), (9, 20), (14, 20), (17, 20), (20, 21), (7, 22), (12, 22), (16, 22), (19, 23), (9, 23)]
# final col, width, height, paper, ribbon, ribbon columns
GIFTS = [(18, 4, 4, 'T', 'Y', (2,)), (14, 3, 3, 'W', 'D', (1,)), (8, 5, 4, 'Y', 'D', (1, 4))]

def santa_presents():
    # (start, walk frames, stop col): in, crouch 5, out again; the third time he stays to celebrate
    TRIPS = [(0, 13, 9), (31, 10, 5), (56, 6, -1)]
    CHEER, EXIT, FADE, NF = 67, 101, 109, 118
    fr = []
    pal = {**PAL3, 'G': (0, 165, 45), 'C': (0, 220, 255)}
    Rr = random.Random(4)
    gone = {(x, y): Rr.randrange(FADE, NF - 1) for x in range(W) for y in range(32)}
    for f in range(NF):
        a = np.zeros((32, W, 3)); a[:] = (15, 55, 175)
        def put(x, y, ch): px(a, x, y, pal[ch])
        cheer = CHEER <= f < EXIT
        c = f - CHEER                                      # 0-3 stands up, 4-12 admires the tree, 13-23 laughs, 24-33 waves
        laugh, wave = cheer and 13 <= c < 24, cheer and c >= 24
        glow = 25 - (c - 3) * 2.6 if cheer else 99          # light runs up the tree while he looks at it
        for i, (x, y) in enumerate([(0, 4), (2, 5), (4, 5), (6, 4), (8, 3)]): put(x, y, 'DYJW'[(i + f // 6) % 4])
        for x in (1, 5):                                   # stockings
            put(x, 6, 'W'); put(x + 1, 6, 'W')
            for y in (7, 8): put(x, y, 'D'); put(x + 1, y, 'D')
            for dx in range(3): put(x + dx, 9, 'D')
        for y in (29, 30, 31):
            for x in range(W): put(x, y, 'B')
        for y in range(24, 29):
            for x in (13, 14, 15): put(x, y, 'H')
        for y, h in TREE.items():
            for x in range(14 - h, 15 + h): put(x, y, 'G')
        for i, (x, y) in enumerate(BULBS):
            if cheer and abs(y - glow) < 3: put(x, y, 'W')
            elif cheer and y > glow: put(x, y, 'DYCT'[(i + c // 5) % 4])
            elif (i + f // 5) % 4: put(x, y, 'DYCT'[i % 4])
        for x, y in ((14, 1), (13, 2), (14, 2), (15, 2), (14, 3)): put(x, y, 'W' if cheer and 11 <= c < 16 else 'Y')
        trip = sum(f >= t0 for t0, _, _ in TRIPS) - 1
        t0, n, stop = TRIPS[trip]; t = f - t0
        crouch, left = 0, False
        if t < n: sx = round(-10 + (stop + 10) * t / n)
        elif t < n + 5: sx, crouch = stop, 2
        elif trip < 2: sx, left = round(stop - (stop + 10) * (t - n - 4) / n), True
        elif f >= EXIT: sx, left = round(stop - (f - EXIT + 1) * 1.5), True
        else: sx, crouch = stop, 1 if c < 2 else 0
        def gift(i, x, bot):
            _, w, h, c1, c2, rib = GIFTS[i]
            for yy in range(h):
                for xx in range(w):
                    k = (x + xx) % W, bot - yy
                    if f >= FADE and f >= gone[k]: continue
                    put(x + xx, bot - yy, 'W' if f >= FADE and f == gone[k] - 1 else c2 if xx in rib or yy == h - 1 else c1)
        for i in range(3):                                 # presents already under the tree sit behind Santa
            if i < trip or (i == trip and t >= n + 4): gift(i, GIFTS[i][0], 28)
        def b(x, y, ch): put(sx + (9 - x if left else x), y, ch)
        walking = t < n or left
        st = (f // 2) % 2 if walking else 0
        nod = (0, 1, 1, 0, 1, 1, 0, 0, 1, 0, 0)[c - 13] if laugh else 0
        for i, row in enumerate(SIDE_SANTA):
            for x, ch in enumerate(row):
                if ch != '.' and not (i < 8 and nod): b(x, 11 + i + crouch, ch)
        if nod:                                            # head and beard sink into the shoulders on each 'ho'
            for i, row in enumerate(SIDE_SANTA[:8]):
                for x, ch in enumerate(row):
                    if ch != '.': b(x, 12 + i, ch)
        if laugh or wave:                                  # turns to face us
            for x, ch in enumerate('SKSSKS'): b(2 + x, 15 + nod, ch)
            for x, ch in enumerate('PSPPSP'): b(2 + x, 16 + nod, ch)
            for x in (2, 8): b(x, 17 + nod, 'W')
            if wave and c in (29, 30): b(6, 15, 'S')
        for y in range(26 + crouch, 28):
            for x in (2 + st, 3 + st, 6 - st, 7 - st): b(x, y, 'D')
        for x in (2 + st, 3 + st, 4 + st, 6 - st, 7 - st, 8 - st): b(x, 28, 'H')
        if laugh:                                          # hands on a jiggling belly
            b(3, 22 - nod, 'W'); b(6, 22 - nod, 'W')
            if nod: b(4, 18, 'D'); b(5, 18, 'D'); b(9, 22, 'D'); b(9, 23, 'K')
        elif wave:                                         # relaxed wave: up, side to side, down
            k = c - 24
            if k in (0, 9): b(9, 21, 'D'); b(9, 20, 'W')
            else:
                lean = (0, 0, 1, 1, 0, -1, -1, 0, 0, 0)[k]
                for y in (18, 19, 20): b(9, y, 'D')
                b(9 + lean, 17, 'D'); b(9 + lean, 16, 'W'); b(9 + lean, 15, 'W'); b(9 + lean, 14, 'W')
            b(4, 18, 'D'); b(5, 18, 'D')
        elif cheer and 5 <= c < 12: b(8, 19, 'D'); b(8, 18, 'W')       # hand to his chin
        elif left: b(8, 22, 'D'); b(9, 23, 'J')
        else: b(9, 21 + crouch, 'W'); b(9, 22 + crouch, 'J')
        if t < n: gift(trip, sx + 9, 23)
        elif t < n + 4: gift(trip, GIFTS[trip][0], min(28, 25 + (t - n) * 2))
        fr.append(a)
    return fr

# ================= Fireplace with stockings (redo: softer colours, no pure reds) =================
def fireplace():
    NF, fr = 60, []
    BRICK, MORTAR, WOOD = (240, 180, 130), (150, 100, 75), (190, 115, 25)
    AMBER, GOLDEN, PALE = (255, 135, 20), (255, 185, 40), (255, 235, 130)
    STOCK = ["WWWW", "WWWW", ".CCC", ".CCC", ".CCC", "CCCC", "CCCC"]          # both toes point left
    Rr = random.Random(12)
    waves = [[(Rr.uniform(.5, 1.3), Rr.choice([2, 3, 4, 5, 7]), Rr.uniform(0, 6.28)) for _ in range(3)] for _ in range(W)]
    sparks = [(Rr.randrange(5, 17), Rr.randrange(NF)) for _ in range(7)]
    for f in range(NF):
        a = np.zeros((32, W, 3))
        for y in range(32):
            for x in range(W):
                a[y, x] = MORTAR if y % 3 == 0 or (x + (y // 3) * 2) % 5 == 0 else BRICK
        # mantel shelf with a garland and slow twinkling lights
        for x in range(W):
            px(a, x, 11, (0, 190, 60)); px(a, x, 12, (0, 190, 60) if x % 3 else WOOD); px(a, x, 13, WOOD)
            if x % 3 == 1: px(a, x, 11, ((255, 235, 130), (90, 190, 255), (255, 150, 190))[(x // 3 + f // 15) % 3])
        for x0, col, flip in ((3, (235, 85, 120), False), (14, (0, 170, 75), False)):
            for r, row in enumerate(STOCK):
                for c, ch in enumerate(row[::-1] if flip else row):
                    if ch != '.': px(a, x0 + c, 14 + r, (255, 255, 255) if ch == 'W' else col)
        # firebox
        for y in range(22, 32):
            for x in range(3, 19): px(a, x, y, (0, 0, 0))
        for x in range(4, 18):
            hump = 5.6 - 0.07 * (x - 10.5) ** 2 + 1.3 * math.cos((x - 10.5) * 1.55)
            h = hump + sum(A * math.sin(2 * math.pi * n * f / NF + p) for A, n, p in waves[x]) * .75
            h = max(1.5, min(8, h))
            for k in range(int(round(h))):
                # pale core only in the heart of each flame tongue, amber at the edges and tips
                core = h - 3.2 - 0.05 * (x - 10.5) ** 2 + math.sin(2 * math.pi * 3 * f / NF + x * 1.7)
                px(a, x, 29 - k, PALE if k < core * .55 else GOLDEN if k < core * 1.3 else AMBER)
        for x, t0 in sparks:
            k = (f - t0) % NF
            if k < 8: px(a, x, 24 - k // 3, GOLDEN)
        for x in range(4, 18): px(a, x, 30, WOOD)
        for x in range(4, 18): px(a, x, 31, WOOD if x % 4 else (0, 0, 0))
        fr.append(a)
    return fr

# ================= Snow globe (redo): round globe in the lower panes, base on the sill, gets a shake =================
def snow_globe():
    NF, fr = 100, []
    CX, CY, RAD = 0, 762, 372
    XY = {(int(c), int(r)): (float(x), float(y)) for x, y, r, c in zip(X, Y, RY, RX)}
    dist = {k: math.hypot(x - CX, y - CY) for k, (x, y) in XY.items()}
    HOUSE = {14: (5, 6), 15: (4, 7), 16: (3, 8), 17: (3, 8)}                         # roof rows
    PINE = {13: (15, 15), 14: (14, 16), 15: (14, 16), 16: (13, 17), 17: (14, 16), 18: (13, 17), 19: (13, 17), 20: (12, 18), 21: (12, 18)}
    Rr = random.Random(9)
    flakes = [(Rr.uniform(2, 19), Rr.uniform(2, 19), Rr.uniform(11, 20), Rr.uniform(.12, .3), Rr.uniform(0, 6.28), Rr.uniform(3, 12)) for _ in range(46)]
    stars = [(3, 5), (7, 3), (5, 8), (14, 2), (17, 5), (20, 7), (13, 7), (1, 8)]
    for f in range(NF):
        a = np.zeros((32, W, 3))
        def put(x, y, c): px(a, x, y, c)
        def inside(x, y): return dist.get((int(round(x)), int(round(y))), 999) < RAD - 28
        for (x, y), d in dist.items():
            if d < RAD and 11 <= y <= 26: a[y, x] = (15, 75, 200)
        def ip(x, y, c):
            if inside(x, y): put(x, y, c)
        for x in range(W):                                    # snowy hill
            for y in range(23 if 2 < x < 19 else 24, 27): ip(x, y, (255, 255, 255))
        settled = f < 6 or f >= 78                            # snow lies on the roof and branches until it is shaken off
        for y, (x0, x1) in PINE.items():
            for x in range(x0, x1 + 1): ip(x, y, (0, 185, 70))
            if settled and y in (13, 16, 20): ip(x0, y, (255, 255, 255)); ip(x1, y, (255, 255, 255)); ip(x0 + 1, y, (255, 255, 255))
        ip(15, 22, (190, 100, 20))
        for i, (x, y) in enumerate([(15, 15), (14, 18), (16, 19), (13, 21), (17, 21), (15, 17)]):
            ip(x, y, [(255, 220, 60), (255, 120, 170), (120, 225, 255)][(i + f // 10) % 3])
        for y in range(18, 23):
            for x in range(4, 8): ip(x, y, (255, 150, 80))
        for y, (x0, x1) in HOUSE.items():
            for x in range(x0, x1 + 1): ip(x, y, (255, 255, 255) if settled and y < 17 else (205, 70, 120))
        ip(8, 14, (205, 130, 90)); ip(8, 15, (205, 130, 90))
        glow = (255, 235, 110) if f % 20 not in (7, 8) else (255, 205, 60)
        for x in (4, 5):
            for y in (19, 20): ip(x, y, glow)
        for y in (20, 21, 22): ip(7, y, (150, 75, 0))
        for x0, xt, yt, v, ph, t0 in flakes:                  # whirled up by the shake, then drift down
            t = f - t0
            if t < 0: continue
            if t < 14:
                k = 1 - (1 - t / 14) ** 2
                x = x0 + (xt - x0) * k + 3 * math.sin(ph + t * .7) * (1 - k); y = 23 + (yt - 23) * k
            else:
                x = xt + .9 * math.sin(ph + t * .16); y = yt + (t - 14) * v
            if y < 23: ip(x, y, (255, 255, 255))
        for (x, y), d in dist.items():                        # glass rim with a highlight
            if RAD - 28 <= d < RAD + 6 and 11 <= y <= 26: a[y, x] = (150, 215, 255)
        for x, y in ((4, 14), (5, 13), (3, 15)): put(x, y, (255, 255, 255))
        for y, x0, c in ((27, 4, (255, 195, 30)), (28, 3, (190, 100, 20)), (29, 3, (190, 100, 20)), (30, 2, (190, 100, 20)), (31, 1, (255, 195, 30))):
            for x in range(x0, 22 - x0): put(x, y, c)
        for x in (5, 7, 9, 12, 14, 16): put(x, 29, (255, 235, 130))
        sh = {2: 1, 3: 1, 4: -1, 5: -1, 6: 1, 7: 1, 8: -1, 9: -1, 10: 1, 11: 1}.get(f, 0)
        if sh:                                                # the shake: globe and base jog one LED column
            b = np.zeros_like(a)
            for y in range(11, 32):
                for x in range(W):
                    src = x - sh
                    if src in (10, 11): src = 9 if src == 10 else 12
                    if 0 <= src < W: b[y, x] = a[y, src]
            a = b
        for i, (x, y) in enumerate(stars):
            if (f // 5 + i * 3) % 5: px(a, x, y, (255, 225, 130) if i % 2 else (190, 225, 255))
        fr.append(a)
    return fr

# ================= Nutcracker, full window: tosses a walnut in, cracks it, salutes =================
BIGNUT = {0: "........WW", 1: "........WW", 2: "........WW", 3: "....YYYYYY", 4: "....RRRRRR", 5: "....RRRRYY", 6: "....RRRRYY", 7: "....RRRRRR", 8: "....RRRRRR",
          9: "...YYYYYYY", 11: "..WSSSSSSS", 12: "..WSHHHHSS", 13: "..WSWWKKSS", 14: "..WSWWKKSS", 15: "..WPPSSSNN", 16: "..WHSHHHHH", 17: "..WSSWWWWW",
          19: "YYYYJJJJJJ", 20: "YYYYJJJJJY", 21: "JJJ.JJYYYY", 22: "JJJ.JJJJJY", 23: "JJJ.JJYYYY", 24: "YYY.JJJJJY", 25: "SSS.HHHHYY", 26: "SSS.JJJJJJ",
          27: "....WWWWW.", 28: "....WWWWW.", 29: "....HHHHH.", 30: "....HHHHH.", 31: "...HHHHHH."}
JAW = ["..WSSWWWWW", "...WWWWWWW", ".....WWWWW"]

def nutcracker():
    NF, fr = 96, []
    pal = {'W': (255, 255, 255), 'Y': (255, 195, 30), 'R': (235, 55, 95), 'S': (255, 195, 145), 'H': (165, 80, 0), 'K': (0, 0, 0),
           'P': (255, 130, 130), 'N': (255, 130, 130), 'J': (0, 180, 85)}
    WAL = (255, 150, 0)
    snow = falling(NF, 12, 14)
    Rr = random.Random(3)
    bits = [(sg * Rr.uniform(.5, 1.5), Rr.uniform(-1.3, -.2), Rr.choice([WAL, (255, 225, 130)])) for sg in (-1, 1) for _ in range(8)]
    for f in range(NF):
        a = np.zeros((32, W, 3)); a[:] = (15, 55, 175)
        for x, y in snow(f): px(a, x, y, pal['W'])
        def sym(x, y, ch):
            if ch in pal: px(a, x, y, pal[ch]); px(a, 21 - x, y, pal[ch])
        for y, row in BIGNUT.items():
            for x, ch in enumerate(row): sym(x, y, ch)
        strain = 34 <= f < 45
        d = (min(3, (f - 14) // 2) if 14 <= f < 32 else 2 if 32 <= f < 45 else (0, 1)[(f // 3) % 2] if 56 <= f < 68 else 0)
        for y in range(18, 18 + d):
            for x in range(4, 10): sym(x, y, 'K')
            sym(2, y, 'W'); sym(3, y, 'S')
        for i, row in enumerate(JAW):
            for x, ch in enumerate(row): sym(x, 18 + d + i, ch)
        # eyes: follow the nut, squeeze shut while he bites, blink
        if strain or f in (6, 7, 90, 91) or 45 <= f < 48:
            for x in (4, 5, 6, 7): sym(x, 13, 'S'); sym(x, 14, 'K')
        elif 18 <= f < 32:
            for y in (13, 14):
                for x in (4, 5, 6, 7): sym(x, y, 'W')
                for x in (4, 5, 14, 15): px(a, x, y, pal['K'])
        # walnut: in his hand, tossed up in an arc, held in the jaws
        def nut(x, y):
            for dx in (0, 1, 2):
                for dy in (0, 1): px(a, x + dx, y + dy, WAL)
            px(a, x + 1, y, (255, 225, 130))
        if f < 18 or f >= 88: nut(0, 24)
        elif f < 31:
            t = (f - 18) / 13; nut(7 * t, 24 - 6 * t - 44 * t * (1 - t))
        elif f < 45:
            j = (f % 2) if strain else 0
            for x in (7, 8, 9, 12, 13, 14):
                for y in (18, 19): px(a, x, y, WAL if (x + y + j) % 3 else (255, 225, 130))
        if 45 <= f < 56:                                      # crack!
            t = f - 45
            if t < 2:
                for x, y in ((6, 17), (15, 17), (7, 19), (14, 19), (5, 18), (16, 18)): px(a, x, y, (255, 235, 130))
            for vx, vy, c in bits: px(a, 10.5 + math.copysign(1.5, vx) + vx * t, 18 + vy * t + .16 * t * t, c)
        if 70 <= f < 86:                                      # salute with the other arm
            for y in range(21, 27):
                for x in (19, 20, 21): px(a, x, y, (15, 55, 175))
            up = f not in (70, 85)
            if up:
                for y in range(13, 21): px(a, 21, y, pal['J']); px(a, 20, y, pal['J'] if y > 14 else pal['Y'])
                px(a, 21, 13, pal['Y'])
                for x in (18, 19, 20): px(a, x, 12, pal['S'])
                for x in (17, 18, 19): px(a, x, 11, pal['S'])
            else:
                for x in (19, 20, 21): px(a, x, 21, pal['J']); px(a, x, 20, pal['S'])
        fr.append(a)
    return fr

JOBS = [('snow_globe', snow_globe, 110), ('nutcracker', nutcracker, 110), ('fireplace', fireplace, 120), ('santa_presents', santa_presents, 110), ('nutcracker_ballet', nutcracker_ballet, 110), ('shelf_elf', shelf_elf, 110), ('santas_dog', santas_dog, 110), ('christmas_dog', christmas_dog, 110)]
only = sys.argv[1:]
for name, fn, dur in JOBS:
    if only and name not in only: continue
    frs = fn()
    save(name, frs, dur=dur, colors=24)
    print(name, len(frs), 'frames', len(frs) * dur / 1000, 's', os.path.getsize(f'{OUT}/{name}.gif'), 'B')
