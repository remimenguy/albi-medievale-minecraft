"""Pont-Vieux : piles, arches, tour-porte, maisons sur le pont."""
from kit import *
from salvi import PIE
A = (486.5, 284.0)
B = (557.0, 426.0)
# V : +t = ouest (aval)
L = math.hypot(B[0] - A[0], B[1] - A[1])
U = ((B[0] - A[0]) / L, (B[1] - A[1]) / L)
V = (-U[1], U[0])
PILES = [11, 31, 51, 71, 90, 108, 125, 141]
DEMI = 3.1


def st(x, z):
    a, b = (x + 0.5 - A[0], z + 0.5 - A[1])
    return (a * U[0] + b * U[1], a * V[0] + b * V[1])


def P(s_, t):
    return (A[0] + U[0] * s_ + V[0] * t, A[1] + U[1] * s_ + V[1] * t)


def build(W, s):
    y0, y1 = (g_(s, 483, 276), g_(s, 558, 430))

    # dessus de chaussee (demi-blocs)
    def tab(q):
        a = y0 + 1 + (q + 22) * 0.5 if q < 0 else 1000000000.0
        d = 78.5 + 1 - abs(q - 84) * 0.016
        fin = y1 + 1 + max(0, L - 2 - q) * 0.12
        return math.floor(min(a, d, fin) * 2) / 2

    pav = [('cobblestone', 5), ('stone', 2), ('andesite', 2), ('mossy_cobblestone', 1)]
    cells = [(x, z) + st(x, z) for x in range(470, 575) for z in range(258, 432)]
    s.pont = {}
    for x, z, q, t in cells:
        if not -22 <= q <= L + 1:
            continue
        # top = bloc plein superieur
        h = tab(q)
        d = math.floor(h)
        half = h - d > 0.4
        top = d - 1
        pil = [p for p in PILES if abs(q - p) <= 8]
        p = min(PILES, key=lambda p: abs(q - p))
        e = abs(q - p)
        g = g_(s, x, z)
        if abs(t) <= 3.05:
            s.pont[x, z] = (top, abs(t) <= 2.05)
            if q < PILES[0] - DEMI:
                lo = None if q < 4 else 'arc'
            m = [a for a in PILES if a <= q]
            n = [a for a in PILES if a > q]
            if e <= DEMI or q < 2 or q > PILES[-1] + 10:
                yi = -99
            else:
                a = m[-1] + DEMI if m else 2.0
                b = n[0] - DEMI if n else PILES[-1] + 10
                yi = float(arch(np.array(abs(q - (a + b) / 2)), (b - a) / 2, 65.5, top - 2.6))
            for y in range(min(g, 59) - 2 if yi < 0 else 60, top + 1):
                if y < yi:
                    continue
                W.set(x, y, z, PIE if y < yi + 1.2 or (yi < 0 and y < 72) else BRQ if y > 70 else PIE)
            W.fill(x, top + 1, z, x, top + 7, z, 'air')
            if abs(t) <= 2.05:
                W.set(x, top, z, pav)
                W.set(x, top + 1, z, 'cobblestone_slab') if half else None
            else:
                W.set(x, top + 1, z, BRQ)
                W.set(x, top + 2, z, 'granite_slab' if not half else BRQ)
        elif e <= 8:
            k = abs(t) - 3
            if t < 0 and k + e <= DEMI + 2.6 or (t > 0 and k <= 1.6 and (e <= DEMI - 0.4)):
                for y in range(min(g, 59) - 2, 75 if t < 0 else 73):
                    W.set(x, y, z, PIE)
                W.set(x, 75 if t < 0 else 73, z, 'cut_sandstone_slab')
    # tour-porte Notre-Dame sur la 5e pile depuis la ville
    q0 = PILES[3]
    d = math.floor(tab(q0))
    h0 = d + 15
    for x, z, q, t in cells:
        e = abs(q - q0)
        k = abs(t)
        if e <= 3.9 and k <= 4.6:
            bord = e > 2.6 or k > 3.1
            for y in range(d - 6, h0 + 1):
                if k <= 2.05 and d <= y < d + (5 if k <= 1.2 else 4):
                    continue
                if y < d:
                    W.set(x, y, z, PIE) if W.gi(x, y, z) == 0 else None
                elif bord or y in (d + 5, d + 10, h0):
                    W.set(x, y, z, (PIE if y < d + 4 else BRQ) if bord else 'spruce_planks')
                elif k > 2.05 and y < d + 5:
                    W.set(x, y, z, BRQ)
                else:
                    W.set(x, y, z, 'air')
            if e > 2.9 or k > 3.6:
                W.set(x, h0 + 1, z, BRQ)
                W.set(x, h0 + 2, z, BRQ) if (x + z) % 4 < 2 else None
        if 3.9 < e <= 4.9 and k <= 4.6:
            W.set(x, h0, z, 'brick_slab[type=top]')
            W.set(x, h0 + 1, z, BRQ)
    for y in range(d, h0 + 1):
        x, z = [math.floor(v) for v in P(q0, -2.2)]
        W.set(x, y, z, 'ladder[facing=west]')
        W.set(x + 1, y, z, 'bricks')
    # toit de la tour
    for x, z, q, t in cells:
        e = abs(q - q0)
        k = abs(t)
        if e <= 2.9 and k <= 3.4:
            for y in (h0 + 1, h0 + 2, h0 + 3):
                if e > 1.9 and k > 2.4:
                    W.set(x, y, z, 'dark_oak_log')
        if e <= 3.6 and k <= 4.1:
            h = h0 + 4 + min(3.6 - e, 4.1 - k) * 0.8
            f = math.floor(h)
            W.set(x, f, z, W.pick(TUILE) + ('[type=bottom]' if h - f < 0.5 else '[type=double]'))
    a = P(q0 - 4.0, 0)
    b = math.atan2(-U[0], -U[1])
    statue(W, a[0] - U[0] * 0.25, d + 6.4, a[1] - U[1] * 0.25, b, 'blue_wool', 'white_wool',
        'white_terracotta', 1.1, True)
    a = P(q0 + 4.0, 0)
    statue(W, a[0] + U[0] * 0.25, d + 6.4, a[1] + U[1] * 0.25, b + math.pi, 'white_wool', 'blue_wool',
        'white_terracotta', 1.1, True)
    c = [math.floor(v) for v in P(q0 + 1, 1)]
    W.set(c[0], d + 6, c[1], 'grindstone[face=floor]')
    c = [math.floor(v) for v in P(q0 - 1, 1.5)]
    W.set(c[0], d + 6, c[1], 'chest[facing=north]')
    W.set(c[0], d + 11, c[1], 'gray_bed[part=foot,facing=north]') if False else W.set(c[0], d + 11, c[1],
        'barrel[facing=up]')
    for y in (d + 8, d + 13):
        c = [math.floor(v) for v in P(q0, 0.3)]
        lum(W, c[0], y, c[1])
    # herse et pont-levis
    for x, z, q, t in cells:
        if abs(q - (q0 - 3.2)) <= 0.62 and abs(t) <= 2.05:
            W.set(x, d + 4, z, 'iron_bars') if W.gi(x, d + 4, z) == 0 else None
        if q0 + 5 < q < q0 + 11 and abs(t) <= 2.05:
            W.set(x, math.floor(tab(q)) - 1, z, 'dark_oak_planks')
    for t in (-2.3, 2.3):
        p, r = (P(q0 + 3.9, t), P(q0 + 10.5, t))
        W.beam((p[0], d + 7, p[1]), (r[0], d + 0.6, r[1]), 0.1, 0.1, 'iron_block', (V[0], 0, V[1]),
            view=1.0)
    # chapelle, maisons a pans de bois, moulin sur les piles amont
    for i, (pi, nom) in enumerate(((PILES[1], 'maison'), (PILES[2], 'maison'), (PILES[4], 'chapelle'),
        (PILES[6], 'maison'))):
        d = math.floor(tab(pi))
        r = random.Random(i)
        H = 4 if nom == 'chapelle' else 8
        for x, z, q, t in cells:
            e = abs(q - pi)
            k = -t
            if e <= 3.4 and 2.05 < k <= 8.2:
                bord = e > 2.45 or k <= 3.05 or k > 7.2
                por = e <= 0.6 and k <= 3.05
                for y in range(75, d):
                    W.set(x, y, z, 'dark_oak_planks' if y == d - 1 and (not bord) else PIE if k + e <= 8.4
                        else 'dark_oak_log') if k + e <= DEMI + 5.7 or y >= d - 2 else None
                for y in range(d, d + H + 1):
                    if y == d + 4 or y == d + H:
                        m = 'dark_oak_planks'
                    elif bord:
                        pan = (round(q) + round(k)) % 3 == 0
                        m = BRQ if nom == 'chapelle' or y < d + 3 else 'dark_oak_log' if pan or y == d + 3 else 'mud_bricks'
                        if not pan and (y - d) % 4 == 2 and (k > 3.05):
                            m = 'glass_pane' if nom == 'maison' else 'blue_stained_glass_pane'
                        if por and y < d + 2:
                            m = 'air'
                    else:
                        m = 'air'
                    W.set(x, y, z, m)
                h = d + H + 1 + min(3.9 - e, 8.7 - k, k - 1.6) * 0.6
                f = math.floor(h)
                W.set(x, f, z, W.pick(TUILE) + ('[type=bottom]' if h - f < 0.5 else '[type=double]'))
                W.fill(x, d + H + 1, z, x, f - 1, z, 'bricks') if bord and f > d + H + 1 else None
        for k in range(0, 15):
            a, b = [math.floor(v) for v in P(pi, -1.7 - k * 0.2)]
            W.fill(a, d, b, a, d + 1, b, 'air')
            if W.gi(a, d - 1, b) == 0:
                W.set(a, d - 1, b, 'dark_oak_planks')
        c = [math.floor(v) for v in P(pi, -6.6)]
        if nom == 'chapelle':
            W.set(c[0], d, c[1], 'polished_calcite')
            W.set(c[0], d + 1, c[1], 'candle[candles=3,lit=true]')
            a = P(pi, -7.0)
            statue(W, a[0], d + 1.6, a[1], math.atan2(V[0], V[1]), 'blue_wool', 'white_wool',
                'white_terracotta', 0.8, True)
        else:
            W.set(c[0], d, c[1], 'crafting_table')
            W.set(c[0], d + 1, c[1], 'lantern')
            c2 = [math.floor(v) for v in P(pi + 1.6, -5)]
            W.set(c2[0], d, c2[1], 'barrel[facing=up]')
            c3 = [math.floor(v) for v in P(pi - 1.7, -4.4)]
            W.fill(c3[0], d + 5, c3[1], c3[0], d + 6, c3[1], 'air')
            for y in range(d, d + 5):
                W.set(c3[0], y, c3[1], 'ladder[facing=south]')
                W.set(c3[0], y, c3[1] - 1, 'dark_oak_planks')
            c = [math.floor(v) for v in P(pi + 0.8, -6.2)]
            W.set(c[0], d + 5, c[1], 'chest[facing=west]')
            W.set(c[0] - 1, d + 5, c[1], 'lantern')
