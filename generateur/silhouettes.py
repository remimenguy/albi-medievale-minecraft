"""silhouettes simplifiees des habitants et des betes, pour les apercus seulement"""
from cameras import *
from kit import yaw
ROBE = {'none': 'brown_terracotta', 'farmer': 'hay_block', 'mason': 'gray_wool', 'shepherd': 'white_wool',
    'fletcher': 'green_terracotta', 'librarian': 'red_terracotta', 'cartographer': 'blue_terracotta',
    'butcher': 'white_terracotta', 'leatherworker': 'orange_terracotta', 'weaponsmith': 'black_wool',
    'toolsmith': 'gray_terracotta', 'fisherman': 'cyan_terracotta', 'cleric': 'purple_terracotta',
    'armorer': 'gray_wool', 'nitwit': 'green_wool'}
B = {'sheep': ('white_wool', 0.7, 0.62, 1.15, 0.5, 'light_gray_terracotta'), 'cow': ('brown_terracotta',
    0.8, 0.75, 1.45, 0.7, 'brown_terracotta'), 'goat': ('white_terracotta', 0.55, 0.6, 1.05, 0.55,
    'white_terracotta'), 'pig': ('pink_wool', 0.65, 0.55, 1.1, 0.35, 'pink_wool'), 'horse': ('brown_wool',
    0.7, 0.75, 1.6, 0.95, 'brown_wool'), 'donkey': ('gray_wool', 0.6, 0.65, 1.4, 0.8, 'gray_wool'),
    'wolf': ('light_gray_wool', 0.35, 0.38, 0.8, 0.35, 'light_gray_wool'), 'cat': ('orange_wool', 0.25,
    0.25, 0.6, 0.2, 'orange_wool'), 'chicken': ('white_wool', 0.32, 0.34, 0.42, 0.25, 'white_wool')}


def silhouettes(W):
    n = 0
    for e in list(W.E):
        t = e['id'][10:]
        k = 0.55 if int(e.get('Age', 0)) < 0 else 1.0
        if t != 'villager' and t not in B:
            continue
        x, y, z = (float(v) for v in e['Pos'])
        a = -math.radians(float(e['Rotation'][0]))
        q = yaw(a)
        C, S = (math.cos(a), math.sin(a))
        p = lambda dx, dy, dz: (x + (dx * C + dz * S) * k, y + dy * k, z + (-dx * S + dz * C) * k)
        n += 1
        b = lambda m, c, d: W.disp(m, p(*c), tuple((v * k for v in d)), q, view=1)
        if t == 'villager':
            m = ROBE.get(e['VillagerData']['profession'][10:], 'brown_terracotta')
            b(m, (0, 0.7, 0), (0.5, 1.4, 0.34))
            b(m, (0, 1.08, 0.2), (0.62, 0.22, 0.22))
            b('smooth_sandstone', (0, 1.66, 0), (0.42, 0.5, 0.42))
            b('sandstone', (0, 1.58, 0.26), (0.11, 0.24, 0.12))
        else:
            m, w, h, l, j, c = B[t]
            b(m, (0, j + h / 2, 0), (w, h, l))
            b(c, (0, j + h * 0.95, l / 2 + 0.12), (w * 0.6, h * 0.65, 0.4))
            if t in ('horse', 'donkey'):
                b(c, (0, j + h * 1.15, l / 2), (w * 0.4, h * 0.8, 0.35))
            for i in (-1, 1):
                for u in (-1, 1):
                    b(c, (i * w * 0.32, j / 2, u * l * 0.36), (w * 0.2, j, w * 0.2))
    return n


def vise(W, x, y, z, box, D=(20, 32), el=(22, 40), f=66, wh=(1200, 800), n=360, seed=1):
    """camera la mieux degagee autour d'un point"""
    import random as R
    r = R.Random(seed)
    best = (-1,)
    air = lambda a, b, c: not (X0 <= a < X0 + NX and Z0 <= c < Z0 + NZ and (48 <= b < 190)) or W.gi(a, b,
        c) == 0
    cib = [(x + u, y + 1.2, z + v) for u, v in ((0, 0), (6, 0), (-6, 0), (0, 6), (0, -6), (4, 4), (-4, -4),
        (9, 2), (-9, -2), (2, 9), (-2, -9))]
    for _ in range(n):
        az, d, e = (r.uniform(0, 360), r.uniform(*D), r.uniform(*el))
        a, g = (math.radians(az), math.radians(e))
        c = (x - d * math.cos(g) * math.sin(a), y + d * math.sin(g), z + d * math.cos(g) * math.cos(a))
        if not (box[0] + 4 < c[0] < box[3] - 4 and box[2]
            + 4 < c[2] < box[5] - 4) or any((not air(math.floor(c[0] + i), math.floor(c[1] + j),
            math.floor(c[2] + k)) for i in (-2, 0, 2) for j in (-1, 1) for k in (-2, 0, 2))):
            continue
        v = sum((all((air(*(math.floor(c[i] + (t[i] - c[i]) * k / 36) for i in range(3))) for k in range(1,
            36))) for t in cib))
        if v > best[0]:
            best = (v, (c[0], c[1], c[2], az, -e, f, *wh))
    return (best[1], best[0]) if len(best) > 1 else (None, -1)
