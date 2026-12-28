"""Boîte à outils de construction : murs, arcs, voûtes, baies, portes, escaliers, meubles."""
from core import *
CAL = 'polished_calcite'
CW_ = 'calcite_wall'
PIN = 'calcite_wall'


def arch(c, hw, sp, cr):
    """intrados d'un arc brise : hauteur au point c (demi-ouverture hw), naissance sp, cle cr"""
    f = cr - sp
    r = (hw * hw + f * f) / (2 * hw) if np.all(f > hw) else None
    if r is None:
        return sp + f * np.sqrt(np.clip(1 - (c / hw) ** 2, 0, 1))
    o = r - hw
    return sp + np.sqrt(np.clip(r * r - (c + o) ** 2, 0, None))


def yaw(a):
    return (0.0, math.sin(a / 2), 0.0, math.cos(a / 2))


DIRA = {'south': 0, 'east': math.pi / 2, 'north': math.pi, 'west': -math.pi / 2}


def statue(W, x, y, z, face, robe='polished_calcite', mant=None, peau='polished_calcite', s=1.0, halo=False,
    arms=True, view=0.45):
    """figure drapee ; (x,y,z) = centre des pieds"""
    a = DIRA[face] if isinstance(face, str) else face
    q = yaw(a)
    mant = mant or robe
    C, S = (math.cos(a), math.sin(a))

    def p(dx, dy, dz):
        return (x + (dx * C + dz * S) * s, y + dy * s, z + (-dx * S + dz * C) * s)

    W.disp(robe, p(0, 0.45, 0), (0.44 * s, 0.9 * s, 0.34 * s), q, view=view)
    W.disp(mant, p(0, 1.08, 0), (0.56 * s, 0.44 * s, 0.32 * s), q, view=view)
    W.disp(peau, p(0, 1.44, 0.02), (0.25 * s, 0.28 * s, 0.25 * s), q, view=view)
    if arms:
        W.disp(mant, p(0, 1.0, 0.2), (0.46 * s, 0.16 * s, 0.16 * s), q, view=view)
    if halo:
        W.disp('gold_block', p(0, 1.46, -0.14), (0.42 * s, 0.42 * s, 0.04 * s), q, view=view)


def flamme(W, x, y, z, h=1.2, st='polished_calcite', w=0.34, view=0.5):
    for a in (0, math.pi / 4):
        W.disp(st, (x, y + h / 2, z), (w, h, w * 0.35), yaw(a), view=view)
    W.disp(st, (x, y + h * 0.62, z), (w * 0.45, h * 0.95, w * 0.45), yaw(math.pi / 4), view=view)


def spiral(W, cx, cz, y0, turns, mat='stone_brick', start='south', cw=True, core='stone_bricks',
    steps=None):
    """escalier a vis 3x3 : la marche i a son dessus a y0+i/2 ; toutes les 8 marches on repasse au depart"""
    ring = [(0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0), (1, 1)]
    k = {'south': 0, 'west': 2, 'north': 4, 'east': 6}[start]
    ring = ring[k:] + ring[:k]
    if not cw:
        ring = [ring[0]] + ring[1:][::-1]
    n = steps if steps is not None else turns * 8
    ytop = y0 + (n + 1) // 2
    for dx, dz in ring:
        W.fill(cx + dx, y0, cz + dz, cx + dx, ytop + 2, cz + dz, 'air')
    W.fill(cx, y0 - 1, cz, cx, ytop + 1, cz, core)
    for i in range(1, n + 1):
        dx, dz = ring[i % 8]
        y = y0 + (i - 1) // 2
        W.set(cx + dx, y, cz + dz, f"{mat}_slab[type={('bottom' if i % 2 else 'top')}]")
    return ring


def autel(W, x, y, z, face, tab, view=0.45, croix=True):
    """autel : 3 blocs de large, contre un mur ; face = direction regardee par le pretre inverse"""
    dx, dz = DIRS[face]
    tx, tz = (abs(dz), abs(dx))
    for k in (-1, 0, 1):
        W.set(x + tx * k, y, z + tz * k, 'polished_calcite')
    a = DIRA[face]
    q = yaw(a)
    W.disp('white_wool', (x + 0.5 + dx * 0.02, y + 0.98, z + 0.5 + dz * 0.02), (3.06, 0.08, 1.06), q,
        view=view)
    W.disp(tab[0], (x + 0.5 + dx * 0.52, y + 0.5, z + 0.5 + dz * 0.52), (1.6, 0.8, 0.03), q, view=view)
    for k in (-1, 1):
        W.set(x + tx * k, y + 1, z + tz * k, 'candle[candles=2,lit=true]')
    bx, bz = (x + 0.5 - dx * 0.44, z + 0.5 - dz * 0.44)
    W.disp('gold_block', (bx, y + 2.1, bz), (2.9, 1.7, 0.06), q, view=view)
    for k in (-1, 0, 1):
        cx, cz = (bx + tx * k * 0.93 + dx * 0.05, bz + tz * k * 0.93 + dz * 0.05)
        W.disp(tab[1 + (k + 1)], (cx, y + 2.1, cz), (0.84, 1.5, 0.05), q, view=view)
        W.disp(tab[4], (cx + dx * 0.04, y + 1.85, cz + dz * 0.04), (0.3, 0.8, 0.04), q, view=view)
        W.disp('white_terracotta', (cx + dx * 0.05, y + 2.4, cz + dz * 0.05), (0.2, 0.24, 0.04), q,
            view=view)
        W.disp('gold_block', (cx + dx * 0.03, y + 2.42, cz + dz * 0.03), (0.4, 0.4, 0.03), q, view=view)
    if croix:
        c = (x + 0.5 - dx * 0.1, y + 1.35, z + 0.5 - dz * 0.1)
        W.disp('gold_block', c, (0.07, 0.7, 0.07), q, view=view)
        W.disp('gold_block', (c[0], c[1] + 0.15, c[2]), (0.36, 0.07, 0.07), q, view=view)


BRQ = [('bricks', 14), ('granite', 1), ('mud_bricks', 0.7)]
TUILE = [('waxed_exposed_cut_copper_slab', 8), ('granite_slab', 2), ('polished_granite_slab', 2),
    ('waxed_cut_copper_slab', 0.4)]


def g_(s, x, z):
    return int(s.T[z - Z0, x - X0])


def bloc(W, s, x0, z0, x1, z1, y1, mat=BRQ, y0=None):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(g_(s, x, z) - 2 if y0 is None else y0, y1 + 1):
                W.set(x, y, z, mat)


def cyl(W, s, cx, cz, r, y1, mat=BRQ, y0=None, ri=0, fruit=0):
    """tour ronde, centre en coordonnees reelles"""
    R_ = r + fruit
    for x in range(math.floor(cx - R_), math.ceil(cx + R_)):
        for z in range(math.floor(cz - R_), math.ceil(cz + R_)):
            q = math.hypot(x + 0.5 - cx, z + 0.5 - cz)
            if q <= R_:
                b = g_(s, x, z) - 2 if y0 is None else y0
                for y in range(b, y1 + 1):
                    if q <= r or y < b + 2 + 4 * (1 - (q - r) / max(fruit, 0.01)):
                        if q >= ri:
                            W.set(x, y, z, mat)


def cone(W, cx, cz, r, y, pente=1.0, fleche=True):
    for x in range(math.floor(cx - r), math.ceil(cx + r)):
        for z in range(math.floor(cz - r), math.ceil(cz + r)):
            q = math.hypot(x + 0.5 - cx, z + 0.5 - cz)
            if q <= r:
                h = (r - q) * pente
                k = round(h * 2) / 2
                t = W.pick(COUV[0] or TUILE)
                for u in range(y + max(0, math.floor(k) - (math.ceil(pente) if pente > 1 else 0)),
                    y + math.floor(k)):
                    W.set(x, u, z, t + '[type=double]')
                W.set(x, y + math.floor(k), z, t + ('[type=double]' if k % 1 else '[type=bottom]'))
    if fleche:
        W.disp('waxed_copper_block', (cx, y + r * pente + 1.0, cz), (0.12, 1.8, 0.12), view=1)
        W.disp('gold_block', (cx, y + r * pente + 1.6, cz), (0.3, 0.3, 0.3), yaw(0.785), view=1)


def creneaux(W, cells, y, mat=BRQ, haut=True):
    """parapet crenele sur une suite ordonnee de cases"""
    for i, (x, z) in enumerate(cells):
        W.set(x, y, z, mat)
        if i % 4 < 2:
            W.set(x, y + 1, z, mat)
            W.set(x, y + 2, z, 'granite_slab') if haut else None


def perim(x0, z0, x1, z1):
    return [(x, z0) for x in range(x0, x1 + 1)] + [(x1, z) for z in range(z0 + 1, z1 + 1)] + [(x,
        z1) for x in range(x1 - 1, x0 - 1, -1)] + [(x0, z) for z in range(z1 - 1, z0, -1)]


def anneau(cx, cz, r):
    c = [(x, z) for x in range(math.floor(cx - r), math.ceil(cx + r)) for z in range(math.floor(cz - r),
        math.ceil(cz + r)) if r - 1.05 < math.hypot(x + 0.5 - cx, z + 0.5 - cz) <= r]
    return sorted(c, key=lambda q: math.atan2(q[1] + 0.5 - cz, q[0] + 0.5 - cx))


COUV = [None]


def toit(W, x0, z0, x1, z1, y, ax='x', croupe=True, deb=1, mur=BRQ, pente=0.5):
    """toit de tuiles a deux pans (faitage selon ax) avec croupes ; y = 1er bloc au-dessus du mur"""
    for x in range(x0 - deb, x1 + deb + 1):
        for z in range(z0 - deb, z1 + deb + 1):
            a = min(z - z0, z1 - z) if ax == 'x' else min(x - x0, x1 - x)
            b = min(x - x0, x1 - x) if ax == 'x' else min(z - z0, z1 - z)
            k = min(a, b) if croupe else a
            h = y + k * pente
            t = W.pick(COUV[0] or TUILE)
            f = math.floor(h)
            if not croupe and b in (0,) and (k >= 0):
                for u in range(y, f):
                    W.set(x, u, z, mur)
            if x0 <= x <= x1 and z0 <= z <= z1 or W.gi(x, f, z) == 0:
                W.set(x, f, z, t + ('[type=bottom]' if h == f else '[type=double]' if k == 0
                    else '[type=top]'))


def salle(W, x0, z0, x1, z1, y, h, sol='terracotta', vou=None, nx=1, nz=1, enduit='white_terracotta',
    rib='mushroom_stem', sp=0.45, poutre='dark_oak', view=0.6, mur=None):
    """evide une salle : y = premier bloc d'air, h = hauteur libre ; vou : None (solives) ou 'ogive' ou 'berceau'"""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            st = sol(x - x0, z - z0) if callable(sol) else sol
            W.set(x, y - 1, z, st)
            W.fill(x, y, z, x, y + h - 1, z, 'air')
    # enduit peint : soubassement, faux appareil, frise
    if mur:
        for x, z in perim(x0 - 1, z0 - 1, x1 + 1, z1 + 1):
            for q in range(h):
                n = W.nm(x, y + q, z)
                if n in ('bricks', 'granite', 'mud_bricks'):
                    W.set(x, y + q, z, mur[0] if q == 0 else mur[2 + (x + z) % 2] if q == h - 3 else mur[1])
    if vou is None:
        ax = 'z' if x1 - x0 >= z1 - z0 else 'x'
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                W.set(x, y + h - 1, z, f'stripped_{poutre}_log[axis={ax}]' if (x - x0 if ax == 'z'
                    else z - z0) % 3 == 1 else f'{poutre}_planks')
        return
    lx, lz = ((x1 - x0 + 1) / nx, (z1 - z0 + 1) / nz)
    s0, cr = (h * sp, h - 1.35)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            cx = abs((x - x0 + 0.5) % lx - lx / 2)
            cz = abs((z - z0 + 0.5) % lz - lz / 2)
            H = max(float(arch(np.array(cz), lz / 2, s0, cr)),
                float(arch(np.array(cx), lx / 2, s0,
                cr))) if vou == 'ogive' else float(arch(np.array(cz if nz > 1 or lz <= lx else cx),
                (lz if lz <= lx else lx) / 2, s0, cr))
            for u in range(int(math.ceil(H)), h):
                W.set(x, y + u, z, enduit)
    if vou == 'ogive':
        pf = [0, 0.18, 0.36, 0.54, 0.7, 0.85, 1.0]
        for i in range(nx):
            for j in range(nz):
                mx, mz = (x0 + lx * (i + 0.5), z0 + lz * (j + 0.5))
                a = min(lx, lz) / 2
                hh = lambda t: y + float(arch(np.array(a * t), a, s0, cr)) - 0.12
                for sx in (-1, 1):
                    for sg in (-1, 1):
                        Q = [(mx + sx * (lx / 2 - 0.1) * t, hh(t),
                            mz + sg * (lz / 2 - 0.1) * t) for t in pf]
                        nl = math.hypot(lx, lz)
                        nn = (-sg * lz / nl, 0, sx * lx / nl)
                        for p, q in zip(Q, Q[1:]):
                            e = [(b_ - a_) * 0.07 for a_, b_ in zip(p, q)]
                            W.beam([a_ - c_ for a_, c_ in zip(p, e)], [b_ + c_ for b_, c_ in zip(q, e)],
                                0.3, 0.3, rib, nn, view=view)
                        W.disp(rib, (mx + sx * (lx / 2 - 0.15), y + s0 / 2, mz + sg * (lz / 2 - 0.15)),
                            (0.32, s0, 0.32), view=view)
                W.disp('gold_block' if enduit != 'bricks' else rib, (mx, y + cr - 0.25, mz),
                    (0.6, 0.3, 0.6), yaw(math.pi / 4), view=view)


def baie(W, x, z, n, ep, y, h, larg=3, verre='light_gray_stained_glass_pane', siege=False):
    """fenetre gothique dans un mur epais : (x,z)= case exterieure centrale, n = normale vers l'interieur"""
    dx, dz = n
    tx, tz = (abs(dz), abs(dx))
    w = larg // 2
    for d in range(ep):
        for k in range(-w, w + 1):
            hh = h if abs(k) < w or w == 0 else h - 1
            for q in range(hh):
                W.set(x + dx * d + tx * k, y + q, z + dz * d + tz * k, 'air')
    if ep > 1:
        x2, z2 = (x + dx, z + dz)
    else:
        x2, z2 = (x, z)
    for k in range(-w, w + 1):
        hh = h if abs(k) < w or w == 0 else h - 1
        for q in range(hh):
            W.set(x2 + tx * k, y + q, z2 + tz * k,
                'mushroom_stem' if k == 0 and w and (q < h - 1) else verre)
        W.set(x + tx * k, y - 1, z + tz * k, 'mushroom_stem')
    for q in range(-1, h):
        for k in (-w - 1, w + 1):
            if q % 2:
                W.set(x + tx * k, y + q, z + tz * k, 'mushroom_stem')
    W.set(x, y + h, z, 'mushroom_stem')
    if siege and ep > 2:
        for k in (-w, w):
            W.set(x + dx * (ep - 1) + tx * k, y, z + dz * (ep - 1) + tz * k, 'smooth_stone_slab')


def archere(W, x, z, n, ep, y, h=3):
    dx, dz = n
    for d in range(ep):
        W.fill(x + dx * d, y + (0 if d == 0 else -1), z + dz * d, x + dx * d, y + h - 1, z + dz * d, 'air')


def porte(W, x, z, n, ep, y, double=False, bois='dark_oak'):
    """passage a travers un mur ; battant au milieu"""
    dx, dz = n
    tx, tz = (abs(dz), abs(dx))
    f = [k for k, v in DIRS.items() if v == (dx, dz)][0]
    for k in (0, 1) if double else (0,):
        for d in range(ep):
            W.fill(x + dx * d + tx * k, y, z + dz * d + tz * k, x + dx * d + tx * k, y + 1,
                z + dz * d + tz * k, 'air')
        a, b = (x + dx * (ep // 2) + tx * k, z + dz * (ep // 2) + tz * k)
        hg = 'left' if not double else 'left' if (k == 0) == (f in ('east', 'south')) else 'right'
        for q, hf in ((0, 'lower'), (1, 'upper')):
            W.set(a, y + q, b, f'{bois}_door[facing={f},half={hf},hinge={hg}]')


def lum(W, x, y, z, l=13):
    if W.air(x, y, z):
        W.set(x, y, z, f'light[level={l}]')


def eclaire(W, x0, z0, x1, z1, y, pas=6, l=13):
    for x in range(x0 + min(2, (x1 - x0) // 2), x1 + 1, pas):
        for z in range(z0 + min(2, (z1 - z0) // 2), z1 + 1, pas):
            lum(W, x, y, z, l)


def pend(W, x, z, y0, ymax=14):
    """lanterne pendue au plafond (chaine)"""
    y = y0 + 2
    while y < y0 + ymax and W.air(x, y, z):
        y += 1
    if y >= y0 + ymax or not W.solid(x, y, z):
        return
    for q in range(max(y0 + 3, y - 4), y):
        W.set(x, q, z, 'iron_chain[axis=y]') if q > max(y0 + 3, y - 4) else W.set(x, q, z,
            'lantern[hanging=true]')


def tenture(W, x, y, z, face, w, h, col='red_wool', mot='gold_block', view=0.45):
    """tapisserie plaquee au mur, centre (x,y,z)"""
    q = yaw(DIRA[face])
    dx, dz = DIRS[face]
    tx, tz = (abs(dz), abs(dx))
    W.disp(col, (x, y, z), (w, h, 0.08), q, view=view)
    for sg in (-1, 1):
        W.disp(mot, (x + dx * 0.03, y + sg * (h / 2 - 0.12), z + dz * 0.03), (w, 0.1, 0.06), q, view=view)
    n = max(1, int(w / 1.3))
    for k in range(n):
        o = (k - (n - 1) / 2) * w / n
        W.disp(mot, (x + dx * 0.03 + tx * o, y, z + dz * 0.03 + tz * o), (0.35, 0.35, 0.06),
            qm(q, (0, 0, math.sin(math.pi / 8), math.cos(math.pi / 8))), view=view)


def qm(a, b):
    x, y, z, w = a
    X, Y, Z, W_ = b
    return (w * X + x * W_ + y * Z - z * Y, w * Y - x * Z + y * W_ + z * X, w * Z + x * Y - y * X + z * W_,
        w * W_ - x * X - y * Y - z * Z)


def cheminee(W, x, z, n, y, h, w=3, conduit=None):
    """grande cheminee ; (x,z) case centrale du foyer contre le mur, n vers la salle"""
    dx, dz = n
    tx, tz = (abs(dz), abs(dx))
    f = [k for k, v in DIRS.items() if v == (dx, dz)][0]
    hw = w // 2
    for k in range(-hw - 1, hw + 2):
        a, b = (x + tx * k, z + tz * k)
        if abs(k) == hw + 1:
            W.fill(a, y, b, a, y + 2, b, 'mushroom_stem')
            W.set(a + dx, y, b + dz, 'mushroom_stem') if False else None
        else:
            W.set(a, y, b, f'campfire[facing={f},lit=true]' if abs(k) <= 0 or w > 3 else 'bricks')
            W.set(a, y - 1, b, 'bricks')
            W.fill(a, y + 1, b, a, y + 2, b, 'air')
        W.set(a, y + 3, b, 'mushroom_stem')
        for q in range(4, h):
            if abs(k) <= hw + 1 - (q - 3) // 2:
                W.set(a, y + q, b, 'white_terracotta' if q < h - 1 else 'bricks')
    q = yaw(DIRA[f])
    W.disp('mushroom_stem', (x + 0.5 + dx * 0.62, y + 3.35, z + 0.5 + dz * 0.62), (w + 2.4, 0.5, 0.4), q,
        view=0.5)
    W.disp('red_terracotta', (x + 0.5 + dx * 0.52, y + 4.6, z + 0.5 + dz * 0.52), (0.9, 1.1, 0.1), q,
        view=0.5)
    W.disp('gold_block', (x + 0.5 + dx * 0.56, y + 4.6, z + 0.5 + dz * 0.56), (0.18, 0.9, 0.08), q,
        view=0.5)
    W.disp('gold_block', (x + 0.5 + dx * 0.57, y + 4.7, z + 0.5 + dz * 0.57), (0.7, 0.18, 0.08), q,
        view=0.5)
    if conduit:
        W.fill(x, y + h, z, x, conduit, z, 'bricks')
        W.set(x, conduit + 1, z, 'brick_wall')


def longue_table(W, x0, x1, z, y, ax='x', bancs=True, nappe='white_carpet'):
    for x in range(x0, x1 + 1):
        P = (lambda a, b: (a, b)) if ax == 'x' else lambda a, b: (b, a)
        a, b = P(x, z)
        W.set(a, y, b, 'dark_oak_slab[type=top]' if (x - x0) % 2 else 'dark_oak_planks')
        W.set(a, y + 1, b, 'candle[candles=3,lit=true]' if (x - x0) % 4 == 2 else nappe if nappe else 'air')
        if bancs:
            for d, f in ((-1, 'south' if ax == 'x' else 'east'), (1, 'north' if ax == 'x' else 'west')):
                a, b = P(x, z + d)
                W.set(a, y, b, f'spruce_stairs[facing={OPP[f]}]') if W.air(a, y, b) else None


def lit_dais(W, x, z, f, y, col='red'):
    """lit a baldaquin 2 places : pied en (x,z), tete vers f"""
    dx, dz = DIRS[f]
    tx, tz = (abs(dz), abs(dx))
    for k in (0, 1):
        W.set(x + tx * k, y, z + tz * k, f'{col}_bed[facing={f},part=foot]')
        W.set(x + tx * k + dx, y, z + tz * k + dz, f'{col}_bed[facing={f},part=head]')
    cx, cz = (x + 0.5 + tx * 0.5 + dx * 0.5, z + 0.5 + tz * 0.5 + dz * 0.5)
    q = yaw(DIRA[f])
    W.disp(f'{col}_wool', (cx, y + 2.55, cz), (2.3, 0.14, 2.3), q, view=0.5)
    W.disp(f'{col}_wool', (cx + dx * 1.05, y + 1.5, cz + dz * 1.05), (2.2, 2.0, 0.08), q, view=0.5)
    W.disp('gold_block', (cx - dx * 1.14, y + 2.4, cz - dz * 1.14), (2.3, 0.2, 0.05), q, view=0.5)
    for a in (-1.05, 1.05):
        W.disp('dark_oak_log', (cx + tx * a - dx * 1.05, y + 1.25, cz + tz * a - dz * 1.05), (0.12, 2.5,
            0.12), view=0.5)


def carreaux(a, b):
    k = (a // 2 + b // 2) % 4
    return ('terracotta', 'polished_blackstone', 'green_terracotta',
        'yellow_terracotta')[k] if a % 2 == b % 2 else ('brown_terracotta',
        'yellow_terracotta')[(a + b) // 2 % 2]
