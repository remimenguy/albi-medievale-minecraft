"""raccords des murailles, parvis de la Berbie, portes de la cathedrale"""
from kit import *
from plan import line
import campagne as C
PV = [('cobblestone', 46), ('andesite', 20), ('stone', 6), ('tuff', 9), ('granite', 3), ('gravel', 8),
    ('packed_mud', 4), ('mossy_cobblestone', 2)]
F4 = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}


def mur(W, s, P, h0, h1, mini=4, plat=0.0):
    """mur crenele qui suit la pente par paliers ; exterieur a gauche du sens de marche ; h = niveau des pieds sur le chemin de ronde"""
    ws, wt, L = line(P, 5)
    n = int(L) + 2
    T = s.T
    g = np.full(n, -99.0)
    m = np.abs(wt) < 2.6
    for z, x in zip(*np.nonzero(m)):
        k = int(ws[z, x])
        g[k] = max(g[k], T[z, x])
    u = np.arange(n) / max(L, 1)
    u = np.clip((u - plat) / (1 - 2 * plat), 0, 1)
    h = h0 + (h1 - h0) * u
    h = np.maximum(h, g + 1 + mini)
    # jamais plus d'une marche par bloc
    for _ in range(3 * n):
        h[1:] = np.maximum(h[1:], h[:-1] - 1)
        h[:-1] = np.maximum(h[:-1], h[1:] - 1)
    h = np.round(h).astype(int)
    for z, x in zip(*np.nonzero(np.abs(wt) <= 1.75)):
        wx, wz = (int(x) + X0, int(z) + Z0)
        t = wt[z, x]
        k = int(ws[z, x])
        d = int(h[k])
        gr = int(T[z, x])
        for y in range(gr - 3, d):
            W.set(wx, y, wz, [('cobblestone', 5), ('andesite', 2), ('stone_bricks', 2),
                ('mossy_cobblestone', 1)] if y <= gr + 1 and t < 0 else BRQ)
        W.fill(wx, d, wz, wx, d + 3, wz, 'air')
        if t < -0.75:
            W.set(wx, d, wz, BRQ)
            W.set(wx, d + 1, wz, BRQ)
            if k % 4 < 2:
                W.set(wx, d + 2, wz, BRQ)
                W.set(wx, d + 3, wz, 'granite_slab')
        elif t > 1.05:
            W.set(wx, d, wz, 'brick_wall') if False else W.set(wx, d - 1, wz, 'stone_bricks')
        else:
            W.set(wx, d - 1, wz, 'stone_bricks')
        # marches du chemin de ronde
        if t >= -0.75:
            for dk in (1, -1):
                if 0 <= k + dk < n and h[k + dk] == d + 1:
                    (ax, az), (bx, bz) = next(((a, b) for a, b in zip(P, P[1:])))
                    q = (bx - ax, bz - az) if dk > 0 else (ax - bx, az - bz)
                    f = 'east' if abs(q[0]) > abs(q[1]) and q[0] > 0 else 'west' if abs(q[0]) > abs(
                        q[1]) else 'south' if q[1] > 0 else 'north'
                    W.set(wx, d, wz, f'stone_brick_stairs[facing={f}]')
                    break
    # talus et contreforts au pied du parement exterieur
    for z, x in zip(*np.nonzero((wt < -1.75) & (wt >= -2.8))):
        wx, wz = (int(x) + X0, int(z) + Z0)
        k = int(ws[z, x])
        gr = int(T[z, x])
        c = k % 9 < 2
        for y in range(gr - 2, int(h[k]) - 2 if c else gr + 2 + (k * 7 % 3 == 0)):
            if W.gi(wx, y, wz) == 0 or y <= gr:
                W.set(wx, y, wz, BRQ if c else [('cobblestone', 4), ('mossy_cobblestone', 2),
                    ('andesite', 2), ('bricks', 2)])
    return h


def murailles(W, s):
    # du bout du rempart ouest (sous la cathedrale) au mur des jardins de la Berbie
    mur(W, s, [(337, 568), (336, 558), (335, 540)], 100, 88, 4)
    # de la terrasse nord des jardins au rempart du bord du Tarn
    mur(W, s, [(426, 511), (440, 509), (454, 511)], 89, 91, 5)
    # tourelle de liaison en haut de la pente
    cyl(W, s, 337.5, 569.5, 3.6, 105)
    cyl(W, s, 337.5, 569.5, 2.3, 105, 'air', y0=100)
    creneaux(W, anneau(337.5, 569.5, 3.6), 106)
    cone(W, 337.5, 569.5, 2.9, 107, 1.1)
    for a, b in ((334, 571), (335, 571), (336, 564), (336, 565), (336, 566), (335, 570), (334, 570),
        (337, 566), (337, 567)):
        W.fill(a, 100, b, a, 101, b, 'air')
    W.fill(336, 99, 567, 339, 99, 572, 'spruce_planks')
    W.set(337, 103, 569, 'lantern[hanging=true]') if W.solid(337, 104, 569) else W.set(339, 100, 570,
        'lantern')
    # creneau reste en l'air au-dessus du passage
    W.set(450, 96, 512, 'air')
    W.set(450, 97, 512, 'air')


def berbie_parvis(W, s):
    """porte sud degagee : rampe large, parvis pave, bornes, bannieres ; parvis est le long de la rue"""
    T = s.T
    # devant la porte
    for z in range(593, 600):
        for x in range(400, 408):
            y = int(T[z - Z0, x - X0])
            W.fill(x, y + 1, z, x, y + 7, z, 'air') if W.nm(x, 103, z) == 'air' or z > 594 else W.fill(x,
                y + 1, z, x, 99, z, 'air')
    for z in range(536, 606):
        for x in range(392, 449):
            y = int(T[z - Z0, x - X0])
            if (z >= 594 or x >= 441) and W.nm(x, y, z) in ('grass_block', 'dirt',
                'coarse_dirt') and (W.gi(x, y + 1, z) == 0) and (s.lab[z - Z0, x - X0] == 0):
                W.set(x, y, z, PV)
    for x in (399, 408):
        y = int(T[596 - Z0, x - X0])
        W.set(x, y + 1, 596, 'mushroom_stem')
        W.set(x, y + 2, 596, 'mushroom_stem')
        W.set(x, y + 3, 596, 'lantern')
    # entree de l'allee depuis la place
    for x, z in ((397, 617), (411, 617)):
        y = int(T[z - Z0, x - X0])
        if W.gi(x, y + 1, z) == 0:
            W.set(x, y + 1, z, 'stone_bricks')
            W.set(x, y + 2, z, 'stone_brick_wall')
            W.set(x, y + 3, z, 'lantern')
    for x, c in ((399, 'red'), (408, 'yellow')):
        for zz in (593,):
            if W.solid(x, 98, 592) and W.gi(x, 98, 593) == 0:
                W.set(x, 98, 593, f'{c}_wall_banner[facing=south]')


def cathedrale(W, s):
    """portail sud elargi et eclaire, degres vers la place ; porte nord vers le quartier canonial"""
    F = 99
    ZC = 659
    cx = 361
    for z in range(672, 676):
        W.fill(cx - 1, F + 1, z, cx + 1, F + 4, z, 'air')
        W.set(cx, F + 5, z, 'air')
        for x in (cx - 2, cx + 2):
            W.fill(x, F + 1, z, x, F + 5, z, 'calcite_pillar')
        W.set(cx - 1, F + 5, z, 'calcite_stairs[half=top,facing=west]')
        W.set(cx + 1, F + 5, z, 'calcite_stairs[half=top,facing=east]')
        W.fill(cx - 1, F + 6, z, cx + 1, F + 6, z, 'polished_calcite')
        W.fill(cx - 1, F, z, cx + 1, F, z, 'polished_andesite')
    for x, hg, f in ((cx - 1, 'left', 'north'), (cx + 1, 'right', 'north')):
        for h, hf in ((1, 'lower'), (2, 'upper')):
            W.set(x, F + h, 673, f'dark_oak_door[facing={f},half={hf},hinge={hg},open=true]')
    # encadrement interieur, lanternes, tapis depuis la nef
    for x in (cx - 2, cx + 2):
        if W.gi(x, F + 3, 671) == 0:
            W.disp('dark_oak_log', (x + 0.5, F + 3.9, 671.8), (0.12, 0.12, 0.5))
            W.set(x, F + 3, 671, 'lantern[hanging=true]') if W.solid(x, F + 4, 671) else W.set(x, F + 1,
                671, 'lantern')
    for z in range(660, 672):
        for x in (cx,):
            if W.gi(x, F + 1, z) == 0 and W.solid(x, F, z):
                W.set(x, F + 1, z, 'red_carpet')
    W.text((cx + 0.5, F + 5.55, 671.93), 180, 'PLACE  SAINTE-CÉCILE', 0.55, '#f2e2b0')
    # degres au sud du baldaquin
    x0, x1 = (356, 366)
    for i, z in enumerate(range(684, 693)):
        for x in range(x0, x1 + 1):
            g = int(s.T[z - Z0, x - X0])
            d = F - (i + 1) // 2 if i else F
            d = F - 1 - i // 2
            y = max(d, g) if d > g + 0 else g
            if d <= g:
                continue
            b = x in (x0, x1)
            W.fill(x, g - 1, z, x, d, z, 'polished_calcite_bricks' if b else 'stone_bricks')
            W.fill(x, d + 1, z, x, d + 6, z, 'air')
            if i % 2 == 0:
                W.set(x, d + 1, z, 'stone_brick_slab' if not b else 'calcite_slab')
    # porte nord, dans la 4e chapelle
    cx = 347
    for z in range(641, 648):
        for x in range(cx - 1, cx + 2):
            W.fill(x, F + 1, z, x, F + 3, z, 'air')
            W.set(x, F, z, 'smooth_stone' if z > 641 else 'stone_bricks')
        W.set(cx, F + 4, z, 'air') if z > 641 else None
        if z in range(642, 647):
            W.set(cx - 1, F + 4, z, 'stone_brick_stairs[half=top,facing=west]')
            W.set(cx + 1, F + 4, z, 'stone_brick_stairs[half=top,facing=east]')
            W.fill(cx - 1, F + 5, z, cx + 1, F + 5, z, 'stone_bricks')
            for x in (cx - 2, cx + 2):
                W.fill(x, F + 1, z, x, F + 4, z, 'stone_bricks')
    for x, hg in ((cx - 1, 'right'), (cx + 1, 'left')):
        for h, hf in ((1, 'lower'), (2, 'upper')):
            W.set(x, F + h, 645, f'dark_oak_door[facing=south,half={hf},hinge={hg},open=true]')
    for x in (cx - 2, cx + 2):
        W.set(x, F + 1, 641, 'stone_bricks')
        W.set(x, F + 2, 641, 'lantern')
    for i, z in enumerate((640, 639)):
        for x in range(cx - 2, cx + 3):
            g = int(s.T[z - Z0, x - X0])
            if g < F - 1 - i + 1:
                W.fill(x, g, z, x, F - 1 - i, z, 'stone_bricks')
                W.set(x, F - i, z, 'stone_brick_stairs[facing=south]') if W.gi(x, F - i, z) == 0 else None
    W.text((cx + 0.5, F + 4.55, 647.07), 0, 'QUARTIER  CANONIAL', 0.5, '#f2e2b0')
    s.sites += [('Cathédrale, portail sud', 361, F + 1, 678), ('Cathédrale, porte nord', 347, F + 1, 643)]
