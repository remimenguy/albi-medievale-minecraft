"""place Sainte-Cecile : meme emprise, activites par zones, axes degages vers la cathedrale et la Berbie"""
from vie import *
import campagne as C
from salvi import PIE
VEC = {'south': (0, 1), 'north': (0, -1), 'east': (1, 0), 'west': (-1, 0)}
AZ = {'south': 0, 'west': 90, 'north': 180, 'east': 270}


def libre(V, cs, h=4, rg=1):
    W = V.W
    t = []
    for x, z in cs:
        if not V.pave(x, z) or (x, z) in V.pris:
            return None
        y = V.g(x, z)
        if any((W.gi(x, y + k, z) != 0 for k in range(1, h + 1))) or W.disps_(x,
            z) if False else any((W.gi(x, y + k, z) != 0 for k in range(1, h + 1))):
            return None
        t.append(y)
    return max(t) if max(t) - min(t) <= rg else None


def assise(V, cs, F, mat=PIE):
    for x, z in cs:
        for y in range(V.g(x, z) + 1, F + 1):
            V.W.set(x, y, z, mat)


def etal(V, x, z, f, w, goods, cols, prof=None, pendus=None, nom=None, marge=1):
    """(x,z) angle nord-ouest ; comptoir cote f, marchand derriere"""
    W, r = (V.W, V.r)
    n = VEC[f]
    t = (abs(n[1]), abs(n[0]))
    dx, dz = (w, 2) if t[0] else (2, w)
    cs = [(x + i, z + j) for i in range(dx) for j in range(dz)]
    lg = [(x + i, z + j) for i in range(-marge, dx + marge) for j in range(-marge, dz + marge)]
    if libre(V, lg, 4, 2) is None:
        return False
    F = libre(V, cs)
    if F is None:
        return False
    assise(V, cs, F)
    V.pris.update(cs)
    av = [c for c in cs if (c[0] + n[0], c[1] + n[1]) not in cs]
    ar = [c for c in cs if c not in av]
    for i, (a, b) in enumerate(av):
        W.set(a, F + 1, b, r.choice(('spruce_planks', 'spruce_planks',
            'barrel[facing=%s]' % f)) if i % 2 else 'spruce_planks')
        V.denree(a + 0.5, F + 2, b + 0.5, goods[i % len(goods)])
        if r.random() < 0.5:
            W.disp(cols[0], (a + 0.5 + n[0] * 0.52, F + 1.62, b + 0.5 + n[1] * 0.52), (1.0, 0.7,
                0.04) if n[1] else (0.04, 0.7, 1.0), view=0.6)
    # montants et toile
    X0_, X1_, Z0_, Z1_ = (x, x + dx, z, z + dz)
    for px in (X0_ + 0.08, X1_ - 0.08):
        for pz in (Z0_ + 0.08, Z1_ - 0.08):
            q = (px - (X0_ + X1_) / 2) * n[0] + (pz - (Z0_ + Z1_) / 2) * n[1]
            W.beam((px, F + 1, pz), (px, F + (3.2 if q > 0 else 3.75), pz), 0.11, 0.11, 'spruce_log',
                (1, 0, 0) if n[1] else (0, 0, 1), view=0.6)
    cx, cz = ((X0_ + X1_) / 2, (Z0_ + Z1_) / 2)
    long = 2.9
    ch = 0.75
    L = math.hypot(long, ch)
    nr = (n[0] * ch / L, long / L, n[1] * ch / L)
    k = int(w * 2) + 1
    for j in range(k):
        o = (j + 0.5) * (w + 0.5) / k - (w + 0.5) / 2
        c = cols[j % len(cols)]
        p = (cx - n[0] * 1.25 + t[0] * o, F + 3.9, cz - n[1] * 1.25 + t[1] * o)
        q = (p[0] + n[0] * long, F + 3.9 - ch, p[2] + n[1] * long)
        W.beam(p, q, (w + 0.5) / k + 0.005, 0.06, c, nr, view=0.9)
        W.disp(c, (q[0], q[1] - 0.15, q[2]), ((w + 0.5) / k, 0.3, 0.05) if n[1] else (0.05, 0.3,
            (w + 0.5) / k), view=0.8)
    if pendus:
        for j in range(w):
            if r.random() < 0.75:
                a, b = ar[j]
                h = r.uniform(0.7, 1.1)
                W.disp(pick(pendus, r), (a + 0.5 - n[0] * 0.42, F + 3.45 - h / 2, b + 0.5 - n[1] * 0.42),
                    (0.8, h, 0.06) if n[1] else (0.06, h, 0.8), view=0.6)
    if prof:
        a, b = ar[w // 2]
        V.gens(a + 0.5, F + 1, b + 0.5, AZ[f], prof)
    if nom:
        W.text((cx + n[0] * 1.72, F + 3.32, cz + n[1] * 1.72), {'south': 0, 'north': 180, 'east': 90,
            'west': 270}[f], nom, 0.55, '#4a2f18')
    # reserves a cote
    for a, b in ((x - 1, z), (x + dx, z + dz - 1)):
        if r.random() < 0.6 and V.pave(a, b) and (W.gi(a, V.g(a, b) + 1, b) == 0):
            y = V.g(a, b) + 1
            if r.random() < 0.5:
                V.sac(a + 0.35, y, b + 0.4)
                V.sac(a + 0.7, y, b + 0.65)
            else:
                W.set(a, y, b, r.choice(('barrel[facing=up]', 'composter[level=6]', 'hay_block')))
            V.pris.add((a, b))
    V.cpt('etals du marche')
    return True


def clients(V, x0, z0, x1, z1, n, fixe=True):
    r = V.r
    k = 0
    for _ in range(n * 12):
        if k >= n:
            break
        x, z = (r.randint(x0, x1), r.randint(z0, z1))
        if (x, z) in V.pris or not V.pave(x, z):
            continue
        y = V.g(x, z) + 1
        if V.W.gi(x, y, z) != 0 or V.W.gi(x, y + 1, z) != 0:
            continue
        V.gens(x + 0.5, y, z + 0.5, r.random() * 360,
            r.choice(('none', 'none', 'farmer', 'mason', 'shepherd', 'fletcher', 'librarian',
            'cartographer')), fixe)
        V.pris.add((x, z))
        k += 1


def enclos(V, x, z, w, d, betes, gate='south'):
    W, r = (V.W, V.r)
    cs = [(x + i, z + j) for i in range(w) for j in range(d)]
    F = libre(V, cs, 3, 1)
    if F is None:
        return False
    assise(V, cs, F, 'packed_mud')
    V.pris.update(cs)
    for a, b in cs:
        W.set(a, F, b, r.choice(('coarse_dirt', 'packed_mud', 'rooted_dirt', 'coarse_dirt', 'gravel')))
        bd = a in (x, x + w - 1) or b in (z, z + d - 1)
        if bd:
            g = (gate == 'south' and b == z + d - 1 or (gate == 'north' and b == z)) and a == x + w // 2
            W.set(a, F + 1, b, f'spruce_fence_gate[facing={gate}]' if g else 'spruce_fence')
        elif r.random() < 0.12:
            W.disp('hay_block', (a + 0.5, F + 1.05, b + 0.5), (0.9, 0.1, 0.8), yaw(r.random() * 3),
                view=0.5)
    W.set(x + 1, F + 1, z + 1, 'hay_block')
    W.set(x + w - 2, F + 1, z + 1, 'water_cauldron[level=3]')
    for e in betes:
        C.bete(W, x + r.uniform(1.6, w - 1.6), F + 1, z + r.uniform(2.4, d - 1.6), e, r)
    V.cpt('enclos')
    return True


def pile(V, x, z):
    """la Pile : auge de pierre a mesurer le grain"""
    W, r = (V.W, V.r)
    cs = [(x + i, z + j) for i in range(-3, 4) for j in range(-2, 3)]
    F = libre(V, cs, 4, 1)
    if F is None:
        print('pile non placee')
        return
    assise(V, cs, F)
    V.pris.update(cs)
    for a, b in cs:
        W.set(a, F, b, 'stone_bricks' if abs(a - x) < 3 and abs(b - z) < 2 else 'polished_andesite')
    for i in (-1, 0, 1):
        W.set(x + i, F + 1, z, 'stone_bricks' if False else 'chiseled_stone_bricks' if i
            else 'stone_bricks')
    for i in (-1, 0, 1):
        W.disp('hay_block', (x + i + 0.5, F + 2.18, z + 0.5), (1.0, 0.14, 0.62), view=0.7)
        for sg in (-0.42, 0.42):
            W.disp('stone_bricks', (x + i + 0.5, F + 2.2, z + 0.5 + sg), (1.0, 0.42, 0.17), view=0.7)
    for sg in (-1.42, 1.42):
        W.disp('stone_bricks', (x + 0.5 + sg, F + 2.2, z + 0.5), (0.17, 0.42, 1.0), view=0.7)
    # setier, quarton
    for i, h in ((-2, 0.5), (2, 0.38)):
        W.disp('barrel[facing=up]', (x + i + 0.5, F + 1 + h / 2, z + 1.2), (h, h, h), view=0.6)
    for i in range(7):
        V.sac(x - 2.4 + i * 0.8, F + 1, z - 1.2 + r.uniform(-0.2, 0.2),
            r.choice(('white_terracotta', 'packed_mud')))
    W.text((x + 0.5, F + 1.5, z + 1.06), 0, 'LA PILA', 0.6, '#efe6cf')
    V.gens(x + 0.5, F + 1, z - 0.6, 0, 'cartographer')
    V.gens(x - 1.5, F + 1, z + 2.2, 200, 'farmer')
    V.gens(x + 2.2, F + 1, z + 2.3, 140, 'librarian')


def croix(V, x, z):
    W = V.W
    cs = [(x + i, z + j) for i in range(-2, 3) for j in range(-2, 3)]
    F = libre(V, cs, 5, 1)
    if F is None:
        print('croix non placee')
        return
    assise(V, cs, F)
    V.pris.update(cs)
    for i in range(-2, 3):
        for j in range(-2, 3):
            k = max(abs(i), abs(j))
            if k == 2:
                W.set(x + i, F + 1, z + j, 'stone_brick_stairs[facing=%s]' % ('east' if i == -2 else 'west'
                    if i == 2 else 'south' if j == -2 else 'north'))
            else:
                W.set(x + i, F + 1, z + j, 'stone_bricks')
    W.set(x, F + 2, z, 'chiseled_stone_bricks')
    W.fill(x, F + 3, z, x, F + 5, z, 'calcite_pillar[axis=y]')
    W.disp('polished_calcite', (x + 0.5, F + 6.6, z + 0.5), (0.24, 1.4, 0.2), view=1)
    W.disp('polished_calcite', (x + 0.5, F + 6.75, z + 0.5), (1.0, 0.22, 0.2), view=1)


def treteaux(V, x, z, f='north'):
    """estrade des jongleurs, toile de fond, bannieres"""
    W, r = (V.W, V.r)
    cs = [(x + i, z + j) for i in range(9) for j in range(6)]
    F = libre(V, cs, 6, 1)
    if F is None:
        print('estrade non placee')
        return
    V.pris.update(cs)
    y = F + 2
    for a, b in cs:
        bd = a in (x, x + 8) or b in (z, z + 5)
        W.set(a, y, b, 'spruce_planks')
        if bd and (a - x) % 2 == 0:
            W.fill(a, V.g(a, b) + 1, b, a, y - 1, b, 'spruce_fence')
        if b == z and a not in (x, x + 8):
            W.disp(('red_wool', 'yellow_wool')[(a - x) % 2], (a + 0.5, F + 1.95, z - 0.03),
                (1.0, 1.8, 0.05), view=0.8)
    for a in (x, x + 4, x + 8):
        W.fill(a, y + 1, z + 5, a, y + 5, z + 5, 'spruce_fence')
    for i in range(16):
        W.disp(('blue_wool', 'yellow_wool', 'red_wool', 'white_wool')[i % 4], (x + 0.75 + i * 0.5, y + 3.2,
            z + 5.35), (0.5, 4.0, 0.07), view=0.9)
    for a in (x, x + 8):
        W.fill(a, y + 1, z, a, y + 4, z, 'spruce_fence')
        W.set(a, y + 5, z, 'red_banner[rotation=8]' if a == x else 'yellow_banner[rotation=8]')
    V.fanions((x + 0.5, y + 4.7, z + 0.5), (x + 8.5, y + 4.7, z + 0.5))
    V.fanions((x + 0.5, y + 4.9, z + 0.5), (x + 0.5, y + 5.3, z + 5.4))
    V.fanions((x + 8.5, y + 4.9, z + 0.5), (x + 8.5, y + 5.3, z + 5.4))
    W.set(x + 9, F + 1, z + 3, 'spruce_stairs[facing=west]') if V.g(x + 9, z + 3) == F and W.gi(x + 9,
        F + 1, z + 3) == 0 else None
    V.gens(x + 3.5, y + 1, z + 2.5, 180, 'cleric')
    V.gens(x + 5.6, y + 1, z + 2.2, 200, 'fletcher')
    W.set(x + 7, y + 1, z + 4, 'barrel[facing=up]')
    W.set(x + 1, y + 1, z + 4, 'note_block')
    for i, (dx, h) in enumerate(((3.1, 2.9), (3.5, 3.4), (3.9, 2.9))):
        W.disp(('red_concrete', 'yellow_concrete', 'blue_concrete')[i], (x + dx, y + h, z + 2.1),
            (0.16, 0.16, 0.16), view=0.6)
    for i in range(9):
        a, b = (x + i, z - 3 - i * 5 % 3)
        if V.pave(a, b) and (a, b) not in V.pris and (W.gi(a, V.g(a, b) + 1,
            b) == 0) and (r.random() < 0.8):
            V.gens(a + 0.5, V.g(a, b) + 1, b + 0.5, V.vers(a, b, x + 4, z + 2),
                r.choice(('none', 'farmer', 'mason', 'shepherd', 'butcher')))
            V.pris.add((a, b))


def orme(V, x, z):
    """orme de la place, banc circulaire"""
    W, r = (V.W, V.r)
    F = libre(V, [(x + i, z + j) for i in range(-3, 4) for j in range(-3, 4)], 6, 2)
    if F is None:
        return False
    cs = [(x + i, z + j) for i in range(-3, 4) for j in range(-3, 4)]
    V.pris.update(cs)
    assise(V, cs, F)
    for i in range(-2, 3):
        for j in range(-2, 3):
            if abs(i) + abs(j) < 4:
                W.set(x + i, F, z + j, 'rooted_dirt' if max(abs(i), abs(j)) < 2 else 'cobblestone')
            if max(abs(i), abs(j)) == 2 and abs(i) + abs(j) < 4:
                W.set(x + i, F + 1, z + j, 'spruce_stairs[facing=%s]' % ('east' if i == -2 else 'west'
                    if i == 2 else 'south' if j == -2 else 'north'))
    for i, j in ((0, 0), (1, 0), (0, 1), (1, 1)) if False else ((0, 0),):
        W.fill(x + i, F + 1, z + j, x + i, F + 7, z + j, 'dark_oak_log')
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        W.set(x + a, F + 1, z + b, 'dark_oak_wood')
        W.set(x + a * 2, F + 6, z + b * 2, 'dark_oak_log[axis=%s]' % ('x' if a else 'z'))
        W.set(x + a, F + 6, z + b, 'dark_oak_log[axis=%s]' % ('x' if a else 'z'))
    for i in range(-5, 6):
        for j in range(-5, 6):
            for k in range(-2, 5):
                q = (i / 4.9) ** 2 + (j / 4.9) ** 2 + (k / 3.6) ** 2 + bruit3(i, j, k)
                if q < 1 and W.gi(x + i, F + 8 + k, z + j) == 0:
                    W.set(x + i, F + 8 + k, z + j,
                        'oak_leaves' + C.LV if (i * 3 + j + k) % 4 else 'dark_oak_leaves' + C.LV)
    V.cpt('orme')
    return True


def bruit3(i, j, k):
    return 0.32 * math.sin(i * 1.9 + k) * math.sin(j * 1.7 - k * 1.3)


def chantier(V, x, z):
    """loge des tailleurs de pierre, grue a roue, blocs, chaux"""
    W, r = (V.W, V.r)
    cs = [(x + i, z + j) for i in range(9) for j in range(5)]
    F = libre(V, cs, 5, 2)
    if F is None:
        print('loge non placee')
        return
    assise(V, cs, F)
    V.pris.update(cs)
    for i in (0, 4, 8):
        for j in (0, 4):
            W.fill(x + i, F + 1, z + j, x + i, F + 3 + (j > 0), z + j, 'spruce_log')
    for i in range(-1, 10):
        for j in range(-1, 6):
            h = F + 4 + (j + 1) * 0.25
            fl = math.floor(h * 2) / 2
            W.set(x + i, int(fl), z + j, pick([('spruce_slab', 4), ('dark_oak_slab', 1),
                ('mud_brick_slab', 1)], r) + ('[type=bottom]' if fl % 1 == 0 else '[type=top]')) if W.gi(x
                + i, int(fl), z + j) == 0 else None
    for i, m in ((2, 'calcite'), (4, 'polished_calcite'), (6, 'calcite')):
        W.set(x + i, F + 1, z + 2, 'spruce_planks')
        W.disp(m, (x + i + 0.5, F + 2.25, z + 2.5), (0.8, 0.5, 0.6), yaw(0.2 * i), view=0.6)
        V.gens(x + i + 0.5, F + 1, z + 3.6, 180, 'mason') if i != 4 else None
    for i in range(1, 8, 2):
        W.disp('white_concrete_powder', (x + i + 0.5, F + 1.03, z + 1.3), (1.1, 0.06, 0.9), yaw(i),
            view=0.4)
    # blocs tailles
    for k in range(9):
        a, b = (x + 11 + k % 3 * 2, z + k // 3 * 2)
        if libre(V, [(a, b)], 3) is None:
            continue
        y = V.g(a, b)
        W.set(a, y + 1, b, r.choice(('polished_calcite', 'calcite', 'calcite_pillar[axis=x]',
            'smooth_sandstone')))
        V.pris.add((a, b))
        if k % 4 == 0:
            W.set(a, y + 2, b, 'polished_calcite_slab')
    # grue : mat, volee, roue a marcher
    gx, gz = (x + 20, z + 2)
    cs = [(gx + i, gz + j) for i in range(-2, 3) for j in range(-2, 3)]
    G = libre(V, cs, 6, 2)
    if G is None:
        print('grue non placee')
        return
    assise(V, cs, G, 'spruce_planks')
    V.pris.update(cs)
    for i in (-2, 2):
        W.fill(gx + i, G + 1, gz, gx + i, G + 4, gz, 'spruce_log')
    W.fill(gx, G + 1, gz - 2, gx, G + 8, gz - 2, 'dark_oak_log')
    for k in range(12):
        a = k * math.pi / 6
        W.disp('spruce_planks', (gx + 0.5, G + 2.6 + 1.5 * math.sin(a), gz + 0.9 + 1.5 * math.cos(a)), (1.6,
            0.1, 0.86), (-math.sin(a / 2 + math.pi / 4), 0, 0, math.cos(a / 2 + math.pi / 4)), view=0.9)
    for k in range(3):
        a = k * math.pi / 3
        for sg in (-0.75, 0.75):
            W.disp('dark_oak_planks', (gx + 0.5 + sg, G + 2.6, gz + 0.9), (0.1, 0.14, 3.0),
                (math.sin(a / 2), 0, 0, math.cos(a / 2)), view=0.9)
    W.beam((gx + 0.5, G + 5.5, gz - 1.4), (gx + 0.5, G + 11, gz - 6.4), 0.32, 0.32, 'dark_oak_log',
        (1, 0, 0), view=1.4)
    W.beam((gx + 0.5, G + 8.8, gz - 1.5), (gx + 0.5, G + 10.6, gz - 6.0), 0.06, 0.06, 'stripped_birch_log',
        (1, 0, 0), view=1)
    W.beam((gx + 0.5, G + 10.9, gz - 6.4), (gx + 0.5, G + 4.2, gz - 6.4), 0.06, 0.06, 'stripped_birch_log',
        (1, 0, 0), view=1)
    W.disp('polished_calcite', (gx + 0.5, G + 3.8, gz - 6.4), (0.9, 0.7, 0.7), view=1)
    V.gens(gx + 3.5, V.g(gx + 3, gz) + 1, gz + 0.5, 90, 'mason') if libre(V, [(gx + 3, gz)],
        2) is not None else None
    # fosse a chaux, sable
    for i in range(3):
        for j in range(3):
            a, b = (x + 4 + i, z + 8 + j)
            if libre(V, [(a, b)], 2) is not None:
                W.set(a, V.g(a, b), b, 'white_concrete_powder' if i == j == 1 else 'calcite' if (i + j) % 2
                    else 'smooth_sandstone')
                V.pris.add((a, b))


def table(V, x, z, k):
    W, r = (V.W, V.r)
    cs = [(x + i, z + j) for i in range(4) for j in range(3)]
    F = libre(V, cs, 3, 0)
    if F is None:
        return False
    V.pris.update(cs)
    W.disp('spruce_planks', (x + 2, F + 1.82, z + 1.5), (3.4, 0.1, 0.9), view=0.6)
    for i in (0.6, 3.4):
        W.disp('spruce_log', (x + i, F + 1.4, z + 1.5), (0.16, 0.8, 0.7), view=0.5)
    for sg in (0.35, 2.65):
        W.disp('spruce_planks', (x + 2, F + 1.48, z + sg), (3.2, 0.08, 0.34), view=0.6)
        [W.disp('spruce_log', (x + i, F + 1.22, z + sg), (0.12, 0.44, 0.3), view=0.5) for i in (0.7, 3.3)]
    for i in range(3):
        V.denree(x + 0.9 + i * 1.1, F + 1.87, z + 1.5, r.choice(('vin', 'pain', 'fromage', 'poterie')))
    for i in range(4):
        W.set(x + i, F + 1, z + 1, 'barrier') if False else None
    V.cpt('tables de taverne')
    return True


def pavois(V, x, z, h=7, c='red'):
    W = V.W
    if libre(V, [(x, z)], h + 2) is None:
        return None
    y = V.g(x, z)
    W.fill(x, y + 1, z, x, y + h, z, 'spruce_fence')
    W.set(x, y + h + 1, z, f'{c}_banner[rotation=4]')
    V.pris.add((x, z))
    return (x + 0.5, y + h + 0.4, z + 0.5)


def animer(V):
    W, r = (V.W, V.r)
    n0 = len(W.E)
    PA = [('red_wool', 'white_wool'), ('green_wool', 'white_wool'), ('yellow_wool', 'white_wool'),
        ('blue_wool', 'white_wool'), ('orange_wool', 'yellow_wool'), ('red_wool', 'yellow_wool'),
        ('white_wool', 'light_gray_wool'), ('light_blue_wool', 'white_wool'), ('green_wool', 'yellow_wool'),
        ('brown_wool', 'white_wool')]
    # la Pile, la croix, l'orme et le puits d'abord : ce sont les reperes de la place
    pile(V, 458, 689)
    croix(V, 474, 690)
    next((1 for x, z in ((412, 693), (418, 694), (420, 690), (484, 652), (440, 692), (480, 660)) if orme(V,
        x, z)), print('orme non place') if False else None)
    F = libre(V, [(402 + i, 692 + j) for i in range(-2, 3) for j in range(-2, 3)], 4, 1)
    if F is not None:
        assise(V, [(402 + i, 692 + j) for i in range(-1, 2) for j in range(-1, 2)], F)
        C.puits(W, 402, 692, F)
        V.pris.update(((402 + i, 692 + j) for i in range(-2, 3) for j in range(-2, 3)))
        V.gens(404.5, V.g(404, 693) + 1, 693.5, 60, 'farmer')
    treteaux(V, 428, 690)
    # place aux Herbes : legumes, fruits, oeufs, fromage, pain
    G = [(('legumes',), 'farmer'), (('fruits',), 'farmer'), (('legumes', 'fruits'), 'farmer'),
        (('fromage', 'oeufs'), 'farmer'), (('pain',), 'farmer'), (('legumes',), 'farmer'),
        (('epices',), 'cleric'), (('fleurs', 'legumes'), 'farmer'), (('poisson',), 'fisherman'),
        (('viande',), 'butcher'), (('oeufs', 'fromage'), 'shepherd'), (('poterie',), 'mason')]
    k = 0
    for j, z in enumerate((648, 653, 658, 663, 668)):
        for i in range(5):
            g, p = G[(k * 5 + j) % len(G)]
            x = 449 + i * 5 + j % 2
            if etal(V, x + r.choice((-1, 0, 0, 1)), z + r.choice((-1, 0, 0, 1)),
                r.choice(('south', 'north', 'south', 'north', 'east', 'west')), 3, g, PA[k * 3 % len(PA)],
                p if r.random() < 0.8 else None):
                k += 1
    print('place aux herbes', k)
    # drapiers, pastel, laine
    k2 = 0
    for j, z in enumerate((650, 656, 662, 668)):
        for i, x in enumerate((417, 423, 429, 435)):
            g, p, pd = ((('drap',), 'shepherd', TEINT), (('pastel',), 'shepherd',
                [('blue_wool', 3), ('light_blue_wool', 2), ('cyan_wool', 1)]), (('laine', 'drap'),
                'shepherd', BLANC), (('cuir',), 'leatherworker', [('brown_wool', 2),
                ('orange_terracotta', 1)]), (('fer', 'cuir'), 'toolsmith', None))[(i + j * 2) % 5]
            if etal(V, x + r.choice((-1, 0, 0, 1)), z + r.choice((-1, 0, 0, 1)),
                r.choice(('south', 'north', 'south', 'north', 'west')), r.choice((3, 4)), g,
                PA[(k2 * 7 + 1) % len(PA)], p if r.random() < 0.75 else None, pd):
                k2 += 1
    print('drapiers', k2)
    # foire aux bestiaux, au nord-est du chevet
    for x, z, w, d, b in ((414, 622, 8, 6, ('sheep',) * 5), (424, 622, 7, 6, ('pig',) * 4),
        (414, 631, 8, 6, ('cow', 'cow', 'cow')), (424, 631, 7, 6, ('donkey', 'horse', 'donkey')),
        (433, 622, 6, 5, ('chicken',) * 6), (433, 631, 6, 6, ('goat',) * 3)):
        if not enclos(V, x, z, w, d, b):
            print('enclos refuse', x, z)
    for x, z in ((418, 640), (428, 640)):
        if libre(V, [(x + i, z + j) for i in (-1, 0, 1) for j in (-1, 0, 1)], 3, 1) is not None:
            C.chariot(W, x + 0.5, V.g(x, z) + 1, z + 0.5, 1.4)
            V.pris.update(((x + i, z + j) for i in (-1, 0, 1) for j in (-2, -1, 0, 1, 2)))
    etal(V, 449, 622, 'west', 3, ('viande',), PA[0], 'butcher',
        [('pink_terracotta', 2), ('red_terracotta', 1)])
    etal(V, 449, 629, 'west', 3, ('oeufs',), PA[4], 'farmer')
    etal(V, 449, 636, 'west', 3, ('poisson',), PA[7], 'fisherman')
    for x, z, f, g, p, pd in ((440, 688, 'south', ('poterie',), 'mason', None), (445, 693, 'north',
        ('drap',), 'shepherd', TEINT), (479, 687, 'west', ('pain',), 'farmer', None), (479, 693, 'west',
        ('epices',), 'cleric', None), (465, 697, 'north', ('laine',), 'shepherd', BLANC), (415, 686,
        'south', ('cuir',), 'leatherworker', [('brown_wool', 1)]), (404, 686, 'south', ('fruits',),
        'farmer', None)):
        etal(V, x, z, f, 3, g, PA[(x + z) % 10], p, pd)
    # objets de pelerinage au pied des degres
    for x, g in ((372, ('cire',)), (378, ('cire', 'fleurs')), (384, ('pain',))):
        etal(V, x, 696, 'north', 3, g, PA[x // 3 % 10], 'cleric' if g[0] == 'cire' else 'farmer')
    chantier(V, 312, 686)
    # tables devant les maisons du sud
    for i, x in enumerate(range(440, 478, 6)):
        table(V, x, 697, i)
    etal(V, 467, 697, 'north', 3, ('vin',), PA[1], 'butcher')
    # mats pavoises le long des deux axes
    ms = [pavois(V, x, z, 7, c) for x, z, c in ((398, 673, 'red'), (398, 685, 'red'), (422, 673, 'yellow'),
        (422, 685, 'yellow'), (446, 673, 'blue'), (446, 685, 'blue'), (478, 673, 'red'), (478, 685, 'red'))]
    for a, b in ((0, 2), (2, 4), (1, 3), (3, 5), (0, 1), (2, 3), (4, 5), (6, 7)):
        if ms[a] and ms[b]:
            V.fanions(ms[a], ms[b])
    # depots de marchandises et paille foulee entre les etals
    k = 0
    for _ in range(4000):
        if k >= 34:
            break
        x, z = (r.randint(398, 482), r.randint(618, 701))
        if abs(z - 679) < 7 or abs(x - 443) < 4 or libre(V,
            [(x + i, z + j) for i in (-1, 0, 1) for j in (-1, 0, 1)], 3, 1) is None:
            continue
        y = V.g(x, z) + 1
        k += 1
        q = r.random()
        if q < 0.3:
            for i, j in ((0, 0), (1, 0), (0, 1)):
                if V.g(x + i, z + j) == y - 1:
                    W.set(x + i, y, z + j, r.choice(('barrel[facing=up]', 'barrel[facing=up]',
                        'barrel[facing=east]', 'composter[level=6]')))
            W.set(x, y + 1, z, 'barrel[facing=up]') if r.random() < 0.5 else V.denree(x + 0.5, y + 1,
                z + 0.5, r.choice(('legumes', 'fruits', 'oeufs')))
        elif q < 0.55:
            for i in range(5):
                V.sac(x + r.uniform(-0.6, 1.4), y, z + r.uniform(-0.6, 1.4))
        elif q < 0.7:
            W.set(x, y, z, 'hay_block')
            W.set(x + 1, y, z, 'hay_block[axis=x]') if V.g(x + 1, z) == y - 1 else None
        elif q < 0.85:
            C.chariot(W, x + 0.5, y, z + 0.5, r.random() * 6)
            V.cpt('charrettes')
        else:
            W.set(x, y - 1, z, 'stone_bricks')
            W.set(x, y, z, 'campfire[lit=true,facing=north]')
            [W.disp('spruce_log', (x + 0.5 + 1.3 * math.cos(a), y + 0.22, z + 0.5 + 1.3 * math.sin(a)),
                (0.42, 0.44, 0.42), yaw(a), view=0.5) for a in (0, 1.6, 3.1, 4.7)]
        V.pris.update(((x + i, z + j) for i in (-1, 0, 1) for j in (-1, 0, 1)))
    # sol foule et boueux autour des etals
    for x in range(400, 484):
        for z in range(618, 702):
            if V.pave(x, z) and (x, z) not in V.pris and (W.gi(x, V.g(x, z) + 1,
                z) == 0) and any(((x + i, z + j) in V.pris for i in (-1, 0, 1) for j in (-1, 0,
                1))) and (r.random() < 0.3):
                W.set(x, V.g(x, z), z, r.choice(('gravel', 'gravel', 'gravel', 'tuff', 'packed_mud')))
    clients(V, 449, 646, 474, 672, 16)
    clients(V, 406, 648, 438, 672, 9)
    clients(V, 412, 618, 448, 645, 7)
    clients(V, 448, 684, 478, 700, 7)
    clients(V, 396, 674, 480, 683, 7, False)
    clients(V, 340, 684, 392, 700, 6, False)
    for x, z, e in ((396, 688, 'donkey'), (424, 698, 'cat'), (466, 672, 'cat'), (444, 694, 'chicken'),
        (470, 684, 'chicken')):
        if libre(V, [(x, z)], 2) is not None:
            C.bete(W, x + 0.5, V.g(x, z) + 1, z + 0.5, e, r)
    print('place : entites', len(W.E) - n0)
