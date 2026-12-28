"""Porte du Tarn, rue du rempart et rampe du pont : retouches appliquées à un monde déjà écrit, le reste est conservé."""
import sys, os, pickle, time
from animation import *
import animation as AN, rempart as RP, pont as PO, toits, kit
from lecture import ouvre, libre_, dem
from plan import line, WALL_N, GATES, BDP
from PIL import Image, ImageDraw
import vie
SRC = SP + '/retouches/base'


class S_:
    pass


def contexte():
    W = ouvre(SRC)
    D = np.load(SP + '/ville/ville.npz')
    P = np.load(SP + '/geo/plan.npz')
    s = S_()
    for k in ('T', 'pav', 'road', 'lak', 'town', 'castel', 'bout', 'wt', 'moat', 'mon', 'lab'):
        setattr(s, k, D[k].copy())
    for k in ('ws', 'wns', 'wnt'):
        setattr(s, k, P[k])
    s.T = s.T.astype(int)
    s.S = s.T + 1.0
    nm = np.array([n[10:] for n, _ in W.pal])
    sl = np.array([n.endswith('_slab') and p.get('type') == 'bottom' for n, p in W.pal])
    zz, xx = np.mgrid[0:NZ, 0:NX]
    s.half = sl[W.a[np.clip(s.T + 1 - Y0, 0, NY - 1), zz, xx]] & s.pav
    s.jardin = np.zeros_like(s.pav)
    V = vie.Vie(W, s, None, random.Random(1492))
    V.occ = set()
    V.eaux = []
    V.fait = []
    V.po = []
    for e in W.E:
        p = [float(v) for v in e['Pos']]
        (V.occ if e['id'][10:] in FIGES else V.pris).add((math.floor(p[0]), math.floor(p[2])))
    V.neufs = len(W.E)
    return V


SOLS = ('cobblestone', 'stone', 'andesite', 'mossy_cobblestone', 'gravel', 'tuff', 'coarse_dirt',
    'packed_mud', 'polished_andesite', 'stone_bricks', 'smooth_stone')
PAVE = [('cobblestone', 50), ('stone', 14), ('andesite', 18), ('mossy_cobblestone', 10), ('gravel', 5),
    ('tuff', 3)]


def oter(V, f, quoi=('block_display', 'text_display', 'item_display')):
    """retire des entites (jamais celles que l'on vient d'ajouter)"""
    W = V.W
    n = len(W.E)
    W.E = [e for e in W.E if not ((quoi is None or e['id'][10:] in quoi)
        and f(*[float(v) for v in e['Pos']]))]
    return n - len(W.E)


def dist8m(m, n):
    d = np.where(m, 0, n + 1)
    c = m.copy()
    for k in range(1, n + 1):
        q = c.copy()
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                if i or j:
                    q |= dec(c, i, j, False)
        d[q & ~c] = k
        c = q
    return d


def laplace(H, fixe, dom, n=1500):
    """surface la plus douce qui passe par les cases fixes"""
    A = H.astype(float).copy()
    zz, xx = np.nonzero(dom)
    b = (slice(max(1, zz.min() - 1), zz.max() + 2), slice(max(1, xx.min() - 1), xx.max() + 2))
    a = A[b]
    d = dom[b]
    lib_ = d & ~fixe[b]
    for _ in range(n):
        q = np.zeros_like(a)
        c = np.zeros_like(a)
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q += dec(np.where(d, a, 0), i, j, 0)
            c += dec(d.astype(float), i, j, 0)
        a = np.where(lib_, q / np.maximum(c, 1), a)
    A[b] = a
    return A


def niveler(V, dom, H, garder=lambda x, z: False):
    """H = hauteur de marche voulue ; la rue garde sa matiere, le vide est rempli, les objets du sol sont retires la ou le sol bouge"""
    W, s = (V.W, V.S)
    fr = H - np.floor(H)
    C = np.where((fr > 0.33) & (fr < 0.67), np.floor(H) + 0.5, np.floor(H + 0.5))
    n = 0
    zz, xx = np.nonzero(dom)
    bouge = np.zeros_like(dom)
    for z, x in zip(zz.tolist(), xx.tolist()):
        wx, wz = (x + X0, z + Z0)
        g = int(s.T[z, x])
        h0 = g + 1 + (0.5 if s.half[z, x] else 0)
        h1 = float(C[z, x])
        if h1 == h0 or garder(wx, wz):
            continue
        demi = h1 % 1 > 0
        y1 = int(math.floor(h1)) - 1
        old = W.get(wx, g, wz)
        m = old if old[0][10:] in SOLS else None
        # objets poses
        for y in range(g + 1, max(g, y1) + 9):
            k = W.nm(wx, y, wz)
            if k == 'air':
                if y > max(g + 1, y1 + 3):
                    break
                continue
            if y > y1 + 4 and (not k.endswith(('_log', '_fence', '_wall', 'lantern'))):
                break
            W.set(wx, y, wz, 'air')
            W.BE.pop((wx, y, wz), None)
        # sol abaisse : l'ancien dessus disparait
        for y in range(y1 + 1, g + 1):
            W.set(wx, y, wz, 'air')
            W.BE.pop((wx, y, wz), None)
        for y in range(min(g, y1) - 1, y1):
            W.set(wx, y, wz, 'stone' if y < y1 - 2 else 'dirt')
        W.set(wx, y1, wz, m or PAVE)
        if demi:
            W.set(wx, y1 + 1, wz, {'andesite': 'andesite_slab',
                'mossy_cobblestone': 'mossy_cobblestone_slab', 'stone': 'stone_slab'}.get(W.nm(wx, y1, wz),
                'cobblestone_slab'))
        s.T[z, x] = y1
        s.half[z, x] = demi
        s.pav[z, x] = True
        bouge[z, x] = abs(h1 - h0) >= 1
        n += 1
    s.S = s.T + 1.0
    return (n, bouge)


# 1. fontaine de la rue de la Berbie
def fontaine(V):
    W, s = (V.W, V.S)
    x, z = (454, 587)
    F = 91
    c = (x + 0.5, z + 0.5)
    k = oter(V, lambda a, b, d: math.hypot(a - c[0], d - c[1]) < 3.4 and F - 0.5 < b < F + 7)
    zz, xx = np.mgrid[z - 4:z + 5, x - 4:x + 5]
    for a in range(x - 4, x + 5):
        for b in range(z - 4, z + 5):
            i, j = (abs(a - x), abs(b - z))
            if i + j >= 7 or max(i, j) > 3:
                continue
            for y in range(F + 1, F + 5):
                if W.nm(a, y, b) in ('water', 'mushroom_stem', 'stone_bricks', 'stone_brick_wall',
                    'calcite_pillar', 'polished_calcite_bricks', 'polished_calcite', 'stone_brick_slab'):
                    W.set(a, y, b, 'air')
            W.set(a, F - 1, b, 'dirt')
            W.set(a, F, b, PAVE)
            s.T[b - Z0, a - X0] = F
            s.half[b - Z0, a - X0] = False
            V.pris.discard((a, b))
    # le cercle de badauds regardait la fontaine : il se tourne vers la rue
    r = V.r
    for e in W.E:
        p = [float(v) for v in e['Pos']]
        if e['id'][10:] == 'villager' and math.hypot(p[0] - c[0], p[2] - c[1]) < 4.6:
            e['Rotation'] = [float(r.random() * 360), 0.0]
    print('fontaine : objets retires', k)


# 2. rue du rempart, de la Berbie a la porte du Tarn
QP = [0, 8, 24, 36, 48, 60, 68, 76, 84, 96, 140]
LP = [87, 86, 85, 84, 83, 82, 81.2, 80.4, 79.7, 79, 79]


def rue(V):
    W, s = (V.W, V.S)
    wn, wt = (s.wns, s.wnt)
    lab = s.lab
    X, Z = np.meshgrid(np.arange(NX) + X0, np.arange(NZ) + Z0)
    ok = np.abs(wt) < 100000000.0
    q = np.where(ok, wn, 0)
    boite = (X >= 450) & (X <= 568) & (Z >= 432) & (Z <= 514)
    # tours : la base ne mord plus sur la chaussee
    for u in (26, 82):
        tour_rasee(V, u)
    dur = np.zeros_like(boite)
    zz, xx = np.nonzero(boite)
    for z, x in zip(zz.tolist(), xx.tolist()):
        g = int(s.T[z, x])
        n1, n2 = (W.nm(x + X0, g + 1, z + Z0), W.nm(x + X0, g + 3, z + Z0))
        dur[z, x] = n1 in ('bricks', 'granite', 'mud_bricks', 'stone_bricks') and n2 in ('bricks',
            'granite', 'mud_bricks', 'stone_bricks')
    cote = ok & (wt > 1.45) | ~ok & (Z > 452) | (X > 548) & (Z >= 433)
    dom = boite & cote & (lab <= 0) & ~s.lak & ~((wt < 1.45) & ok & (X < 548)) & (~dur | (wt < 3.0) & ok
        & (q > 86) & (q < 112))
    # le petit jardin clos garde son sol
    jar = np.zeros_like(dom)
    jar[490 - Z0:501 - Z0, 476 - X0:483 - X0] = True
    jar[495 - Z0:501 - Z0, 474 - X0:476 - X0] = True
    dom &= ~(jar & ~s.pav)
    H0 = s.T + 1.0 + s.half * 0.5
    L = np.interp(q, QP, LP) + 1
    dm = dist8m((lab > 0) & boite, 3)
    # composante reliee a la rue
    c = np.zeros_like(dom)
    c[int(505 - Z0), int(462 - X0)] = True
    for _ in range(400):
        n = c.copy()
        n[1:] |= c[:-1]
        n[:-1] |= c[1:]
        n[:, 1:] |= c[:, :-1]
        n[:, :-1] |= c[:, 1:]
        n &= dom
        if (n == c).all():
            break
        c = n
    dom = c
    pied = ok & (wt > 1.45) & ((wt < 5.2) | (X >= 470) & (X < 476) & (Z >= 484) & (Z < 495))
    fixe = (dm <= 1) | pied & (X < 556) | ~boite | ok & (wt > 17) | ~ok | (Z >= 512) | (q < 2)
    H = np.where(pied & (X < 556) & (q >= 2), L, H0)
    H = np.where((dm <= 1) & pied & (H0 - L > 1), (H0 + L) / 2, H)
    coin = dom & (X >= 476) & (X <= 483) & (Z >= 484) & (Z <= 488) & (wt > 1.45)
    H = np.where(coin, 85.0, H)
    fixe = fixe | coin
    H = laplace(np.where(dom, H, H0), fixe, dom)
    # objets de la zone remuee : tout est retire puis la rue est rehabillee
    vif = dom & (np.abs(H - H0) >= 0.8)
    v2 = dist8m(vif, 1) <= 1
    f = lambda x, y, z: 0 <= math.floor(z) - Z0 < NZ and 0 <= math.floor(x) - X0 < NX and bool(
        v2[math.floor(z) - Z0, math.floor(x) - X0]) and (s.T[math.floor(z) - Z0,
        math.floor(x) - X0] - 1 < y < max(s.T[math.floor(z) - Z0, math.floor(x) - X0] + 9, 86))
    k = oter(V, f, None)
    n, b = niveler(V, dom, H)
    print('rue : cases reprises', n, 'dont', int(b.sum()), 'd un bloc ou plus ; objets retires', k)
    # muret qui etranglait le haut de la rue
    for z in (510, 511):
        W.set(456, 87, z, W.get(457, 87, z))
        W.set(456, 86, z, 'cobblestone')
        W.fill(456, 88, z, 456, 93, z, 'air')
        s.T[z - Z0, 456 - X0] = 86
        s.half[z - Z0, 456 - X0] = s.half[z - Z0, 457 - X0]
        s.pav[z - Z0, 456 - X0] = True
    # niche au pied du mur : le chemin de ronde reste au-dessus
    for x, z in ((456, 507), (457, 507), (456, 508), (456, 509)):
        W.set(x, 86, z, PAVE)
        W.fill(x, 87, z, x, 90, z, 'air')
        W.set(x, 91, z, 'stone_bricks')
        s.T[z - Z0, x - X0] = 86
        s.half[z - Z0, x - X0] = False
        s.pav[z - Z0, x - X0] = True
    W.set(457, 87, 509, 'air') if W.nm(457, 87, 509) == 'barrel' else None
    W.BE.pop((457, 87, 509), None)
    # galerie d'un bloc au pied du rempart, sous le chemin de ronde, la ou la rue se resserre
    tx, tz, td = RP.pt(WALL_N, 26)
    tn = (td[1], -td[0])
    tc = (tx + tn[0] * 1.6, tz + tn[1] * 1.6)
    n = 0
    for z, x in zip(*np.nonzero(ok & (wt > 0.35) & (wt <= 1.75) & (q > 2) & (q < 60) & (lab <= 0))):
        wx, wz = (int(x) + X0, int(z) + Z0)
        lv = int(round(float(np.interp(q[z, x], QP, LP))))
        if math.hypot(wx + 0.5 - tc[0], wz + 0.5 - tc[1]) < 4.7 or W.gi(wx, lv + 2, wz) == 0:
            continue
        W.set(wx, lv, wz, PAVE)
        W.fill(wx, lv + 1, wz, wx, lv + 4, wz, 'air')
        if W.gi(wx, lv + 5, wz) != 0:
            W.set(wx, lv + 5, wz, 'stone_bricks')
        s.T[z, x] = lv
        s.half[z, x] = False
        s.pav[z, x] = True
        n += 1
    print('galerie au pied du rempart : cases', n)
    V.domrue = dom
    V.vif = v2 & dom


def tour_rasee(V, u):
    W, s = (V.W, V.S)
    x, z, d = RP.pt(WALL_N, u)
    n = (d[1], -d[0])
    cx, cz = (x + n[0] * 1.6, z + n[1] * 1.6)
    L = int(round(np.interp(u, QP, LP)))
    e = (1 if -n[0] > 0 else -1, 0) if abs(n[0]) > abs(n[1]) else (0, 1 if -n[1] > 0 else -1)
    a, b = (math.floor(cx), math.floor(cz))
    k = 0
    for X in range(math.floor(cx - 6), math.ceil(cx + 7)):
        for Z in range(math.floor(cz - 6), math.ceil(cz + 7)):
            # t : vers la ville
            q = math.hypot(X + 0.5 - cx, Z + 0.5 - cz)
            t = -((X + 0.5 - x) * n[0] + (Z + 0.5 - z) * n[1])
            if q > 5.6:
                continue
            # la premiere tour est ouverte a la gorge
            if t > (1.95 if u != 26 else -0.6):
                for y in range(L - 1, L + 6):
                    if W.gi(X, y, Z):
                        k += 1
                    W.set(X, y, Z, 'air' if y > L else PAVE)
                if q <= 4.4 and W.solid(X, L + 7, Z):
                    W.set(X, L + 6, Z, BRQ)
                elif q <= 4.4:
                    W.set(X, L + 6, Z, 'air')
                s.T[Z - Z0, X - X0] = L
                s.half[Z - Z0, X - X0] = False
                s.pav[Z - Z0, X - X0] = True
            elif t > 0.95 and q <= 4.6 and (u != 26):
                for y in range(L - 4, L + 7):
                    W.set(X, y, Z, BRQ)
            # sol de la salle basse au niveau de la rue
            elif q <= 2.8:
                for y in range(min(L, L) - 8, L + 1):
                    if W.nm(X, y, Z) in ('air', 'barrel', 'hay_block', 'chest', 'lantern',
                        'ladder') or y == L:
                        W.set(X, y, Z, 'stone_bricks')
                        W.BE.pop((X, y, Z), None)
                for y in (L + 1, L + 2):
                    if W.nm(X, y, Z) != 'ladder':
                        W.set(X, y, Z, 'air')
    for j in range(0, 9):
        X, Z = (a + e[0] * j, b + e[1] * j)
        if math.hypot(X + 0.5 - cx, Z + 0.5 - cz) > 5.2:
            break
        for y in (L + 1, L + 2):
            if W.nm(X, y, Z) != 'ladder':
                W.set(X, y, Z, 'air')
        W.set(X, L, Z, 'stone_bricks') if math.hypot(X + 0.5 - cx, Z + 0.5 - cz) < 4.5 else None
    print('tour', u, (round(cx), round(cz)), 'sol', L, 'blocs ouverts', k)


# 3. porte du Tarn et fin du pont
def porte_tarn(V):
    W, s = (V.W, V.S)
    gx, gz = GATES['Porte du Tarn']
    F = 79
    h = next((y for y in range(F + 6, F + 14) if W.nm(gx + 3, y, gz) == 'spruce_planks' and W.gi(gx + 3,
        y + 1, gz) == 0)) + 1
    k = oter(V, lambda x, y, z: 547 <= x < 568 and 419 <= z < 434 and (70 < y < 106))
    # l'ancien rempart traversait le passage
    for x in range(545, 569):
        for z in range(424, 434):
            for y in range(F + 1, h + 13):
                if 549 < x < 564:
                    W.set(x, y, z, 'air')
                    W.BE.pop((x, y, z), None)
    # niveau de sol propre devant et derriere
    for x in range(549, 565):
        for z in range(431, 442):
            if s.lab[z - Z0, x - X0] <= 0 and s.T[z - Z0, x - X0] != F and (z < 436):
                g = int(s.T[z - Z0, x - X0])
                W.fill(x, min(g, F) - 1, z, x, F - 1, z, 'dirt')
                W.set(x, F, z, PAVE)
                W.fill(x, F + 1, z, x, F + 5, z, 'air')
                s.T[z - Z0, x - X0] = F
                s.half[z - Z0, x - X0] = False
    RP.porte_(W, s, 'Porte du Tarn', h, lambda x, z: True)
    print('porte du Tarn : h', h, 'objets refaits', k)
    # le tablier monte doucement jusqu'au seuil et s'evase vers l'arche
    L = PO.L
    q0 = 112
    h0 = PO.math.floor((79.5 - abs(q0 - 84) * 0.016) * 2) / 2
    S = lambda q: h0 + (F + 1 - h0) * min(1, max(0, (q - q0) / (L - 12 - q0)))
    # bord est evase
    est = lambda z: 486.5 + (z + 0.5 - 284) * 0.4966 + 2.29 + max(0, min(1, (z - 406) / 12.0)) * 2.75
    tw = [(gx + 1 + 0.5 * 0 - 6.1 - 0.0 + 0.0, gz - 3), (gx + 1 + 7.1 - 0.5, gz - 3)]
    R = {}
    old = {}
    for x in range(515, 566):
        for z in range(378, 424):
            q, t = PO.st(x, z)
            if q < q0:
                continue
            old[x, z] = (q, t)
            tour_ = min(math.hypot(x + 0.5 - (gx + 0.5 - 6.1), z + 0.5 - (gz - 3.5 + 0.5)),
                math.hypot(x + 0.5 - (gx + 0.5 + 7.1), z + 0.5 - (gz - 3.5 + 0.5))) <= 3.85
            if tour_:
                continue
            if abs(t) <= 2.05 or (t <= -2.05 and z >= 406 and (x + 0.5 < min(est(z), 559.0))):
                R[x, z] = (q, t)
    P_ = {}
    for (x, z), (q, t) in R.items():
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                c = (x + i, z + j)
                if c not in R and c in old and (z + j < 424) and (c not in P_):
                    if min(math.hypot(c[0] + 0.5 - (gx + 0.5 - 6.1), c[1] + 0.5 - (gz - 3)),
                        math.hypot(c[0] + 0.5 - (gx + 0.5 + 7.1),
                        c[1] + 0.5 - (gz - 3))) > 3.85 and old[c][0] >= q0:
                        P_[c] = old[c]

    def appui(x, z, q, top):
        e = min((abs(q - p) for p in PO.PILES))
        p = min(PO.PILES, key=lambda p: abs(q - p))
        g = g_(s, x, z)
        if e <= PO.DEMI or q > 151:
            yi = -99
        else:
            m = [a for a in PO.PILES if a <= q]
            n = [a for a in PO.PILES if a > q]
            a = m[-1] + PO.DEMI
            b = n[0] - PO.DEMI if n else 151
            yi = float(arch(np.array(abs(q - (a + b) / 2)), (b - a) / 2, 65.5, top - 2.6))
        for y in range(min(g, 59) - 2 if yi < 0 else 60, top + 1):
            if y >= yi:
                W.set(x, y, z, PO.PIE if y < yi + 1.2 or (yi < 0 and y < 72) else BRQ if y > 70 else PO.PIE)

    # anciens garde-corps
    for (x, z), (q, t) in old.items():
        if abs(t) <= 3.05 and (x, z) not in P_:
            W.fill(x, 78, z, x, 85, z, 'air') if not min(math.hypot(x + 0.5 - (gx + 0.5 - 6.1),
                z + 0.5 - (gz - 3)), math.hypot(x + 0.5 - (gx + 0.5 + 7.1),
                z + 0.5 - (gz - 3))) <= 3.85 else None
    pav = [('cobblestone', 5), ('stone', 2), ('andesite', 2), ('mossy_cobblestone', 1)]
    for (x, z), (q, t) in R.items():
        v = math.floor(S(q) * 2) / 2
        d = math.floor(v)
        half = v > d
        appui(x, z, q, d - 1)
        W.set(x, d - 1, z, 'dark_oak_planks' if 419 <= z <= 423 else pav)
        W.fill(x, d, z, x, d + 7, z, 'air')
        if half:
            W.set(x, d, z, 'cobblestone_slab')
    for (x, z), (q, t) in P_.items():
        v = math.floor(S(q) * 2) / 2
        d = math.floor(v)
        appui(x, z, q, d - 1)
        W.fill(x, d, z, x, d + 7, z, 'air')
        W.set(x, d, z, BRQ)
        W.set(x, d + 1, z, 'granite_slab' if v == d else BRQ)
    for b in (-1.6, 2.6):
        p = (gx + 1.0 + b, gz - 4.6)
        W.beam((p[0], F + 7.4, p[1]), (p[0] + (-0.6 if b < 0 else 0.3), F + 1.1, p[1] - 4.3), 0.12, 0.12,
            'iron_block', (1, 0, 0), view=1.0)
    print('pont : tablier repris', len(R), 'garde-corps', len(P_))


def tout(V, parties):
    for f in parties:
        t = time.time()
        f(V)
        print('   %s %.1fs' % (f.__name__, time.time() - t), flush=True)
