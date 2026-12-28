"""Campagne et mobilier : fermes, champs, vergers, arbres, puits, jardins, cours."""
from kit import *
from salvi import feuilles, PIE
from plan import line
import toits as TT
LV = '[persistent=true]'


# arbres
def arbre(W, x, y, z, esp, r):
    """y = 1er bloc d'air"""
    if esp == 'chene':
        h = r.randint(4, 6)
        for q in range(h):
            W.set(x, y + q, z, 'oak_log')
        feuilles(W, x, y + h + 1, z, r.uniform(2.6, 3.6), 'oak_leaves', r)
        for a, b in r.sample([(1, 0), (-1, 0), (0, 1), (0, -1)], 2):
            W.set(x + a, y + h - 1, z + b, 'oak_log[axis=%s]' % ('x' if a else 'z'))
    elif esp == 'peuplier':
        h = r.randint(11, 17)
        for q in range(h):
            W.set(x, y + q, z, 'poplar_log')
        st = r.choice(('birch_leaves',) + ('birch_leaves',) * 5 + ('oak_leaves',) * 3)
        for q in range(2, h + 3):
            rr = 1.7 if 4 < q < h - 2 else 1.05 if q < h + 1 else 0.6
            for i in (-2, -1, 0, 1, 2):
                for j in (-2, -1, 0, 1, 2):
                    if math.hypot(i, j) <= rr + r.random() * 0.35 and W.gi(x + i, y + q, z + j) == 0:
                        W.set(x + i, y + q, z + j, st + LV)
    elif esp == 'cypres':
        h = r.randint(7, 10)
        for q in range(h - 1):
            W.set(x, y + q, z, 'spruce_log')
        for q in range(1, h + 1):
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    if abs(i) + abs(j) <= (1 if q < h - 2 else 0) and W.gi(x + i, y + q, z + j) == 0:
                        W.set(x + i, y + q, z + j, 'spruce_leaves' + LV)
    elif esp == 'fruit':
        h = r.randint(2, 3)
        for q in range(h):
            W.set(x, y + q, z, 'cherry_log' if r.random() < 0.25 else 'oak_log')
        feuilles(W, x, y + h, z, r.uniform(1.5, 2.1),
            r.choice(('oak_leaves', 'flowering_azalea_leaves', 'azalea_leaves', 'cherry_leaves')), r)
    elif esp == 'saule':
        h = 4
        for q in range(h):
            W.set(x, y + q, z, 'mangrove_log' if False else 'oak_log')
        feuilles(W, x, y + h, z, 2.8, 'azalea_leaves', r)
        for _ in range(10):
            i, j = (r.randint(-3, 3), r.randint(-3, 3))
            if W.nm(x + i, y + h - 1, z + j).endswith('leaves'):
                for q in range(1, 3):
                    if W.gi(x + i, y + h - 1 - q, z + j) == 0:
                        W.set(x + i, y + h - 1 - q, z + j, 'azalea_leaves' + LV)


def sol_plat(W, s, x0, z0, x1, z1, F, mat='grass_block', bord=3):
    for x in range(x0 - bord, x1 + bord + 1):
        for z in range(z0 - bord, z1 + bord + 1):
            if not (X0 <= x < X1 and Z0 <= z < Z1):
                continue
            e = max(x0 - x, x - x1, z0 - z, z - z1, 0)
            g = g_(s, x, z)
            y = F if e == 0 else max(F - (e + 1), min(F + (e + 1), g))
            W.fill(x, min(g, y) - 1, z, x, y - 1, z, 'dirt')
            W.set(x, y, z, mat if e == 0 else 'grass_block' if not s.road[z - Z0, x - X0] else 'dirt_path')
            if g >= y or e == 0:
                W.fill(x, y + 1, z, x, max(g, y) + 3, z, 'air')
            s.T[z - Z0, x - X0] = y
            s.half[z - Z0, x - X0] = False


def batisse(W, x0, z0, x1, z1, F, h, mur, ax='x', colomb=False, r=None):
    """murs + toit ; renvoie rien"""
    for x, z in perim(x0, z0, x1, z1):
        W.set(x, F, z, 'cobblestone')
        for q in range(1, h + 1):
            coin = x in (x0, x1) and z in (z0, z1)
            t = x - x0 if z in (z0, z1) else z - z0
            W.set(x, F + q, z, 'cobblestone' if q == 1 else 'dark_oak_log' if colomb
                and (coin or t % 3 == 0 or q == h) else mur)
    toit(W, x0, z0, x1, z1, F + h + 1, ax, croupe=False, mur=mur)


def ferme(W, s, x0, z0, F, r, ori=1):
    """cour de ferme 26 x 24 : maison, etable, grange, pigeonnier, puits, fumier, potager, enclos"""
    X = lambda a: x0 + a if ori > 0 else x0 + 25 - a
    rt = random.Random(x0 * 31 + z0)
    c1 = TT.tirage(TT.FERME, rt)
    cv = lambda: COUV.__setitem__(0, TT.TON[c1 if rt.random() < 0.6 else TT.tirage(TT.FERME, rt)])
    cv()
    E_, O_ = ('east', 'west') if ori > 0 else ('west', 'east')

    def rc(a, b):
        return (min(X(a), X(b)), max(X(a), X(b)))

    pis = r.choice(('packed_mud', 'mud_bricks', 'packed_mud'))
    for a in range(26):
        for b in range(24):
            if 8 <= b <= 17 and 1 <= a <= 24:
                W.set(X(a), F, z0 + b, r.choice(('coarse_dirt', 'coarse_dirt', 'dirt_path', 'gravel',
                    'packed_mud')))
    # maison (2 niveaux) a=1..11 b=0..7
    a0, a1 = rc(1, 11)
    z1 = z0 + 7
    batisse(W, a0, z0, a1, z1, F, 7, pis, 'x', True)
    for x in range(a0 + 1, a1):
        for z in range(z0 + 1, z1):
            W.set(x, F, z, 'packed_mud' if r.random() < 0.7 else 'mud_bricks')
            W.fill(x, F + 1, z, x, F + 7, z, 'air')
            W.set(x, F + 4, z, 'spruce_planks' if x % 3 else 'stripped_spruce_log[axis=z]')
    d = X(6)
    porte(W, d, z1, (0, -1), 1, F + 1, bois='spruce')
    for a in (3, 9):
        W.set(X(a), F + 2, z1, 'spruce_trapdoor[facing=south,half=bottom,open=true]' if False
            else 'glass_pane')
        W.set(X(a), F + 6, z1, 'glass_pane')
        W.set(X(a), F + 6, z0, 'glass_pane')
    for a in (2, 4, 8, 10):
        W.set(X(a), F + 2, z1 + 1, 'spruce_trapdoor[facing=south,half=bottom,open=true]')
    hx = X(1) + (1 if ori > 0 else -1)
    W.set(hx, F + 1, z0 + 3, 'campfire[lit=true,facing=%s]' % E_)
    W.set(hx, F, z0 + 3, 'bricks')
    W.set(hx, F + 3, z0 + 3, 'bricks')
    W.fill(hx, F + 4, z0 + 3, hx, F + 12, z0 + 3, 'bricks')
    W.set(hx, F + 13, z0 + 3, 'brick_wall')
    W.set(hx, F + 1, z0 + 2, 'cauldron')
    W.set(hx, F + 1, z0 + 4, 'barrel[facing=up]')
    W.set(hx, F + 1, z0 + 1, 'crafting_table')
    W.set(X(5), F + 1, z0 + 1, 'chest[facing=south]')
    W.set(X(6), F + 1, z0 + 1, 'loom')
    W.set(X(7), F + 1, z0 + 1, 'barrel[facing=south]')
    W.set(X(4), F + 1, z0 + 4, 'spruce_fence')
    W.set(X(4), F + 2, z0 + 4, 'spruce_pressure_plate')
    W.set(X(5), F + 1, z0 + 4, f'spruce_stairs[facing={E_}]')
    W.set(X(4), F + 3, z0 + 3, 'lantern[hanging=true]')
    for y in range(F + 1, F + 5):
        W.set(X(10), y, z0 + 1, 'ladder[facing=south]')
    for k, (a, c) in enumerate(((2, 'brown'), (4, 'gray'), (6, 'white'))):
        W.set(X(a), F + 5, z0 + 1, f'{c}_bed[part=head,facing=north]')
        W.set(X(a), F + 5, z0 + 2, f'{c}_bed[part=foot,facing=north]')
    W.set(X(8), F + 5, z0 + 6, 'chest[facing=north]')
    W.set(X(9), F + 5, z0 + 6, 'hay_block')
    W.set(X(8), F + 5, z0 + 1, 'spruce_planks')
    W.set(X(8), F + 6, z0 + 1, 'candle[candles=2,lit=true]')
    # etable + fenil a=14..24 b=0..7
    cv()
    a0, a1 = rc(14, 24)
    batisse(W, a0, z0, a1, z1, F, 5, pis, 'x', False)
    for x in range(a0 + 1, a1):
        for z in range(z0 + 1, z1):
            W.set(x, F, z, 'coarse_dirt')
            W.fill(x, F + 1, z, x, F + 5, z, 'air')
    for q in range(1, 4):
        for a in (18, 19, 20):
            W.set(X(a), F + q, z1, 'air')
    W.set(X(18), F + 1, z1, 'spruce_fence_gate[facing=south]')
    W.set(X(19), F + 1, z1, 'spruce_fence_gate[facing=south]')
    W.set(X(20), F + 1, z1, 'spruce_fence_gate[facing=south]')
    for a in (16, 18, 20, 22):
        W.fill(X(a), F + 1, z0 + 1, X(a), F + 1, z0 + 3, 'spruce_fence')
        W.set(X(a), F + 2, z0 + 3, 'spruce_fence')
    for a in (15, 17, 19, 21, 23):
        W.set(X(a), F + 1, z0 + 1, 'hay_block' if a % 4 == 1 else 'water_cauldron[level=2]')
    W.set(X(23), F + 1, z0 + 6, 'hay_block')
    W.set(X(23), F + 2, z0 + 6, 'hay_block')
    W.set(X(22), F + 1, z0 + 6, 'hay_block')
    W.set(X(15), F + 1, z0 + 6, 'composter[level=5]')
    W.set(X(19), F + 5, z0 + 4, 'spruce_log[axis=x]')
    W.set(X(19), F + 4, z0 + 4, 'lantern[hanging=true]')
    for k in range(2):
        bete(W, X(17 + k * 4) + 0.5, F + 1, z0 + 5.5, r.choice(('cow', 'cow', 'sheep', 'pig')), r)
    cv()
    # grange a claire-voie a=15..24 b=16..23
    a0, a1 = rc(15, 24)
    zb0, zb1 = (z0 + 16, z0 + 23)
    for x in range(a0, a1 + 1):
        for z in range(zb0, zb1 + 1):
            W.set(x, F, z, 'packed_mud')
            W.fill(x, F + 1, z, x, F + 6, z, 'air')
            if x in (a0, a1) and (z - zb0) % 7 == 0 or (z in (zb0, zb1) and (x - a0) % 3 == 0):
                W.fill(x, F + 1, z, x, F + 5, z, 'dark_oak_log')
            elif z == zb1 or x == a1 or x == a0:
                W.fill(x, F + 1, z, x, F + 4, z, 'spruce_planks')
                W.set(x, F + 5, z, 'spruce_fence')
            if z in (zb0, zb1):
                W.set(x, F + 5, z, 'dark_oak_log[axis=x]')
    toit(W, a0, zb0, a1, zb1, F + 6, 'x', croupe=False, mur='spruce_planks')
    for _ in range(16):
        x, z = (r.randint(a0 + 1, a1 - 1), r.randint(zb0 + 3, zb1 - 1))
        q = 1
        while W.nm(x, F + q, z) == 'hay_block' and q < 4:
            q += 1
        W.set(x, F + q, z, 'hay_block')
    chariot(W, X(17) + 0.5, F + 1, z0 + 13.5, r.random() * 3)
    COUV[0] = None
    # pigeonnier albigeois sur piliers a=3..6 b=18..21
    a0, a1 = rc(2, 6)
    zp = z0 + 17
    for x in (a0, a1):
        for z in (zp, zp + 4):
            W.fill(x, F + 1, z, x, F + 4, z, 'bricks')
    for x in range(a0, a1 + 1):
        for z in range(zp, zp + 5):
            W.set(x, F + 5, z, 'spruce_planks')
            b = x in (a0, a1) or z in (zp, zp + 4)
            for q in (6, 7, 8, 9):
                W.set(x, F + q, z, ('dark_oak_log' if x in (a0, a1) and z in (zp,
                    zp + 4) else pis) if b else 'air')
    for q in (7, 8):
        W.set((a0 + a1) // 2, F + q, zp + 4,
            'spruce_trapdoor[facing=south,half=bottom,open=false]' if False else 'iron_bars')
    toit(W, a0, zp, a1, zp + 4, F + 10, 'x', croupe=True, pente=1)
    for y in range(F + 1, F + 6):
        W.set(a0 + 1, y, zp, 'ladder[facing=south]') if False else W.set(a0, y, zp + 1,
            'ladder[facing=%s]' % 'south')
    W.set(a0, F + 6, zp + 1, 'air')
    W.set(a0, F + 7, zp + 1, 'air')
    # puits, fumier, bois, potager, enclos
    px, pz = (X(12), z0 + 11)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            W.set(px + i, F + 1, pz + j, 'cobblestone' if i or j else 'air')
            W.set(px + i, F, pz + j, 'cobblestone' if i or j else 'water')
    W.fill(px, F - 6, pz, px, F - 1, pz, 'water')
    for i in (-1, 1):
        W.fill(px + i, F + 2, pz, px + i, F + 3, pz, 'spruce_fence')
    for i in (-1, 0, 1):
        W.set(px + i, F + 4, pz, 'spruce_slab')
    for i, j in ((0, 0), (1, 0), (0, 1), (1, 1), (2, 1)):
        W.set(X(22) + i - 1, F + 1, z0 + 10 + j, 'podzol' if (i + j) % 2 else 'mud')
    for i in range(3):
        for j in range(1 + i % 2 + 1):
            W.set(X(1), F + 1 + j, z0 + 10 + i, 'oak_log[axis=x]')
    for a in range(8, 14):
        for b in range(18, 24):
            x = X(a)
            z = z0 + b
            if a in (8, 13) or b in (18, 23):
                W.set(x, F + 1, z, 'spruce_fence' if not (a == 10 and b == 18)
                    else 'spruce_fence_gate[facing=north]')
            else:
                W.set(x, F, z, 'farmland[moisture=7]')
                W.set(x, F + 1, z, ('carrots[age=7]', 'beetroots[age=3]', 'wheat[age=5]',
                    'beetroots[age=2]')[b % 4])
    for _ in range(3):
        bete(W, X(r.randint(8, 21)) + 0.5, F + 1, z0 + r.randint(9, 15) + 0.5, 'chicken', r)


def bete(W, x, y, z, esp, r):
    d = {'id': 'minecraft:' + esp, 'Pos': [Do(x), Do(y), Do(z)], 'Rotation': [float(r.randint(0, 359)),
        0.0], 'PersistenceRequired': By(1), 'Tags': ['albi']}
    if esp == 'sheep':
        d['Color'] = By(r.choice((0, 0, 0, 12, 8)))
    W.ent(d)


def chariot(W, x, y, z, a):
    q = yaw(a)
    C, S = (math.cos(a), math.sin(a))
    p = lambda dx, dy, dz: (x + dx * C + dz * S, y + dy, z - dx * S + dz * C)
    W.disp('spruce_planks', p(0, 0.75, 0), (1.3, 0.12, 2.4), q)
    for sg in (-1, 1):
        W.disp('spruce_planks', p(sg * 0.65, 1.05, 0), (0.08, 0.5, 2.4), q)
        W.disp('dark_oak_log', p(sg * 0.4, 0.7, 1.9), (0.1, 0.1, 1.6), q)
        for k in range(2):
            W.disp('dark_oak_planks', p(sg * 0.8, 0.6, -0.3), (0.12, 1.15, 1.15),
                qm(q, (math.sin(k * math.pi / 8), 0, 0, math.cos(k * math.pi / 8))))
    W.disp('hay_block', p(0, 1.15, -0.2), (1.1, 0.7, 1.7), q)


def moulin(W, s, x, z, F, r):
    """moulin-tour a vent"""
    cyl(W, s, x + 0.5, z + 0.5, 4.2, F + 11, PIE)
    cyl(W, s, x + 0.5, z + 0.5, 2.9, F + 11, 'air', y0=F + 1)
    cyl(W, s, x + 0.5, z + 0.5, 2.9, F, 'stone_bricks', y0=F)
    for y in (F + 5, F + 10):
        cyl(W, s, x + 0.5, z + 0.5, 2.9, y, 'spruce_planks', y0=y)
    cone(W, x + 0.5, z + 0.5, 5.0, F + 12, 1.1)
    porte(W, x, z + 4, (0, -1), 2, F + 1, bois='spruce')
    for y in range(F + 1, F + 11):
        W.set(x - 2, y, z, 'ladder[facing=east]')
    W.set(x, F + 6, z, 'smooth_stone')
    W.set(x, F + 7, z, 'smooth_stone_slab')
    W.set(x + 1, F + 6, z, 'barrel[facing=up]')
    W.set(x + 2, F + 1, z, 'hay_block')
    W.set(x, F + 4, z, 'lantern[hanging=true]')
    W.beam((x + 0.5, F + 10, z + 4.2), (x + 0.5, F + 10, z + 6.1), 0.35, 0.35, 'dark_oak_log', (0, 1, 0),
        view=1.5)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2 + 0.2
        ux, uy = (math.cos(a), math.sin(a))
        W.beam((x + 0.5, F + 10, z + 5.9), (x + 0.5 + ux * 7.5, F + 10 + uy * 7.5, z + 5.9), 0.22, 0.16,
            'dark_oak_log', (0, 0, 1), view=2)
        c = (x + 0.5 + ux * 4.6 - uy * 0.55, F + 10 + uy * 4.6 + ux * 0.55, z + 5.95)
        W.disp('white_wool', c, (5.4, 1.1, 0.05), (0, 0, math.sin(a / 2), math.cos(a / 2)), view=2)


def moulin_eau(W, s, x, z, F, r):
    """moulin du Chapitre : batiment sur la rive, roue a aubes"""
    for a in range(x, x + 13):
        for b in range(z, z + 10):
            for y in range(58, F + 1):
                W.set(a, y, b, PIE)
    batisse(W, x, z, x + 12, z + 9, F, 6, 'bricks', 'x')
    for a in range(x + 1, x + 12):
        for b in range(z + 1, z + 9):
            W.set(a, F, b, 'stone_bricks')
            W.fill(a, F + 1, b, a, F + 6, b, 'air')
    porte(W, x + 6, z + 9, (0, -1), 1, F + 1)
    for c in (3, 8):
        W.set(x + c, F + 1, z + 3, 'smooth_stone')
        W.set(x + c, F + 2, z + 3, 'smooth_stone_slab')
        W.disp('spruce_planks', (x + c + 0.5, F + 3.2, z + 3.5), (1.0, 0.6, 1.0))
        W.set(x + c + 1, F + 1, z + 3, 'barrel[facing=up]')
        W.set(x + c, F + 1, z + 7, 'hay_block')
    W.set(x + 6, F + 6, z + 5, 'spruce_log[axis=x]')
    W.set(x + 6, F + 5, z + 5, 'lantern[hanging=true]')
    for wx in (x + 3.5, x + 9.5):
        c = (wx, 65.6, z - 1.1)
        for k in range(8):
            a = k * math.pi / 8 * 2
            W.beam((c[0], c[1], c[2]), (c[0] + 2.8 * math.cos(a), c[1] + 2.8 * math.sin(a), c[2]), 0.2, 1.3,
                'dark_oak_planks', (0, 0, 1), view=1.2)
            W.disp('spruce_planks', (c[0] + 2.7 * math.cos(a), c[1] + 2.7 * math.sin(a), c[2]), (0.8, 0.12,
                1.6), (0, 0, math.sin(a / 2), math.cos(a / 2)), view=1.2)


def eglise(W, s, x0, z0, x1, z1, F, nom, h=9, clocher='ouest', r=None):
    """petite eglise gothique meridionale, choeur a l'est"""
    cz = (z0 + z1 + 1) / 2
    hw = (z1 - z0 + 1) / 2
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x > x1 - hw and math.hypot(x + 0.5 - (x1 + 1 - hw), z + 0.5 - cz) > hw:
                continue
            for y in range(min(g_(s, x, z), F) - 2, F + h + 3):
                W.set(x, y, z, PIEB_ if y < F + 2 else BRQ)
    salle(W, x0 + 2, z0 + 2, int(x1 - hw), z1 - 2, F + 1, h + 1, lambda i,
        j: 'terracotta' if (i + j) % 2 else 'smooth_stone', 'ogive', max(1, int((x1 - hw - x0 - 1) // 5)),
        1, 'white_terracotta', mur=('red_terracotta', 'white_terracotta', 'lapis_block',
        'yellow_terracotta'))
    for x in range(int(x1 - hw) + 1, x1):
        for z in range(z0 + 2, z1 - 1):
            q = math.hypot(x + 0.5 - (x1 + 1 - hw), z + 0.5 - cz)
            if q < hw - 1.9:
                W.set(x, F, z, 'smooth_stone')
                W.fill(x, F + 1, z, x, F + int(h * 0.55 + h * 0.4 * math.sqrt(max(0,
                    1 - (q / (hw - 1.5)) ** 2))), z, 'air')
    ax = int(x1 - 3)
    autel(W, ax, F + 1, int(cz), 'west', ('red_terracotta', 'blue_terracotta', 'lapis_block',
        'green_terracotta', 'red_wool'))
    statue(W, ax + 0.75, F + 3.6, cz + 0.5 if False else int(cz) + 0.5, 'west', 'blue_wool', 'white_wool',
        'white_terracotta', 0.9, True)
    for x in range(x0 + 4, int(x1 - hw) - 1, 2):
        for z in range(z0 + 3, z1 - 2):
            if abs(z + 0.5 - cz) > 1:
                W.set(x, F + 1, z, 'spruce_stairs[facing=west]') if z not in (z0 + 2, z1 - 2) else None
    porte(W, x0, int(cz), (1, 0), 2, F + 1)
    W.set(x0 + 3, F + 1, z0 + 2, 'water_cauldron[level=3]')
    # emmarchement
    for k in range(1, 9):
        hm = F - k * 0.5 + 0.5
        f = math.floor(hm)
        q = [g_(s, x0 - k, int(cz) + u) for u in (-1, 0, 1)]
        if k > 1 and hm <= max(q):
            break
        for u in (-1, 0, 1):
            W.fill(x0 - k, min(q), int(cz) + u, x0 - k, f, int(cz) + u, 'stone_bricks')
            W.fill(x0 - k, f + 1, int(cz) + u, x0 - k, f + 4, int(cz) + u, 'air')
            if hm > f:
                W.set(x0 - k, f + 1, int(cz) + u, 'stone_brick_slab')
    n = max(1, int((x1 - hw - x0 - 1) // 5))
    w = (int(x1 - hw) - x0 - 1) / n
    for i in range(n):
        x = int(x0 + 2 + w * (i + 0.5))
        baie(W, x, z0, (0, 1), 2, F + 4, h - 4, 1, 'blue_stained_glass_pane')
        baie(W, x, z1, (0, -1), 2, F + 4, h - 4, 1, 'red_stained_glass_pane')
        pend(W, x, int(cz), F + 2, 16)
        for z in (z0 - 1, z1 + 1):
            xx = int(x0 + 2 + w * i)
            for y in range(g_(s, xx, z) - 1, F + h):
                W.set(xx, y, z, BRQ)
    eclaire(W, x0 + 2, z0 + 2, int(x1 - hw), z1 - 2, F + 3)
    toit(W, x0, z0, int(x1 - hw), z1, F + h + 3, 'x', croupe=False)
    for x in range(int(x1 - hw) + 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            q = math.hypot(x + 0.5 - (x1 + 1 - hw), z + 0.5 - cz)
            if q <= hw + 0.9:
                v = F + h + 3 + max(0, hw - q) * 0.5
                f = math.floor(v * 2) / 2
                W.set(x, int(f), z, W.pick(TUILE) + ('[type=bottom]' if f % 1 == 0 else '[type=double]'))
    # clocher-mur a arcades (type toulousain)
    for z in range(z0 + 1, z1):
        t = abs(z + 0.5 - cz)
        H = F + h + 4 + int(max(0, hw - t) * 1.3) + 2
        for y in range(F + h + 2, H):
            W.set(x0, y, z, BRQ)
            W.set(x0 + 1, y, z, BRQ) if y < F + h + 5 else None
    c = int(cz)
    for b in (-2, 2):
        if z0 + 1 < c + b < z1 - 1:
            W.fill(x0, F + h + 6, c + b, x0, F + h + 8, c + b, 'air')
            W.set(x0, F + h + 9, c + b, BRQ)
            W.set(x0, F + h + 8, c + b, 'bell[attachment=ceiling,facing=east]')
    W.disp('gold_block', (x0 + 0.5, F + h + int(hw * 1.3) + 8.2, cz), (0.14, 1.7, 0.14), view=1.2)
    W.disp('gold_block', (x0 + 0.5, F + h + int(hw * 1.3) + 8.5, cz), (0.14, 0.14, 0.9), view=1.2)
    W.text((x0 - 0.08, F + 4.2, cz), 90, nom, 1.0, '#f4e6c2', 260)


PIEB_ = [('cobblestone', 3), ('stone_bricks', 2), ('andesite', 1)]


def halle(W, s, x0, z0, x1, z1, F):
    """place du marche couvert"""
    pave = [('cobblestone', 5), ('andesite', 2), ('gravel', 1), ('stone', 1)]
    sol_plat(W, s, x0, z0, x1, z1, F, pave, 0)
    a, b, c, d = (x0 + 9, x1 - 9, z0 + 9, z1 - 10)
    for x in range(a, b + 1):
        for z in range(c, d + 1):
            k = min(z - c, d - z, x - a, b - x)
            W.set(x, F, z, 'smooth_stone' if (x + z) % 2 else 'stone_bricks')
            if (x - a) % 5 == 0 and (z - c) % 5 == 0 or (x == b and (z - c) % 5 == 0):
                W.set(x, F + 1, z, 'stone_bricks')
                W.fill(x, F + 2, z, x, F + 5 + min(k // 2, 3), z, 'dark_oak_log')
            if (z - c) % 5 == 0:
                W.set(x, F + 5 + min(k // 2, 3), z, 'dark_oak_log[axis=x]')
    COUV[0] = TT.TON['lauze']
    toit(W, a, c, b, d, F + 6, 'x', croupe=True)
    COUV[0] = None
    r = random.Random(9)
    cols = ['red_wool', 'blue_wool', 'yellow_wool', 'green_wool', 'white_wool', 'orange_wool']

    def etal(x, z, i, toile=True):
        for q in (0, 1, 2):
            W.set(x + q, F + 1, z, 'barrel[facing=up]' if q % 2 else 'spruce_planks')
        g = ('melon', 'hay_block', cols[i % 6], 'decorated_pot', 'composter[level=7]', 'cake', 'red_wool',
            'light_blue_wool', 'brown_wool')
        for q in (0, 1, 2):
            W.set(x + q, F + 2, z, ('potted_oxeye_daisy', 'brown_carpet', 'white_carpet', 'decorated_pot',
                'candle[candles=2,lit=true]', 'cake', 'yellow_carpet', 'blue_carpet')[(i * 3 + q) % 8])
        if toile:
            for q in (0, 2):
                W.set(x + q, F + 1, z + 1, 'spruce_fence')
                W.set(x + q, F + 2, z + 1, 'spruce_fence')
                W.set(x + q, F + 3, z + 1, 'spruce_fence')
            for q in range(3):
                for j in (0, 1):
                    W.set(x + q, F + 4, z + j, cols[(i + q % 2 * 3) % 6].replace('wool',
                        'carpet')) if False else W.set(x + q, F + 4, z + j, cols[(i + q % 2 * 3) % 6])

    W.set((a + b) // 2, F + 5 + 3, (c + d) // 2, 'dark_oak_log[axis=x]')
    for x in (a + 5, b - 5):
        pend(W, x, (c + d) // 2 + 1, F + 1)
    # pilori et puits
    px, pz = (x0 + 4, z1 - 8)
    W.fill(px - 1, F + 1, pz - 1, px + 1, F + 1, pz + 1, 'stone_bricks')
    W.fill(px, F + 2, pz, px, F + 4, pz, 'dark_oak_log')
    W.disp('spruce_planks', (px + 0.5, F + 3.9, pz + 0.5), (1.6, 0.5, 0.2))
    puits(W, x1 - 4, z1 - 8, F)


def puits(W, x, z, F):
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            W.set(x + i, F, z + j, 'stone_bricks')
            W.set(x + i, F + 1, z + j, 'mushroom_stem' if i or j else 'air')
    W.fill(x, F - 6, z, x, F, z, 'water')
    for i in (-1, 1):
        W.fill(x + i, F + 2, z, x + i, F + 3, z, 'dark_oak_fence')
    for i in (-1, 0, 1):
        W.set(x + i, F + 4, z, W.pick(TUILE) + '[type=bottom]')
    W.set(x, F + 3, z, 'iron_chain[axis=y]') if False else None


def couvent(W, s, x0, z0, x1, z1, F, nom):
    """couvent mendiant : eglise au nord, cloitre au sud"""
    sol_plat(W, s, x0, z0, x1, z1, F, 'grass_block', 1)
    eglise(W, s, x0 + 2, z0 + 3, min(x1 - 2, x0 + 46), z0 + 17, F, nom, 12)
    a, b, c, d = (x0 + 2, min(x1 - 2, x0 + 40), z0 + 20, z1 - 2)
    for x in range(a, b + 1):
        for z in range(c, d + 1):
            k = min(x - a, b - x, z - c, d - z)
            cx = min(x - a, b - x) == k
            if k < 7:
                W.set(x, F, z, 'terracotta' if (x + z) % 2 else 'smooth_stone')
            elif abs(x - (a + b) // 2) < 1 or abs(z - (c + d) // 2) < 1:
                W.set(x, F, z, 'gravel')
            elif W.rng.random() < 0.15:
                W.set(x, F + 1, z, W.rng.choice(('oxeye_daisy', 'allium', 'fern', 'poppy')))
            if k in (0, 4):
                for q in range(1, 7):
                    W.set(x, F + q, z, BRQ)
            if k == 4 and (x - a if not cx else z - c) % 4 == 1:
                W.fill(x, F + 3, z, x, F + 4, z, 'glass_pane') if False else None
            if k == 7:
                t = z - c if cx else x - a
                if t % 2 == 0:
                    W.fill(x, F + 1, z, x, F + 3, z, 'calcite_wall')
                elif abs(t - ((d - c) // 2 if cx else (b - a) // 2)) > 1:
                    W.set(x, F + 1, z, 'smooth_sandstone_slab')
                W.set(x, F + 4, z, 'bricks')
            if 0 < k < 4:
                W.set(x, F + 6, z, 'spruce_planks')
            if k <= 8:
                h = F + 7 + min(k, 4 - min(k, 4) + 0 if False else k) * 0.5 if k <= 2 else F + 7 + max(0,
                    4 - k) * 0.5 if k <= 4 else F + 7 - (k - 4) * 0.5
                f = math.floor(h)
                W.set(x, f, z, W.pick(TUILE) + ('[type=bottom]' if h == f else '[type=double]'))
    mx, mz = ((a + b) // 2, (c + d) // 2)
    for x, z, n in ((mx, c + 4, (0, 1)), (mx, d - 4, (0, -1)), (a + 4, mz, (1, 0)), (b - 4, mz, (-1, 0))):
        dx, dz = n
        porte(W, x, z, n, 1, F + 1)
    porte(W, mx - 5, c, (0, 1), 1, F + 1)
    W.fill(mx - 5, F + 1, z0 + 18, mx - 5, F + 2, c - 1, 'air')
    for x in range(a + 1, b, 3):
        for z, f in ((c + 1, 'north'), (d - 1, 'south')):
            if abs(x - mx) > 2 and abs(x - mx + 5) > 1:
                W.set(x, F + 1, z, f'gray_bed[part=head,facing={f}]')
                W.set(x, F + 1, z + (1 if f == 'north' else -1), f'gray_bed[part=foot,facing={f}]')
                W.set(x + 1, F + 1, z, 'chest[facing=%s]' % OPP[f])
    for z in range(c + 6, d - 5, 2):
        W.set(b - 2, F + 1, z, 'dark_oak_planks')
        W.set(b - 2, F + 2, z, 'candle[candles=2,lit=true]')
        W.set(a + 1, F + 1, z, 'bookshelf')
        W.set(a + 1, F + 2, z, 'bookshelf')
    for x, z in ((mx - 8, c + 2), (mx + 8, c + 2), (mx - 8, d - 2), (mx + 8, d - 2), (a + 2, mz),
        (b - 2, mz + 3)):
        W.set(x, F + 5, z, 'lantern[hanging=true]') if W.solid(x, F + 6, z) else None
    for x in range(a + 2, b, 5):
        for z in (c + 2, d - 2):
            lum(W, x, F + 3, z)
    for z in range(c + 3, d, 5):
        for x in (a + 2, b - 2):
            lum(W, x, F + 3, z)
    puits(W, mx, mz, F)


def chaussee(W, s):
    """chaussee (digue) oblique des moulins, barrant le Tarn"""
    from sol import WEIR
    m = (np.abs(s.wrt) < 4.2) & (s.wru > -6) & (s.wru < s.wrl + 6)
    for z, x in zip(*np.nonzero(m)):
        t = s.wrt[z, x]
        wx, wz = (int(x) + X0, int(z) + Z0)
        if not s.lak[z, x] and s.T[z, x] >= 66:
            continue
        h = 67 if t > 1.2 else 66 if t > -0.2 else 65 if t > -1.6 else 64 if t > -3 else 63
        W.fill(wx, 57, wz, wx, h - 1, wz, PIEB_)
        W.set(wx, h, wz, 'cobblestone' if h > 66 else 'mossy_cobblestone_slab[type=bottom,waterlogged=true]'
            if (wx + wz) % 3 else 'cobblestone_slab[type=bottom,waterlogged=true]')
        if h > 66:
            W.set(wx, h + 1, wz, 'air')
        for y in range(h + 1, 69):
            if W.nm(wx, y, wz) == 'water':
                W.set(wx, y, wz, 'air')


# paysage
def arb(W, x, y, z, e, r):
    if X0 + 4 <= x < X1 - 4 and Z0 + 4 <= z < Z1 - 4:
        arbre(W, x, y, z, e, r)


def champs(W, s, libre2, gm, hm, ok=lambda x, z, m=0: True, nb=46):
    T = s.T
    # champs : quartiers et lanieres
    noise = lambda x, z: math.sin(x / 57.0) + math.sin(z / 49.0 + 1) + math.sin((x + z) / 83.0 + 2)
    rg = random.Random(1451)
    xs = [-540]
    while xs[-1] < 1420:
        xs.append(xs[-1] + rg.choice((44, 50, 56, 62)))
    zs = [-540]
    while zs[-1] < 1630:
        zs.append(zs[-1] + rg.choice((36, 42, 48)))
    CU = ['ble', 'ble', 'ble', 'pastel', 'pastel', 'vigne', 'vigne', 'chou', 'chanvre', 'jachere', 'pre',
        'verger', 'seigle']
    ids = W.id
    TT = T
    fer_ = ids('farmland[moisture=7]')
    n = 0
    for i, (xa, xb) in enumerate(zip(xs, xs[1:])):
        for j, (za, zb) in enumerate(zip(zs, zs[1:])):
            if xb <= X0 or xa >= X1 or zb <= Z0 or (za >= Z1):
                continue
            if not ok((xa + xb) // 2, (za + zb) // 2, 40):
                continue
            r = random.Random(i * 7919 + j * 104729)
            mil = ((xa + xb) // 2, (za + zb) // 2)
            bois = noise(*mil) > 1.25 or r.random() < 0.06
            pre = not bois and r.random() < 0.13
            hor = r.random() < 0.5
            w = r.choice((7, 8, 9, 10, 12))
            off = r.randint(0, 5)
            for x in range(max(xa, X0), min(xb, X1)):
                for z in range(max(za, Z0), min(zb, Z1)):
                    if not libre2[z - Z0, x - X0]:
                        continue
                    y = int(TT[z - Z0, x - X0]) + 1
                    pent = gm[z - Z0, x - X0]
                    hors = hm[z - Z0, x - X0]
                    if W.gi(x, y, z) != 0 or not W.nm(x, y - 1, z) in ('grass_block', 'andesite', 'stone',
                        'coarse_dirt', 'mossy_cobblestone'):
                        continue
                    if bois or hors or pent > 0.62:
                        q = r.random()
                        d = 0.026 if bois or hors else 0.011
                        if q < d and W.gi(x + 1, y, z) == 0:
                            arb(W, x, y, z, 'chene' if r.random() < 0.8 else 'cypres' if pent < 0.8
                                else 'saule', r) if W.nm(x, y - 1, z) == 'grass_block' else None
                        elif q < 0.16:
                            W.set(x, y, z, r.choice(('short_grass', 'short_grass', 'fern', 'short_grass',
                                'leaf_litter' if bois else 'short_grass')))
                        elif q < 0.175:
                            W.set(x, y, z, r.choice(('poppy', 'oxeye_daisy', 'azure_bluet', 'cornflower',
                                'sweet_berry_bush[age=2]')))
                        continue
                    bord = x - xa < 1 or z - za < 1
                    # haies et murets
                    if bord:
                        if (x * 7 + z * 3) % 23 > 3:
                            W.set(x, y, z, 'oak_leaves' + LV if (x + z) % 5 else 'azalea_leaves' + LV)
                            if r.random() < 0.35:
                                W.set(x, y + 1, z, 'oak_leaves' + LV)
                            if r.random() < 0.03:
                                arb(W, x, y, z, 'chene', r)
                        continue
                    if x - xa == 1 or z - za == 1 or pre:
                        q = r.random()
                        if q < 0.3:
                            W.set(x, y, z, 'short_grass')
                        elif q < 0.34:
                            W.set(x, y, z, r.choice(('poppy', 'oxeye_daisy', 'dandelion', 'azure_bluet')))
                        elif pre and q < 0.3403:
                            bete(W, x + 0.5, y, z + 0.5, r.choice(('sheep', 'sheep', 'cow', 'horse')),
                                r) if n < nb else None
                            n += 1 if pre and q < 0.3403 else 0
                        continue
                    t = x - xa if hor else z - za
                    l = z - za if hor else x - xa
                    k = (t + off) // w
                    c = CU[(i * 5 + j * 3 + k * 7) % len(CU)]
                    u = (t + off) % w
                    if u == 0:
                        W.set(x, y - 1, z, 'grass_block' if l % 3 else 'coarse_dirt')
                        continue
                    if c in ('ble', 'seigle'):
                        W.a[y - 1 - Y0, z - Z0, x - X0] = fer_
                        W.set(x, y, z, 'wheat[age=%d]' % (7 if c == 'ble' else r.choice((5, 6, 7))))
                    elif c == 'pastel':
                        W.set(x, y - 1, z, 'coarse_dirt' if u % 2 == 0 else 'grass_block')
                        W.set(x, y, z, 'dandelion' if r.random() < 0.75
                            else 'short_grass') if u % 2 else None
                    elif c == 'chou':
                        if u % 2:
                            W.a[y - 1 - Y0, z - Z0, x - X0] = fer_
                            W.set(x, y, z, 'beetroots[age=%d]' % r.choice((2,
                                3)) if k % 2 else 'carrots[age=7]')
                        else:
                            W.set(x, y - 1, z, 'coarse_dirt')
                    elif c == 'chanvre':
                        W.set(x, y - 1, z, 'grass_block')
                        W.set(x, y, z, 'tall_grass[half=lower]')
                        W.set(x, y + 1, z, 'tall_grass[half=upper]')
                    elif c == 'vigne':
                        W.set(x, y - 1, z, 'coarse_dirt')
                        if u % 3 == 1:
                            if l % 4 == 0:
                                W.set(x, y, z, 'spruce_fence')
                            else:
                                W.set(x, y, z, 'azalea_leaves' + LV if r.random() < 0.7 else 'oak_leaves'
                                    + LV)
                    elif c == 'verger':
                        if u % 5 == 3 and l % 5 == 2:
                            arb(W, x, y, z, 'fruit', r)
                        elif r.random() < 0.3 and W.gi(x, y, z) == 0:
                            W.set(x, y, z, 'short_grass')
                    elif c == 'jachere':
                        q = r.random()
                        W.set(x, y - 1, z, 'coarse_dirt') if q < 0.35 else W.set(x, y, z,
                            r.choice(('short_grass', 'poppy', 'cornflower',
                            'short_grass'))) if q < 0.7 else None
                    if c in ('ble', 'seigle') and r.random() < 0.0015:
                        W.set(x, y - 1, z, 'grass_block')
                        W.set(x, y, z, 'hay_block')
                        W.set(x, y + 1, z, 'hay_block') if r.random() < 0.5 else None


def build(W, s, box=None):
    r = random.Random(1450)
    T = s.T
    ok = lambda x, z, m=0: box is None or (box[0] - m <= x <= box[2] + m and box[1] - m <= z <= box[3] + m)
    a = np.abs(s.wt)
    aw = a
    libre = ~s.urb & ~s.lak & ~s.road & ~s.moat & ~s.mon & (a > 19) & (np.abs(s.wnt) > 8)
    rp = np.abs(s.rt) < 20
    libre &= ~rp
    pl = np.zeros_like(libre)
    pl[:] = False
    g = np.abs(np.gradient(T.astype(float), axis=0)) + np.abs(np.gradient(T.astype(float), axis=1))
    k = np.ones(9) / 9
    gm = np.apply_along_axis(lambda q: np.convolve(q, k, 'same'), 0,
        np.apply_along_axis(lambda q: np.convolve(q, k, 'same'), 1, g))
    reserv = np.zeros_like(libre)

    def libre_rect(x0, z0, x1, z1):
        if x0 < 4 or z0 < 4 or x1 > 904 or (z1 > 1110):
            return False
        q = (slice(z0 - Z0, z1 - Z0 + 1), slice(x0 - X0, x1 - X0 + 1))
        return libre[q].all() and (not reserv[q].any()) and (T[q].max() - T[q].min() <= 5)

    def res(x0, z0, x1, z1, m=2):
        reserv[z0 - m - Z0:z1 + m + 1 - Z0, x0 - m - X0:x1 + m + 1 - X0] = True

    # grands etablissements hors les murs
    s.sites = getattr(s, 'sites', [])

    def site(nm, x0, z0, x1, z1, fn):
        F = int(np.median(T[z0 - Z0:z1 - Z0 + 1, x0 - X0:x1 - X0 + 1]))
        res(x0, z0, x1, z1, 3)
        s.sites.append((nm, (x0 + x1) // 2, F + 1, (z0 + z1) // 2))
        if ok((x0 + x1) // 2, (z0 + z1) // 2, 30):
            fn(F)

    site('Couvent des Cordeliers', 556, 1012, 606, 1062,
        lambda F: couvent(W, s, 556, 1012, 606, 1062, F, 'COUVENT DES CORDELIERS'))

    def lep(F):
        sol_plat(W, s, 176, 868, 205, 884, F)
        eglise(W, s, 178, 870, 192, 880, F, 'CHAPELLE SAINT-MARTIN', 7)

    site('Léproserie Saint-Martin', 176, 868, 205, 884, lep)
    site('Moulin à vent', 846, 642, 858, 654,
        lambda F: (sol_plat(W, s, 846, 642, 858, 654, F), moulin(W, s, 852, 648, F, r)))
    site('Moulin à vent du nord', 250, 92, 262, 104,
        lambda F: (sol_plat(W, s, 250, 92, 262, 104, F), moulin(W, s, 256, 98, F, r)))
    if ok(620, 340, 60):
        chaussee(W, s)
        z = max((z for z in range(330, 425) if s.lak[z - Z0, 592 - X0])) - 5
        moulin_eau(W, s, 585, z, 69, r)
        s.sites.append(('Moulin du Chapitre', 591, 70, z + 5))
        res(583, z - 2, 600, z + 12)
    # abords du pont
    res(470, 262, 505, 312)
    res(538, 404, 574, 436)
    # fermes
    nf = 0
    cand = [(x, z) for x in range(10, 880, 7) for z in range(10, 1085, 7)]
    r.shuffle(cand)
    fer = []
    rd = np.zeros_like(libre)
    for x, z in cand:
        if nf >= 27:
            break
        if not libre_rect(x - 1, z - 1, x + 27, z + 25) or any((math.hypot(x - u, z - v) < 78 for u,
            v in fer)):
            continue
        q = s.road[max(0, z - 18 - Z0):z + 44 - Z0, max(0, x - 18 - X0):x + 46 - X0]
        if not q.any():
            continue
        fer.append((x, z))
        nf += 1
        res(x, z, x + 25, z + 23, 3)
        F = int(np.median(T[z - Z0:z + 24 - Z0, x - X0:x + 26 - X0]))
        if ok(x + 13, z + 12, 20):
            sol_plat(W, s, x, z, x + 25, z + 23, F)
            ferme(W, s, x, z, F, random.Random(x * 1000 + z), r.choice((1, -1)))
        else:
            r.choice((1, -1))
        s.sites.append(('Ferme', x + 13, F + 1, z + 12))
    s.fermes = fer
    import animation
    reserv |= animation.patures(W, s, libre & ~reserv & (aw > 30), 16, random.Random(1460))
    libre2 = libre & ~reserv
    champs(W, s, libre2, gm, np.zeros_like(libre), ok)
    # ripisylve, bords de chemins, ravin
    nr = s.lak.copy()
    for _ in range(9):
        nr = nr | dec(nr, 1, 0) | dec(nr, -1, 0) | dec(nr, 0, 1) | dec(nr, 0, -1)
    zz, xx = np.nonzero((nr & ~s.lak | rp) & ~s.urb & ~s.road & ~s.moat & ~s.mon & ~reserv & (a > 7)
        & (np.abs(s.wnt) > 6))
    for z, x in zip(zz.tolist(), xx.tolist()):
        wx, wz = (x + X0, z + Z0)
        if not ok(wx, wz):
            continue
        y = int(T[z, x]) + 1
        q = r.random()
        if W.gi(wx, y, wz) != 0 or W.nm(wx, y - 1, wz) != 'grass_block':
            continue
        if q < 0.012:
            arbre(W, wx, y, wz, 'peuplier' if y < 74 else 'chene', r)
        elif q < 0.02:
            arbre(W, wx, y, wz, 'saule', r)
        elif q < 0.3:
            W.set(wx, y, wz, r.choice(('short_grass', 'fern', 'short_grass')))
    m = s.road.copy()
    e = dec(m, 3, 0) | dec(m, -3, 0) | dec(m, 0, 3) | dec(m, 0, -3)
    zz, xx = np.nonzero(e & ~m & libre2)
    for z, x in zip(zz.tolist(), xx.tolist()):
        if r.random() < 0.022 and ok(x + X0, z + Z0):
            y = int(T[z, x]) + 1
            if W.nm(x + X0, y - 1, z + Z0) in ('grass_block', 'farmland', 'coarse_dirt'):
                W.set(x + X0, y - 1, z + Z0, 'grass_block')
                W.set(x + X0, y, z + Z0, 'air')
                arbre(W, x + X0, y, z + Z0, r.choice(('chene', 'peuplier', 'cypres')), r)


N4 = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def comps(m):
    lab = np.zeros(m.shape, int)
    n = 0
    out = []
    for a, b in zip(*np.nonzero(m)):
        if lab[a, b]:
            continue
        n += 1
        q = [(a, b)]
        lab[a, b] = n
        for u, v in q:
            for da, db in N4:
                c = (u + da, v + db)
                if 0 <= c[0] < m.shape[0] and 0 <= c[1] < m.shape[1] and m[c] and (not lab[c]):
                    lab[c] = n
                    q.append(c)
        out.append(q)
    return (lab, out)


def ville(W, s, box=None):
    """jardins, places, mobilier des rues"""
    r = random.Random(1500)
    T = s.T
    ok = lambda x, z: box is None or (box[0] <= x <= box[2] and box[1] <= z <= box[3])
    Y = s.P['yard']
    lb, co = comps(Y)
    for c in co:
        a, b = c[len(c) // 2]
        if not ok(X0 + 3 * b + 1, Z0 + 3 * a + 1):
            continue
        kind = 'pave' if len(c) < 4 else r.choice(('jardin', 'jardin', 'potager', 'potager', 'cour'))
        cells = [(X0 + 3 * q + u, Z0 + 3 * p + v) for p, q in c for u in range(3) for v in range(3)]
        S_ = set(cells)
        rc_ = random.Random(int(a) * 997 + int(b))
        clot = rc_.choice(('muret', 'muret', 'lierre', 'palis', 'palis', 'haie', 'haie', 'ouvert'))
        for x, z in cells:
            y = int(T[z - Z0, x - X0]) + 1
            if W.gi(x, y, z) != 0 or W.nm(x, y - 1, z) not in ('grass_block', 'dirt'):
                continue
            bd = any(((x + i, z + j) not in S_ for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))))
            rue = any((s.pav[z + j - Z0, x + i - X0] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))))
            if rue and kind != 'pave':
                if (x * 3 + z) % 9 == 4:
                    W.set(x, y, z, 'spruce_fence_gate[facing=%s]' % ('south' if s.pav[z + 1 - Z0,
                        x - X0] or s.pav[z - 1 - Z0, x - X0] else 'east'))
                elif clot in ('muret', 'lierre'):
                    W.set(x, y, z, rc_.choice(('cobblestone', 'cobblestone', 'mossy_cobblestone',
                        'andesite')))
                    if clot == 'lierre' and rc_.random() < 0.45:
                        W.set(x, y + 1, z, 'oak_leaves' + LV)
                    elif rc_.random() < 0.85:
                        W.set(x, y + 1, z, rc_.choice(('cobblestone_wall', 'cobblestone_slab',
                            'cobblestone_wall', 'mossy_cobblestone_wall')))
                elif clot == 'palis':
                    W.set(x, y, z, 'spruce_fence')
                    W.set(x, y - 1, z, 'coarse_dirt')
                elif clot == 'haie':
                    W.set(x, y, z, 'oak_leaves' + LV if rc_.random() < 0.7 else 'azalea_leaves' + LV)
                    if rc_.random() < 0.5:
                        W.set(x, y + 1, z, 'oak_leaves' + LV)
                elif rc_.random() < 0.3:
                    W.set(x, y, z, rc_.choice(('short_grass', 'fern', 'oak_leaves' + LV)))
                continue
            if kind in ('pave', 'cour'):
                W.set(x, y - 1, z, r.choice(('cobblestone',) * 6 + ('andesite',) * 3 + ('stone', 'tuff',
                    'gravel', 'mossy_cobblestone')))
                if bd and r.random() < 0.1 and (not any((W.nm(x + i, y + q,
                    z + j).endswith('_door') for q in (-1, 0, 1) for i, j in ((1, 0), (-1, 0), (0, 1),
                    (0, -1))))):
                    W.set(x, y, z, r.choice(('barrel[facing=up]', 'hay_block', 'composter[level=3]',
                        'oak_log', 'water_cauldron[level=3]',
                        'potted_fern' if False else 'barrel[facing=up]')))
            elif bd:
                W.set(x, y - 1, z, rc_.choice(('coarse_dirt', 'dirt_path', 'grass_block', 'coarse_dirt',
                    'rooted_dirt')))
            elif kind == 'potager':
                if x % 3:
                    W.set(x, y - 1, z, 'farmland[moisture=7]')
                    W.set(x, y, z, ('carrots[age=7]', 'beetroots[age=3]', 'wheat[age=7]',
                        'beetroots[age=2]')[(z // 3 + a) % 4])
                else:
                    W.set(x, y - 1, z, 'dirt_path')
            else:
                q = r.random()
                if q < 0.02:
                    arbre(W, x, y, z, 'fruit', r)
                elif q < 0.3:
                    W.set(x, y, z, r.choice(('short_grass', 'poppy', 'oxeye_daisy', 'cornflower', 'allium',
                        'fern', 'azure_bluet')))
        if len(c) >= 9 and kind != 'pave':
            x, z = cells[len(cells) // 2]
            y = int(T[z - Z0, x - X0])
            if all(((x + i, z + j) in S_ and abs(T[z + j - Z0, x + i - X0] - y) < 1 for i in (-2, -1, 0, 1,
                2) for j in (-2, -1, 0, 1, 2))):
                for i in (-1, 0, 1):
                    for j in (-1, 0, 1):
                        W.fill(x + i, y + 1, z + j, x + i, y + 5, z + j, 'air')
                puits(W, x, z, y)
    # abords des monuments : parvis pave ou enclos herbeux
    zz, xx = np.nonzero(s.mon)
    for z, x in zip(zz.tolist(), xx.tolist()):
        wx, wz = (x + X0, z + Z0)
        y = int(T[z, x])
        if not ok(wx, wz) or W.nm(wx, y, wz) != 'grass_block' or W.gi(wx, y + 1, wz) != 0:
            continue
        if 585 <= wx <= 640 and 861 <= wz <= 943:
            q = r.random()
            if wz > 919 and q < 0.015:
                arbre(W, wx, y + 1, wz, 'fruit', r)
            elif q < 0.25:
                W.set(wx, y + 1, wz, r.choice(('short_grass', 'poppy', 'oxeye_daisy', 'fern')))
        elif wx >= 334 and wx <= 460 and (wz <= 606):
            pass
        else:
            W.set(wx, y, wz, r.choice(('cobblestone', 'cobblestone', 'andesite', 'cobblestone', 'gravel',
                'stone')))
    # mobilier : lanternes murales, tonneaux, bancs, charrettes
    pv = s.pav & ~s.half
    n = 0
    zz, xx = np.nonzero(pv)
    larg = pv.copy()
    for _ in range(4):
        larg &= dec(larg, 1, 0) & dec(larg, -1, 0) & dec(larg, 0, 1) & dec(larg, 0, -1)
    for z, x in zip(zz.tolist(), xx.tolist()):
        wx, wz = (x + X0, z + Z0)
        q = r.random()
        if q > 0.03 or not ok(wx, wz) or (300 <= wx <= 486 and 590 <= wz <= 706
            and (q > 0.017 or q < 0.0012)):
            continue
        y = int(T[z, x]) + 1
        if W.gi(wx, y, wz) != 0 or W.gi(wx, y + 1, wz) != 0:
            continue
        mur = [(i, j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)) if W.solid(wx + i, y,
            wz + j) and W.solid(wx + i, y + 1, wz + j)]
        if not mur or any((W.nm(wx + i, y, wz + j).endswith('_door') for i in (-2, -1, 0, 1,
            2) for j in (-2, -1, 0, 1, 2))):
            if larg[z, x] and q < 0.0006:
                chariot(W, wx + 0.5, y, wz + 0.5, r.random() * 6)
            continue
        if len(mur) != 1:
            continue
        if q < 0.017:
            i, j = mur[0]
            if W.gi(wx, y + 2, wz) == 0 and W.gi(wx, y + 3, wz) == 0 and W.solid(wx + i, y + 3, wz + j):
                W.set(wx, y + 3, wz, 'spruce_trapdoor[facing=%s,half=top,open=false]' % {(1, 0): 'west',
                    (-1, 0): 'east', (0, 1): 'north', (0, -1): 'south'}[i, j])
                W.set(wx, y + 2, wz, 'lantern[hanging=true]')
        elif q < 0.022:
            W.set(wx, y, wz, r.choice(('barrel[facing=up]', 'barrel[facing=up]', 'hay_block',
                'composter[level=4]', 'water_cauldron[level=3]', 'oak_log')))
        elif q < 0.026:
            i, j = mur[0]
            W.set(wx, y, wz, 'spruce_stairs[facing=%s]' % {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south',
                (0, -1): 'north'}[i, j])
        elif q < 0.0275:
            W.set(wx, y, wz, 'potted_poppy' if q < 0.027 else 'potted_fern')
