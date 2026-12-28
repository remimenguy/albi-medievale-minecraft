"""Le sol : nivellement des rues, fossés, berges, chaussée des moulins, chemins."""
from core import *
import numpy as np
from plan import blur, line, poly, iz, ix, WALL_E, WALL_N, GATES, CV
R = np.random.RandomState(1282)
# chemins hors les murs : (points, largeur)
ROUTES = {'vigan': ([(772, 812), (800, 812), (850, 800), (905, 792), (960, 785)], 2.6),
    'vigan2': ([(800, 812), (835, 850), (868, 905), (905, 960), (960, 1010)], 2.1),
    'ronel': ([(760, 597), (790, 590), (840, 560), (900, 545), (960, 535)], 2.2),
    'neuve': ([(757, 955), (772, 985), (790, 1030), (800, 1090), (806, 1170)], 2.2),
    'verdusse': ([(532, 936), (532, 985), (528, 1040), (520, 1100), (515, 1170)], 2.4),
    'verd2': ([(532, 985), (470, 1005), (400, 1030), (330, 1050), (240, 1080), (120, 1100), (-48, 1112)],
    2.0), 'castel': ([(60, 690), (20, 705), (-48, 720)], 1.8),
    'ravin': ([(250, 742), (235, 790), (215, 850), (190, 930), (170, 1010), (160, 1090), (160, 1168)], 2.0),
    'tour': ([(800, 812), (792, 740), (780, 660), (790, 590)], 1.6),
    'tour2': ([(772, 985), (700, 1000), (620, 1000), (532, 985)], 1.6),
    'nord': ([(545, 170), (548, 110), (560, 50), (566, -48)], 2.4),
    'nord2': ([(400, 206), (380, 140), (350, 70), (330, -48)], 2.0),
    'ouest': ([(302, 300), (240, 330), (170, 370), (80, 430), (20, 470), (-48, 500)], 2.2),
    'ouest2': ([(302, 240), (220, 220), (120, 200), (20, 190), (-48, 185)], 1.8),
    'est': ([(690, 170), (760, 110), (830, 60), (900, 20), (960, -10)], 2.0)}


def smooth_lip(S2, m, n=50, st=0.5):
    a = np.where(m, S2, 1000000.0)
    for _ in range(n):
        b = a.copy()
        b[1:] = np.minimum(b[1:], a[:-1] + st)
        b[:-1] = np.minimum(b[:-1], a[1:] + st)
        b[:, 1:] = np.minimum(b[:, 1:], a[:, :-1] + st)
        b[:, :-1] = np.minimum(b[:, :-1], a[:, 1:] + st)
        b = np.where(m, b, 1000000.0)
        if (b == a).all():
            break
        a = b
    return np.where(m, a, S2)


def ids(W, mix):
    n = [W.id(s) for s, _ in mix]
    p = np.array([w for _, w in mix], float)
    return (n, p / p.sum())


def rnd(W, mix, shape):
    n, p = ids(W, mix)
    return np.asarray(n, '<u2')[R.choice(len(n), size=shape, p=p)]


PAVE = [('cobblestone', 46), ('andesite', 19), ('stone', 6), ('tuff', 9), ('granite', 3), ('gravel', 6),
    ('mossy_cobblestone', 2)]
USE = [('gravel', 22), ('cobblestone', 24), ('packed_mud', 20), ('coarse_dirt', 13), ('andesite', 10),
    ('tuff', 6), ('dripstone_block', 4)]
TERRE = [('packed_mud', 36), ('coarse_dirt', 26), ('gravel', 18), ('rooted_dirt', 11), ('cobblestone', 8)]
PIED = [('mossy_cobblestone', 22), ('gravel', 26), ('coarse_dirt', 24), ('cobblestone', 20),
    ('packed_mud', 8)]
MARCHE_ = ['cobblestone_stairs', 'cobblestone_stairs', 'stone_stairs', 'andesite_stairs', 'tuff_stairs']


def bruit(r, seed):
    """bruit doux, ecart-type 1"""
    q = np.random.RandomState(seed).normal(size=(NZ // 2 + 1, NX // 2 + 1))
    q = blur(q, max(1, r // 2))
    q = np.kron(q, np.ones((2, 2)))[:NZ, :NX]
    return (q - q.mean()) / q.std()


_U = {}


def amas(W, mix, m, seed=71):
    """melange par petites plaques (et non case par case) : evite l'effet damier"""
    k = (seed, NZ, NX)
    if k not in _U:
        v = bruit(4, seed) + 0.42 * np.random.RandomState(seed).normal(size=(NZ, NX))
        o = np.empty(v.size, 'f4')
        o[np.argsort(v, axis=None)] = np.arange(v.size) / v.size
        _U[k] = o.reshape(NZ, NX)
    n, p = ids(W, mix)
    return np.asarray(n, '<u2')[np.minimum(np.searchsorted(np.cumsum(p), _U[k][m]), len(n) - 1)]


def dist8(m, n):
    """distance (carree) au masque m, plafonnee a n+1"""
    d = np.where(m, 0, n + 1)
    c = m.copy()
    for k in range(1, n + 1):
        e = c.copy()
        for dz in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dz or dx:
                    s_ = np.zeros_like(c)
                    s_[max(0, dz):NZ + min(0, dz), max(0, dx):NX + min(0, dx)] = c[max(0, -dz):NZ + min(0,
                        -dz), max(0, -dx):NX + min(0, -dx)]
                    e |= s_
        d[e & ~c] = k
        c = e
    return d


PATH = [('dirt_path', 62), ('coarse_dirt', 16), ('gravel', 12), ('packed_mud', 10)]


class Sol:
    pass


# chaussee des moulins : en amont le Tarn est 3 m plus haut
WEIR = ((599, 360), (671, 205))


def amont(S, urb, riv):
    from collections import deque
    X, Z = np.meshgrid(np.arange(NX) + X0 + 0.0, np.arange(NZ) + Z0 + 0.0)
    (ax, az), (bx, bz) = WEIR
    L = math.hypot(bx - ax, bz - az)
    # >0 du cote est (amont) si oriente S->N
    t = ((X - ax) * (bz - az) - (Z - az) * (bx - ax)) / L
    t = t * np.sign((785 - ax) * (bz - az) - (140 - az) * (bx - ax))
    u = ((X - ax) * (bx - ax) + (Z - az) * (bz - az)) / L
    ok = (S < 69.0) & (t > -1) & ~urb & (X > 560) & (Z < 400)
    m = np.zeros_like(ok)
    m[int(140 - Z0), int(785 - X0)] = True
    for _ in range(1500):
        n = m.copy()
        n[1:] |= m[:-1]
        n[:-1] |= m[1:]
        n[:, 1:] |= m[:, :-1]
        n[:, :-1] |= m[:, 1:]
        n &= ok
        if (n == m).all():
            break
        m = n
    return (m, t, u, L)


def raccord(s, road, urb):
    """relie les chemins aux rues du Castelviel et du Bout-du-Pont"""
    from collections import deque
    pav = s.street | s.ronde
    bl = (s.lab > 0) | s.mon | s.river | (np.abs(s.wt) < 4.5)
    bl2 = bl.copy()
    bl2[1:] |= bl[:-1]
    bl2[:-1] |= bl[1:]
    bl2[:, 1:] |= bl[:, :-1]
    bl2[:, :-1] |= bl[:, 1:]
    out = np.zeros_like(road)
    for x, z in ((62, 691), (250, 741), (545, 172), (400, 207), (303, 300), (303, 240), (689, 171),
        (305, 707), (92, 699)):
        for essai in (0, 1):
            a, b = (int(z - Z0), int(x - X0))
            D = {(a, b): None}
            q = deque([(a, b)])
            fin = None
            if essai:
                for u in range(-9, 10):
                    for v in range(-9, 10):
                        if not bl[a + u, b + v]:
                            D[a + u, b + v] = None
                            q.append((a + u, b + v))
            while q:
                c = q.popleft()
                if pav[c] and (not s.town[c]):
                    fin = c
                    break
                for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    n = (c[0] + d[0], c[1] + d[1])
                    if n in D or abs(n[0] - a) > 130 or abs(n[1] - b) > 130 or (not (0 <= n[0] < NZ
                        and 0 <= n[1] < NX)):
                        continue
                    if (bl2[n] if len(D) > 30 and (not essai) else bl[n]) and (not pav[n]):
                        continue
                    D[n] = c
                    q.append(n)
            if fin is None:
                if essai:
                    print('raccord impossible', x, z, len(D))
                continue
            c = fin
            while c is not None:
                out[max(0, c[0] - 1):c[0] + 2, max(0, c[1] - 1):c[1] + 2] = True
                c = D[c]
            break
    return out & ~bl & ~pav


def prepare():
    P = np.load(SP + '/geo/plan.npz')
    s = Sol()
    up = lambda c: np.pad(np.kron(c, np.ones((3, 3), c.dtype)), ((0, NZ - 3 * c.shape[0]), (0, 0)))
    # parvis de la Berbie : pas de maison devant la porte
    P = dict(P)
    lots = P['lab'].copy()
    cz = lambda z: (z - Z0) // 3
    cx = lambda x: (x - X0) // 3
    box = (slice(cz(591), cz(617) + 1), slice(cx(398), cx(410) + 1))
    k = np.unique(lots[box])
    k = k[k > 0]
    ote = np.isin(lots, k)
    P['lab'] = np.where(ote, 0, lots)
    P['street'] = P['street'] | ote
    print('lots otes devant la Berbie', len(k))
    s.street = up(P['street'])
    s.ronde = up(P['ronde'])
    s.lab = up(P['lab'])
    s.yard = up(P['yard'])
    s.P = P
    for k in ('town', 'castel', 'bout', 'mon', 'ws', 'wt', 'wns', 'wnt', 'river', 'rt'):
        setattr(s, k, P[k])
    parv = np.zeros_like(s.street)
    parv[617 - Z0:693 - Z0, 303 - X0:427 - X0] = True
    s.street = s.street | parv & s.mon & s.town
    urb = s.town | s.castel | s.bout
    X, Z = np.meshgrid(np.arange(NX) + X0 + 0.0, np.arange(NZ) + Z0 + 0.0)
    s.X, s.Z = (X, Z)
    S = P['Sb'].copy()
    far = blur(np.where(s.river, 64.5, S), 6)
    u = blur(urb.astype(float), 5)
    S = np.where(s.river, S, S * u + far * (1 - u))
    # cotes : ravin deja creuse ; bordure de carte
    d = np.maximum.reduce([-X, X - 908, -Z, Z - 1114, np.zeros_like(X)]) / 44
    w = np.clip(d, 0, 1)
    w = w * w * (3 - 2 * w)
    pass
    G = np.load(SP + '/geo/couronne.npz')
    gz, gx = (Z0 + 496, X0 + 496)
    Lg = G['S'][gz:gz + NZ, gx:gx + NX].astype(float)
    S = S * (1 - w) + blur(Lg, 3) * w
    s.w = w
    s.river = s.river | (G['R'][gz:gz + NZ, gx:gx + NX] == 1) & (w > 0)
    riv = s.river
    s.am, s.wrt, s.wru, s.wrl = amont(S, urb, s.river)
    # berge
    s.riv = riv
    # fosse sec
    a = np.abs(s.wt)
    out = ~s.town & (a < 100000000.0)
    base = S.copy()
    # niveau du terrain au pied du mur, lisse selon l'abscisse
    ws = s.ws
    L = int(ws.max()) + 2
    m = (a < 9) & ~s.town
    lev = np.zeros(L)
    cnt = np.zeros(L)
    np.add.at(lev, ws[m].astype(int), S[m])
    np.add.at(cnt, ws[m].astype(int), 1)
    k = np.arange(L)
    g = cnt > 0
    lev = np.interp(k, k[g], lev[g] / cnt[g])
    ker = np.ones(41) / 41
    lev = np.convolve(np.pad(lev, 20, mode='edge'), ker, 'valid')
    s.levE = lev
    prof = np.interp(a, [0, 3, 4, 6, 12.5, 16, 16.01], [0, 0, 2, 5.5, 5.5, 0, 0])
    # pas de fosse au-dessus du ravin, du Tarn ni contre la cathedrale
    fade = np.interp(ws, [0, 150, 170, 1190, 1230, 1500, L], [0, 0, 1, 1, 0.0, 0, 0])
    s.moat = out & (a > 3) & (a < 16) & (fade > 0.3) & ~s.mon
    S = np.where(out & ~s.mon, S - prof * fade, S)
    s.S = S
    # chemins
    road = np.zeros((NZ, NX), bool)
    for k, (pts, wd) in ROUTES.items():
        r1, r2, _ = line(pts, int(wd) + 2)
        jit = (np.sin(r1 / 9.0) + np.sin(r1 / 4.3)) * 0.35
        road |= np.abs(r2 + jit) <= wd
    s.road = road & ~urb & ~s.river & ~s.am & ~s.moat & ~s.mon & (a > 16)
    s.road |= raccord(s, s.road, urb)
    # cases oubliees entre la rue et un monument : pavees comme le reste
    yd = s.yard if s.yard.dtype == bool else s.yard > 0
    oub = s.town & ~s.street & ~s.ronde & (s.lab <= 0) & ~s.mon & ~yd & (np.abs(s.wt) > 6) & ~s.river
    for _ in range(4):
        v = s.street.copy()
        for q in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            v |= dec(s.street, *q)
        s.street = s.street | v & oub
    print('cases oubliees pavees', int((s.street & oub).sum()))
    pav = s.street | s.ronde
    # rues : pente continue lissee dans la rue, marches franches d'un bloc, rares demi-hauteurs
    pv = pav | s.road
    q = np.maximum.reduce([474 - X, X - 511, 715 - Z, Z - 751, np.zeros_like(X)])
    m = pv.astype(float)
    S2 = np.where(pv, blur(np.where(pv, S, 0), 3) / np.maximum(blur(m, 3), 1e-06), S)
    S2 = np.where(pav & (q < 9), np.clip(S2, 96 - 0.5 * q, 96 + 0.5 * q), S2)
    S2 = np.where(pav & (X >= 400) & (X <= 407) & (Z >= 592) & (Z <= 595), 91, S2)
    S2 = np.where(pv, smooth_lip(S2, pv), S2)
    T = np.floor(S2 + 0.5).astype(int) - 1
    # efface les bosses isolees : majorite des voisins de rue
    for _ in range(2):
        up = np.zeros(T.shape, int)
        dn = up.copy()
        nb = up.copy()
        for dz in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dz or dx:
                    t_ = dec(T, dz, dx)
                    p_ = dec(pv, dz, dx)
                    up += p_ & (t_ > T)
                    dn += p_ & (t_ < T)
                    nb += p_
        T = np.where(pv & (up >= 5) & (up * 2 > nb), T + 1,
            np.where(pv & (dn >= 5) & (dn * 2 > nb), T - 1, T))
    # pied de marche : la case basse au contact d'une case plus haute
    s.half = np.zeros_like(pv)
    s.dir = np.zeros(T.shape, 'i1')
    for k, (dz, dx) in enumerate(((0, 1), (0, -1), (1, 0), (-1, 0)), 1):
        t_ = dec(T, -dz, -dx)
        p_ = dec(pv, -dz, -dx)
        o_ = dec(T, dz, dx)
        op = dec(pv, dz, dx)
        c = pv & p_ & (t_ == T + 1) & op & (o_ <= T) & ~s.half
        s.half |= c
        s.dir[c] = k
    # rien contre les facades, sauf ici ou la
    al = dist8(~pv, 1) <= 1
    s.half &= ~al | (bruit(5, 3) > 0.2)
    s.half &= bruit(4, 4) > -0.55
    s.raide = blur((s.half & pv).astype(float), 4) / np.maximum(blur(m, 4), 1e-06)
    T = np.where(pv, T, np.round(S).astype(int) - 1)
    # le terrain libre rejoint la rue en pente douce : au plus un bloc par pas
    lib = ~pv & (s.lab <= 0) & ~s.mon & ~riv & ~s.am & ~s.moat & (np.abs(s.wt) > 5)
    hi = np.where(pv, T, -999)
    lo = np.where(pv, T, 999)
    for _ in range(9):
        h2 = hi.copy()
        l2 = lo.copy()
        for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            h2 = np.maximum(h2, dec(hi, dz, dx, -999) - 1)
            l2 = np.minimum(l2, dec(lo, dz, dx, 999) + 1)
        hi = np.where(lib | pv, h2, hi)
        lo = np.where(lib | pv, l2, lo)
        hi = np.where(pv, T, hi)
        lo = np.where(pv, T, lo)
    ok = lib & (hi > -900) & (lo < 900) & (hi <= lo)
    T = np.where(ok, np.clip(T, hi, lo), T)
    lak = riv & (S < 66)
    T = np.where(lak, 60, T)
    T = np.where(s.am, 63, T)
    s.lak = lak | s.am
    s.eau = np.where(s.am, 66, 63)
    # berges douces
    s.T = T
    s.pav = pav
    s.urb = urb
    return s


def lay(W, s):
    T = s.T
    yy = np.arange(Y0, Y0 + NY)[:, None, None]
    st = W.id('stone')
    di = W.id('dirt')
    gr = W.id('grass_block')
    top = np.full((NZ, NX), gr, '<u2')
    top[s.road] = amas(W, PATH, s.road)
    p = s.pav
    dm = dist8(~p, 4)
    n1 = bruit(14, 11)
    n2 = bruit(3, 12)
    v = n1 * 0.95 + n2 * 0.22 + np.where(dm <= 1, 0.3, 0) - np.where(dm >= 4, 0.5, 0) + np.where(s.town, 0,
        0.7)
    pave = np.maximum.reduce([425 - s.X, s.X - 486, 600 - s.Z, s.Z - 712, np.zeros_like(s.X)]) <= 0
    v = np.where(pave, v - 0.25, v)
    s.sale = v
    v = v + np.random.RandomState(8).rand(NZ, NX) * 0.5 - 0.25
    axe = (np.abs(s.Z - 679) <= 3) & (s.X >= 394) & (s.X <= 500) | (np.abs(s.X - 443) <= 2) & (
        s.Z >= 604) & (s.Z <= 679)
    v = np.where((s.X >= 300) & (s.X <= 490) & (s.Z >= 590) & (s.Z <= 712), np.minimum(v, 1.3), v)
    v = np.where(axe, -9, v)
    for lo, hi, mix in ((-99, -5, [('stone_bricks', 22), ('andesite', 30), ('stone', 22),
        ('cobblestone', 18), ('cracked_stone_bricks', 8)]), (-5, 0.35,
        [('cobblestone', 52), ('andesite', 24), ('stone', 14), ('tuff', 10)]), (0.35, 0.95,
        [('cobblestone', 44), ('andesite', 20), ('gravel', 22), ('tuff', 9), ('stone', 5)]), (0.95, 1.5,
        [('gravel', 62), ('cobblestone', 18), ('andesite', 10), ('tuff', 10)]), (1.5, 2.05,
        [('gravel', 34), ('coarse_dirt', 36), ('packed_mud', 18), ('rooted_dirt', 8), ('cobblestone', 4)]),
        (2.05, 99, [('coarse_dirt', 44), ('packed_mud', 28), ('rooted_dirt', 14), ('gravel', 14)])):
        m = p & (v >= lo) & (v < hi)
        top[m] = amas(W, mix, m, 72) if lo >= 0.9 else rnd(W, mix, int(m.sum()))
    m = p & (dm == 1) & (n2 > 0.35) & (v < 1.5) & ~axe
    top[m] = rnd(W, [('mossy_cobblestone', 20), ('gravel', 42), ('tuff', 10), ('cobblestone', 28)],
        int(m.sum()))
    m = s.moat
    top[m] = rnd(W, [('grass_block', 60), ('coarse_dirt', 22), ('podzol', 10), ('moss_block', 8)],
        int(m.sum()))
    m = s.lak
    top[m] = rnd(W, [('gravel', 40), ('sand', 30), ('stone', 12), ('clay', 8), ('andesite', 10)],
        int(m.sum()))
    # rochers sur les pentes raides
    g = np.abs(np.gradient(T.astype(float), axis=0)) + np.abs(np.gradient(T.astype(float), axis=1))
    m = (g >= 1.5) & ~s.pav & ~s.road & ~s.lak & ~s.moat
    top[m] = rnd(W, [('grass_block', 50), ('coarse_dirt', 14), ('andesite', 14), ('stone', 12),
        ('mossy_cobblestone', 10)], int(m.sum()))
    # rive : vase et galets
    near = np.zeros_like(s.lak)
    for dz in range(-3, 4):
        for dx in range(-3, 4):
            near |= dec(s.lak, dz, dx)
    m = near & ~s.lak & ~s.pav & (T < 70)
    top[m] = rnd(W, [('grass_block', 45), ('gravel', 20), ('coarse_dirt', 15), ('mud', 10), ('sand', 10)],
        int(m.sum()))
    for i, y in enumerate(range(Y0, Y0 + NY)):
        a = W.a[i]
        a[...] = np.where(y < T - 3, st, np.where(y < T, di, np.where(y == T, top, 0)))
        if y <= 66:
            a[(y > T) & s.lak & (y <= s.eau)] = W.id('water')
    F4 = ('', 'east', 'west', 'south', 'north')
    zz, xx = np.nonzero(s.half)
    for z, x in zip(zz.tolist(), xx.tolist()):
        wx, wz, y = (x + X0, z + Z0, int(T[z, x]) + 1)
        if s.pav[z, x]:
            W.set(wx, y, wz, W.pick(MARCHE_) + '[facing=%s]' % F4[s.dir[z, x]] if s.raide[z,
                x] > 0.13 else W.pick(['cobblestone_slab', 'andesite_slab', 'stone_slab', 'tuff_slab']))
        elif s.raide[z, x] > 0.13:
            W.set(wx, y, wz, 'mud_brick_slab')
        else:
            s.half[z, x] = False
    s.top = top
