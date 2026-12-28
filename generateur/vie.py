"""vie des rues et de la place : linge, tentures, echoppes, enseignes, objets, betes, habitants, marche"""
from kit import *
from toits import pick
import campagne as C
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
DN = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}
BLANC = [('white_wool', 6), ('light_gray_wool', 2), ('white_terracotta', 2), ('calcite', 1.5)]
TEINT = [('light_blue_wool', 3), ('blue_wool', 2.4), ('red_wool', 2.6), ('yellow_wool', 2.2),
    ('orange_wool', 1.2), ('green_wool', 1.6), ('brown_wool', 1), ('pink_wool', 0.5), ('cyan_wool', 0.8),
    ('white_wool', 1.2)]
PAIRE = [('red_wool', 'white_wool'), ('blue_wool', 'white_wool'), ('yellow_wool', 'red_wool'),
    ('green_wool', 'white_wool'), ('orange_wool', 'white_wool'), ('light_blue_wool', 'white_wool'),
    ('red_wool', 'yellow_wool'), ('brown_wool', 'white_wool'), ('green_wool', 'yellow_wool'),
    ('blue_wool', 'yellow_wool'), ('white_wool', 'light_gray_wool')]
SAC = ['white_terracotta', 'packed_mud', 'brown_wool', 'light_gray_wool', 'white_wool']


# axe x local -> (ux,uz)
def yaw_dir(ux, uz):
    return math.atan2(-uz, ux)


def perp(p, q):
    d = np.subtract(q, p)
    L = math.hypot(d[0], d[2]) or 1
    return (-d[2] / L, 0, d[0] / L)


class Vie:
    def __init__(s, W, S, B, r):
        s.W = W
        s.S = S
        s.B = B
        s.r = r
        s.T = S.T
        s.pris = set()
        s.n = {}

    def g(s, x, z):
        return int(s.T[z - Z0, x - X0])

    def cpt(s, k):
        s.n[k] = s.n.get(k, 0) + 1

    def centre(s, x, z, d=105):
        return min(math.hypot(x - 445, z - 672), math.hypot(x - 525, z - 705)) < d

    def pave(s, x, z):
        return 0 <= x - X0 < NX and 0 <= z - Z0 < NZ and bool(s.S.pav[z - Z0, x - X0])

    # etoffes
    def corde(s, p, q, fl=0.35):
        m = [(a + b) / 2 for a, b in zip(p, q)]
        m[1] -= fl
        for a, b in ((p, m), (m, q)):
            s.W.beam(a, b, 0.035, 0.035, 'stripped_birch_log', perp(a, b), view=0.6)
        return lambda t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t - fl * (1 - abs(2 * t - 1)),
            p[2] + (q[2] - p[2]) * t)

    def linge(s, p, q, mix=BLANC, dens=0.72):
        W, r = (s.W, s.r)
        f = s.corde(p, q)
        L = math.hypot(q[0] - p[0], q[2] - p[2])
        a = yaw_dir((q[0] - p[0]) / L, (q[2] - p[2]) / L)
        u = 0.45
        while u < L - 0.5:
            w = r.uniform(0.45, 1.05)
            h = r.uniform(0.65, 1.35)
            if u + w > L - 0.35:
                break
            if r.random() < dens:
                c = f((u + w / 2) / L)
                W.disp(pick(mix if r.random() < 0.72 else TEINT, r), (c[0], c[1] - h / 2 + 0.03, c[2]),
                    (w, h, 0.045), qm(yaw(a), (math.sin(r.uniform(-0.05, 0.05)), 0, 0,
                    1.0)) if False else yaw(a), view=0.6)
            u += w + r.uniform(0.08, 0.35)
        s.cpt('cordes a linge')

    def fanions(s, p, q, cols=None):
        W, r = (s.W, s.r)
        f = s.corde(p, q, 0.5)
        L = math.hypot(q[0] - p[0], q[2] - p[2])
        a = yaw_dir((q[0] - p[0]) / L, (q[2] - p[2]) / L)
        n = max(3, int(L / 0.95))
        cols = cols or r.choice((('red_wool', 'yellow_wool'), ('blue_wool', 'yellow_wool', 'red_wool'),
            ('red_wool', 'white_wool'), ('green_wool', 'yellow_wool', 'red_wool', 'blue_wool')))
        for i in range(1, n):
            c = f(i / n)
            W.disp(cols[i % len(cols)], (c[0], c[1] - 0.2, c[2]), (0.32, 0.32, 0.04),
                qm(yaw(a), (0, 0, math.sin(math.pi / 8), math.cos(math.pi / 8))), view=0.7)
        s.cpt('fanions')

    def drap(s, x, z, n, y, h, mat, w=0.92, bord=None, retour=True):
        """etoffe pendue contre une facade ; (x,z) case de mur, n normale, y = haut"""
        W = s.W
        a = yaw_dir(abs(n[1]), abs(n[0])) if n[1] else yaw_dir(0, 1)
        cx, cz = (x + 0.5 + n[0] * 0.555, z + 0.5 + n[1] * 0.555)
        W.disp(mat, (cx, y - h / 2, cz), (w, h, 0.07), yaw(a), view=0.65)
        if bord:
            W.disp(bord, (cx + n[0] * 0.02, y - h + 0.13, cz + n[1] * 0.02), (w + 0.01, 0.16, 0.075),
                yaw(a), view=0.65)
        if retour and s.centre(x, z):
            W.disp(mat, (x + 0.5 + n[0] * 0.42, y + 0.03, z + 0.5 + n[1] * 0.42), (w, 0.06,
                0.34) if n[1] else (0.34, 0.06, w), view=0.65)

    def auvent(s, cases, n, y, cols, long=1.6, chute=0.62, frange=True, dem=2):
        """toile inclinee, bandes alternees ; cases = cases de mur le long de t"""
        W = s.W
        t = (abs(n[1]), abs(n[0]))
        L = math.hypot(long, chute)
        nr = (n[0] * chute / L, long / L, n[1] * chute / L)
        w = len(cases)
        cx = sum((c[0] for c in cases)) / w + 0.5 + n[0] * 0.5
        cz = sum((c[1] for c in cases)) / w + 0.5 + n[1] * 0.5

        def pan(o, l, c, e, dy=0):
            p = (cx + t[0] * o, y + dy, cz + t[1] * o)
            q = (p[0] + n[0] * long, y + dy - chute, p[2] + n[1] * long)
            W.beam(p, q, l, e, c, nr, view=0.75)
            return q

        q = pan(0, w, cols[0], 0.05)
        if frange:
            W.disp(cols[0], (q[0], q[1] - 0.13, q[2]), (w, 0.28, 0.05) if n[1] else (0.05, 0.28, w),
                view=0.7)
        if dem > 1:
            for i in range(w):
                pan(i - w / 2 + 0.75, 0.5, cols[1], 0.06, 0.012)

    def sac(s, x, y, z, mat=None, k=1.0):
        r = s.r
        h = r.uniform(0.45, 0.62) * k
        s.W.disp(mat or r.choice(SAC), (x, y + h / 2, z), (0.46 * k, h, 0.42 * k), yaw(r.random() * 3),
            view=0.5)
        if r.random() < 0.5:
            s.W.disp(r.choice(('hay_block', 'red_concrete_powder', 'brown_concrete_powder',
                'yellow_concrete_powder', 'white_concrete_powder', 'moss_block')), (x, y + h + 0.02, z),
                (0.34 * k, 0.06, 0.32 * k), yaw(r.random() * 3), view=0.4)

    # marchandises sur 1 bloc de table
    def denree(s, x, y, z, k):
        W, r = (s.W, s.r)
        v = 0.45

        def b(m, dx, dy, dz, sz, a=None):
            W.disp(m, (x + dx, y + dy + sz[1] / 2, z + dz), sz,
                yaw(r.uniform(-0.5, 0.5) if a is None else a), view=v)

        if k == 'legumes':
            b('spruce_planks', -0.24, 0, 0, (0.44, 0.16, 0.62), 0)
            b('spruce_planks', 0.25, 0, 0, (0.44, 0.16, 0.62), 0)
            for m, dx in ((r.choice(('moss_block', 'lime_wool', 'green_concrete_powder')), -0.24),
                (r.choice(('red_concrete', 'orange_concrete', 'melon', 'purple_wool')), 0.25)):
                for _ in range(3):
                    b(m, dx + r.uniform(-0.1, 0.1), 0.12, r.uniform(-0.2, 0.2), (0.19, 0.17, 0.19))
        elif k == 'fruits':
            b('spruce_planks', 0, 0, 0, (0.86, 0.14, 0.62), 0)
            for i in range(3):
                b(('red_concrete', 'lime_concrete', 'orange_concrete_powder')[i], -0.28 + 0.28 * i, 0.1, 0,
                    (0.25, 0.12, 0.5), 0)
        elif k == 'pain':
            for i in range(4):
                b(r.choice(('orange_terracotta', 'terracotta', 'hay_block')), -0.27 + 0.18 * i, 0,
                    r.uniform(-0.1, 0.1), (0.16, 0.13, 0.42))
            b('orange_terracotta', 0, 0.12, 0, (0.34, 0.14, 0.3))
        elif k == 'fromage':
            b('yellow_wool', -0.22, 0, 0.05, (0.36, 0.17, 0.36))
            b('white_terracotta', 0.2, 0, -0.08, (0.3, 0.14, 0.3))
            b('yellow_terracotta', 0.2, 0.14, -0.08, (0.26, 0.12, 0.26))
            b('white_wool', 0.18, 0, 0.26, (0.18, 0.1, 0.18))
        elif k == 'drap':
            for i in range(4):
                b(pick(TEINT, r), -0.2, 0.1 * i, 0, (0.42, 0.1, 0.62), 0)
            for i in range(3):
                b(pick(TEINT, r), 0.26, 0.1 * i, 0, (0.38, 0.1, 0.6), 0)
        elif k == 'poterie':
            for dx, dz, h in ((-0.28, -0.12, 0.36), (0.02, 0.14, 0.28), (0.28, -0.1, 0.42)):
                b(r.choice(('terracotta', 'orange_terracotta', 'brown_terracotta', 'green_terracotta')), dx,
                    0, dz, (0.23, h, 0.23))
                b('black_terracotta', dx, h, dz, (0.13, 0.03, 0.13))
        elif k == 'viande':
            b('oak_planks', 0, 0, 0, (0.8, 0.05, 0.6), 0)
            b('red_terracotta', -0.2, 0.05, 0, (0.34, 0.17, 0.22))
            b('pink_terracotta', 0.2, 0.05, 0.1, (0.3, 0.13, 0.2))
            b('red_concrete', 0.16, 0.05, -0.16, (0.2, 0.12, 0.16))
        elif k == 'poisson':
            for i in range(4):
                b(r.choice(('light_gray_concrete', 'light_blue_terracotta', 'gray_concrete', 'iron_block')),
                    -0.3 + 0.2 * i, 0, r.uniform(-0.05, 0.05), (0.11, 0.06, 0.5))
        elif k == 'fer':
            b('iron_block', -0.25, 0, 0, (0.1, 0.08, 0.6))
            b('smooth_stone', 0, 0, 0, (0.08, 0.05, 0.5))
            b('anvil[facing=north]', 0.26, 0, 0, (0.36, 0.36, 0.36), 0)
            b('dark_oak_planks', -0.05, 0, 0.25, (0.4, 0.05, 0.07))
        elif k == 'cuir':
            for i in range(3):
                b(('brown_wool', 'orange_terracotta', 'brown_terracotta')[i], -0.15, 0.07 * i, 0,
                    (0.5, 0.07, 0.55))
            for dx in (0.24, 0.38):
                b('brown_concrete', dx, 0, 0.1, (0.1, 0.14, 0.26), 0)
        elif k == 'epices':
            for i, m in enumerate(('orange_concrete_powder', 'red_concrete_powder',
                'yellow_concrete_powder', 'brown_concrete_powder')):
                dx, dz = ((-0.22, 0.22)[i % 2], (-0.16, 0.17)[i // 2])
                b('white_terracotta', dx, 0, dz, (0.3, 0.17, 0.27), 0)
                b(m, dx, 0.17, dz, (0.22, 0.07, 0.2), 0)
        elif k == 'pastel':
            for i in range(5):
                b(r.choice(('blue_concrete_powder', 'light_blue_terracotta', 'blue_terracotta',
                    'cyan_terracotta')), -0.3 + 0.15 * i, 0.14 * (i % 2), r.uniform(-0.15, 0.15),
                    (0.18, 0.17, 0.18))
        elif k == 'vin':
            b('barrel[facing=up]', -0.15, 0, 0, (0.46, 0.42, 0.46), 0.785)
            b('terracotta', 0.26, 0, 0.1, (0.13, 0.24, 0.13))
            b('brown_terracotta', 0.3, 0, -0.15, (0.12, 0.18, 0.12))
        elif k == 'laine':
            for i in range(4):
                b(('white_wool', 'light_gray_wool', 'white_wool', 'brown_wool')[i], -0.22 + 0.42 * (i % 2),
                    0.24 * (i // 2), 0, (0.38, 0.24, 0.5))
        elif k == 'cire':
            b('white_candle[candles=4,lit=false]', -0.22, 0, 0, (0.7, 0.7, 0.7), 0)
            b('yellow_candle[candles=3,lit=false]', 0.2, 0, 0, (0.7, 0.7, 0.7), 0)
            b('gold_block', 0.05, 0, 0.22, (0.12, 0.03, 0.12))
        elif k == 'oeufs':
            b('hay_block', 0, 0, 0, (0.6, 0.14, 0.5), 0)
            for _ in range(5):
                b('white_terracotta', r.uniform(-0.2, 0.2), 0.13, r.uniform(-0.16, 0.16),
                    (0.09, 0.09, 0.09))
        elif k == 'fleurs':
            for m, dx in (('potted_poppy', -0.28), ('potted_cornflower', 0.02),
                ('potted_oxeye_daisy', 0.3)):
                W.disp(m, (x + dx, y + 0.4, z + r.uniform(-0.1, 0.1)), (0.8, 0.8, 0.8), view=v)

    def bloc(s, x, y, z, k, f='north'):
        r = s.r
        l = {'drap': ('red_carpet', 'blue_carpet', 'yellow_carpet', 'green_carpet', 'white_carpet',
            'orange_carpet'), 'pastel': ('blue_carpet', 'light_blue_carpet', 'cyan_carpet'),
            'laine': ('white_carpet', 'light_gray_carpet', 'brown_carpet'), 'cuir': ('brown_carpet',
            'orange_carpet'), 'vin': ('decorated_pot', 'barrel[facing=up]', 'candle[candles=2,lit=true]'),
            'poterie': ('decorated_pot', 'flower_pot', 'decorated_pot'),
            'cire': ('white_candle[candles=4,lit=false]', 'yellow_candle[candles=3,lit=false]',
            'candle[candles=4,lit=true]'), 'oeufs': ('turtle_egg[eggs=4]', 'turtle_egg[eggs=3]',
            'potted_fern'), 'fer': ('lantern', 'anvil[facing=%s]' % f, 'chain' if False else 'lantern'),
            'legumes': ('composter[level=6]', 'melon', 'potted_brown_mushroom', 'potted_red_mushroom'),
            'fleurs': ('potted_poppy', 'potted_cornflower', 'potted_allium')}.get(k)
        if l:
            s.W.set(x, y, z, r.choice(l))
            return True

    # gens et betes
    def gens(s, x, y, z, az, prof, fixe=True, nom=None):
        """az : 0 sud, 90 ouest, 180 nord, 270 est (angle du jeu)"""
        d = {'id': 'minecraft:villager', 'Pos': [Do(x), Do(y), Do(z)], 'Rotation': [float(az), 0.0],
            'Tags': ['albi', 'habitant'], 'VillagerData': {'type': 'minecraft:' + s.r.choice(('plains',
            'plains', 'plains', 'taiga', 'swamp')), 'profession': 'minecraft:' + prof,
            'level': s.r.choice((1, 1, 2, 3))}, 'Xp': 1, 'Invulnerable': By(1)}
        if fixe:
            d['NoAI'] = By(1)
        s.W.ent(d)
        s.cpt('habitants')

    def vers(s, x, z, tx, tz):
        return math.degrees(math.atan2(-(tx - x), tz - z)) % 360

    def enseigne(s, x, y, z, f, txt):
        l = ['', txt, '', ''] if type(txt) is str else ([''] + list(txt) + ['', '', ''])[:4]
        T = {'messages': l, 'color': 'white', 'has_glowing_text': By(0)}
        s.W.set(x, y, z, f'spruce_wall_hanging_sign[facing={f}]', {'id': 'minecraft:hanging_sign',
            'front_text': T, 'back_text': dict(T), 'is_waxed': By(1)})
        s.cpt('enseignes')


MET = {'drapier': ('drap', 'shepherd', 'DRAPIÈR'), 'forgeron': ('fer', 'weaponsmith', 'FABRE'),
    'tavernier': ('vin', 'butcher', 'TAVÈRNA'), 'boulanger': ('pain', 'farmer', 'FORNIÈR'),
    'tanneur': ('cuir', 'leatherworker', 'PELISSIÈR'), 'tonnelier': ('vin', 'toolsmith', 'BARRICAIRE'),
    'epicier': ('epices', 'cleric', 'ESPECIÈR'), 'potier': ('poterie', 'mason', 'TOPINIÈR'),
    'pastelier': ('pastel', 'shepherd', 'PASTELIÈR')}
AUTRE = [('legumes', 'farmer', 'ÒRTS'), ('fromage', 'farmer', 'FORMATGE'), ('viande', 'butcher', 'MAZEL'),
    ('poisson', 'fisherman', 'PEISSONIÈR'), ('cire', 'cleric', 'CIRIÈR'), ('laine', 'shepherd', 'CARDAIRE'),
    ('cuir', 'leatherworker', 'SABATIÈR'), ('fer', 'toolsmith', 'COTELIÈR'),
    ('fer', 'armorer', 'PAIROLIÈR'), ('oeufs', 'farmer', 'GALINAIRE')]


def echoppes(V):
    """toiles, taulas et enseignes devant les ouvroirs"""
    W, s, B, r = (V.W, V.S, V.B, V.r)
    nv = 0
    for i, H in B.H.items():
        if not hasattr(H, 'main') or not hasattr(H, 'met'):
            continue
        n, (x0, z0), t, L, k = H.main
        F = H.F
        if k != 'S':
            continue
        A = [u for u, c in enumerate(H.gp) if c == 'A' and (x0 + t[0] * u, z0 + t[1] * u) in H.w0]
        gr = []
        for u in A:
            if gr and gr[-1][-1] == u - 1:
                gr[-1].append(u)
            else:
                gr.append([u])
        if H.met in ('ecurie', 'ferme') or not gr:
            continue
        kd, prof, nom = MET.get(H.met) or r.choice(AUTRE)
        g = max(gr, key=len)
        cs = [(x0 + t[0] * u, z0 + t[1] * u) for u in g]
        out = [(x + n[0], z + n[1]) for x, z in cs]
        if not all((V.pave(*c) and abs(V.g(*c) - F) <= 1 and (W.gi(c[0], F + 2, c[1]) == 0) for c in out)):
            continue
        lg = 99
        for x, z in out:
            q = 0
            while q < 9 and V.pave(x + n[0] * q, z + n[1] * q) and (W.gi(x + n[0] * q,
                V.g(x + n[0] * q, z + n[1] * q) + 2, z + n[1] * q) == 0):
                q += 1
            lg = min(lg, q)
        if lg < 3:
            continue
        cols = r.choice(PAIRE)
        ce = V.centre(*cs[0])
        ok = [c for c, o in zip(cs, out) if not W.nm(o[0], F + 3, o[1]).endswith('stairs')]
        suite = len(ok) == len(cs)
        # simple atelier, sans etal
        if not ce and r.random() < 0.42:
            continue
        if r.random() < (0.85 if ce else 0.6) and ok and suite:
            for c in ok:
                o = (c[0] + n[0], c[1] + n[1])
                if W.nm(o[0], F + 3, o[1]).endswith('trapdoor'):
                    W.set(o[0], F + 3, o[1], 'air')
            V.auvent(ok, n, F + 3.93, cols, 1.75 if lg >= 5 else 1.35, 0.6,
                dem=2 if ce or r.random() < 0.45 else 1)
            V.cpt('auvents')
        # marchandise : sur la tablette, et sur une planche rabattue dans la rue quand elle est large
        for (x, z), (a, b) in zip(cs, out):
            if W.gi(x, F + 2, z) == 0 and W.gi(x, F + 1,
                z) != 0 and (not (not ce and V.bloc(x, F + 2, z, kd, DN[n]))):
                V.denree(x + 0.5, F + 2, z + 0.5, kd)
            gy = V.g(a, b)
            if lg >= 5 and gy == F and (r.random() < (0.75 if ce else 0.3)) and (W.gi(a, F + 1,
                b) == 0) and (not any((W.nm(a + i_, F + 1, b + j_).endswith('_door') for i_ in (-1, 0,
                1) for j_ in (-1, 0, 1)))):
                W.set(a, F + 1, b, f'{H.sh}_trapdoor[facing={DN[n]},half=top,open=false]')
                V.denree(a + 0.5, F + 2, b + 0.5, kd)
                V.pris.add((a, b))
                V.cpt('etals devant boutique')
        # pendus sous l'auvent
        if ce and kd in ('drap', 'viande', 'cuir', 'laine', 'pastel') and ok:
            for x, z in ok:
                if r.random() < 0.6:
                    m = {'drap': TEINT, 'pastel': [('blue_wool', 3), ('light_blue_wool', 3),
                        ('cyan_wool', 1)], 'viande': [('pink_terracotta', 2), ('red_terracotta', 2)],
                        'cuir': [('brown_wool', 2), ('orange_terracotta', 1)], 'laine': [('white_wool', 2),
                        ('light_gray_wool', 1)]}[kd]
                    w, h = (0.22, 0.5) if kd == 'viande' else (0.6, 0.75)
                    W.disp(pick(m, r), (x + 0.5 + n[0] * 1.2, F + 3.2 - h / 2, z + 0.5 + n[1] * 1.2), (w, h,
                        0.08 if kd != 'viande' else 0.2) if n[1] else (0.08 if kd != 'viande' else 0.2, h,
                        w), view=0.5)
        # enseigne
        for u in (g[0] - 1, g[-1] + 1):
            x, z = (x0 + t[0] * u, z0 + t[1] * u)
            a, b = (x + n[0], z + n[1])
            if 0 <= u < L and W.solid(x, F + 3, z) and (W.gi(a, F + 3, b) == 0) and (W.gi(a, F + 2,
                b) == 0) and V.pave(a, b):
                V.enseigne(a, F + 3, b, DN[t], nom) if ce or r.random() < 0.7 else None
                break
        # marchand derriere la tablette
        x, z = cs[len(cs) // 2]
        a, b = (x - n[0], z - n[1])
        if nv < 46 and r.random() < 0.3 and (W.gi(a, F + 1, b) == 0) and (W.gi(a, F + 2,
            b) == 0) and W.solid(a, F, b):
            V.gens(a + 0.5, F + 1, b + 0.5, V.vers(a, b, x, z), prof)
            nv += 1


def facades(V):
    """linge aux fenetres, tentures, pots de fleurs, cordes d'une facade a l'autre"""
    W, s, B, r = (V.W, V.S, V.B, V.r)
    po = list(getattr(V, 'po', []))
    for i, H in B.H.items():
        if not getattr(H, 'runs1', None):
            continue
        F = H.F
        riche = r.random() < 0.09
        ct = pick(TEINT, r)
        cb = r.choice(('yellow_wool', 'white_wool', 'red_wool'))
        for n, (x0, z0), t, L, k in H.runs1:
            for u in range(L):
                x, z = (x0 + t[0] * u, z0 + t[1] * u)
                ox, oz = (x + n[0], z + n[1])
                for lv in range(1, H.n):
                    y0 = F + 4 * lv
                    if 'glass' not in W.nm(x, y0 + 2, z):
                        # solier : linge sur la balustrade
                        if W.nm(x, y0 + 1, z).endswith('_fence') and W.gi(x, y0 + 2,
                            z) == 0 and (r.random() < 0.2):
                            V.drap(x, z, n, y0 + 2.02, r.uniform(0.7, 1.2),
                                pick(BLANC if r.random() < 0.6 else TEINT, r))
                        continue
                    if W.gi(ox, y0 + 1, oz) != 0 or (W.gi(ox, y0,
                        oz) != 0 and (not W.nm(ox, y0, oz).endswith('stairs'))):
                        continue
                    q = r.random()
                    if riche and k == 'S' and (lv == 1):
                        V.drap(x, z, n, y0 + 2.02, 1.75, ct, 0.96, cb)
                        V.cpt('tentures')
                    elif q < (0.13 if k == 'S' else 0.07):
                        V.drap(x, z, n, y0 + 2.02, r.uniform(0.8, 1.5),
                            pick(BLANC if r.random() < 0.55 else TEINT, r), r.uniform(0.6, 0.95))
                        V.cpt('draps aux fenetres')
                    elif q < 0.25 and k == 'S' and (W.gi(ox, y0 + 2, oz) == 0):
                        W.set(ox, y0 + 1, oz, f'{H.sh}_trapdoor[facing={DN[n]},half=top,open=false]')
                        W.set(ox, y0 + 2, oz, r.choice(('potted_poppy', 'potted_cornflower', 'potted_fern',
                            'potted_oxeye_daisy', 'potted_dandelion',
                            'potted_blue_orchid' if False else 'potted_azure_bluet', 'potted_allium')))
                        V.cpt('pots de fleurs')
            # cordes par-dessus la rue ou la cour
            if L < 3 or H.n < 2:
                continue
            for lv in range(1, H.n):
                for u in r.sample(range(1, L - 1), min(4, L - 2)):
                    x, z = (x0 + t[0] * u, z0 + t[1] * u)
                    y = F + 4 * lv + 3
                    if r.random() > (0.75 if k == 'S' else 0.3) or not W.solid(x, y, z):
                        continue
                    j = 1
                    while j < 10 and W.gi(x + n[0] * j, y,
                        z + n[1] * j) == 0 and (W.gi(x + n[0] * j, y - 1, z + n[1] * j) == 0):
                        j += 1
                    a, b = (x + n[0] * j, z + n[1] * j)
                    if not 4 <= j <= 9 or not W.solid(a, y,
                        b) or any((math.hypot(x - p, z - q) < 9 and abs(y - w) < 8 for p, w, q in po)):
                        continue
                    mid = (x + n[0] * (j // 2), z + n[1] * (j // 2))
                    if y - V.g(*mid) < 6:
                        continue
                    po.append((x, y, z))
                    p = (x + 0.5 + n[0] * 0.5, y + 0.55, z + 0.5 + n[1] * 0.5)
                    q = (a + 0.5 - n[0] * 0.5, y + 0.5, b + 0.5 - n[1] * 0.5)
                    (V.fanions if riche and k == 'S' else V.linge)(p, q)


def objets(V):
    """tonneaux, sacs, caisses, bois, paniers, echelles, bancs, charrettes, braseros le long des murs"""
    W, s, r = (V.W, V.S, V.r)
    zz, xx = np.nonzero(s.pav & ~s.half)
    ids = list(range(len(zz)))
    r.shuffle(ids)
    po = {}
    LF = {(1, 0): 'west', (-1, 0): 'east', (0, 1): 'north', (0, -1): 'south'}
    for q in ids:
        x, z = (int(xx[q]) + X0, int(zz[q]) + Z0)
        k = (x // 7, z // 7)
        # place, parvis : traites a part
        if 300 <= x <= 480 and 590 <= z <= 706:
            continue
        if any(((k[0] + i, k[1] + j) in po and max(abs(po[k[0] + i, k[1] + j][0] - x),
            abs(po[k[0] + i, k[1] + j][1] - z)) < (5 if V.centre(x, z) else 7) for i in (-1, 0,
            1) for j in (-1, 0, 1))):
            continue
        y = V.g(x, z) + 1
        if W.gi(x, y, z) != 0 or W.gi(x, y + 1, z) != 0 or (x, z) in V.pris:
            continue
        m = [d for d in N4 if W.solid(x + d[0], y, z + d[1]) and W.solid(x + d[0], y + 1, z + d[1])]
        if len(m) != 1:
            continue
        d = m[0]
        t = (abs(d[1]), abs(d[0]))
        if any((W.nm(x + i, y + h, z + j).endswith('_door') for i in (-2, -1, 0, 1, 2) for j in (-2, -1, 0,
            1, 2) for h in (-1, 0, 1))):
            continue
        lg = 1
        while lg < 6 and V.pave(x - d[0] * lg, z - d[1] * lg) and (W.gi(x - d[0] * lg,
            V.g(x - d[0] * lg, z - d[1] * lg) + 1, z - d[1] * lg) == 0):
            lg += 1
        if lg < 3:
            continue
        po[k] = (x, z)
        p = r.random()
        cx, cz = (x + 0.5 + d[0] * 0.15, z + 0.5 + d[1] * 0.15)
        c2 = (x + t[0], z + t[1])
        lib = V.pave(*c2) and V.g(*c2) == y - 1 and (W.gi(c2[0], y, c2[1]) == 0) and W.solid(c2[0] + d[0],
            y, c2[1] + d[1]) and (lg >= 4)
        if p < 0.17:
            W.set(x, y, z, 'barrel[facing=up]')
            if r.random() < 0.4:
                W.set(x, y + 1, z, 'barrel[facing=up]') if r.random() < 0.4 else V.denree(x + 0.5, y + 1,
                    z + 0.5, r.choice(('vin', 'legumes', 'oeufs', 'poterie')))
            if lib:
                W.set(c2[0], y, c2[1], r.choice(('barrel[facing=up]', 'composter[level=6]',
                    'barrel[facing=%s]' % LF[d])))
        elif p < 0.36:
            for i in range(r.randint(2, 4)):
                V.sac(cx + t[0] * (i * 0.42 - 0.5), y, cz + t[1] * (i * 0.42 - 0.5))
        # buches
        elif p < 0.48:
            for h in range(3):
                for i in range(3 - h):
                    W.disp(r.choice(('spruce_log', 'oak_log', 'dark_oak_log')),
                        (cx + t[0] * ((i + h * 0.5) * 0.3 - 0.35), y + 0.15 + h * 0.27,
                        cz + t[1] * ((i + h * 0.5) * 0.3 - 0.35)), (0.28, 0.9, 0.28),
                        (math.sin(math.pi / 4), 0, 0, math.cos(math.pi / 4)) if d[1] else (0, 0,
                        math.sin(math.pi / 4), math.cos(math.pi / 4)), view=0.5)
        # paniers et caisse
        elif p < 0.58:
            for i in (0, 1):
                W.disp('composter[level=0]', (cx + t[0] * (i * 0.55 - 0.28), y + 0.24,
                    cz + t[1] * (i * 0.55 - 0.28)), (0.48, 0.48, 0.48), view=0.5)
                W.disp(r.choice(('hay_block', 'moss_block', 'red_concrete', 'orange_concrete_powder',
                    'white_wool', 'brown_wool', 'lime_wool')), (cx + t[0] * (i * 0.55 - 0.28), y + 0.43,
                    cz + t[1] * (i * 0.55 - 0.28)), (0.38, 0.1, 0.38), view=0.5)
        # echelle appuyee
        elif p < 0.66:
            a = (cx - d[0] * 0.55, y, cz - d[1] * 0.55)
            b = (cx + d[0] * 0.3, y + 3.1, cz + d[1] * 0.3)
            nr = np.cross((t[0], 0, t[1]), np.subtract(b, a))
            nr = nr / np.linalg.norm(nr)
            for sg in (-0.24, 0.24):
                W.beam((a[0] + t[0] * sg, a[1], a[2] + t[1] * sg), (b[0] + t[0] * sg, b[1],
                    b[2] + t[1] * sg), 0.07, 0.07, 'spruce_planks', tuple(nr), view=0.5)
            for h in range(1, 8):
                f = h / 8
                W.disp('spruce_planks', tuple((a[i] + (b[i] - a[i]) * f for i in range(3))), (0.5, 0.05,
                    0.05) if t[0] else (0.05, 0.05, 0.5), view=0.45)
        # banc
        elif p < 0.75:
            W.disp('spruce_planks', (cx, y + 0.45, cz), (1.5, 0.08, 0.36) if t[0] else (0.36, 0.08, 1.5),
                view=0.5)
            for sg in (-0.55, 0.55):
                W.disp('spruce_log', (cx + t[0] * sg, y + 0.2, cz + t[1] * sg), (0.12, 0.42,
                    0.3) if t[0] else (0.3, 0.42, 0.12), view=0.5)
            if r.random() < 0.35:
                V.denree(cx, y + 0.49, cz, r.choice(('oeufs', 'pain', 'poterie')))
        elif p < 0.81:
            W.set(x, y, z, 'water_cauldron[level=3]')
            W.disp('spruce_planks', (cx - d[0] * 0.2 + t[0] * 0.75, y + 0.18,
                cz - d[1] * 0.2 + t[1] * 0.75), (0.3, 0.36, 0.3), view=0.5)
        elif p < 0.87:
            W.set(x, y, z, 'hay_block')
            W.set(c2[0], y, c2[1], 'hay_block[axis=%s]' % ('x' if t[0]
                else 'z')) if lib and r.random() < 0.5 else None
        elif p < 0.93 and lg >= 5:
            C.chariot(W, x + 0.5 - d[0] * 0.7, y, z + 0.5 - d[1] * 0.7, yaw_dir(*t) + math.pi / 2)
            V.cpt('charrettes')
        else:
            # pots, balai, roue
            W.set(x, y, z, r.choice(('potted_fern', 'potted_dandelion', 'decorated_pot',
                'composter[level=4]', 'potted_allium')))
            W.disp('dark_oak_planks', (cx + t[0] * 0.8, y + 0.55, cz + t[1] * 0.8), (0.1, 1.05,
                1.05) if d[0] else (1.05, 1.05, 0.1), (0, 0, math.sin(math.pi / 8),
                math.cos(math.pi / 8)) if d[1] else (math.sin(math.pi / 8), 0, 0, math.cos(math.pi / 8)),
                view=0.5)
        V.cpt('objets de rue')


def betes(V):
    W, s, r = (V.W, V.S, V.r)
    zz, xx = np.nonzero(s.pav & ~s.half)
    n = 0
    po = []
    for _ in range(9000):
        if n >= 105:
            break
        q = r.randrange(len(zz))
        x, z = (int(xx[q]) + X0, int(zz[q]) + Z0)
        y = V.g(x, z) + 1
        if W.gi(x, y, z) or W.gi(x, y + 1, z) or any((abs(x - a) + abs(z - b) < 13 for a, b in po)):
            continue
        e = r.choice(('chicken', 'chicken', 'chicken', 'cat', 'pig', 'passant', 'passant', 'bavards',
            'ane'))
        po.append((x, z))
        n += 1
        if e == 'chicken':
            for i in range(r.randint(1, 3)):
                C.bete(W, x + 0.5 + i * 0.2, y, z + 0.5, 'chicken', r)
                V.cpt('betes')
        elif e in ('cat', 'pig'):
            C.bete(W, x + 0.5, y, z + 0.5, e, r)
            V.cpt('betes')
        elif e == 'ane':
            C.bete(W, x + 0.5, y, z + 0.5, 'donkey', r)
            V.cpt('betes')
        elif e == 'passant':
            V.gens(x + 0.5, y, z + 0.5, r.random() * 360,
                r.choice(('none', 'farmer', 'mason', 'shepherd', 'cartographer', 'none')), fixe=False)
        else:
            c = [(x + i, z + j) for i, j in N4 if V.pave(x + i, z + j) and V.g(x + i,
                z + j) == y - 1 and (W.gi(x + i, y, z + j) == 0) and (W.gi(x + i, y + 1, z + j) == 0)]
            for a, b in c[:2]:
                V.gens(a + 0.5, y, b + 0.5, V.vers(a, b, x, z),
                    r.choice(('none', 'farmer', 'fletcher', 'librarian', 'shepherd', 'mason')))
