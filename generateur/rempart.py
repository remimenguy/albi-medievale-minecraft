"""Enceinte de la ville : courtines, tours, portes, palissades."""
from kit import *
from plan import WALL_E, WALL_N, GATES
NRM = {'Porte du Tarn': (0, -1), 'Porte de Ronel': (1, 0), 'Porte du Vigan': (1, 0), 'Porte Neuve': (0, 1),
    'Porte de Verdusse': (0, 1), 'Porte de la Trébalhe': (-1, 0)}
# hauteur des portes basses des tours
HP = 2
SANSFOSSE = {'Porte du Tarn', 'Porte de la Trébalhe'}
TN = ['Tour du Port Vieil', 'Tour Violette', 'Tour Neuve', 'Tour du Teule']


def pt(poly, q):
    for a, b in zip(poly, poly[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        if q <= l:
            return (a[0] + (b[0] - a[0]) * q / l + 0.5, a[1] + (b[1] - a[1]) * q / l + 0.5,
                ((b[0] - a[0]) / l, (b[1] - a[1]) / l))
        q -= l
    return (b[0] + 0.5, b[1] + 0.5, ((b[0] - a[0]) / l, (b[1] - a[1]) / l))


def longueur(p):
    return sum((math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(p, p[1:])))


def build(W, s, box=None):
    T = s.T
    Sf = s.S + 0.0
    ok = lambda x, z: box is None or (box[0] <= x <= box[2] and box[1] <= z <= box[3])
    TOURS = []
    for poly, ws, wt, nom in ((WALL_E, s.ws, s.wt, 'E'), (WALL_N, s.wns, s.wnt, 'N')):
        L = longueur(poly)
        n = int(L) + 3
        a = np.abs(wt)
        # niveau du terrain cote ville, lisse ; chemin de ronde
        m = (wt > 2) & (wt < 8)
        lev = np.zeros(n)
        c = np.zeros(n)
        k = ws[m].astype(int).clip(0, n - 1)
        np.add.at(lev, k, T[m])
        np.add.at(c, k, 1)
        i = np.arange(n)
        lev = np.interp(i, i[c > 0], lev[c > 0] / c[c > 0])
        ker = np.ones(31) / 31
        lev = np.convolve(np.pad(lev, 15, mode='edge'), ker, 'valid')
        g = []
        for nm, (gx, gz) in GATES.items():
            q = 0
            best = (1000000000.0, 0)
            for u in range(int(L) + 1):
                x, z, _ = pt(poly, u)
                best = min(best, (math.hypot(x - gx, z - gz), u))
            if best[0] < 6:
                g.append((best[1], nm))
        Y = lev + 1 + 7.0
        for _ in range(60):
            Y[1:] = np.minimum(Y[1:], Y[:-1] + 0.35)
            Y[:-1] = np.minimum(Y[:-1], Y[1:] + 0.35)
        Y = np.floor(Y * 2) / 2
        # tours regulieres hors des portes
        pos = []
        u = 26
        while u < L - 14:
            if all((abs(u - q) > 19 for q, _ in g)):
                pos.append(u)
                u += 76 if nom == 'E' else 56
            else:
                u += 3
        zz, xx = np.nonzero(a <= 3.4)
        for z, x in zip(zz.tolist(), xx.tolist()):
            wx, wz = (x + X0, z + Z0)
            if not ok(wx, wz):
                continue
            q, t = (ws[z, x], wt[z, x])
            h = Y[min(int(q), n - 1)]
            d = math.floor(h)
            hf = h > d
            gr = int(T[z, x])
            if -2.05 <= t <= 1.45:
                for y in range(gr - 3, d):
                    W.set(wx, y, wz, BRQ if y > gr + 1 or t > 0 else PIEB if y < gr + 1 else BRQ)
                W.set(wx, d - 1, wz, 'stone_bricks' if t > -1 else BRQ)
                if t > -1.05:
                    if hf:
                        W.set(wx, d, wz, 'stone_brick_slab')
                    W.fill(wx, d + (1 if hf else 0), wz, wx, d + 3, wz, 'air')
                else:
                    W.set(wx, d, wz, BRQ)
                    W.set(wx, d + 1, wz, BRQ)
                    W.fill(wx, d + 2, wz, wx, d + 3, wz, 'air')
                    if int(q) % 5 < 3:
                        W.set(wx, d + 2, wz, BRQ)
                        W.set(wx, d + 3, wz, 'granite_slab')
                        if int(q) % 5 == 1:
                            W.set(wx, d + 1, wz, 'air')
            elif -3.3 <= t < -2.05:
                for y in range(gr - 2, min(gr + 2 + (1 if t > -2.7 else 0), d - 3)):
                    W.set(wx, y, wz, BRQ)
                w = int(q) % 62
                # hourds de bois
                if 18 < w < 44 and int(q) // 62 % 2 == 0 and all((abs(q - v) > 14 for v, _ in g)):
                    W.set(wx, d - 1, wz, 'spruce_planks')
                    W.set(wx, d, wz, 'spruce_planks')
                    W.set(wx, d + 1, wz, 'spruce_planks' if w % 3 else 'spruce_fence')
                    W.set(wx, d + 2, wz, 'spruce_planks')
                    if w % 4 == 0:
                        W.set(wx, d - 2, wz, 'dark_oak_log')
                    W.set(wx, d + 3, wz, 'waxed_exposed_cut_copper_slab')
            if -2.05 <= t <= 1.45:
                w = int(q) % 62
                if 18 < w < 44 and int(q) // 62 % 2 == 0 and all((abs(q - v) > 14 for v, _ in g)):
                    if t <= -1.05:
                        W.set(wx, d + 3, wz, 'waxed_exposed_cut_copper_slab[type=top]')
                        W.set(wx, d + 2, wz, 'air')
                        W.set(wx, d + 1, wz, 'air') if w % 3 == 0 else None
                    else:
                        W.set(wx, d + 4, wz, W.pick(TUILE) + '[type=bottom]') if t < 0.6 else None
                    if t > 0.4 and w % 4 == 0:
                        W.fill(wx, d + 1, wz, wx, d + 3, wz, 'dark_oak_fence')
        # escaliers d'acces : le long du parement interieur
        for v in [q + 15 for q, _ in g if q + 34 < L] + [p + 8 for p in pos[1::3]]:
            v = int(v)
            x, z, _ = pt(poly, v)
            if not ok(x, z):
                continue
            m = (wt > 1.45) & (wt <= 2.9) & (ws >= v) & (ws <= v + 20)
            for z_, x_ in zip(*np.nonzero(m)):
                wx, wz = (int(x_) + X0, int(z_) + Z0)
                gr = int(T[z_, x_])
                e = Y[min(int(ws[z_, x_]), n - 1)]
                h = min(e, lev[v] + 1 + (int(ws[z_, x_]) - v) * 0.5)
                if h <= gr + 1:
                    continue
                d = math.floor(h)
                for y in range(gr - 1, d):
                    W.set(wx, y, wz, BRQ)
                if h > d:
                    W.set(wx, d, wz, 'brick_slab')
                W.fill(wx, d + (1 if h > d else 0), wz, wx, d + 3, wz, 'air')
        for v in pos:
            TOURS.append((pt(poly, v), Y[v], lev[v], nom, v))
        for v, nm in g:
            if nom == 'E':
                porte_(W, s, nm, Y[v], ok)
    for i, ((x, z, u), h, lv, nom, v) in enumerate(TOURS):
        if ok(x, z):
            tour(W, s, x, z, u, math.floor(h), int(round(lv)), i,
                big=nom == 'E' and math.hypot(x - 722, z - 346) < 30)
    if ok(722, 346):
        tour(W, s, 722.5, 347.0, (1, 0), math.floor(82), g_(s, 716, 356), 0, True)
    print('tours', len(TOURS) + 1)


PIEB = [('cobblestone', 3), ('stone_bricks', 2), ('mossy_cobblestone', 1), ('andesite', 1)]


def tour(W, s, x, z, u, h, lv, i, big=False):
    # normale exterieure (gauche du sens de marche)
    r = 6.2 if big else 4.4
    n = (u[1], -u[0])
    cx, cz = (x + n[0] * 1.6, z + n[1] * 1.6)
    top = h + (14 if big else 6)
    ri = r - 1.6
    for X in range(math.floor(cx - r - 1), math.ceil(cx + r + 1)):
        for Z in range(math.floor(cz - r - 1), math.ceil(cz + r + 1)):
            q = math.hypot(X + 0.5 - cx, Z + 0.5 - cz)
            if q > r + 0.9:
                continue
            gr = g_(s, X, Z)
            if q > r:
                for y in range(gr - 2, gr + 3):
                    W.set(X, y, Z, PIEB)
                continue
            for y in range(gr - 3, top + 1):
                if q > ri:
                    W.set(X, y, Z, PIEB if y < gr + 1 else BRQ)
                elif y in (lv, h - 1, top) or y < lv:
                    W.set(X, y, Z, 'stone_bricks' if y <= lv else 'spruce_planks')
                else:
                    W.set(X, y, Z, 'air')
    icx, icz = (math.floor(cx), math.floor(cz))
    # passage du chemin de ronde a travers la tour
    for k in range(-int(r + 3), int(r + 3) + 1):
        X, Z = (math.floor(x + u[0] * k), math.floor(z + u[1] * k))
        for y in (h, h + 1):
            if W.nm(X, y, Z) != 'air' and math.hypot(X + 0.5 - cx, Z + 0.5 - cz) <= r + 0.3:
                W.set(X, y, Z, 'air')
        for a, b in ((1, 0), (0, 1)):
            if math.hypot(X + a + 0.5 - cx, Z + b + 0.5 - cz) <= r + 0.3:
                W.fill(X + a, h, Z + b, X + a, h + 1, Z + b, 'air')
        if W.nm(X, h - 1, Z) == 'air':
            W.set(X, h - 1, Z, 'spruce_planks')
    # porte basse vers la ville
    d = (1 if -n[0] > 0 else -1, 0) if abs(n[0]) > abs(n[1]) else (0, 1 if -n[1] > 0 else -1)
    a, b = (icx, icz)
    for k in range(0, 9):
        X, Z = (a + d[0] * k, b + d[1] * k)
        if W.nm(X, lv + 1, Z) != 'air' or (HP > 2 and k):
            W.fill(X, lv + 1, Z, X, lv + HP, Z, 'air')
        if math.hypot(X + 0.5 - cx, Z + 0.5 - cz) > r + 1.5:
            break
    # echelle interieure continue, contre le mur, niveaux
    e = (-d[0], -d[1])
    lx, lz = (a, b)
    while math.hypot(lx + e[0] + 0.5 - cx, lz + e[1] + 0.5 - cz) <= ri:
        lx += e[0]
        lz += e[1]
    f = [k for k, v in DIRS.items() if v == d][0]
    for y in range(lv + 1, top + 1):
        W.set(lx, y, lz, f'ladder[facing={f}]')
        if not W.solid(lx + e[0], y, lz + e[1]):
            W.set(lx + e[0], y, lz + e[1], 'bricks')
    # archeres
    for ang in (-60, 0, 60):
        t = math.atan2(n[1], n[0]) + math.radians(ang)
        # fente basse hors de portee d'un grimpeur
        yb = lv + 2 if HP < 3 else max(lv + 3,
            max((g_(s, math.floor(cx + q * math.cos(t)),
            math.floor(cz + q * math.sin(t))) for q in (r + 0.5, r + 1.4, r + 2.2))) + 5)
        for y in (yb, h + 2) if h + 3 < top else (yb,):
            if y == yb and yb + 2 > h - 1 and (HP > 2):
                continue
            for q in np.arange(ri - 0.3, r + 0.8, 0.4):
                X, Z = (math.floor(cx + q * math.cos(t)), math.floor(cz + q * math.sin(t)))
                if (X, Z) != (lx + e[0], lz + e[1]):
                    W.fill(X, y, Z, X, y + 1, Z, 'air')
    for j, (o, b_) in enumerate((('barrel[facing=up]', 1), ('hay_block', -1), ('chest[facing=%s]' % f, 2))):
        t = math.atan2(d[1], d[0]) + b_ * 1.05
        X, Z = (math.floor(cx + (ri - 0.7) * math.cos(t)), math.floor(cz + (ri - 0.7) * math.sin(t)))
        if (X, Z) != (lx, lz) and W.air(X, lv + 1, Z):
            W.set(X, lv + 1, Z, o)
    if W.solid(a, h - 1, b) and (a, b) != (lx, lz):
        W.set(a, h - 2, b, 'lantern[hanging=true]')
    lum(W, a + d[0], h + 2, b + d[1], 12)
    if big or i % 2 == 0:
        an = anneau(cx, cz, r + 0.9)
        for X, Z in an:
            W.set(X, top, Z, 'brick_slab[type=top]') if W.air(X, top, Z) else None
        creneaux(W, an, top + 1)
        if big:
            W.disp('dark_oak_log', (cx, top + 4.5, cz), (0.2, 8, 0.2), view=1.5)
            W.disp('red_wool', (cx + 1.6, top + 7.4, cz), (3, 1.8, 0.06), view=1.5)
            W.disp('gold_block', (cx + 1.6, top + 7.4, cz), (0.4, 1.2, 0.1), view=1.5)
    else:
        an = anneau(cx, cz, r)
        for k, (X, Z) in enumerate(an):
            W.set(X, top + 1, Z, BRQ)
            W.set(X, top + 2, Z, BRQ if k % 4 < 2 else 'air')
            W.set(X, top + 3, Z, BRQ) if k % 4 < 2 else None
        cone(W, cx, cz, r + 1, top + 4, 1.15)


def porte_(W, s, nom, h, ok):
    gx, gz = GATES[nom]
    if not ok(gx, gz):
        return
    # a : vers l'exterieur
    n = NRM[nom]
    tt = (abs(n[1]), abs(n[0]))
    P = lambda a, b: (gx + n[0] * a + tt[0] * b, gz + n[1] * a + tt[1] * b)
    f = [k for k, v in DIRS.items() if v == n][0]
    fi = OPP[f]
    ins = [g_(s, *P(-k, b)) for k in (6, 7, 8) for b in (0, 1)]
    F = int(round(np.median(ins)))
    h = max(math.floor(h), F + 8)
    top = h + 6
    fos = nom not in SANSFOSSE
    av = 4 if nom != 'Porte de la Trébalhe' else 3
    # corps
    for a in range(-4, av + 1):
        for b in range(-6, 8):
            x, z = P(a, b)
            gr = g_(s, x, z)
            for y in range(min(gr, F) - 4, top + 1):
                W.set(x, y, z, PIEB if y < F - 1 else BRQ)
    for sg in (-1, 1):
        cx, cz = P(av - 0.5, 0)
        cx += 0.5 + tt[0] * (0.5 + sg * 6.6)
        cz += 0.5 + tt[1] * (0.5 + sg * 6.6)
        cyl(W, s, cx, cz, 3.8, top + 2, fruit=0.8)
        cyl(W, s, cx, cz, 2.3, top + 2, 'air', y0=F + 1)
        for y in (h - 1, top):
            cyl(W, s, cx, cz, 2.3, y, 'spruce_planks', y0=y)
        creneaux(W, anneau(cx, cz, 3.8), top + 3)
        if sg > 0 or nom in SANSFOSSE:
            cone(W, cx, cz, 4.8, top + 6, 1.2)
        for y in (F + 3, h + 2):
            for q in (2, 3):
                X, Z = (math.floor(cx + n[0] * q), math.floor(cz + n[1] * q))
                W.fill(X, y, Z, X, y + 1, Z, 'air')
        # acces : salle basse de la tour depuis le passage
        x0, z0 = P(0, sg * 4 if sg < 0 else 5)
        # local de garde
        for a in (-2, -1, 0, 1):
            for b in (3, 4, 5) if sg > 0 else (-2, -3, -4):
                x, z = P(a, b)
                W.fill(x, F + 1, z, x, F + 3, z, 'air')
                W.set(x, F, z, 'spruce_planks')
        a_, b_ = P(-1, 3 if sg > 0 else -2)
        W.set(a_, F + 1, b_, 'air')
        a_, b_ = P(1, 5 if sg > 0 else -4)
        W.set(a_, F + 1, b_, 'barrel[facing=up]')
        W.set(a_, F + 2, b_, 'lantern')
        a_, b_ = P(-2, 5 if sg > 0 else -4)
        W.set(a_, F + 1, b_, 'chest[facing=%s]' % f)
    # passage voute, vantaux, herse
    for a in range(-4, av + 1):
        for b in (-1, 0, 1, 2):
            x, z = P(a, b)
            hh = 5 if b in (0, 1) else 4
            W.fill(x, F + 1, z, x, F + hh, z, 'air')
            W.set(x, F, z, 'cobblestone' if (a + b) % 3 else 'andesite')
            if a in (-4, av):
                W.set(x, F + hh + 1, z, 'mushroom_stem')
        for b in (-2, 3):
            x, z = P(a, b)
            if a in (-4, av, 1):
                W.fill(x, F + 1, z, x, F + 4, z, 'mushroom_stem')
    for b in (-1, 0, 1, 2):
        x, z = P(2, b)
        W.set(x, F + 5 if b in (0, 1) else F + 4, z, 'iron_bars')
        W.set(x, F + 4, z, 'iron_bars')
    # vantaux ouverts
    for sg, b in ((-1, -1), (1, 2)):
        for a in (-1, 0):
            x, z = P(a, b)
            for y in range(F + 1, F + 4):
                W.disp('dark_oak_planks', (x + 0.5 - tt[0] * -sg * 0.42 * -1, y + 0.5,
                    z + 0.5 - tt[1] * -sg * 0.42 * -1), (0.12 if tt[0] else 1, 1, 0.12 if tt[1] else 1),
                    view=0.6)
    # salle de la herse
    for a in range(-3, av):
        for b in range(-4, 6):
            x, z = P(a, b)
            W.set(x, h - 1, z, 'spruce_planks')
            W.fill(x, h, z, x, top - 1, z, 'air')
            W.set(x, top, z, 'spruce_planks')
    for b in (-3, 0, 4):
        for a in (av, -4):
            x, z = P(a, b)
            W.fill(x, h + 1, z, x, h + 2, z, 'air')
    x, z = P(2, 0)
    W.set(x, h, z, 'dark_oak_log[axis=%s]' % ('z' if tt[1] else 'x'))
    x, z = P(2, 1)
    W.set(x, h, z, 'dark_oak_log[axis=%s]' % ('z' if tt[1] else 'x'))
    x, z = P(-2, -4)
    W.set(x, h, z, 'chest[facing=%s]' % f)
    x, z = P(-3, 5)
    W.set(x, h, z, 'barrel[facing=up]')
    x, z = P(0, 4)
    W.set(x, top - 1, z, 'lantern[hanging=true]')
    # acces au chemin de ronde des deux cotes, echelle depuis la rue, terrasse
    for b in list(range(-9, -3)) + list(range(5, 11)):
        for a in (-1, 0):
            x, z = P(a, b)
            if W.nm(x, h, z) != 'air' or True:
                W.fill(x, h, z, x, h + 1, z, 'air')
            if not W.solid(x, h - 1, z):
                W.set(x, h - 1, z, 'stone_bricks')
    x, z = P(-3, 5)
    for y in range(F + 1, top + 1):
        x, z = P(-3, 4)
        W.set(x, y, z, f'ladder[facing={f}]')
        q = P(-4, 4)
        W.set(q[0], y, q[1], BRQ)
    x, z = P(-2, 4)
    W.fill(x, F + 1, z, x, F + 2, z, 'air')
    crt = [P(a, b) for a in range(-4, av + 1) for b in range(-6, 8) if a in (-4, av) or b in (-6, 7)]
    for i, (x, z) in enumerate(crt):
        W.set(x, top + 1, z, BRQ)
        if i % 3 < 2:
            W.set(x, top + 2, z, BRQ)
    # machicoulis
    for b in range(-4, 6):
        x, z = P(av + 1, b)
        W.set(x, top - 1, z, f'brick_stairs[half=top,facing={fi}]')
        W.set(x, top, z, BRQ)
        W.set(x, top + 1, z, BRQ)
        W.set(x, top + 2, z, BRQ) if b % 3 else None
        x, z = P(av, b)
        W.set(x, top, z, 'spruce_trapdoor[facing=%s,half=top,open=false]' % f) if b % 2 else None
        W.set(x, top + 1, z, 'air')
        W.set(x, top + 2, z, 'air')
    # niche et statue de la Vierge, blason
    cx, cz = P(av, 0)
    c = (cx + 0.5 + tt[0] * 0.5 + n[0] * 0.75, cz + 0.5 + tt[1] * 0.5 + n[1] * 0.75)
    statue(W, c[0], F + 8.0, c[1], f, 'blue_wool', 'white_wool', 'white_terracotta', 1.0, True, view=0.7)
    W.disp('mushroom_stem', (c[0], F + 7.85, c[1]), (0.9, 0.3, 0.9), view=0.7)
    cx, cz = P(-4, 0)
    c = (cx + 0.5 + tt[0] * 0.5 - n[0] * 0.56, cz + 0.5 + tt[1] * 0.5 - n[1] * 0.56)
    W.text((c[0], F + 7.0, c[1]), {'south': 180, 'north': 0, 'east': 90, 'west': -90}[f], nom.upper(), 1.1,
        '#f4e6c2', 300)
    cx, cz = P(av, 0)
    c = (cx + 0.5 + tt[0] * 0.5 + n[0] * 0.56, cz + 0.5 + tt[1] * 0.5 + n[1] * 0.56)
    W.text((c[0], F + 6.6, c[1]), {'south': 0, 'north': 180, 'east': -90, 'west': 90}[f], nom.upper(), 1.1,
        '#f4e6c2', 300)
    # degagement interieur de la rue
    for a in range(-11, -4):
        for b in (-1, 0, 1, 2):
            x, z = P(a, b)
            gr = g_(s, x, z)
            k = -5 - a
            y = F if gr == F else F + max(-math.ceil(k / 2), min(math.ceil(k / 2), gr - F))
            W.fill(x, min(gr, y) - 1, z, x, y, z, 'cobblestone')
            W.fill(x, y + 1, z, x, y + 4, z, 'air') if W.nm(x, y + 1,
                z) not in ('air',) and (not W.nm(x, y + 1, z).endswith('slab')) else None
    pave = [('cobblestone', 5), ('andesite', 2), ('gravel', 1)]
    # pont sur le fosse, pont-levis
    if fos:
        out = [g_(s, *P(a, b)) for a in (19, 20, 21) for b in (0, 1)]
        G = int(round(np.median(out)))
        for a in range(av + 1, 24):
            y2 = 2 * F + round(max(0, a - 14) / 9 * 2 * (G - F))
            y, hf = divmod(y2, 2)
            for b in (-1, 0, 1, 2):
                x, z = P(a, b)
                gr = g_(s, x, z)
                if a <= 9:
                    W.set(x, y, z, 'dark_oak_planks')
                else:
                    W.set(x, y, z, pave)
                    pil = (a - 10) % 4 == 0 or a >= 17
                    for q in range(min(gr, y) - 2, y):
                        W.set(x, q, z, PIEB) if pil or q >= y - 1 else None
                W.fill(x, y + 1, z, x, y + 4, z, 'air')
                if hf:
                    W.set(x, y + 1, z, 'cobblestone_slab')
            for b in (-2, 3):
                x, z = P(a, b)
                if a > 9 and a < 18:
                    for q in range(min(g_(s, x, z), y) - 2 if (a - 10) % 4 == 0 else y - 1, y + 2):
                        W.set(x, q, z, BRQ if q > y - 2 else PIEB)
        for b in (-1.2, 3.2):
            p = (gx + 0.5 + n[0] * (av + 0.6) + tt[0] * (b - 0.5),
                gz + 0.5 + n[1] * (av + 0.6) + tt[1] * (b - 0.5))
            W.beam((p[0], F + 8, p[1]), (p[0] + n[0] * 4.6, F + 1.0, p[1] + n[1] * 4.6), 0.12, 0.12,
                'iron_block', (tt[0], 0, tt[1]), view=0.9)
        if nom in ('Porte du Vigan', 'Porte de Verdusse'):
            barbacane(W, s, P, n, tt, G, nom)


def barbacane(W, s, P, n, tt, G, nom):
    """barbacane semi-circulaire au-dela du pont"""
    ox, oz = P(20, 0)
    cx, cz = (ox + 0.5 + tt[0] * 0.5, oz + 0.5 + tt[1] * 0.5)
    for x in range(math.floor(cx - 14), math.ceil(cx + 14)):
        for z in range(math.floor(cz - 14), math.ceil(cz + 14)):
            q = math.hypot(x + 0.5 - cx, z + 0.5 - cz)
            a = (x + 0.5 - cx) * n[0] + (z + 0.5 - cz) * n[1]
            b = (x + 0.5 - cx) * tt[0] + (z + 0.5 - cz) * tt[1]
            if a < -3 or q > 12.3:
                continue
            gr = g_(s, x, z)
            ouv = abs(b) <= 2
            if q > 10:
                hh = G + (6 if q > 11.2 else 4)
                for y in range(gr - 3, hh + 1):
                    if ouv and a > 0 and (G < y <= G + 4):
                        W.set(x, y, z, 'air')
                    else:
                        W.set(x, y, z, PIEB if y < gr else BRQ)
                if ouv and a > 0:
                    W.set(x, G, z, 'cobblestone')
                if q > 11.2:
                    if (x + 2 * z) % 4 < 2:
                        W.set(x, hh + 1, z, BRQ)
            else:
                W.fill(x, min(gr, G) - 1, z, x, G, z, 'gravel' if W.rng.random() < 0.4 else 'cobblestone')
                W.fill(x, G + 1, z, x, G + 6, z, 'air')
    # escalier vers le chemin de ronde
    for k in range(8):
        a, b = (9 - k * 0, -3 - k)
    for sg in (-1, 1):
        x, z = P(27, 0)
        x += tt[0] * sg * 5
        z += tt[1] * sg * 5
        for y in range(G + 1, G + 5):
            W.set(x, y, z, 'ladder[facing=%s]' % [k for k, v in DIRS.items() if v == (-n[0],
                -n[1])][0]) if W.solid(x + n[0], y, z + n[1]) and W.air(x, y, z) else None
    x, z = P(22, 7)
    W.set(x, G + 1, z, 'hay_block')
    x, z = P(23, -6)
    W.set(x, G + 1, z, 'barrel[facing=up]')


def palenc(W, s):
    """palissade au bord exterieur du fosse"""
    wt = s.wt
    m = (wt < -16.2) & (wt > -17.4) & ~s.road & ~s.lak
    for z, x in zip(*np.nonzero(m)):
        q = s.ws[z, x]
        if 160 < q < 1200:
            wx, wz = (int(x) + X0, int(z) + Z0)
            y = int(s.T[z, x]) + 1
            if W.gi(wx, y, wz) == 0 and W.gi(wx, y - 1, wz) != 0:
                W.set(wx, y, wz, 'spruce_log')
                W.set(wx, y + 1, wz, 'spruce_log' if (wx + wz) % 2 else 'spruce_fence')
