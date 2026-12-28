"""rues et placettes : guirlandes, fontaines, petits marches en desordre, attroupements, paturages, bancs d'eglise"""
from place import *
import campagne as C, collections
PA = [('red_wool', 'white_wool'), ('green_wool', 'white_wool'), ('yellow_wool', 'white_wool'),
    ('blue_wool', 'white_wool'), ('orange_wool', 'yellow_wool'), ('red_wool', 'yellow_wool'),
    ('white_wool', 'light_gray_wool'), ('light_blue_wool', 'white_wool'), ('green_wool', 'yellow_wool'),
    ('brown_wool', 'white_wool'), ('light_gray_wool', 'brown_wool'), ('purple_wool', 'white_wool')]
MARCH = [('legumes', 'farmer'), ('fruits', 'farmer'), ('pain', 'farmer'), ('fromage', 'farmer'),
    ('drap', 'shepherd'), ('poterie', 'mason'), ('viande', 'butcher'), ('poisson', 'fisherman'),
    ('fer', 'toolsmith'), ('cuir', 'leatherworker'), ('epices', 'cleric'), ('pastel', 'shepherd'),
    ('laine', 'shepherd'), ('cire', 'cleric'), ('oeufs', 'farmer'), ('fleurs', 'farmer'),
    ('vin', 'butcher')]
METIER = ('none', 'none', 'farmer', 'mason', 'shepherd', 'fletcher', 'librarian', 'cartographer', 'butcher',
    'leatherworker', 'weaponsmith', 'fisherman')


def rep(x, z, a):
    C_, S_ = (math.cos(a), math.sin(a))
    return lambda dx, dz: (x + dx * C_ + dz * S_, z - dx * S_ + dz * C_)


def cases(x, z, a, w, d):
    p = rep(x, z, a)
    n = int(max(w, d) * 3) + 2
    return list({(math.floor(p((i / n - 0.5) * w, (j / n - 0.5) * d)[0]),
        math.floor(p((i / n - 0.5) * w, (j / n - 0.5) * d)[1])) for i in range(n + 1)
        for j in range(n + 1)})


def quidam(V, x, z, tx=None, tz=None, prof=None, enfant=False, y=None):
    """personne figee, tournee vers (tx,tz)"""
    a, b = (math.floor(x), math.floor(z))
    W = V.W
    if y is None:
        if not V.pave(a, b) or V.S.half[b - Z0, a - X0] or (a, b) in V.occ:
            return False
        y = V.g(a, b) + 1
        if W.gi(a, y, b) != 0 or W.gi(a, y + 1, b) != 0:
            return False
    V.occ.add((a, b))
    V.gens(x, y, z, V.vers(x, z, tx, tz) if tx is not None else V.r.random() * 360,
        prof or V.r.choice(METIER))
    if enfant:
        W.E[-1]['Age'] = -2000000000
    return True


def animal(V, x, z, e, ang=None):
    a, b = (math.floor(x), math.floor(z))
    W = V.W
    if not V.pave(a, b) or V.S.half[b - Z0, a - X0] or (a, b) in V.occ or ((a, b) in V.pris):
        return False
    y = V.g(a, b) + 1
    if W.gi(a, y, b) != 0 or W.gi(a, y + 1, b) != 0:
        return False
    V.occ.add((a, b))
    C.bete(W, x, y, z, e, V.r)
    V.cpt('betes')
    if ang is not None:
        W.E[-1]['Rotation'] = [float(ang % 360), 0.0]
    return True


# elements libres, a n'importe quel angle
def etal_libre(V, x, z, a, w, kd, prof, cols, toile='pan', cl=2, F=None):
    W, r = (V.W, V.r)
    cs = cases(x, z, a, w + 0.5, 2.3)
    if F is None:
        F = libre(V, cs, 4, 1)
        if F is None:
            return False
        assise(V, cs, F)
    V.pris.update(cs)
    q = yaw(a)
    p = rep(x, z, a)
    y = F + 1
    P = lambda dx, dy, dz: (p(dx, dz)[0], y + dy, p(dx, dz)[1])
    W.disp('spruce_planks', P(0, 0.93, 0.25), (w, 0.1, 0.95), q, view=0.7)
    for sg in (-1, 1):
        W.disp('spruce_log', P(sg * (w / 2 - 0.3), 0.44, 0.25), (0.14, 0.88, 0.7), q, view=0.6)
    if r.random() < 0.6:
        W.disp(cols[0], P(0, 0.62, 0.74), (w * 0.98, 0.6, 0.04), q, view=0.65)
    n = max(1, int(w))
    for i in range(n):
        c = P((i - (n - 1) / 2) * (w / n), 0.98, 0.25)
        V.denree(c[0], c[1], c[2], kd if type(kd) is str else kd[i % len(kd)])
    if toile != 'sans':
        h = (2.5, 2.95) if toile == 'pan' else (2.35, 2.35)
        for sx in (-1, 1):
            for sz, hh in ((1, h[0]), (-1, h[1])):
                W.disp('spruce_log', P(sx * (w / 2 + 0.08), hh / 2, sz * 1.05), (0.11, hh, 0.11), q,
                    view=0.65)
        k = max(2, round(w * 1.1))
        lg = (w + 0.5) / k
        if toile == 'pan':
            an = math.atan2(0.5, 2.6)
            rx = qm(q, (math.sin(an / 2), 0, 0, math.cos(an / 2)))
            for j in range(k):
                o = (j + 0.5) * lg - (w + 0.5) / 2
                W.disp(cols[j % 2], P(o, 2.76, 0), (lg + 0.005, 0.06, 2.75), rx, view=0.9)
                W.disp(cols[j % 2], P(o, 2.36, 1.34), (lg + 0.005, 0.3, 0.05), q, view=0.8)
        else:
            # toit a deux pentes
            for sg in (-1, 1):
                an = sg * 0.62
                rx = qm(q, (math.sin(an / 2), 0, 0, math.cos(an / 2)))
                for j in range(k):
                    o = (j + 0.5) * lg - (w + 0.5) / 2
                    W.disp(cols[j % 2], P(o, 2.78, sg * 0.62), (lg + 0.005, 0.06, 1.62), rx, view=0.9)
    # caisses et tonneaux sous la planche (on ne traverse pas l'etal)
    for i in range(n):
        c = P((i - (n - 1) / 2) * (w / n), 0, -0.1)
        u, v = (math.floor(c[0]), math.floor(c[2]))
        if W.gi(u, y, v) == 0 and r.random() < 0.55 and (F == V.g(u, v) or W.gi(u, y - 1, v) != 0):
            W.disp('barrel[facing=up]', (c[0], y + 0.3, c[2]), (0.55, 0.6, 0.55), yaw(r.random() * 3),
                view=0.5)
    if prof:
        c = P(r.uniform(-0.4, 0.4), 0, -0.75)
        V.gens(c[0], y, c[2], V.vers(c[0], c[2], P(0, 0, 3)[0], P(0, 0, 3)[2]), prof)
        V.occ.add((math.floor(c[0]), math.floor(c[2])))
    for _ in range(cl):
        c = P(r.uniform(-w / 2, w / 2), 0, r.uniform(1.75, 2.6))
        quidam(V, c[0], c[2], x, z, enfant=r.random() < 0.16)
    V.cpt('etals en desordre')
    return True


def au_sol(V, x, z, a, kd, prof):
    """marchandise etalee sur une couverture"""
    W, r = (V.W, V.r)
    cs = cases(x, z, a, 2.1, 1.5)
    F = libre(V, cs, 3, 0)
    if F is None:
        return False
    V.pris.update(cs)
    q = yaw(a)
    p = rep(x, z, a)
    y = F + 1
    W.disp(pick(TEINT + BLANC, r), (x, y + 0.02, z), (2.1, 0.05, 1.4), q, view=0.6)
    for dx in (-0.55, 0.5):
        c = p(dx, r.uniform(-0.15, 0.15))
        V.denree(c[0], y + 0.045, c[1], kd)
    c = p(0, -1.15)
    quidam(V, c[0], c[1], x, z, prof)
    c = p(r.uniform(-0.8, 0.8), 1.5)
    quidam(V, c[0], c[1], x, z) if r.random() < 0.7 else None
    V.cpt('marchandise au sol')
    return True


def tas(V, x, z):
    W, r = (V.W, V.r)
    q = r.random()
    if V.d(x, z) < 3 or libre(V, [(x, z)], 3) is None:
        return False
    y = V.g(x, z) + 1
    b = [(x + i, z + j) for i, j in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)) if (x + i,
        z + j) not in V.occ and libre(V, [(x + i, z + j)], 3) == y - 1]
    if not b:
        return False
    if q < 0.34:
        for i, c in enumerate(b[:r.randint(2, 4)]):
            W.set(c[0], y, c[1], r.choice(('barrel[facing=up]', 'barrel[facing=up]', 'barrel[facing=east]',
                'composter[level=6]', 'barrel[facing=north]')))
            V.pris.add(c)
        if r.random() < 0.6:
            W.set(b[0][0], y + 1, b[0][1], 'barrel[facing=up]')
        else:
            V.denree(b[0][0] + 0.5, y + 1, b[0][1] + 0.5,
                r.choice(('legumes', 'fruits', 'oeufs', 'poterie')))
    elif q < 0.6:
        for _ in range(r.randint(3, 6)):
            V.sac(x + r.uniform(-0.3, 1.3), y, z + r.uniform(-0.3, 1.3))
        V.pris.add((x, z))
    elif q < 0.78:
        for c in b[:r.randint(1, 3)]:
            W.set(c[0], y, c[1], 'hay_block[axis=%s]' % r.choice('xyz'))
            V.pris.add(c)
        for _ in range(3):
            W.disp('hay_block', (x + r.uniform(-1.4, 2.2), y + 0.02, z + r.uniform(-1.4, 2.2)),
                (r.uniform(0.5, 1.1), 0.04, r.uniform(0.4, 0.9)), yaw(r.random() * 3), view=0.5)
    else:
        # cageots renverses
        for _ in range(3):
            u, v = (x + r.uniform(-0.2, 1.2), z + r.uniform(-0.2, 1.2))
            W.disp('composter[level=0]', (u, y + 0.25, v), (0.5, 0.5, 0.5), yaw(r.random() * 3), view=0.55)
            W.disp(r.choice(('red_concrete', 'orange_concrete_powder', 'moss_block', 'lime_wool',
                'yellow_wool', 'brown_wool')), (u, y + 0.44, v), (0.38, 0.1, 0.38), view=0.5)
        for _ in range(4):
            W.disp(r.choice(('red_concrete', 'orange_concrete', 'lime_concrete')),
                (x + r.uniform(-0.8, 1.8), y + 0.08, z + r.uniform(-0.8, 1.8)), (0.16, 0.16, 0.16),
                yaw(r.random() * 3), view=0.35)
        V.pris.add((x, z))
    V.cpt('tas')
    return True


def attelage(V, x, z, a):
    cs = cases(x, z, a, 2.0, 3.0)
    F = libre(V, cs, 3, 0)
    if F is None:
        return False
    V.pris.update(cs)
    C.chariot(V.W, x, F + 1, z, a)
    p = rep(x, z, a)
    if V.r.random() < 0.65:
        c = p(0, 3.1)
        animal(V, c[0], c[1], V.r.choice(('donkey', 'donkey', 'horse', 'cow')), V.vers(x, z, *p(0, 9)))
        c = p(1.4, 2.6)
        quidam(V, c[0], c[1], *p(0, 3.1))
    V.cpt('charrettes')
    return True


def tablee(V, x, z, a):
    """table de taverne improvisee, buveurs autour"""
    W, r = (V.W, V.r)
    cs = cases(x, z, a, 2.8, 1.0)
    F = libre(V, cs, 3, 0)
    if F is None:
        return False
    V.pris.update(cs)
    q = yaw(a)
    p = rep(x, z, a)
    y = F + 1
    W.disp('spruce_planks', (x, y + 0.84, z), (2.8, 0.1, 0.9), q, view=0.65)
    for sg in (-1.1, 1.1):
        c = p(sg, 0)
        W.disp('spruce_log', (c[0], y + 0.4, c[1]), (0.14, 0.8, 0.7), q, view=0.55)
    for dx in (-0.9, 0, 0.9):
        c = p(dx, 0)
        V.denree(c[0], y + 0.89, c[1], r.choice(('vin', 'vin', 'pain', 'fromage', 'poterie')))
    for sg in (-1, 1):
        c = p(0, sg * 0.95)
        W.disp('spruce_planks', (c[0], y + 0.42, c[1]), (2.5, 0.08, 0.34), q, view=0.6)
        for dx in (-1, 1):
            c = p(dx, sg * 0.95)
            W.disp('spruce_log', (c[0], y + 0.19, c[1]), (0.12, 0.4, 0.3), q, view=0.5)
        for dx in (-0.8, 0.7):
            if r.random() < 0.6:
                c = p(dx, sg * 1.45)
                quidam(V, c[0], c[1], x, z)
    V.cpt('tables')
    return True


def cercle(V, x, z, kind, R=2.7, n=8):
    """attroupement : conteur, musicien, joueurs de des, crieur, precheur"""
    W, r = (V.W, V.r)
    F = libre(V, [(x + i, z + j) for i in (-1, 0, 1) for j in (-1, 0, 1)], 4, 1)
    if F is None:
        return False
    c = (x + 0.5, z + 0.5)
    y = F + 1
    if kind == 'precheur':
        for i in (0, 1):
            W.set(x + i, y, z, 'spruce_planks')
        assise(V, [(x, z), (x + 1, z)], F)
        W.set(x, y + 1, z, 'spruce_fence') if False else None
        V.gens(x + 1.0, y + 1, z + 0.5, r.random() * 360, 'cleric')
        W.disp('dark_oak_planks', (x + 1.0, y + 2.0, z + 1.15), (0.9, 0.08, 0.5),
            (math.sin(0.2), 0, 0, math.cos(0.2)), view=0.6)
        W.disp('dark_oak_log', (x + 1.0, y + 1.5, z + 1.15), (0.12, 1.0, 0.12), view=0.6)
    elif kind == 'musicien':
        W.set(x, V.g(x, z) + 1, z, 'barrel[facing=up]')
        V.gens(c[0], V.g(x, z) + 2, c[1], r.random() * 360, 'fletcher')
        W.disp('spruce_planks', (x + 0.95, V.g(x, z) + 2.9, z + 0.5), (0.12, 0.7, 0.3), yaw(0.4), view=0.5)
        W.set(x + 1, V.g(x + 1, z) + 1, z, 'note_block')
    elif kind == 'des':
        W.set(x, V.g(x, z) + 1, z, 'barrel[facing=up]')
        for i in range(3):
            W.disp('polished_calcite', (c[0] + r.uniform(-0.3, 0.3), V.g(x, z) + 2.05,
                c[1] + r.uniform(-0.3, 0.3)), (0.1, 0.1, 0.1), yaw(r.random() * 3), view=0.35)
        R = 1.5
        n = 5
    elif kind == 'lutte':
        W.set(x, V.g(x, z), z, 'coarse_dirt')
        V.gens(x + 0.1, V.g(x, z) + 1, z + 0.5, 270, 'none')
        V.gens(x + 0.9, V.g(x, z) + 1, z + 0.5, 90, 'none')
        for _ in range(5):
            W.disp('hay_block', (x + r.uniform(-1.2, 2), y + 0.02, z + r.uniform(-1.2, 2)), (1, 0.05, 0.8),
                yaw(r.random() * 3), view=0.5)
    elif kind == 'feu':
        g = V.g(x, z)
        W.set(x, g, z, 'stone_bricks')
        W.set(x, g + 1, z, 'campfire[lit=true,facing=north]')
        n = 6
        R = 2.1
        for a in (0.3, 2.0, 3.9):
            W.disp('spruce_log', (c[0] + 1.5 * math.cos(a), g + 1.22, c[1] + 1.5 * math.sin(a)), (0.42,
                0.44, 0.42), yaw(a), view=0.5)
    else:
        # conteur
        V.gens(c[0], V.g(x, z) + 1, c[1], r.random() * 360, 'librarian')
    V.pris.update({(x, z), (x + 1, z)})
    V.occ.update({(x, z), (x + 1, z)})
    vide = r.random() * 6.3
    for i in range(n):
        a = i / n * 6.283 + r.uniform(-0.25, 0.25)
        R_ = R + r.uniform(-0.35, 0.7)
        if min(abs(a - vide), 6.283 - abs(a - vide)) < 0.45 and n > 6:
            continue
        quidam(V, c[0] + R_ * math.cos(a), c[1] + R_ * math.sin(a), *c, enfant=r.random() < 0.22)
    V.cpt('attroupements')
    return True


# reperes des placettes
def loin_eau(V, x, z, d=34):
    if any((math.hypot(x - a, z - b) < d for a, b in V.eaux)):
        return True
    V.eaux.append((x, z))
    return False


def griffoul(V, x, z, var=0):
    """fontaine : bassin rond, colonne, vasque, quatre jets"""
    W, r = (V.W, V.r)
    cs = [(x + i, z + j) for i in range(-3, 4) for j in range(-3, 4) if abs(i) + abs(j) < 6]
    F = libre(V, cs, 6, 1)
    if F is None or loin_eau(V, x, z):
        return False
    assise(V, cs, F)
    V.pris.update(cs)
    m = ('mushroom_stem', 'stone_bricks', 'polished_calcite_bricks')[var % 3]
    cy = (x + 0.5, z + 0.5)
    for a, b in cs:
        i, j = (abs(a - x), abs(b - z))
        k = max(i, j)
        W.set(a, F, b, 'polished_andesite' if k == 3 or i + j >= 4 else 'stone_bricks')
        if k == 2 or (i, j) == (2, 2):
            if i + j < 4:
                W.set(a, F + 1, b, m)
            else:
                # pan coupe
                W.disp(m, (a + 0.5 - 0.32 * (1 if a > x else -1), F + 1.5,
                    b + 0.5 - 0.32 * (1 if b > z else -1)), (1.1, 1.0, 0.5),
                    yaw(math.pi / 4 * (1 if (a > x) == (b > z) else -1)), view=1.0)
        elif k < 2 and (i, j) != (0, 0):
            W.set(a, F + 1, b, 'water')
    W.set(x, F + 1, z, 'stone_bricks')
    W.fill(x, F + 2, z, x, F + 3, z, 'calcite_pillar[axis=y]' if var % 3 else 'stone_brick_wall')
    for a in (0, math.pi / 4):
        W.disp('polished_calcite' if var % 3 else 'smooth_stone', (cy[0], F + 3.05, cy[1]), (1.5, 0.2, 1.5),
            yaw(a), view=1.0)
        W.disp('light_blue_stained_glass', (cy[0], F + 3.17, cy[1]), (1.25, 0.05, 1.25), yaw(a), view=0.8)
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        u, v = (math.cos(a), math.sin(a))
        W.beam((cy[0] + u * 0.7, F + 3.05, cy[1] + v * 0.7), (cy[0] + u * 1.15, F + 1.9, cy[1] + v * 1.15),
            0.12, 0.05, 'light_blue_stained_glass', (-v, 0, u), view=0.9)
    W.disp(('stone_bricks', 'polished_calcite', 'stone_bricks')[var % 3], (cy[0], F + 4.25, cy[1]),
        (0.34, 0.5, 0.34), yaw(0.785), view=1.0)
    # porteuses d'eau, seaux, chien
    for a in (0.4, 2.3, 4.4):
        quidam(V, cy[0] + 3.7 * math.cos(a), cy[1] + 3.7 * math.sin(a), *cy)
    for a in (1.2, 3.4):
        W.disp('spruce_planks', (cy[0] + 3.1 * math.cos(a), F + 1.18, cy[1] + 3.1 * math.sin(a)), (0.32,
            0.36, 0.32), yaw(a), view=0.5)
        W.disp('light_blue_stained_glass', (cy[0] + 3.1 * math.cos(a), F + 1.35, cy[1] + 3.1 * math.sin(a)),
            (0.25, 0.04, 0.25), yaw(a), view=0.4)
    V.cpt('fontaines')
    return True


def borne(V, x, z):
    """petite fontaine a borne et auge, pour les coins etroits"""
    W, r = (V.W, V.r)
    ax = r.random() < 0.5
    cs = [(x + (i if ax else j), z + (j if ax else i)) for i in range(4) for j in range(2)]
    F = libre(V, cs, 4, 0)
    if F is None or loin_eau(V, x, z):
        return False
    V.pris.update(cs)
    q = lambda i, j: (x + (i if ax else j), z + (j if ax else i))
    for i in range(4):
        for j in (0, 1):
            a, b = q(i, j)
            W.set(a, F, b, 'stone_bricks')
    a, b = q(0, 0)
    W.fill(a, F + 1, b, a, F + 2, b, 'stone_bricks')
    W.set(a, F + 3, b, 'stone_brick_slab')
    a, b = q(0, 1)
    W.set(a, F + 1, b, 'stone_bricks')
    for i in (1, 2, 3):
        for j in (0, 1):
            a, b = q(i, j)
            W.set(a, F + 1, b, 'water_cauldron[level=3]' if i < 3 else 'mushroom_stem')
    a, b = q(0, 0)
    c = (a + 0.5 + (0.8 if ax else 0), b + 0.5 + (0 if ax else 0.8))
    W.disp('iron_block', (c[0] - (0.2 if ax else 0), F + 2.4, c[1] - (0 if ax else 0.2)), (0.45, 0.1,
        0.1) if ax else (0.1, 0.1, 0.45), view=0.6)
    W.disp('light_blue_stained_glass', (c[0] + 0.03, F + 2.15, c[1] + 0.03), (0.08, 0.5, 0.08), view=0.7)
    a, b = q(2, 2)
    animal(V, a + 0.5, b + 0.5, r.choice(('donkey', 'horse', 'sheep')), V.vers(a, b, *q(2, 0)))
    a, b = q(1, -1)
    quidam(V, a + 0.5, b + 0.5, *q(1, 0))
    V.cpt('fontaines')
    return True


def puits_couvert(V, x, z):
    W = V.W
    cs = [(x + i, z + j) for i in range(-2, 3) for j in range(-2, 3)]
    F = libre(V, cs, 5, 1)
    if F is None or loin_eau(V, x, z):
        return False
    assise(V, cs, F)
    V.pris.update(cs)
    for a, b in cs:
        W.set(a, F, b, 'cobblestone' if (a + b) % 3 else 'andesite')
    C.puits(W, x, z, F)
    W.disp('spruce_log', (x + 0.5, F + 3.4, z + 0.5), (1.9, 0.16, 0.16), view=0.7)
    W.disp('spruce_planks', (x + 0.5, F + 2.3, z + 0.5), (0.34, 0.38, 0.34), view=0.6)
    W.disp('stripped_birch_log', (x + 0.5, F + 2.9, z + 0.5), (0.05, 0.9, 0.05), view=0.5)
    for a in (0.9, 3.6):
        quidam(V, x + 0.5 + 2.6 * math.cos(a), z + 0.5 + 2.6 * math.sin(a), x + 0.5, z + 0.5)
    V.cpt('puits')
    return True


def arbre_banc(V, x, z):
    W, r = (V.W, V.r)
    cs = [(x + i, z + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    F = libre(V, cs, 8, 1)
    if F is None:
        return False
    assise(V, cs, F)
    V.pris.update(cs)
    for a, b in cs:
        i, j = (a - x, b - z)
        if i or j:
            W.set(a, F + 1, b, 'spruce_slab[type=bottom]' if abs(i) + abs(j) == 1 else 'stone_bricks')
        W.set(a, F, b, 'rooted_dirt' if not (i or j) else 'cobblestone')
    H = r.randint(5, 6)
    W.fill(x, F + 1, z, x, F + H, z, 'oak_log')
    for i in range(-3, 4):
        for j in range(-3, 4):
            for k in range(-1, 3):
                if (i / 3.1) ** 2 + (j / 3.1) ** 2 + ((k - 0.4) / 2.1) ** 2 + bruit3(i, j,
                    k) * 0.7 < 1 and W.gi(x + i, F + H + k, z + j) == 0:
                    W.set(x + i, F + H + k, z + j,
                        ('oak_leaves' if (i + j * 2 + k) % 5 else 'azalea_leaves') + C.LV)
    V.cpt('arbres a banc')
    return True


def petite_croix(V, x, z):
    W = V.W
    cs = [(x + i, z + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    F = libre(V, cs, 5, 1)
    if F is None:
        return False
    assise(V, cs, F)
    V.pris.update(cs)
    for a, b in cs:
        W.set(a, F + 1, b, 'stone_brick_slab' if (a, b) != (x, z) else 'chiseled_stone_bricks')
    W.fill(x, F + 2, z, x, F + 4, z, 'stone_brick_wall')
    W.disp('polished_calcite', (x + 0.5, F + 5.5, z + 0.5), (0.2, 1.1, 0.18), view=0.9)
    W.disp('polished_calcite', (x + 0.5, F + 5.65, z + 0.5), (0.8, 0.18, 0.18), view=0.9)
    quidam(V, x + 0.5, z + 2.6, x + 0.5, z + 0.5, 'none')
    quidam(V, x - 1.6, z + 1.9, x + 0.5, z + 0.5)
    V.cpt('croix')
    return True


def parc(V, x, z, betes):
    """parquet a bestiaux de travers : claies plantees au hasard"""
    W, r = (V.W, V.r)
    w, d = (r.randint(4, 5), r.randint(4, 5))
    cs = [(x + i, z + j) for i in range(w) for j in range(d)]
    F = libre(V, cs, 3, 0)
    if F is None:
        return False
    V.pris.update(cs)
    V.occ.update(cs)
    for a, b in cs:
        W.set(a, F, b, r.choice(('coarse_dirt', 'packed_mud', 'gravel', 'rooted_dirt')))
        if a in (x, x + w - 1) or b in (z, z + d - 1):
            W.set(a, F + 1, b, 'spruce_fence' if r.random() < 0.93 else 'hay_block')
    e = r.choice(betes)
    for i in range(r.randint(3, 4) if e != 'chicken' else 6):
        C.bete(W, x + r.uniform(1.4, w - 1.4), F + 1, z + r.uniform(1.4, d - 1.4), e, r)
        V.cpt('betes')
    quidam(V, x - 0.5, z + d / 2, x + 2, z + 2, 'farmer')
    quidam(V, x + w / 2, z + d + 0.6, x + 2, z + 2)
    V.cpt('enclos')
    return True


# remplissage d'une placette
def carte_dist(V):
    s = V.S
    W = V.W
    zz, xx = np.indices(s.T.shape)
    yi = np.clip(s.T + 1 - Y0, 0, NY - 2)
    full = np.array([REG[n][1] for n, _ in W.pal])
    c = s.pav & ~full[W.a[yi, zz, xx]] & ~full[W.a[yi + 1, zz, xx]] & (s.lab <= 0)
    d = np.zeros(c.shape, int)
    for k in range(1, 16):
        d[c] = k
        e = c.copy()
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                if i or j:
                    e &= dec(c, i, j, False)
        c = e
        if not c.any():
            break
    return d


def garnir(V, x, z, R, rep_, nb, gens=1.0, church=False):
    """(x,z) centre ; repere central, puis nb elements jetes au hasard, puis la foule"""
    r = V.r
    fa = False
    for f in rep_:
        for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 1), (-2, -1), (1, -2), (-1, 2), (3, 0),
            (-3, 0), (0, 3), (0, -3)):
            if V.d(x + i, z + j) >= 4 and f(V, x + i, z + j):
                fa = True
                break
        if fa:
            break
    k = 0
    for t in range(nb * 30):
        if k >= nb:
            break
        an = r.random() * 6.283
        q = R * math.sqrt(r.random())
        a, b = (int(x + q * math.cos(an)), int(z + q * math.sin(an)))
        if V.d(a, b) < 3:
            continue
        u = r.random()
        kd, pf = r.choice(MARCH)
        w = r.choice((2.0, 2.4, 3.0, 3.4))
        k += bool(etal_libre(V, a + r.random(), b + r.random(), r.random() * 6.283, w, kd, pf, r.choice(PA),
            r.choice(('pan', 'pan', 'tente', 'sans')), r.randint(0, 2)) if u < 0.4 else au_sol(V, a + 0.5,
            b + 0.5, r.random() * 6.283, kd, pf) if u < 0.55 else tas(V, a, b) if u < 0.72 else tablee(V,
            a + 0.5, b + 0.5, r.random() * 6.283) if u < 0.79 else attelage(V, a + 0.5, b + 0.5,
            r.random() * 6.283) if u < 0.87 else cercle(V, a, b,
            r.choice(('conteur', 'musicien', 'des', 'lutte', 'feu', 'crieur'))) if u < 0.95 else parc(V, a,
            b, ('pig', 'sheep', 'goat', 'chicken')))
    m = int(R * gens * 0.62)
    for _ in range(m * 8):
        if m <= 0:
            break
        an = r.random() * 6.283
        q = (R + 2) * math.sqrt(r.random())
        a, b = (x + q * math.cos(an), z + q * math.sin(an))
        if (math.floor(a), math.floor(b)) in V.pris:
            continue
        if r.random() < 0.3:
            m -= animal(V, a, b, r.choice(('chicken', 'chicken', 'wolf', 'cat', 'pig', 'goat', 'chicken')))
        elif quidam(V, a, b, enfant=r.random() < 0.15):
            m -= 1
            c = (a + r.uniform(-1.3, 1.3), b + r.uniform(-1.3, 1.3))
            if math.hypot(c[0] - a, c[1] - b) > 0.8 and quidam(V, c[0], c[1], a, b):
                V.W.E[-2]['Rotation'] = [float(V.vers(a, b, *c)), 0.0]
                m -= 1
    return (fa, k)


def halle(V):
    """marche couvert et ses abords : tout de travers"""
    W, s, r = (V.W, V.S, V.r)
    x0, z0, x1, z1 = (531, 582, 575, 617)
    F = int(s.T[600 - Z0, 553 - X0])
    s.pav[z0 - Z0:z1 + 1 - Z0, x0 - X0:x1 + 1 - X0] = True
    s.half[z0 - Z0:z1 + 1 - Z0, x0 - X0:x1 + 1 - X0] = False
    V.D = carte_dist(V)
    n = 0
    a, b, c, d = (x0 + 9, x1 - 9, z0 + 9, z1 - 10)
    griffoul(V, x0 + 4, z0 + 5, 1)
    [arbre_banc(V, *c) for c in ((x1 - 3, z0 + 4), (x0 + 3, z1 - 2))]
    # sous la charpente : tables sans toile
    for _ in range(700):
        if n >= 11:
            break
        x, z = (r.uniform(a + 1.5, b - 1), r.uniform(c + 1.5, d - 1))
        kd, pf = r.choice(MARCH)
        n += bool(etal_libre(V, x, z, r.choice((0, 1.57, 3.14, 4.71)) + r.uniform(-0.5, 0.5),
            r.choice((2.0, 2.6, 3.2)), kd, pf, r.choice(PA), 'sans', r.randint(1, 3)))
    m = 0
    # tout autour, dans tous les sens
    for _ in range(1500):
        if m >= 26:
            break
        x, z = (r.uniform(x0 - 3, x1 + 3), r.uniform(z0 - 3, z1 + 5))
        if a - 1 <= x <= b + 2 and c - 1 <= z <= d + 2 or V.d(math.floor(x), math.floor(z)) < 2:
            continue
        kd, pf = r.choice(MARCH)
        m += bool(etal_libre(V, x, z, r.random() * 6.283, r.choice((1.8, 2.4, 3.0, 3.6)), kd, pf,
            r.choice(PA), r.choice(('pan', 'pan', 'tente', 'tente', 'sans')), r.randint(0, 2)))
    k = 0
    for _ in range(900):
        if k >= 24:
            break
        x, z = (r.randint(x0 - 2, x1 + 2), r.randint(z0 - 2, z1 + 4))
        u = r.random()
        kd, pf = r.choice(MARCH)
        if V.d(x, z) < 2:
            continue
        k += bool(au_sol(V, x + 0.5, z + 0.5, r.random() * 6.283, kd, pf) if u < 0.35 else tas(V, x,
            z) if u < 0.72 else attelage(V, x + 0.5, z + 0.5, r.random() * 6.283) if u < 0.82 else tablee(V,
            x + 0.5, z + 0.5, r.random() * 6.283) if u < 0.9 else cercle(V, x, z,
            r.choice(('des', 'crieur', 'musicien'))) if u < 0.96 else parc(V, x, z,
            ('pig', 'sheep', 'chicken')))
    j = 0
    for _ in range(900):
        if j >= 30:
            break
        x, z = (r.uniform(x0 - 2, x1 + 3), r.uniform(z0 - 2, z1 + 4))
        if (math.floor(x), math.floor(z)) in V.pris:
            continue
        j += bool(quidam(V, x, z, enfant=r.random() < 0.15) if r.random() < 0.75 else animal(V, x, z,
            r.choice(('chicken', 'pig', 'wolf', 'cat', 'goat', 'donkey'))))
    # sol jonche : paille, boue, trognons
    for _ in range(140):
        x, z = (r.randint(x0, x1), r.randint(z0, z1))
        g = V.g(x, z)
        if W.gi(x, g + 1, z) != 0:
            continue
        if r.random() < 0.55:
            W.disp('hay_block', (x + r.random(), g + 1.02, z + r.random()), (r.uniform(0.4, 1.2), 0.04,
                r.uniform(0.3, 0.9)), yaw(r.random() * 3), view=0.45)
        else:
            W.set(x, g, z, r.choice(('gravel', 'packed_mud', 'coarse_dirt', 'tuff')))
    print('halle :', n, 'tables,', m, 'etals autour,', k, 'autres,', j, 'passants')


def eglises(V):
    """devant chaque portail : mendiants, cierges, croix, fontaine, petit marche"""
    out = []
    for x, z, nm in ((508, 628, 'julien'), (628, 503, 'affric'), (598, 522, 'affric sud'),
        (608, 851, 'carmes'), (650, 869, 'carmes est'), (506, 677, 'salvi'), (536, 676, 'salvi nord')):
        q = [(i, j) for i in range(-6, 7) for j in range(-6, 7) if V.d(x + i, z + j) >= 4]
        if not q:
            out.append((nm, 'pas de place'))
            continue
        i, j = max(q, key=lambda c: V.d(x + c[0], z + c[1]) * 1.5 - math.hypot(*c) * 0.5)
        d = V.d(x + i, z + j)
        reps = {'carmes': (griffoul, puits_couvert), 'julien': (petite_croix, borne),
            'affric': (griffoul, borne), 'affric sud': (petite_croix,), 'salvi': (griffoul, borne),
            'salvi nord': (borne, petite_croix), 'carmes est': (arbre_banc, petite_croix)}.get(nm,
            (petite_croix,))
        out.append((nm, (x + i, z + j, d), garnir(V, x + i, z + j, min(d + 2, 8), reps, 3 + d // 2, 1.2)))
        for _ in range(3):
            a = V.r.uniform(-4, 4)
            quidam(V, x + i + a, z + j + a * 0.6, x, z, 'none')
        V.fait.append((x + i, z + j, d + 2))
    print('eglises', out)


def placettes(V):
    """tous les autres elargissements de la ville et des faubourgs"""
    s, r = (V.S, V.r)
    D = V.D.copy()
    D[590 - Z0:708 - Z0, 296 - X0:492 - X0] = 0
    D[575 - Z0:625 - Z0, 526 - X0:582 - X0] = np.minimum(D[575 - Z0:625 - Z0, 526 - X0:582 - X0], 0)
    reps = [(griffoul, puits_couvert, borne, arbre_banc), (arbre_banc, borne),
        (puits_couvert, borne, petite_croix), (griffoul, arbre_banc), (petite_croix, borne),
        (borne, arbre_banc)]
    n = 0
    bil = []
    for x, z, d in V.fait:
        D[max(0, z - Z0 - 9):z - Z0 + 10, max(0, x - X0 - 9):x - X0 + 10] = 0
    while D.max() >= 4 and n < 78:
        j, i = np.unravel_index(D.argmax(), D.shape)
        d = int(D[j, i])
        x, z = (int(i) + X0, int(j) + Z0)
        q = d + 7
        D[max(0, j - q):j + q + 1, max(0, i - q):i + q + 1] = 0
        if s.S[j, i] < 70 and False:
            continue
        f = garnir(V, x, z, min(d + 2.5, 13),
            reps[n % 6] if d >= 5 else ((borne,) if n % 2 else (petite_croix,)) if d == 4 and n % 3 else (),
            {4: 1, 5: 3, 6: 5, 7: 7, 8: 9}.get(d, 11 if d < 12 else 16), {4: 0.7}.get(d, 1.1))
        bil.append((x, z, d, f[0], f[1]))
        n += 1
        # mats et fanions rayonnants
        if d >= 8:
            ms = [pavois(V, x + int(e * math.cos(a)), z + int(e * math.sin(a)), 6,
                ('red', 'yellow', 'blue', 'green')[k % 4]) for k, (a,
                e) in enumerate(((0.5, d - 2), (2.1, d - 1), (3.7, d - 2), (5.2, d - 1)))]
            ms = [m for m in ms if m]
            for a, b in zip(ms, ms[1:] + ms[:1]):
                if a is not b and passe(V.W, a, b):
                    V.fanions(a, b)
    print('placettes', n, 'avec repere', sum((b[3] for b in bil)), 'elements', sum((b[4] for b in bil)))
    V.bilan = bil


def passe(W, p, q):
    n = int(math.dist(p, q) * 2) + 1
    return all((W.gi(math.floor(p[0] + (q[0] - p[0]) * k / n),
        math.floor(p[1] + (q[1] - p[1]) * k / n - 0.5 * (1 - abs(2 * k / n - 1))),
        math.floor(p[2] + (q[2] - p[2]) * k / n)) == 0 for k in range(1, n)))


def guirlandes(V):
    """fanions tendus d'une facade a l'autre dans toutes les rues d'au moins 5 blocs"""
    W, B, r = (V.W, V.B, V.r)
    V.po = []
    cand = []
    for i, H in B.H.items():
        if not getattr(H, 'runs1', None):
            continue
        for n, (x0, z0), t, L, k in H.runs1:
            if k == 'S' and L >= 3:
                cand += [(H, n, x0 + t[0] * u, z0 + t[1] * u, t) for u in range(1, L - 1)]
    r.shuffle(cand)
    nb = 0
    larg = 0
    for H, n, x, z, t in cand:
        ok = False
        for lv in range(1, H.n):
            y = H.F + 4 * lv + (3 if r.random() < 0.7 else 2)
            if not W.solid(x, y, z) or W.gi(x + n[0], y, z + n[1]) != 0:
                continue
            if any((math.hypot(x - p, z - q) < 7.5 for p, w, q in V.po)):
                break
            # en biais, plus vivant
            for dt in r.sample((-3, -2, 2, 3, 0), 5):
                j = 1
                u = lambda j: (x + n[0] * j + t[0] * dt * j / 9, z + n[1] * j + t[1] * dt * j / 9)
                while j < 24 and W.gi(round(u(j)[0]), y, round(u(j)[1])) == 0:
                    j += 1
                a, b = (round(u(j)[0]), round(u(j)[1]))
                if not 6 <= j <= 23 or not W.solid(a, y, b):
                    continue
                p = (x + 0.5 + n[0] * 0.52, y + 0.6, z + 0.5 + n[1] * 0.52)
                e = (x + n[0] * (j - 1) + t[0] * dt * (j - 1) / 9,
                    z + n[1] * (j - 1) + t[1] * dt * (j - 1) / 9)
                q = (e[0] + 0.5 + n[0] * 0.45, y + 0.55, e[1] + 0.5 + n[1] * 0.45)
                m = ((p[0] + q[0]) / 2, (p[2] + q[2]) / 2)
                if y - V.g(math.floor(m[0]), math.floor(m[1])) < 5 or not V.pave(math.floor(m[0]),
                    math.floor(m[1])) or (not passe(W, p, q)):
                    continue
                V.po.append((x, y, z))
                V.po.append((a, y, b))
                V.fanions(p, q)
                nb += 1
                ok = True
                break
            if ok:
                break
    # seconde passe : partir du milieu des rues larges encore nues et s'accrocher a n'importe quel mur
    s = V.S
    p = s.pav & s.town
    runs = []
    for ax in (0, 1):
        A = np.moveaxis(p, ax, 0)
        R = np.zeros(A.shape, int)
        u = np.zeros(A.shape[1], int)
        for i in range(A.shape[0]):
            u = np.where(A[i], u + 1, 0)
            R[i] = u
        for i in range(A.shape[0] - 2, -1, -1):
            R[i] = np.where(A[i] & A[i + 1], R[i + 1], R[i])
        runs.append(np.moveaxis(R, 0, ax))
    lg = np.minimum(*runs)
    rue = p & (lg >= 5) & (lg <= 24)
    rue[590 - Z0:712 - Z0, 300 - X0:490 - X0] = False
    zz, xx = np.nonzero(rue)
    o = list(range(len(zz)))
    r.shuffle(o)
    mil = [((a[0] + b[0]) / 2, (a[2] + b[2]) / 2) for a, b in zip(V.po[::2], V.po[1::2])]
    n1 = nb
    grille = collections.defaultdict(list)
    for m in mil:
        grille[int(m[0] // 10), int(m[1] // 10)].append(m)
    libre_ = lambda x, z: not any((math.hypot(x - a, z - b) < 9.5 for i in (-1, 0, 1) for j in (-1, 0,
        1) for a, b in grille.get((int(x // 10) + i, int(z // 10) + j), ())))
    for k in o:
        x, z = (int(xx[k]) + X0 + 0.5, int(zz[k]) + Z0 + 0.5)
        if not libre_(x, z):
            continue
        g = V.g(math.floor(x), math.floor(z))
        best = None
        for dy in (6, 7, 5, 8, 9):
            y = g + dy
            if W.gi(math.floor(x), y, math.floor(z)) != 0:
                continue
            for an in (0, 0.4, 0.8, 1.2, 1.57, 1.97, 2.36, 2.75):
                c, q = (math.cos(an), math.sin(an))
                h = []
                for sg in (-1, 1):
                    d = 1.0
                    while d < 20 and W.gi(math.floor(x + sg * c * d), y, math.floor(z + sg * q * d)) == 0:
                        d += 0.5
                    if d >= 20 or not W.solid(math.floor(x + sg * c * d), y,
                        math.floor(z + sg * q * d)) or 'leaves' in W.nm(math.floor(x + sg * c * d), y,
                        math.floor(z + sg * q * d)):
                        break
                    h.append(d - 0.45)
                if len(h) == 2 and 5 <= sum(h) <= 24 and (best is None or sum(h) < best[0]):
                    P = (x - c * h[0], y + 0.55, z - q * h[0])
                    Q = (x + c * h[1], y + 0.55, z + q * h[1])
                    if passe(W, P, Q):
                        best = (sum(h), P, Q)
            if best:
                break
        if not best:
            continue
        _, P, Q = best
        m = ((P[0] + Q[0]) / 2, (P[2] + Q[2]) / 2)
        if not libre_(*m):
            continue
        V.fanions(P, Q)
        V.po += [P, Q]
        grille[int(m[0] // 10), int(m[1] // 10)].append(m)
        nb += 1
    print('guirlandes de facade', n1, 'ajoutees', nb - n1)
    np.save(SP + '/ville/guirlandes.npy',
        np.array([((a[0] + b[0]) / 2, (a[2] + b[2]) / 2) for a, b in zip(V.po[::2], V.po[1::2])]))
    print('guirlandes', nb)


def foule(V):
    """petits groupes figes dans les rues"""
    s, r = (V.S, V.r)
    zz, xx = np.nonzero(s.pav & ~s.half & s.town & (V.D >= 2))
    po = []
    n = 0
    for _ in range(14000):
        if n >= 80:
            break
        k = r.randrange(len(zz))
        x, z = (int(xx[k]) + X0, int(zz[k]) + Z0)
        if (x, z) in V.pris or any((abs(x - a) + abs(z - b) < 15 for a, b in po)):
            continue
        po.append((x, z))
        n += 1
        c = (x + 0.5, z + 0.5)
        u = r.random()
        # bavards
        if u < 0.45:
            for i in range(r.choice((2, 2, 3, 4))):
                a = i * 2.1 + r.random()
                quidam(V, c[0] + 0.95 * math.cos(a), c[1] + 0.95 * math.sin(a), *c,
                    enfant=r.random() < 0.12)
        elif u < 0.6:
            quidam(V, *c)
            animal(V, c[0] + 1.4, c[1] + 0.3, r.choice(('donkey', 'wolf', 'goat', 'cow')))
        elif u < 0.75:
            for i in range(3):
                quidam(V, c[0] + r.uniform(-1.8, 1.8), c[1] + r.uniform(-1.8, 1.8), enfant=True)
        elif u < 0.87:
            for i in range(4):
                animal(V, c[0] + r.uniform(-1.8, 1.8), c[1] + r.uniform(-1.8, 1.8), 'chicken')
        else:
            quidam(V, *c, prof='cleric')
            quidam(V, c[0] + 0.9, c[1] + 0.2, prof='cleric')


def animer(V):
    V.eaux = []
    V.pris.update(((x, z) for x in range(449, 462) for z in range(525, 533)))
    # placettes : du pave use, avec seulement des plaques de boue (plus de grande etendue de terre nue)
    s, W, r = (V.S, V.W, V.r)
    zz, xx = np.nonzero(s.pav & (s.town | s.castel) & ~s.half)
    n = 0
    for z, x in zip(zz.tolist(), xx.tolist()):
        X, Z, y = (x + X0, z + Z0, int(s.T[z, x]))
        if 300 <= X <= 490 and 590 <= Z <= 712 or W.nm(X, y, Z) not in ('coarse_dirt', 'dirt', 'packed_mud',
            'rooted_dirt', 'grass_block') or W.gi(X, y + 1, Z) != 0:
            continue
        if bruit3(X // 3, 1, Z // 3) > -0.13:
            W.set(X, y, Z, [('cobblestone', 6), ('andesite', 3), ('gravel', 2), ('mossy_cobblestone', 1),
                ('tuff', 1)])
            n += 1
    print('terre remplacee par du pave', n)
    V.occ = set()
    V.fait = []
    V.D = carte_dist(V)
    V.d = lambda x, z: int(V.D[z - Z0, x - X0]) if 0 <= x - X0 < NX and 0 <= z - Z0 < NZ else 0
    n = len(V.W.E)
    halle(V)
    eglises(V)
    placettes(V)
    print('placettes : entites', len(V.W.E) - n)


# bancs
def bancs(W, s):
    """bancs de priere, fideles et officiant"""
    r = random.Random(1480)
    n = [0]

    def rang(x, zs, F, f, bois='dark_oak'):
        cs = [z for z in zs if W.gi(x, F + 1, z) == 0 and W.gi(x, F + 2, z) == 0 and W.solid(x, F, z)]
        if len(cs) < 2:
            return
        for z in cs:
            W.set(x, F + 1, z, f'{bois}_stairs[facing={f}]')
            n[0] += 1
        d = 0.52 if f == 'east' else -0.52
        for z in (cs[0], cs[-1]):
            W.disp(f'{bois}_planks', (x + 0.5, F + 1.55, z + (-0.02 if z == cs[0] else 1.02)), (1.0, 1.1,
                0.08), view=0.6)
        # tablette
        W.disp(f'{bois}_planks', (x + 0.5 + d * 1.18, F + 1.86, (cs[0] + cs[-1] + 1) / 2), (0.26, 0.05,
            len(cs)), view=0.6)

    def fidele(x, z, F, az, p='none'):
        if W.gi(x, F + 1, z) != 0:
            return
        W.ent({'id': 'minecraft:villager', 'Pos': [Do(x + 0.5), Do(F + 1), Do(z + 0.5)],
            'Rotation': [float(az), 25.0], 'Tags': ['albi', 'habitant'],
            'VillagerData': {'type': 'minecraft:' + r.choice(('plains', 'plains', 'taiga', 'swamp')),
            'profession': 'minecraft:' + p, 'level': 1}, 'Xp': 1})

    # cathedrale : autel au pied du Jugement dernier, nef tournee vers l'ouest
    F = 99
    for x in (327, 328, 329, 330):
        for z in range(655, 663):
            if W.gi(x, F + 1, z) == 0:
                W.set(x, F + 1, z, 'smooth_stone_slab' if x == 330 else 'smooth_stone')
    for z in (657, 658, 659, 660):
        W.set(328, F + 2, z, 'polished_calcite')
    W.disp('white_wool', (328.5, F + 3.03, 659), (1.12, 0.06, 4.1), view=0.8)
    W.disp('gold_block', (328.4, F + 3.5, 659), (0.08, 0.9, 0.08), view=0.8)
    W.disp('gold_block', (328.4, F + 3.62, 659), (0.08, 0.08, 0.5), view=0.8)
    for z in (657, 660):
        W.set(328, F + 3, z, 'white_candle[candles=3,lit=true]')
    for x in range(334, 357, 2):
        for zs in (range(651, 657), range(661, 667)):
            rang(x, zs, F, 'east')
    for x in range(331, 358):
        for z in (658, 659):
            if W.gi(x, F + 1, z) == 0:
                W.set(x, F + 1, z, 'red_carpet')
    for x, z in ((331, 655), (331, 662)):
        W.set(x, F + 1, z, 'stone_brick_wall')
        W.set(x, F + 2, z, 'lantern')
    fidele(329, 658, F + 1, 270, 'cleric')
    for x in range(333, 356, 2):
        for z in list(range(651, 657)) + list(range(661, 667)):
            if r.random() < 0.17:
                fidele(x, z, F, 90, r.choice(('none', 'none', 'farmer', 'mason', 'shepherd', 'librarian')))
    # Saint-Salvi : nef vers le choeur
    F = 99
    for x in range(508, 538, 2):
        if x in (514, 516):
            continue
        for zs in ((701, 702, 703), (706, 707, 708)):
            rang(x, zs, F, 'west', 'spruce')
    for x in range(509, 538, 2):
        for z in (701, 702, 703, 706, 707, 708):
            if r.random() < 0.13:
                fidele(x, z, F, 270, r.choice(('none', 'farmer', 'shepherd')))
    # petites eglises : elles avaient deja leurs bancs, on y ajoute des fideles
    for x0, x1, z0, z1, F in ((511, 517, 607, 615, None), (605, 611, 496, 505, None),
        (592, 622, 868, 877, None), (561, 590, 1018, 1026, None)):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                g = next((y for y in range(90, 102) if W.solid(x, y - 1, z) and W.gi(x, y,
                    z) == 0 and (W.gi(x, y + 1, z) == 0)), None)
                if g and W.nm(x + 1, g, z) == 'spruce_stairs' and (r.random() < 0.12):
                    fidele(x, z, g - 1, 270)
    print('bancs', n[0])


# campagne
def patures(W, s, libre, n, r, marge=6, dmin=62):
    """pres clos (vaches, brebis, chevaux, pourceaux, chevres) et troupeaux gardes ; renvoie les cases prises"""
    T = s.T
    pris = np.zeros_like(libre)
    k = 0
    f = []
    rd = s.road
    po = []
    cand = [(x, z) for x in range(X0 + marge, X1 - 30, 5) for z in range(Z0 + marge, Z1 - 28, 5)]
    r.shuffle(cand)
    tot = 0
    ESP = [('sheep', 9), ('cow', 6), ('sheep', 10), ('goat', 7), ('horse', 5), ('pig', 7), ('cow', 7),
        ('donkey', 4)]
    for x, z in cand:
        if k >= n:
            break
        w, d = (r.randint(15, 24), r.randint(13, 20))
        if x + w >= X1 - marge or z + d >= Z1 - marge or any((math.hypot(x - a, z - b) < dmin for a,
            b in po)):
            continue
        q = (slice(z - 1 - Z0, z + d + 2 - Z0), slice(x - 1 - X0, x + w + 2 - X0))
        t = T[q]
        if not libre[q].all() or t.max() - t.min() > 5 or max(np.abs(np.diff(t, axis=0)).max(),
            np.abs(np.diff(t, axis=1)).max()) > 1:
            continue
        if not rd[max(0, z - 26 - Z0):z + d + 26 - Z0, max(0, x - 26 - X0):x + w + 26 - X0].any():
            continue
        e, nb = ESP[k % len(ESP)]
        clos = k % 3 != 2
        po.append((x, z))
        k += 1
        pris[q] = True
        H = lambda a, b: int(T[b - Z0, a - X0])
        pt = (x + w // 2, z + d)
        for a in range(x, x + w + 1):
            for b in range(z, z + d + 1):
                y = H(a, b)
                bd = a in (x, x + w) or b in (z, z + d)
                if W.gi(a, y + 1, b) != 0:
                    continue
                if W.nm(a, y, b) not in ('grass_block', 'andesite', 'stone', 'coarse_dirt',
                    'mossy_cobblestone'):
                    continue
                W.set(a, y, b, 'grass_block' if r.random() < 0.94 else 'coarse_dirt')
                if bd and clos:
                    if (a, b) == pt:
                        W.set(a, y + 1, b, 'spruce_fence_gate[facing=south]')
                        continue
                    W.set(a, y + 1, b, 'spruce_fence')
                    if any((H(a + i, b + j) > y and (a + i in (x,
                        x + w) and z <= b + j <= z + d or (b + j in (z,
                        z + d) and x <= a + i <= x + w)) for i, j in N4)):
                        W.set(a, y + 2, b, 'spruce_fence')
                elif r.random() < 0.2:
                    W.set(a, y + 1, b, r.choice(('short_grass', 'short_grass', 'short_grass', 'dandelion',
                        'oxeye_daisy', 'fern')))

        def pose(a, b, es, az=None):
            u, v = (math.floor(a), math.floor(b))
            y = H(u, v) + 1
            if 'grass' in W.nm(u, y, v) or W.nm(u, y, v) in ('dandelion', 'oxeye_daisy', 'fern'):
                W.set(u, y, v, 'air')
            if W.gi(u, y, v) != 0:
                return
            if es == 'berger':
                W.ent({'id': 'minecraft:villager', 'Pos': [Do(u + 0.5), Do(y), Do(v + 0.5)],
                    'Rotation': [float(r.randint(0, 359)), 0.0], 'Tags': ['albi', 'habitant'],
                    'VillagerData': {'type': 'minecraft:plains',
                    'profession': 'minecraft:' + ('shepherd' if e in ('sheep', 'goat') else 'farmer'),
                    'level': 1}, 'Xp': 1})
                W.disp('stripped_spruce_log', (u + 1.0, y + 0.95, v + 0.55), (0.07, 1.9, 0.07), view=0.5)
            else:
                C.bete(W, u + 0.5, y, v + 0.5, es, r)
                if r.random() < 0.18 and es not in ('wolf',):
                    W.E[-1]['Age'] = -2000000000

        vu = set()
        for _ in range(nb * 6):
            if len(vu) >= nb:
                break
            a, b = (r.randint(x + 2, x + w - 2), r.randint(z + 2,
                z + d - 2)) if clos else (int(r.gauss(x + w / 2, 3.4)), int(r.gauss(z + d / 2, 3.0)))
            if not (x < a < x + w and z < b < z + d) or any((abs(a - i) < 2 and abs(b - j) < 2 for i,
                j in vu)):
                continue
            vu.add((a, b))
            pose(a, b, e)
        tot += len(vu)
        pose(*((x + w // 2 + 2, z + d - 2) if clos else (x + 2, z + d // 2)), 'berger')
        if e in ('sheep', 'goat') or not clos:
            pose(x + w // 2 + 4, z + d - 3, 'wolf')
        # auge, ratelier, abri de planches
        if clos:
            a, b = (x + 3, z + 3)
            y = H(a, b)
            for i in (0, 1, 2):
                if H(a + i, b) == y:
                    W.set(a + i, y + 1, b, 'water_cauldron[level=3]' if i < 2 else 'hay_block')
            a, b = (x + w - 6, z + 1)
            ys = [H(a + i, b + j) for i in range(5) for j in range(4)]
            if max(ys) - min(ys) <= 1:
                y = max(ys)
                for i in range(5):
                    for j in range(4):
                        g = H(a + i, b + j)
                        W.fill(a + i, g + 1, b + j, a + i, y + 4, b + j, 'air')
                        if i in (0, 4) and j in (0, 3):
                            W.fill(a + i, g + 1, b + j, a + i, y + 2 + (j == 0), b + j, 'spruce_log')
                        elif j == 0:
                            W.fill(a + i, g + 1, b + j, a + i, y + 2, b + j, 'spruce_planks')
                        elif r.random() < 0.35:
                            W.disp('hay_block', (a + i + 0.5, g + 1.03, b + j + 0.5), (1.0, 0.06, 1.0),
                                yaw(r.random() * 3), view=0.5)
                    for j in range(-1, 5):
                        if 0 <= j < 4 or W.gi(a + i, y + 3, b + j) == 0:
                            W.set(a + i, y + 3 + (j < 2), b + j,
                                'spruce_slab[type=%s]' % ('bottom' if j in (0, 1,
                                -1) else 'top') if j >= 0 else 'air')
                W.set(a + 1, H(a + 1, b + 1) + 1, b + 1, 'hay_block')
    print('patures', k, 'betes', tot)
    return pris
