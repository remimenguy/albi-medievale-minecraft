"""Rive droite : tête de pont ouverte, enceinte complète du Bout-du-Pont, rues, jardins, abords."""
from retouches_porte_du_tarn import *
import heapq, lisieres
TERRE = [('coarse_dirt', 40), ('gravel', 22), ('packed_mud', 22), ('dirt_path', 16)]
MURS = ('bricks', 'granite', 'mud_bricks', 'stone_bricks', 'granite_slab', 'cobblestone',
    'mossy_cobblestone', 'andesite', 'brick_wall', 'brick_slab', 'stone_brick_wall', 'iron_bars')
# emprise de travail
ZB = (280, 90, 715, 385)
LAND = [(318, 366), (300, 350), (293, 336), (293, 230), (302, 217), (320, 206), (352, 197), (382, 196),
    (406, 196), (424, 190), (436, 174), (450, 160), (476, 146), (500, 149), (532, 150), (556, 150),
    (573, 134), (592, 114), (607, 112), (621, 126), (645, 140), (668, 150), (683, 158), (686, 163),
    (686, 181), (690, 190)]
PORTES = [('Porte de las Morgas', (293, 239), (-1, 0)), ('Porte de la Fustarié', (394, 196), (0, -1)),
    (None, (544, 150), (0, -1)), (None, (293, 303), (-1, 0)), (None, (686, 171), (1, 0))]


def zone(V):
    Z = np.zeros((NZ, NX), bool)
    x0, z0, x1, z1 = ZB
    Z[z0 - Z0:z1 - Z0, x0 - X0:x1 - X0] = True
    return Z


def rives(V):
    """tracé du front de riviere : 4 blocs devant les maisons"""
    s = V.S
    H = (s.lab > 0) & zone(V) & s.bout
    o = []
    for x in range(338, 690, 10):
        c = H[:, max(0, x - 9 - X0):x + 10 - X0]
        z = np.nonzero(c.any(1))[0]
        if len(z):
            o.append([x, int(z.max()) + Z0 + 4])
    eau = s.lak | (s.T < 67)
    for p in o:
        c = [z for z in range(p[1] - 14, p[1] + 1) if eau[z - Z0 - 0:z - Z0 + 3,
            p[0] - X0 - 3:p[0] - X0 + 4].any()]
        if c:
            p[1] = min(p[1], c[0] - 1)
    z = np.array([p[1] for p in o], float)
    z = np.maximum(np.convolve(np.pad(z, 2, mode='edge'), np.ones(5) / 5, 'valid'), z - 1.0)
    o = [(p[0], int(round(min(v, p[1])))) for p, v in zip(o, z)]
    a, b = (PO.P(1.0, 6.6), PO.P(1.0, -6.6))
    a = (int(round(a[0])), int(round(a[1])))
    b = (int(round(b[0])), int(round(b[1])))
    est = [p for p in o if p[0] > b[0] + 7][::-1]
    ou = [p for p in o if p[0] < a[0] - 7][::-1]
    # trois maisons ont les pieds dans l'eau : leur facade aveugle ferme la ville, le mur bute de part et d'autre
    e1 = [LAND[-1]] + [q for q in est if q[0] >= 688] + [(685, 194), (680, 196)]
    e2 = [(647, 197), (640, 198)] + [q for q in est if q[0] <= 632] + [b]
    return ([e1, e2], [a] + ou + [LAND[0]])


# nettoyage
def nettoyer(V):
    W, s = (V.W, V.S)
    Zb = zone(V)
    _, wt, _ = line(BDP + [BDP[0]], 8)
    n = 0
    for z, x in zip(*np.nonzero((np.abs(wt) <= 1.9) & (s.lab <= 0) & Zb & ~s.lak)):
        wx, wz = (int(x) + X0, int(z) + Z0)
        g = int(s.T[z, x])
        f = 0
        for y in range(g + 1, g + 20):
            if W.nm(wx, y, wz) in MURS:
                W.set(wx, y, wz, 'air')
                f = 1
        if f:
            n += 1
            if W.nm(wx, g, wz) in ('bricks', 'granite', 'mud_bricks', 'stone_bricks'):
                W.set(wx, g, wz, 'coarse_dirt')
    # ferme trop pres du futur mur : rebatie 32 blocs plus a l'ouest
    k = oter(V, lambda x, y, z: 266 <= x < 297 and 257 <= z < 289, None)
    F0 = int(np.median(s.T[262 - Z0:286 - Z0, 270 - X0:294 - X0]))
    for x in range(267, 297):
        for z in range(258, 289):
            g = int(s.T[z - Z0, x - X0])
            W.fill(x, g + 1, z, x, g + 26, z, 'air')
            W.set(x, g, z, 'grass_block')
            for y in (g - 1, g - 2):
                W.set(x, y, z, 'dirt') if not W.solid(x, y, z) or 'planks' in W.nm(x, y, z) else None
            for y in range(g, g + 27):
                W.BE.pop((x, y, z), None)
    fx, fz = (236, 262)
    F = int(np.median(s.T[fz - Z0:fz + 24 - Z0, fx - X0:fx + 26 - X0]))
    oter(V, lambda x, y, z: fx - 3 <= x < fx + 29 and fz - 3 <= z < fz + 27, None)
    for x in range(fx - 3, fx + 29):
        for z in range(fz - 3, fz + 27):
            g = int(s.T[z - Z0, x - X0])
            W.fill(x, g + 1, z, x, g + 14, z, 'air')
    C.sol_plat(W, s, fx, fz, fx + 25, fz + 23, F)
    C.ferme(W, s, fx, fz, F, random.Random(77), 1)
    COUV[0] = None
    print('fragments de mur retires', n, 'ferme deplacee, objets', k)


# tete de pont
def tete_pont(V):
    W, s = (V.W, V.S)
    r = V.r
    oter(V, lambda x, y, z: -26 < PO.st(x - 0.5, z - 0.5)[0] < 9 and abs(PO.st(x - 0.5,
        z - 0.5)[1]) < 9 and (y > 70))
    for x in range(458, 512):
        for z in range(248, 298):
            q, t = PO.st(x, z)
            if s.lab[z - Z0, x - X0] > 0:
                continue
            g = int(s.T[z - Z0, x - X0])
            if -24 <= q < 0.5 and abs(t) <= 3.7:
                W.fill(x, g + 1, z, x, 96, z, 'air')
            elif -8 < q < 0.5 and abs(t) <= 12:
                for y in range(g + 1, g + 22):
                    if W.nm(x, y, z) in MURS:
                        W.set(x, y, z, 'air')
            elif 0.5 <= q <= 14 and abs(t) <= 5.5:
                W.fill(x, 78 if abs(t) <= 3.05 else max(g + 1, 70), z, x, 96, z, 'air')
    # tablier evase, plat, garde-corps bas
    d = 78
    lg = lambda q: 2.05 + max(0, (13 - q) / 13) * 2.4
    R = {}
    pav = [('cobblestone', 5), ('stone', 2), ('andesite', 2), ('mossy_cobblestone', 1)]
    for x in range(470, 512):
        for z in range(268, 304):
            q, t = PO.st(x, z)
            if 0.5 <= q <= 14 and abs(t) <= lg(q) + 1.05:
                g = int(s.T[z - Z0, x - X0])
                b = abs(t) <= lg(q)
                R[x, z] = b
                W.fill(x, min(g, 60) - 1 if q < 3 or (7.8 < q < 14 and abs(t) > 3) else 73, z, x, d - 2, z,
                    PO.PIE)
                W.set(x, d - 1, z, pav if b else BRQ)
                if not b and q > 2.2:
                    W.set(x, d, z, BRQ)
                    W.set(x, d + 1, z, 'granite_slab')
                s.T[z - Z0, x - X0] = d - 1
                s.half[z - Z0, x - X0] = False
                s.pav[z - Z0, x - X0] = b
    # la place monte en pente douce jusqu'au tablier
    X, Z = np.meshgrid(np.arange(NX) + X0, np.arange(NZ) + Z0)
    Q = (X + 0.5 - PO.A[0]) * PO.U[0] + (Z + 0.5 - PO.A[1]) * PO.U[1]
    Tt = (X + 0.5 - PO.A[0]) * PO.V[0] + (Z + 0.5 - PO.A[1]) * PO.V[1]
    H0 = s.T + 1.0 + s.half * 0.5
    dm = dist8m(s.lab > 0, 3)
    dom = (X >= 452) & (X <= 516) & (Z >= 248) & (Z <= 294) & (s.lab <= 0) & ~s.lak & (Q < 0.5) & V.dedans
    seuil = (Q > -3.5) & (np.abs(Tt) <= 5) & dom
    fx = (dm <= 1) & ~seuil | (X < 456) | (X > 512) | (Z < 252)
    loin = np.maximum(-3.5 - Q, 0) + np.maximum(np.abs(Tt) - 5, 0) * 0.8
    R_ = np.maximum(H0, d - 0.17 * loin)
    H = np.where(seuil, d, np.where(dm <= 1, np.minimum(R_, H0 + 1), R_))
    H = np.where(dom, H, H0)
    for _ in range(6):
        H = laplace(H, (dm <= 1) & ~seuil | ~dom | seuil | (X < 456) | (X > 512) | (Z < 252), dom, 2)
    n, _ = niveler(V, dom, H)
    for z, x in zip(*np.nonzero(dom & (Q > -22) & (np.abs(Tt) < 13))):
        wx, wz = (int(x) + X0, int(z) + Z0)
        if W.nm(wx, int(s.T[z, x]), wz) not in SOLS:
            W.set(wx, int(s.T[z, x]), wz, PAVE)
        s.pav[z, x] = True
    V.place = dom & (Q > -22) & (np.abs(Tt) < 13)
    for x, z in R:
        V.place[z - Z0, x - X0] = True
    print('tete de pont : cases reprises', n)


# mur
def niveaux(V, poly, hauts, bas=False):
    s = V.S
    ws, wt, L = line(poly, 10)
    ok = np.abs(wt) < 100000000.0
    n = int(L) + 3
    m = ok & (wt > (4 if bas else 2)) & (wt < 9) & ~s.lak
    lev = np.zeros(n)
    c = np.zeros(n)
    k = ws[m].astype(int).clip(0, n - 1)
    np.add.at(lev, k, s.T[m])
    np.add.at(c, k, 1)
    i = np.arange(n)
    lev = np.interp(i, i[c > 0], lev[c > 0] / c[c > 0])
    w = 17
    lev = np.convolve(np.pad(lev, w // 2, mode='edge'), np.ones(w) / w, 'valid')
    return (ws, wt, L, lev, lev + 1 + hauts)


def limiter(Y, p=0.34):
    for _ in range(80):
        Y[1:] = np.minimum(Y[1:], Y[:-1] + p)
        Y[:-1] = np.minimum(Y[:-1], Y[1:] + p)
    return Y


def bande(V, ws, wt, lev, trou):
    """chemin de terre au pied interieur du mur, raccorde en douceur au terrain"""
    s = V.S
    n = len(lev)
    ok = np.abs(wt) < 100000000.0
    dom = ok & (wt > 1.2) & (wt < 9) & (s.lab <= 0) & ~s.lak & ~trou
    dm = dist8m(s.lab > 0, 2)
    H0 = s.T + 1.0 + s.half * 0.5
    L_ = lev[np.where(ok, ws, 0).astype(int).clip(0, n - 1)] + 1
    pied = dom & (wt < 4.3) & (dm > 1) & (dist8m(portes_(V), 4) > 3)
    H = np.where(pied, np.round(L_), H0)
    H = laplace(H, pied | (dm <= 1) | (wt >= 8), dom, 700)
    f = np.floor(H + 0.5)
    return niveler(V, dom, np.where(dom, f, H0))[0]


def batir(V, poly, hauts, tours, portes, bas=False):
    W, s = (V.W, V.S)
    ws, wt, L, lev, Y = niveaux(V, poly, hauts, bas)
    n = len(lev)
    ok = np.abs(wt) < 100000000.0
    q_ = np.where(ok, ws, 0).astype(int).clip(0, n - 1)
    s.trou = getattr(s, 'trou', np.zeros_like(ok))
    bande(V, ws, wt, lev, s.trou)
    Y = np.floor(limiter(Y) * 2) / 2
    # vegetation et objets sur l'emprise
    emp = ok & (wt > -3) & (wt < 3) & (s.lab <= 0)
    oter(V, lambda x, y, z: 0 <= math.floor(z) - Z0 < NZ and 0 <= math.floor(x) - X0 < NX
        and bool(emp[math.floor(z) - Z0, math.floor(x) - X0]) and (y > 60), None)
    for z, x in zip(*np.nonzero(ok & (wt >= -2.75) & (wt <= 1.5) & ~s.trou & (s.lab <= 0))):
        wx, wz = (int(x) + X0, int(z) + Z0)
        t = wt[z, x]
        k = int(q_[z, x])
        h = float(Y[k])
        d = math.floor(h)
        hf = h > d
        gr = int(s.T[z, x])
        # talus et contreforts fins
        if t < -1.55:
            c = k % 11 == 0
            for y in range(gr - 2, max(gr + 1, d - 3) if c else gr + 2 + (k * 7 % 3 == 0)):
                W.set(wx, y, wz, BRQ if y > gr + 1 else RP.PIEB)
            continue
        W.fill(wx, gr + 1, wz, wx, d + 9, wz, 'air')
        for y in range(min(gr, int(lev[k])) - 3, d):
            W.set(wx, y, wz, RP.PIEB if y < gr + 1 else BRQ)
        W.set(wx, d - 1, wz, 'stone_bricks' if t > -0.75 else BRQ)
        if t > -0.75:
            if hf:
                W.set(wx, d, wz, 'stone_brick_slab')
        else:
            W.set(wx, d, wz, BRQ)
            W.set(wx, d + 1, wz, BRQ)
            if k % 5 < 3:
                W.set(wx, d + 2, wz, BRQ)
                W.set(wx, d + 3, wz, 'granite_slab')
                if k % 5 == 1:
                    W.set(wx, d + 1, wz, 'air')
        s.T[z, x] = max(gr, 0)
    # escaliers d'acces contre le parement interieur
    for v in portes:
        v = int(v) + 9
        zs = ok & (wt > 1.5) & (wt <= 2.9) & (ws >= v) & (ws <= v + 18) & (s.lab <= 0)
        for z, x in zip(*np.nonzero(zs)):
            wx, wz = (int(x) + X0, int(z) + Z0)
            gr = int(s.T[z, x])
            e = float(Y[int(q_[z, x])])
            h = min(e, round(lev[v]) + 1 + (int(ws[z, x]) - v) * 0.5)
            if h <= gr + 1:
                continue
            d = math.floor(h)
            W.fill(wx, gr + 1, wz, wx, d + 3, wz, 'air')
            for y in range(gr - 1, d):
                W.set(wx, y, wz, BRQ)
            if h > d:
                W.set(wx, d, wz, 'brick_slab')
    for i, (u, g) in enumerate(tours):
        x, z, dr = RP.pt(poly, u)
        lv = int(round(lev[min(int(u), n - 1)]))
        RP.tour(W, s, x, z, dr, math.floor(Y[min(int(u), n - 1)]), lv, g)
    return (ws, wt, L, lev, Y)


def tour_fine(V, cx, cz, r, F, top, nom=None):
    """tourelle ronde, elancee, toit pointu"""
    W, s = (V.W, V.S)
    cyl(W, s, cx, cz, r, top, BRQ)
    cyl(W, s, cx, cz, r - 1.2, top, 'air', y0=F + 1)
    cyl(W, s, cx, cz, r - 1.2, F, 'stone_bricks', y0=F)
    for y in (F + 6, top):
        cyl(W, s, cx, cz, r - 1.2, y, 'spruce_planks', y0=y)
    an = anneau(cx, cz, r + 0.7)
    for X, Z in an:
        W.set(X, top - 1, Z, 'brick_slab[type=top]') if W.air(X, top - 1, Z) else None
        W.set(X, top, Z, BRQ)
        W.set(X, top + 1, Z, BRQ)
    cyl(W, s, cx, cz, r - 0.2, top + 3, 'air', y0=top + 1)
    for k, (X, Z) in enumerate(an):
        W.set(X, top + 2, Z, BRQ if k % 3 else 'air')
        W.set(X, top + 3, Z, BRQ)
    COUV[0] = [('waxed_exposed_cut_copper_slab', 5), ('granite_slab', 2)]
    cone(W, cx, cz, r + 1.2, top + 4, 1.5)
    COUV[0] = None


def porte4(V, g, n, nom, h):
    """petite tour-porte carree, passage de 4 blocs, toit de tuiles"""
    W, s, r = (V.W, V.S, V.r)
    gx, gz = g
    tt = (abs(n[1]), abs(n[0]))
    P = lambda a, b: (gx + n[0] * a + tt[0] * b, gz + n[1] * a + tt[1] * b)
    f = [k for k, v in DIRS.items() if v == n][0]
    fi = OPP[f]
    F = int(round(np.median([g_(s, *P(-k, b)) for k in (4, 5, 6) for b in (0, 1)])))
    h = max(math.floor(h), F + 7)
    top = h + 4
    for a in range(-2, 4):
        for b in range(-4, 6):
            x, z = P(a, b)
            gr = g_(s, x, z)
            W.fill(x, min(gr, F) + 1, z, x, top + 10, z, 'air')
            for y in range(min(gr, F) - 3, top + 1):
                W.set(x, y, z, RP.PIEB if y < F + 1 else BRQ if not (y in (h - 1,
                    top) and -1 <= a <= 2 and (-3 <= b <= 4)) else 'spruce_planks')
            if -1 <= a <= 2 and -3 <= b <= 4:
                W.fill(x, h, z, x, top - 1, z, 'air')
    for a in range(-2, 4):
        for b in range(-1, 3):
            x, z = P(a, b)
            hh = 5 if b in (0, 1) else 4
            W.fill(x, F + 1, z, x, F + hh, z, 'air')
            W.set(x, F, z, PAVE)
            s.T[z - Z0, x - X0] = F
            s.half[z - Z0, x - X0] = False
            s.pav[z - Z0, x - X0] = True
            if a in (-2, 3):
                W.set(x, F + hh + 1, z, 'mushroom_stem')
            if a == 2:
                W.set(x, F + hh, z, 'iron_bars')
        for b in (-2, 3):
            x, z = P(a, b)
            if a in (-2, 3):
                W.fill(x, F + 1, z, x, F + 4, z, 'mushroom_stem')
    # vantaux ouverts contre les jambages
    for sg, b in ((-1, -1), (1, 2)):
        for a in (-1, 0):
            x, z = P(a, b)
            for y in range(F + 1, F + 4):
                W.disp('dark_oak_planks', (x + 0.5 + tt[0] * sg * 0.42, y + 0.5,
                    z + 0.5 + tt[1] * sg * 0.42), (0.12 if tt[0] else 1, 1, 0.12 if tt[1] else 1), view=0.6)
    # chemin de ronde a travers la salle haute
    for b in (-4, 5):
        x, z = P(0, b)
        W.fill(x, h, z, x, h + 2, z, 'air')
    for b in (-2, 1, 4) if False else (-2, 3):
        for a in (3, -2):
            x, z = P(a, b)
            W.fill(x, h + 1, z, x, h + 2, z, 'air')
    x, z = P(1, -3)
    W.set(x, h, z, 'barrel[facing=up]')
    x, z = P(-1, 4)
    W.set(x, h, z, 'chest[facing=%s]' % f)
    x, z = P(0, 0)
    W.set(x, top - 1, z, 'lantern[hanging=true]')
    # machicoulis de brique
    for b in range(-3, 5):
        x, z = P(4, b)
        W.set(x, top - 1, z, f'brick_stairs[half=top,facing={fi}]')
        W.set(x, top, z, BRQ)
        W.set(x, top + 1, z, BRQ if b % 3 else 'granite_slab')
    p, q = (P(-2, -4), P(3, 5))
    x0, x1 = sorted((p[0], q[0]))
    z0, z1 = sorted((p[1], q[1]))
    COUV[0] = r.choice([[('waxed_exposed_cut_copper_slab', 5), ('granite_slab', 2)], [('brick_slab', 4),
        ('granite_slab', 2)]])
    toit(W, x0, z0, x1, z1, top + 1, 'x' if tt[0] else 'z', croupe=True, deb=0)
    COUV[0] = None
    for a, sg in ((-2, -1), (3, 1)):
        c = P(a, 0)
        c = (c[0] + 0.5 + tt[0] * 0.5 + n[0] * 0.56 * sg, c[1] + 0.5 + tt[1] * 0.5 + n[1] * 0.56 * sg)
        if nom:
            W.text((c[0], F + 6.75, c[1]), {'south': 0, 'north': 180, 'east': -90,
                'west': 90}[f if sg > 0 else fi], nom.upper(), 0.9, '#f4e6c2', 260)
        for b in (-2.6, 3.6):
            e = (gx + 0.5 + n[0] * a + tt[0] * b + n[0] * 0.6 * sg,
                gz + 0.5 + n[1] * a + tt[1] * b + n[1] * 0.6 * sg)
            W.disp('red_wool' if b < 0 else 'yellow_wool', (e[0], F + 5.4, e[1]),
                (0.8 if tt[0] else 0.06, 2.2, 0.8 if tt[1] else 0.06), view=0.8)
    return (F, P)


# rues charretieres
def chemin(V, a, b, larg):
    """plus court chemin large entre deux points, en suivant de preference les rues existantes"""
    s = V.S
    x0, z0, x1, z1 = ZB
    bl = (s.lab > 0) | s.lak | (s.T < 66)
    d = dist8m(bl, 4)[z0 - Z0:z1 - Z0, x0 - X0:x1 - X0]
    pv = s.pav[z0 - Z0:z1 - Z0, x0 - X0:x1 - X0]
    T = s.T[z0 - Z0:z1 - Z0, x0 - X0:x1 - X0]
    cout = np.where(d <= 1, 40.0, np.where(d == 2, 6.0, 1.6)) * np.where(pv, 0.55, 1.0)
    ok = (d > 0) & V.dedans[z0 - Z0:z1 - Z0, x0 - X0:x1 - X0]
    A = (a[1] - z0, a[0] - x0)
    B = (b[1] - z0, b[0] - x0)
    D = {A: 0.0}
    pr = {A: None}
    q = [(0.0, A)]
    while q:
        c, u = heapq.heappop(q)
        if u == B:
            break
        if c > D[u]:
            continue
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                v = (u[0] + i, u[1] + j)
                if (i or j) and 0 <= v[0] < ok.shape[0] and (0 <= v[1] < ok.shape[1]) and (ok[v] or v == B):
                    e = c + cout[v] * (1.414 if i and j else 1) * (1 + abs(int(T[v]) - int(T[u])) * 2)
                    if e < D.get(v, 1e+18):
                        D[v] = e
                        pr[v] = u
                        heapq.heappush(q, (e, v))
    if B not in pr:
        print('   pas de chemin', a, b)
        return []
    p = []
    u = B
    while u:
        p.append((u[1] + x0, u[0] + z0))
        u = pr[u]
    return p[::-1]


def voies(V, L):
    """L : (chemin, demi-largeur, materiau, niveau impose aux bouts) ; profil adouci, au plus un demi-bloc par case"""
    s, W = (V.S, V.W)
    Hc = np.full(s.T.shape, np.nan)
    dmin = np.full(s.T.shape, 99.0)
    mat = {}
    X, Z = np.meshgrid(np.arange(NX) + X0, np.arange(NZ) + Z0)
    H0 = s.T + 1.0 + s.half * 0.5
    for p, lg, m, (ha, hb) in L:
        if len(p) < 3:
            continue
        h = np.array([H0[z - Z0, x - X0] for x, z in p], float)
        w = min(13, len(p) // 2 * 2 - 1)
        h = np.convolve(np.pad(h, w // 2, mode='edge'), np.ones(w) / w, 'valid')
        if ha:
            h[:3] = ha
        if hb:
            h[-3:] = hb
        # pente limitee : enveloppe basse, puis raccord aux seuils imposes
        i = np.arange(len(h))
        e = np.abs(i[:, None] - i[None]) * 0.3
        h = (h[None] + e).min(1)
        if ha:
            h = np.maximum(h, ha - 0.3 * np.maximum(i - 2, 0))
        if hb:
            h = np.maximum(h, hb - 0.3 * np.maximum(len(h) - 3 - i, 0))
        for k, (x, z) in enumerate(p):
            j = slice(max(0, z - Z0 - 6), z - Z0 + 7)
            i = slice(max(0, x - X0 - 6), x - X0 + 7)
            d = np.hypot(X[j, i] - x, Z[j, i] - z)
            b = d < dmin[j, i]
            dmin[j, i] = np.where(b, d, dmin[j, i])
            Hc[j, i] = np.where(b, h[k], Hc[j, i])
        for x, z in p:
            mat[x, z] = (lg, m)
    coeur = np.zeros_like(s.pav)
    tb = {}
    for (x, z), (lg, m) in mat.items():
        for i in range(-3, 4):
            for j in range(-3, 4):
                if math.hypot(i, j) <= lg:
                    coeur[z + j - Z0, x + i - X0] = True
                    tb.setdefault((x + i, z + j), m)
    libre = (s.lab <= 0) & ~s.lak & ~getattr(s, 'murs', np.zeros_like(s.pav))
    coeur &= libre
    dom = libre & (dmin <= 5.5) & ~V.place
    dm = dist8m(s.lab > 0, 2)
    H = np.where(coeur, Hc, H0)
    H = np.where((dm <= 1) & (np.abs(H0 - H) > 1), (H + H0) / 2, H)
    H = laplace(np.where(dom, H, H0), coeur | (dm <= 1) | (dmin > 4.6), dom, 500)
    n, _ = niveler(V, dom, H)
    for (x, z), m in tb.items():
        if not coeur[z - Z0, x - X0] or V.place[z - Z0, x - X0]:
            continue
        g = int(s.T[z - Z0, x - X0])
        s.pav[z - Z0, x - X0] = True
        if m is PAVE and W.nm(x, g, z) in SOLS and (W.nm(x, g, z) not in ('coarse_dirt', 'packed_mud')):
            continue
        W.set(x, g, z, m)
        if not s.half[z - Z0, x - X0]:
            for y in (g + 1, g + 2, g + 3):
                if W.nm(x, y, z) != 'air':
                    W.set(x, y, z, 'air')
    V.coeur = getattr(V, 'coeur', np.zeros_like(coeur)) | coeur
    print('voies : cases', int(coeur.sum()), 'reprises', n)


# jardins a la place du pavage en trop
def jardins(V, m):
    W, s, r = (V.W, V.S, V.r)
    zz, xx = np.nonzero(m)
    n = max(6, len(zz) // 85)
    k = r.sample(range(len(zz)), min(n, len(zz)))
    sd = np.array([(zz[i], xx[i]) for i in k], float)
    sd += np.array([(r.uniform(-2, 2), r.uniform(-2, 2)) for _ in k])
    d = (zz[:, None] - sd[:, 0]) ** 2 + (xx[:, None] - sd[:, 1]) ** 2
    id_ = d.argmin(1)
    lot = np.full(m.shape, -1)
    lot[zz, xx] = id_
    ty = [r.choice(('potager', 'potager', 'verger', 'verger', 'pre', 'cour', 'fleurs')) for _ in k]
    hor = [r.random() < 0.5 for _ in k]
    clo = [r.choice(('haie', 'haie', 'claie', 'rien')) for _ in k]
    b_ = [0] * len(k)
    cu = [r.choice(('wheat[age=7]', 'carrots[age=7]', 'beetroots[age=3]', 'potatoes[age=7]')) for _ in k]
    nb = collections.Counter()
    dm = dist8m((s.lab > 0) | ~m, 2)
    for z, x in zip(zz.tolist(), xx.tolist()):
        wx, wz = (x + X0, z + Z0)
        g = int(s.T[z, x])
        i = int(lot[z, x])
        t = ty[i]
        y = g + 1
        s.pav[z, x] = False
        s.half[z, x] = False
        for u in range(y, y + 3):
            if W.gi(wx, u, wz) != 0 and W.nm(wx, u, wz) != 'air':
                W.set(wx, u, wz, 'air')
                W.BE.pop((wx, u, wz), None)
        W.set(wx, g - 1, wz, 'dirt')
        lim = any((0 <= lot[z + a, x + b] != i for a, b in ((0, 1), (1, 0))))
        bordR = lot[z, x + 1] < 0 or lot[z, x - 1] < 0 or lot[z + 1, x] < 0 or (lot[z - 1, x] < 0)
        if lim or bordR:
            W.set(wx, g, wz, 'grass_block' if r.random() < 0.7 else 'coarse_dirt')
            if lim and clo[i] != 'rien' and ((wx * 7 + wz * 5) % 19 > 3):
                W.set(wx, y, wz, ('oak_leaves' if (wx + wz) % 4 else 'azalea_leaves') + C.LV
                    if clo[i] == 'haie' else 'spruce_fence')
            elif r.random() < 0.3:
                W.set(wx, y, wz, r.choice(('short_grass', 'short_grass', 'fern', 'oxeye_daisy',
                    'dandelion')))
            nb['bord'] += 1
            continue
        u = wx if hor[i] else wz
        if t == 'potager':
            if u % 3 == 0:
                W.set(wx, g, wz, 'coarse_dirt')
            else:
                W.set(wx, g, wz, 'farmland[moisture=7]')
                W.set(wx, y, wz, cu[i] if u // 3 % 2 else 'wheat[age=6]')
        elif t == 'cour':
            W.set(wx, g, wz, r.choice(('packed_mud', 'coarse_dirt', 'coarse_dirt', 'gravel', 'dirt_path')))
            if r.random() < 0.02:
                W.set(wx, y, wz, r.choice(('hay_block', 'barrel[facing=up]', 'composter[level=5]',
                    'hay_block[axis=x]')))
        else:
            W.set(wx, g, wz, 'grass_block')
            q = r.random()
            if t == 'fleurs' and q < 0.42:
                W.set(wx, y, wz, r.choice(('poppy', 'cornflower', 'allium', 'oxeye_daisy', 'azure_bluet',
                    'dandelion', 'lily_of_the_valley')))
            elif q < 0.34:
                W.set(wx, y, wz, 'short_grass')
            elif q < 0.38:
                W.set(wx, y, wz, r.choice(('oxeye_daisy', 'dandelion', 'poppy')))
            if t == 'verger' and wx % 5 == 2 and (wz % 5 == 1) and (dm[z, x] > 1) and (W.gi(wx, y + 3,
                wz) == 0):
                W.set(wx, y, wz, 'air')
                C.arb(W, wx, y, wz, 'fruit', r)
            if t == 'pre' and b_[i] < 3 and (r.random() < 0.05) and (dm[z, x] > 1):
                W.set(wx, y, wz, 'air')
                C.bete(W, wx + 0.5, y, wz + 0.5, r.choice(('sheep', 'goat', 'chicken', 'cow', 'chicken')),
                    r)
                b_[i] += 1
                V.occ.add((wx, wz))
        nb[t] += 1
    s.jardin |= m
    print('jardins : cases', len(zz), 'parcelles', len(k), dict(nb))


# tout
def volees(V, p, tours):
    """abscisses ou un petit escalier tient entre le mur et les maisons, une tous les 60 blocs environ"""
    s = V.S
    ws, wt, L = line(p, 5)
    ok = (np.abs(wt) < 100000000.0) & (wt > 1.5) & (wt <= 2.9)
    dm = dist8m(s.lab > 0, 3)
    bon = []
    for v in range(2, int(L) - 22):
        c = ok & (ws >= v + 8) & (ws <= v + 17)
        if c.sum() >= 9 and (dm[c] > 2).all() and (not s.lak[c].any()) and all((abs(v + 12 - u) > 11 for u,
            _ in tours)) and (not bon or v - bon[-1] >= 60):
            bon.append(v)
    return bon


def portes_(V):
    """cases des portes de maison"""
    W = V.W
    k = [i for i, (n, p) in enumerate(W.pal) if n.endswith('_door') and p.get('half') == 'lower']
    return np.isin(W.a, k).any(0)


def chaussee(V):
    """entre les deux maisons du bord de l'eau : un bout de courtine perce d'une poterne vers la chaussee du moulin"""
    W, s = (V.W, V.S)
    F = int(round(np.median([g_(s, x, 195) for x in (666, 667, 668)])))
    for x in (666, 667, 668):
        for z in (197, 198):
            g = g_(s, x, z)
            W.fill(x, g + 1, z, x, F + 9, z, 'air')
            for y in range(min(g, F) - 2, F + 6):
                W.set(x, y, z, RP.PIEB if y < F + 1 else BRQ)
            s.T[z - Z0, x - X0] = F
            s.half[z - Z0, x - X0] = False
        if x != 667:
            W.set(x, F + 6, 198, BRQ)
            W.set(x, F + 7, 198, 'granite_slab')
    for z in (197, 198):
        W.fill(667, F + 1, z, 667, F + 2, z, 'air')
        W.set(667, F, z, 'cobblestone')
    for h, y in (('lower', F + 1), ('upper', F + 2)):
        W.set(667, y, 197, f'spruce_door[facing=south,half={h},hinge=left,open=false]')
    # marches jusqu'a la berge
    for z in range(199, 203):
        g = g_(s, 667, z)
        if g >= F or s.lak[z - Z0, 667 - X0]:
            continue
        h = max(g, F - (z - 198))
        for y in range(g, h + 1):
            W.set(667, y, z, 'cobblestone')
        W.fill(667, h + 1, z, 667, h + 3, z, 'air')
        s.T[z - Z0, 667 - X0] = h


def seuils(V):
    """devant chaque porte : sol au niveau du seuil, puis au plus un demi-bloc par case jusqu'au terrain"""
    W, s = (V.W, V.S)
    H0 = s.T + 1.0 + s.half * 0.5
    H = H0.copy()
    dom = np.zeros_like(s.pav)
    n = 0
    k = [i for i, (q, p) in enumerate(W.pal) if q.endswith('_door') and p.get('half') == 'lower']
    zb = zone(V)
    zb[432 - Z0:515 - Z0, 450 - X0:569 - X0] = True
    for y, z, x in np.argwhere(np.isin(W.a, k) & zb[None]).tolist():
        Y = y + Y0
        if abs(Y - H0[z, x]) > 9:
            continue
        ax = W.pal[W.a[y, z, x]][1]['facing']
        d = DIRS[ax]
        for sg in (1, -1):
            dx, dz = (d[0] * sg, d[1] * sg)
            if s.lab[z + dz, x + dx] > 0 or (s.murs[z + dz, x + dx] and s.lab[z, x] <= 0) or abs(H0[z + dz,
                x + dx] - Y) > 5:
                continue
            if W.solid(x + dx + X0, Y + 1, z + dz + Z0) and H0[z + dz, x + dx] < Y - 1:
                continue
            h = float(Y)
            f = 0
            for i in range(1, 12):
                cx, cz = (x + dx * i, z + dz * i)
                if not (0 <= cx < NX and 0 <= cz < NZ) or s.lab[cz, cx] > 0 or s.murs[cz, cx] or s.lak[cz,
                    cx]:
                    break
                v = min(H[cz, cx], h + (0 if i == 1 else 0.5))
                v = max(v, h - (1.0 if i == 1 else 0.5)) if v < h - 1 else v
                if v == H[cz, cx] and i > 1:
                    break
                for b in (-1, 0, 1):
                    a, c = (cx + abs(dz) * b, cz + abs(dx) * b)
                    if s.lab[c, a] > 0 or s.murs[c, a] or s.lak[c, a]:
                        continue
                    if b and abs(H[c, a] - v) <= 0.5:
                        continue
                    if v != H[c, a]:
                        H[c, a] = v
                        dom[c, a] = True
                        f = 1
                h = v
            n += f
    m, _ = niveler(V, dom, H)
    c = 0
    cu = [i for i, (q, _) in enumerate(W.pal) if q[10:] in ('wheat', 'carrots', 'beetroots', 'potatoes')]
    ld = [i for i, (q, _) in enumerate(W.pal) if q == 'minecraft:farmland']
    b = np.isin(W.a[1:], cu) & ~np.isin(W.a[:-1], ld)
    c = int(b.sum())
    W.a[1:][b] = 0
    print('seuils repris', n, 'cases', m, '| cultures sans terre', c)


def rive(V):
    RP.HP = 3
    W, s, r = (V.W, V.S, V.r)
    nettoyer(V)
    (R1, R2), RO = rives(V)
    loop = LAND + R1[1:] + [(677, 201), (668, 201), (657, 201)] + R2 + RO
    RE = R1 + R2
    im = Image.new('1', (NX, NZ))
    ImageDraw.Draw(im).polygon([(x - X0, z - Z0) for x, z in loop], fill=1)
    V.dedans = np.array(im)
    print('front de riviere est', RE, '\n   ouest', RO)
    tete_pont(V)
    # portes : position sur le trace, ouverture reservee
    L = RP.longueur(LAND)
    s.trou = np.zeros_like(s.pav)
    pos = []
    for nom, g, n in PORTES:
        u = min(range(int(L) + 1), key=lambda u: math.hypot(RP.pt(LAND, u)[0] - 0.5 - g[0], RP.pt(LAND,
            u)[1] - 0.5 - g[1]))
        pos.append(u)
        tt = (abs(n[1]), abs(n[0]))
        for a in range(-9, 10):
            for b in range(-4, 6):
                x, z = (g[0] + n[0] * a + tt[0] * b, g[1] + n[1] * a + tt[1] * b)
                s.trou[z - Z0, x - X0] = abs(a) < 4 or (-1 <= b <= 2 and a < 0)
    T_ = [(3, 0)]
    u = 40
    i = 1
    while u < L - 20:
        if all((abs(u - p) > 17 for p in pos)):
            T_.append((u, i))
            u += 52
            i += 1
        else:
            u += 3
    T_.append((L - 3, 2))
    _, _, _, lev, Y = batir(V, LAND, 6.0, T_, [u if u + 30 < L else u - 36 for u in pos])
    s.trou[:] = False
    info = []
    for (nom, g, n), u in zip(PORTES, pos):
        F, P = porte4(V, g, n, nom, Y[u])
        info.append((F, P, g, n))
        print('   porte', nom or 'poterne', g, 'sol', F)
    # front de riviere, plus bas : le chemin de ronde domine les jardins de 2 blocs
    for p in (R1, R2, RO):
        l = RP.longueur(p)
        t = [(v, k) for k, v in enumerate(range(48, int(l) - 34, 58))]
        batir(V, p, 2.2, t, volees(V, p, t), True)
    chaussee(V)
    # tours d'angle rebaties en dernier : le mur de rive vient buter dessus sans les ouvrir
    for u, g in ((3, 0), (L - 3, 2)):
        x, z, dr = RP.pt(LAND, u)
        i = min(int(u), len(lev) - 1)
        RP.tour(W, s, x, z, dr, math.floor(Y[i]), int(round(lev[i])), g)
    for t in (6.6, -6.6):
        c = PO.P(1.2, t)
        tour_fine(V, c[0], c[1], 2.7, 77, 86)
    murs = np.zeros_like(s.pav)
    for p in (LAND, R1, R2, RO):
        _, wt, _ = line(p, 4)
        murs |= (np.abs(wt) < 100000000.0) & (wt > -2.9) & (wt < 1.6)
    for F, P, g, n in info:
        for a in range(-2, 5):
            for b in range(-4, 6):
                x, z = P(a, b)
                murs[z - Z0, x - X0] = not -1 <= b <= 2
    s.murs = murs
    # rues : de chaque porte au pont
    tete = PO.P(-9, 0)
    tete = (int(tete[0]), int(tete[1]))
    vo = []
    for F, P, g, n in info:
        a = P(-3, 0)
        p = chemin(V, a, tete, 2.3)
        vo.append((p, 2.3, PAVE, (F + 1.0, None)))
        V.pris.update(((x + i, z + j) for x, z in p for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0, 1, 2)))
    V.rues = [v[0] for v in vo]
    voies(V, vo)
    V.info = info


def parterre(V):
    s, W = (V.S, V.W)
    zz, xx = np.mgrid[0:NZ, 0:NX]
    nm = np.array([n[10:] for n, _ in W.pal])
    top = nm[W.a[np.clip(s.T - Y0, 0, NY - 1), zz, xx]]
    D = np.load(SP + '/ville/ville.npz')
    PV = np.isin(top, ['cobblestone', 'andesite', 'stone', 'gravel', 'tuff', 'mossy_cobblestone',
        'polished_andesite', 'packed_mud', 'coarse_dirt', 'stone_bricks'])
    dm = dist8m(s.lab > 0, 2)
    garde = dist8m(D['pav'] | V.coeur | V.place, 2) <= 1
    ex = zone(V) & V.dedans & PV & ~garde & (s.lab <= 0) & ~s.lak & ~s.murs & (s.T > 67)
    jm = ex & (dm > 1)
    # lanieres trop etroites : terre battue
    o = jm.copy()
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        o &= dec(jm, a, b, False)
    j2 = dist8m(o, 1) <= 1
    j2 &= jm
    reste = ex & ~j2
    for z, x in zip(*np.nonzero(reste)):
        wx, wz = (int(x) + X0, int(z) + Z0)
        g = int(s.T[z, x])
        W.set(wx, g, wz, TERRE)
        s.pav[z, x] = False
        if s.half[z, x]:
            W.set(wx, g + 1, wz, 'air')
            s.half[z, x] = False
        if W.gi(wx, g + 1, wz) != 0 and W.nm(wx, g, wz) == 'dirt_path':
            W.set(wx, g, wz, 'coarse_dirt')
    jardins(V, j2)


def abords(V):
    """hors les murs : bande degagee, chemins jusqu'aux portes, lisieres"""
    W, s, r = (V.W, V.S, V.r)
    _, wt, _ = line(LAND, 14)
    ok = np.abs(wt) < 100000000.0
    b = ok & (wt < -1.4) & (wt > -11) & (s.lab <= 0) & ~s.lak & ~s.murs
    n = 0
    veg = lambda k: k.endswith(('leaves', '_log', '_fence')) or k in ('wheat', 'carrots', 'beetroots',
        'potatoes', 'tall_grass', 'vine', 'hay_block', 'sweet_berry_bush', 'dandelion')
    oter(V, lambda x, y, z: 0 <= math.floor(z) - Z0 < NZ and 0 <= math.floor(x) - X0 < NX
        and bool(b[math.floor(z) - Z0, math.floor(x) - X0]) and (y < 104), None)
    pile = []
    for z, x in zip(*np.nonzero(b)):
        wx, wz = (int(x) + X0, int(z) + Z0)
        g = int(s.T[z, x])
        for y in range(g + 1, g + 16):
            k = W.nm(wx, y, wz)
            if k != 'air' and veg(k):
                if k.endswith('_log'):
                    pile.append((wx, y, wz))
                W.set(wx, y, wz, 'air')
                n += 1
        if W.nm(wx, g, wz) in ('farmland', 'dirt_path', 'coarse_dirt', 'dirt'):
            W.set(wx, g, wz, 'grass_block')
    # feuillages restes en l'air
    vu = set()
    for x, y, z in pile:
        for i in range(-4, 5):
            for j in range(-4, 5):
                for k in range(-1, 5):
                    c = (x + i, y + k, z + j)
                    if c not in vu and W.nm(*c).endswith('leaves') and (math.hypot(i,
                        j) < 4.3) and (not any((W.nm(c[0] + a, q, c[2] + e).endswith('_log') for a in (-2,
                        -1, 0, 1, 2) for e in (-2, -1, 0, 1, 2) for q in (y, y + 1)))):
                        vu.add(c)
                        W.set(*c, 'air')
    # chemins : du seuil au chemin existant
    vo = []
    for F, P, g, n_ in V.info:
        a = P(4, 0)
        rd = np.argwhere(s.road & ~V.dedans & zone(V) & ~s.murs)
        rd = [(int(x) + X0, int(z) + Z0) for z, x in rd]
        d = lambda c: math.hypot(c[0] - a[0], c[1] - a[1])
        c = [q for q in rd if 15 <= d(q) <= 24 and (q[0] - a[0]) * n_[0] + (q[1] - a[1]) * n_[1] > 8]
        c = min(c, key=lambda q: abs(d(q) - 20) + math.hypot(*[q[i] - a[i] - n_[i] * 20 for i in (0,
            1)]) * 0.4) if c else (a[0] + n_[0] * 18, a[1] + n_[1] * 18)
        m = (a[0] + n_[0] * 8, a[1] + n_[1] * 8)
        p = []
        for u, v in ((a, m), (m, c)):
            l = int(math.dist(u, v) * 1.5) + 1
            p += [(round(u[0] + (v[0] - u[0]) * k / l),
                round(u[1] + (v[1] - u[1]) * k / l)) for k in range(l)]
        vo.append((p, 2.2, [('dirt_path', 44), ('gravel', 18), ('coarse_dirt', 24), ('cobblestone', 10),
            ('packed_mud', 8)], (F + 1.0, None)))
        print('   chemin', a, '->', c)
    dd = V.dedans.copy()
    voies(V, vo)
    s.road |= V.coeur & ~V.dedans
    print('abords : vegetation degagee', n, 'feuilles en l air', len(vu))
    # lisieres douces, seulement dans l'emprise et hors des ouvrages
    old = W.a.copy()
    sv = s.mon.copy()
    s.mon = s.mon | s.murs
    lisieres.fondre(W, s, 11)
    s.mon = sv
    zb = zone(V) & ~s.murs & (dist8m(b | s.jardin & False | V.coeur & ~V.place | s.pav & V.dedans,
        4) <= 4) & ~V.place
    W.a = np.where(zb[None], W.a, old).astype(old.dtype)


# vie
def guirl(V, p, pas=11, ymin=5):
    """fanions d'une facade a l'autre le long d'une rue"""
    W = V.W
    n = 0
    der = None
    for x, z in p:
        if der and math.dist(der, (x, z)) < pas:
            continue
        g = V.g(x, z)
        c = (x + 0.5, z + 0.5)
        best = None
        for y in (g + ymin, g + ymin + 1, g + ymin + 2):
            for an in np.arange(0, math.pi, 0.26):
                k, q = (math.cos(an), math.sin(an))
                h = []
                for sg in (-1, 1):
                    d = 1.0
                    while d < 16 and W.gi(math.floor(c[0] + sg * k * d), y,
                        math.floor(c[1] + sg * q * d)) == 0:
                        d += 0.5
                    if d >= 16 or not W.solid(math.floor(c[0] + sg * k * d), y,
                        math.floor(c[1] + sg * q * d)) or 'leaves' in W.nm(math.floor(c[0] + sg * k * d), y,
                        math.floor(c[1] + sg * q * d)):
                        break
                    h.append(d - 0.45)
                if len(h) == 2 and 4 <= sum(h) <= 20 and (best is None or sum(h) < best[0]):
                    P_ = (c[0] - k * h[0], y + 0.55, c[1] - q * h[0])
                    Q_ = (c[0] + k * h[1], y + 0.55, c[1] + q * h[1])
                    if passe(W, P_, Q_):
                        best = (sum(h), P_, Q_)
        if best:
            V.fanions(best[1], best[2])
            n += 1
            der = (x, z)
    return n


def animer4(V):
    import charrette as CH
    W, s, r = (V.W, V.S, V.r)
    nb = len(W.E)
    V.coul = []
    sx = lambda x, z: s.S[z - Z0, x - X0]
    s.half &= s.pav
    V.D = carte_dist(V)
    V.d = lambda x, z: int(V.D[z - Z0, x - X0]) if 0 <= x - X0 < NX and 0 <= z - Z0 < NZ else 0
    H = CH.carte(W, (553, 79, 440), 440, 100, 720, 530)
    ok = CH.large(H, 1)
    rail = []
    for a, b in (((457, 515), (553, 440)), ((553, 440), (556, 427)), ((500, 312), (475, 255)),
        ((486, 280), (466, 270)), ((486, 280), (504, 262))):
        p, _ = CH.trajet(ok, a, b)
        if p:
            rail += p
        else:
            print('   couloir ferme', a, b, _)
    for p in V.rues:
        rail += [c for c in p]
    V.rail = rail
    V.pris.update(((x + i, z + j) for x, z in rail for i in (-1, 0, 1) for j in (-1, 0, 1)))
    lane = CH.trajet(ok, (457, 515), (553, 440))[0] or []
    n = (garnir(V, 533, 449, 10, (arbre_banc,), 9, 1.1), garnir(V, 519, 460, 6, (), 3, 0.8),
        garnir(V, 546, 447, 8, (), 4, 1.0))
    n += (garnir(V, 466, 268, 8, (puits_couvert, arbre_banc), 7, 1.1), garnir(V, 497, 266, 7,
        (petite_croix, borne), 5, 1.0))
    # le long de la rue du rempart : etals adosses, badauds
    k = 0
    for x, z in lane[8:-14:7]:
        for _ in range(30):
            a, b = (x + r.randint(-4, 4), z + r.randint(-4, 4))
            if (a, b) in V.pris or V.d(a, b) < 1:
                continue
            u = r.random()
            kd, pf = r.choice(MARCH)
            if tas(V, a, b) if u < 0.3 else au_sol(V, a + 0.5, b + 0.5, r.random() * 6.28, kd,
                pf) if u < 0.55 else quidam(V, a + 0.5, b + 0.5, x + 0.5, z + 0.5):
                k += 1
                break
    g = guirl(V, lane[6:], 12)
    # gardes aux portes, voyageurs sur les chemins, charrettes
    for F, P, q, nn in V.info:
        for b in (-1.4, 3.4) if False else (-1, 2):
            x, z = P(-4, b)
            V.pris.discard((x, z))
            quidam(V, x + 0.5, z + 0.5, *[c + 0.5 for c in P(9, b)], prof='weaponsmith')
        for a in (9, 13):
            x, z = P(a, r.choice((-1, 2)))
            y = int(s.T[z - Z0, x - X0]) + 1
            if W.gi(x, y, z) == 0 and W.gi(x, y + 1, z) == 0:
                V.gens(x + 0.5, y, z + 0.5, V.vers(x, z, *P(0, 0)), r.choice(METIER))
    x, z = V.info[0][1](12, 0)
    y = int(s.T[z - Z0, x - X0]) + 1
    C.chariot(W, x + 0.5, y, z + 2.2, math.pi / 2)
    C.bete(W, x + 3.4, y, z + 2.2, 'donkey', r)
    # rues de la rive droite
    for p in V.rues:
        for x, z in p[10::13]:
            for _ in range(20):
                a, b = (x + r.uniform(-2.6, 2.6), z + r.uniform(-2.6, 2.6))
                c = (math.floor(a), math.floor(b))
                if math.hypot(a - x - 0.5, b - z - 0.5) > 1.4 and quidam(V, a, b, x + 0.5, z + 0.5,
                    enfant=r.random() < 0.15):
                    k += 1
                    break
        g += guirl(V, p[6:], 26)
    print('vie : placettes', n, 'le long des rues', k, 'guirlandes', g, 'entites ajoutees', len(W.E) - nb)
