"""Cathédrale Sainte-Cécile : vaisseau, tour, chœur, jubé, peintures."""
from kit import *
YF = 99
ZC = 659
P0 = 323
N = 12
XA = P0 + 7 * N
LAP = [('lapis_block', 10), ('blue_glazed_terracotta', 1.6)]
ZF = 99


def build(W, s):
    x0, x1, z0, z1 = (304, 428, 636, 692)
    xs = np.arange(x0, x1 + 1)
    zs = np.arange(z0, z1 + 1)
    X, Z = np.meshgrid(xs, zs)
    fx, fz = (X + 0.5, Z + 0.5)
    dz = np.abs(fz - ZC)
    ap = fx > XA
    d = np.where(ap, np.hypot(fx - XA, fz - ZC), dz)
    rel = fx - P0
    b = np.floor(rel / 7).astype(int)
    c = np.abs(rel - b * 7 - 3.5)
    e = 3.5 - c
    u = c / 3.5
    th = np.degrees(np.arctan2(fz - ZC, np.maximum(fx - XA, 1e-06)))
    j = np.clip(np.floor((th + 90) / 36), 0, 4).astype(int)
    tm = -90 + 36 * j + 18
    dt = np.abs(th - tm)
    b = np.where(ap, 20 + j, b)
    c = np.where(ap, d * np.sin(np.radians(dt)), c)
    e = np.where(ap, d * np.sin(np.radians(18 - dt)), e)
    u = np.where(ap, dt / 18, u)
    hw = np.where(ap, np.clip(d * np.sin(np.radians(18)) - 1, 1.8, 2.6), 2.5)
    corps = fx > P0
    S_ = fz > ZC
    H = np.maximum(arch(np.minimum(d, 9), 9.0, 17.6, 29.4), arch(np.minimum(c, 3.4), 3.5, 17.6,
        29.4) - 3.0 * np.minimum(d, 9) / 9.0)
    A1 = arch(np.minimum(c, hw), hw, 5.4, 10.4)
    A2 = arch(np.minimum(c, hw), hw, 18.5, 26.4)
    v = d / 9.0
    diag = np.abs(u - v) <= 0.145
    diag = np.where(ap, np.abs(u - v) <= 0.13, diag)
    trans = e < 1.0
    nerv = np.where(ap, e < 0.62, rel - b * 7 < 1.0)
    wx = slice(x0 - X0, x1 + 1 - X0)
    wz = slice(z0 - Z0, z1 + 1 - Z0)
    T = s.T[wz, wx]
    R = np.random.RandomState(1282)
    I = W.id

    def mix(m, shape):
        n = np.array([I(q) for q, _ in m], '<u2')
        p = np.array([w for _, w in m], float)
        return n[R.choice(len(n), size=shape, p=p / p.sum())]

    BRK = [('bricks', 14), ('granite', 1), ('mud_bricks', 0.6)]

    def L(y):
        return W.a[y - Y0, wz, wx]

    a = X + Z
    cote = np.where(ap, 0, 1)
    G0 = (np.floor(c) + np.floor(d)).astype(int)

    def peint(h):
        """decor peint geometrique, gris-bleu et blanc, symetrique dans chaque travee"""
        A, B, C, O, G, V = [I(q) for q in ('clay', 'light_blue_terracotta', 'polished_diorite',
            'chiseled_sandstone', 'lapis_block', 'polished_andesite')]
        lz = ((G0 + h) % 4 == 0) | ((G0 - h) % 4 == 0)
        no = (G0 % 4 == 0) & (h % 4 == 0)
        if h in (1, 2):
            r = np.where((G0 + h) % 2 == 0, V, A)
        elif h == 3:
            r = np.full(d.shape, G)
        elif h == 11:
            r = np.full(d.shape, G)
        elif h == 12:
            r = np.where(G0 % 2 == 0, O, G)
        elif h == 18:
            r = np.where(G0 % 2 == 0, O, G)
        elif h < 11:
            r = np.where(no, G, np.where(lz, C, A))
        elif h < 18:
            r = np.where((h + G0) % 2 == 0, C, A)
        else:
            r = np.where(no, G, np.where(lz, B, A))
        return r.astype('<u2')

    ST_ = [I(f'{k}_stained_glass_pane') for k in ('blue', 'light_blue', 'red', 'yellow', 'white', 'green')]
    SG = [I(f'{k}_stained_glass') for k in ('blue', 'light_blue', 'red', 'yellow', 'white', 'green')]
    pg = [0.34, 0.14, 0.22, 0.14, 0.11, 0.05]
    seq = [0, 0, 2, 0, 1, 0, 2, 3, 0, 0, 1, 2, 0, 4, 0, 2, 0, 5, 0, 3, 2, 0]

    def vit():
        k = np.array(seq)[(h * 3 + h // 4 + b * 5 + (X + Z) * (1 + b % 2)) % len(seq)]
        return np.where(ap, np.array(SG, '<u2')[k], np.array(ST_, '<u2')[k])

    gris = I('mushroom_stem')
    out_ = lambda h: np.where(d < 14, True, False)
    but = lambda h: np.hypot(e, np.maximum(0, d - 14)) <= 2.45 + (0.65 if h < 3 else 0.3 if h < 8 else 0)
    ouest = fx <= P0
    for h in range(-12, 45):
        y = YF + h
        l = L(y)
        bk = mix(BRK, d.shape)
        ext = corps & ((d < 15) | (d < 17.2) & but(h) & (h <= 33) | (h <= 1) & (d < 16.3 - max(0,
            h + 1) * 0.35))
        if h <= 0:
            m = ext & ((T <= y + 0) | (h > -3))
            l[m] = bk[m]
            if h == 0:
                m = corps & (d < 13)
                sol = np.where((X % 4 == 0) | (Z % 4 == 0), I('polished_andesite'),
                    np.where((X // 4 + Z // 4) % 2 == 0, I('smooth_stone'), I('polished_granite')))
                l[m] = sol[m]
            continue
        if h <= 33:
            nef = corps & (d < 9)
            l[nef] = np.where(h >= H, np.where(h < H + 2.1, np.where((d < 1) & (c < 1), I('gold_block'),
                np.where(nerv, I('lapis_block'), mix(LAP, d.shape))), np.where(h < H + 3.2, bk, 0)), 0)[nef]
            pt = peint(h)
            R1 = corps & (d >= 9) & (d < 13)
            pil = trans & ~((h >= 13) & (h <= 15) & (d >= 12) & (b != 0))
            ch = np.where(pil, pt, np.where(h <= 12, np.where(h >= 11,
                np.where((h == 12) & (d >= 9), I('polished_granite') if h == 12 else pt, pt),
                np.where(h > A1, np.where(h <= A1 + 1, I('blue_terracotta'), pt), 0)), np.where(h > A2,
                np.where(h <= A2 + 1, I('lapis_block'), pt), 0)))
            f = (d < 10) & (h in (11, 12))
            ch = np.where(f, pt, ch)
            f = (d < 10) & ~pil & ((h > A1) & (h <= A1 + 1.3) & (h < 11) | (h > A2) & (h <= A2 + 1.3)
                & (h > 13))
            ch = np.where(f, I('smooth_sandstone'), ch)
            if h == 18:
                ch = np.where(pil & (d < 10), I('raw_gold_block'), ch)
            l[R1] = ch.astype('<u2')[R1]
            m = corps & (d >= 13) & (d < 14)
            l[m] = pt[m]
            m = ext & (d >= 14)
            l[m] = bk[m]
            fen = corps & (c < 1.5) & (d >= 13) & (d < 15.0)
            if 15 <= h <= 26:
                o = fen & ((h <= 25) | (c < 0.5))
                g = vit()
                l[o & (d < 14)] = 0
                k = o & (d >= 14)
                l[k] = np.where((c < 0.5) & (h < 24), gris, g)[k]
            if h in (14, 27):
                l[fen & (d >= 14)] = gris
            if 4 <= h <= 8:
                o = corps & ap & (c < 0.8) & (d >= 13) & (d < 17)
                l[o] = 0
                k = o & (d >= 14) & (d < 15)
                l[k] = vit()[k]
            if h == 13:
                m = corps & (d >= 9) & (d < 10) & ~trans
                l[m] = I('calcite_wall')
            if h == 33:
                m = ext & ~(corps & (d < 14.2))
                l[m] = I('polished_granite')
        # combles et toiture
        if h >= 34:
            q = 33.5 + (15.6 - np.minimum(d, 15.6)) / 2
            q = np.where((fx > 314.6) & (d < 15.6), np.floor(q * 2) / 2, np.where(ext, 33.5, 0))
            m = (q > 0) & (np.floor(q) == h - 0)
            sl = [(k, w) for k, w in (('waxed_exposed_cut_copper_slab', 8), ('granite_slab', 2),
                ('polished_granite_slab', 2), ('waxed_cut_copper_slab', 0.5))]
            bas = mix([(k + '[type=bottom]', w) for k, w in sl], d.shape)
            hau = mix([(k + '[type=double]', w) for k, w in sl], d.shape)
            half = q - np.floor(q) >= 0.5
            l[m] = np.where(half, hau, bas)[m]
        if h == 34:
            m = corps & (d < 17.2) & but(h) & (d >= 15.6)
            l[m] = mix([('waxed_exposed_cut_copper_slab[type=bottom]', 8), ('granite_slab[type=bottom]',
                3)], d.shape)[m]
    # tour-clocher
    tz = fz - ZC
    tour = []
    cyl = [(313.0, -6.5), (313.0, 6.5), (323.0, -6.5), (323.0, 6.5)]
    for h in range(-12, 78):
        y = YF + h
        if y >= Y1:
            break
        l = L(y)
        bk = mix(BRK, d.shape)
        m = np.zeros(d.shape, bool)
        if h <= 40:
            m |= (fx >= 311) & (fx < P0 + 0.6) & (np.abs(tz) < 7.6)
            r = 3.75 if h > 2 else 4.2
            for cx, cz in cyl:
                m |= np.hypot(fx - cx, tz - cz) <= r
            # mur occidental de la nef
            m |= (fx >= 314) & (fx < P0) & (np.abs(tz) < 14.9) & (h <= 33)
            if h <= 0:
                m &= (T <= y) | (h > -3)
            sm = m.copy()
            if h > 33:
                sm &= True
            k = np.where((fx > P0 - 0.4) & (h >= 1) & (h < 31), peint(h), bk)
            if h < 31:
                keep = (fx > P0) & (h >= H) & (d < 9)
                k = np.where(keep, l, k)
            l[sm] = k[sm]
        elif h <= 54:
            m = (fx >= 312) & (fx < 323) & (np.abs(tz) < 5.6)
            for cx, cz in cyl[:2]:
                m |= np.hypot(fx - 313.5, tz - np.sign(cz) * 6.5) <= 2.95
            for cx in (322.0,):
                for sg in (-1, 1):
                    m |= np.hypot(fx - cx, tz - sg * 5) <= 1.8
            l[m] = bk[m]
        elif h <= 66:
            q = np.maximum.reduce([np.abs(fx - 317.5), np.abs(tz),
                (np.abs(fx - 317.5) + np.abs(tz)) * 0.7071])
            m = q <= 5.1
            l[m] = bk[m]
        elif h <= 74:
            q = np.maximum.reduce([np.abs(fx - 317.5), np.abs(tz),
                (np.abs(fx - 317.5) + np.abs(tz)) * 0.7071])
            m = q <= 3.6
            l[m] = bk[m]
        if h in (40, 54, 66, 74):
            l[m] = I('polished_granite')
        if h == 20 or h == 30:
            k = m & (fx < P0 - 1) & (h > 3)
            e_ = k & ~(np.roll(k, 1, 0) & np.roll(k, -1, 0) & np.roll(k, 1, 1) & np.roll(k, -1, 1))
            l[e_] = I('polished_granite')
    clocher(W)
    dedans(W, s)
    portail(W, s)
    sacristies(W, s)
    W.fill(312, ZF + 11, 669, 313, ZF + 16, 672, BRQ)
    W.fill(313, ZF + 13, 668, 313, ZF + 14, 671, 'air')
    W.fill(314, ZF + 13, 671, 323, ZF + 14, 671, 'air')
    for z in (671, 646):
        W.fill(329, ZF + 13, z, 329, ZF + 14, z, 'air')
    W.fill(313, ZF + 1, 668, 324, ZF + 2, 668, 'air')
    W.set(322, ZF + 1, 668, 'dark_oak_door[facing=west,half=lower]')
    W.set(322, ZF + 2, 668, 'dark_oak_door[facing=west,half=upper]')


def clocher(W):
    F = YF
    air = 'air'
    # chambre des sonneurs (h 33) et beffroi (h 41..53)
    W.fill(315, F + 34, ZC - 4, 321, F + 38, ZC + 3, air)
    W.fill(315, F + 33, ZC - 4, 321, F + 33, ZC + 3, 'spruce_planks')
    W.fill(313, F + 41, ZC - 4, 321, F + 52, ZC + 3, air)
    W.fill(313, F + 53, ZC - 4, 321, F + 53, ZC + 3, 'oak_planks')
    for z in range(ZC - 4, ZC + 4):
        for x in range(313, 322):
            if (x - 313) % 4 == 0:
                W.set(x, F + 53, z, 'stripped_dark_oak_log[axis=z]')

    # baies gothiques geminees
    def baie(x, z, ax, y, h):
        for k in (-2, -1, 1, 2):
            for q in range(h):
                if q == h - 1 and abs(k) == 2:
                    continue
                a, b = (x + k, z) if ax == 'x' else (x, z + k)
                for t in (0, 1):
                    p = (a, b + t) if ax == 'x' else (a + t, b)
                    W.set(p[0], y + q, p[1], air)
        for q in range(h):
            for t in (0, 1):
                W.set(x + (0 if ax == 'x' else t), y + q, z + (t if ax == 'x' else 0),
                    'calcite_wall' if q < h - 1 else 'polished_calcite')

    for zz in (ZC - 6, ZC + 4):
        baie(317, zz, 'x', F + 43, 8)
    baie(312, ZC, 'z', F + 43, 8)
    baie(321, ZC, 'z', F + 43, 8)
    W.fill(321, F + 43, ZC - 3, 322, F + 50, ZC + 2, air) if False else None
    # charpente du beffroi et cloches
    for z in (ZC - 2, ZC + 1):
        for x in (314, 320):
            W.fill(x, F + 41, z, x, F + 48, z, 'dark_oak_log')
        W.fill(314, F + 49, z, 320, F + 49, z, 'dark_oak_log[axis=x]')
    W.fill(317, F + 49, ZC - 2, 317, F + 49, ZC + 1, 'dark_oak_log[axis=z]')
    for x, z, sz in ((317.5, ZC, 1.9), (315.4, ZC, 1.2), (319.6, ZC, 1.2)):
        y = F + 49
        for k, (w, hh) in enumerate(((1, 0.18), (0.82, 0.35), (0.68, 0.4), (0.5, 0.2))):
            y0 = y - sz * (1.13 - sum((q for _, q in ((1, 0.18), (0.82, 0.35), (0.68, 0.4),
                (0.5, 0.2))[:k])) - hh / 2)
            for a in (0, math.pi / 4):
                W.disp('waxed_exposed_copper', (x, y0, z), (sz * w * 0.86, sz * hh, sz * w * 0.86), yaw(a),
                    view=0.8)
    # vis sud-ouest : de la nef a la terrasse
    sx, sz = (313, ZC + 6)
    spiral(W, sx, sz, F + 1, 0, steps=8 * 13 + 4)
    # porte dans le pilier, couloirs
    W.fill(313, F + 1, sz + 2, 313, F + 2, sz + 3, air)
    W.fill(313, F + 1, sz + 3, 322, F + 2, sz + 3, air)
    W.fill(313, F + 13, sz + 2, 313, F + 14, sz + 6, air)
    W.fill(313, F + 13, sz + 6, 323, F + 14, sz + 6, air)
    W.fill(323, F + 1, sz + 3, 327, F + 2, sz + 3, air)
    W.set(322, F + 1, sz + 3, 'dark_oak_door[facing=west,half=lower]')
    W.set(322, F + 2, sz + 3, 'dark_oak_door[facing=west,half=upper]')
    # sorties vers les salles : par l'est de la vis (marche i=6 mod 8 -> h-0.5)
    for h, x in ((33, 315), (41, 313)):
        W.fill(314, F + h, sz - 1, 315, F + h + 2, sz - 1, air)
        W.fill(315, F + h, sz - 2, 316, F + h + 2, sz - 1, air)
    W.fill(315, F + 33, sz - 2, 316, F + 33, sz - 1, 'air')
    for h in (8, 18, 28, 38, 46):
        W.set(sx - 3 if h < 41 else sx - 2, F + h, sz, 'air')
        W.set(sx - 2, F + h, sz, 'air')
    # etages octogonaux
    W.fill(314, F + 55, ZC - 3, 320, F + 65, ZC + 2, air)
    W.fill(314, F + 54, ZC - 3, 320, F + 54, ZC + 2, 'oak_planks')
    for zz in (ZC - 6, ZC + 4):
        baie(317, zz, 'x', F + 57, 7)
    baie(312, ZC, 'z', F + 57, 7)
    baie(321, ZC, 'z', F + 57, 7)
    W.fill(316, F + 67, ZC - 2, 318, F + 73, ZC + 1, air)
    for a, b in ((317, ZC - 4), (317, ZC + 3)):
        W.fill(a, F + 68, b, a, F + 72, b, air)
    W.fill(314, F + 68, ZC - 1, 314, F + 72, ZC, air)
    W.fill(320, F + 68, ZC - 1, 320, F + 72, ZC, air)
    # sortie de la vis de plain-pied dans la chambre des cloches
    W.fill(313, F + 54, sz - 3, 314, F + 54, sz - 2, 'oak_planks')
    W.fill(313, F + 55, sz - 3, 314, F + 57, sz - 2, air)
    for h in (33, 41):
        W.set(314, F + h + 2, sz - 1, 'stone_brick_slab')
        W.fill(315, F + h, sz, 315, F + h + 1, sz, air)
        W.fill(315, F + h, sz - 1, 316, F + h + 1, sz - 1, air)
    for y in range(F + 55, F + 75):
        W.set(319 if y < F + 67 else 318, y, ZC + 1, 'ladder[facing=north]')
        W.set(319 if y < F + 67 else 318, y, ZC + 2, 'bricks')
    W.set(318, F + 66, ZC + 1, 'air')
    W.set(319, F + 66, ZC + 1, 'ladder[facing=north]')
    W.fill(317, F + 67, ZC + 1, 319, F + 68, ZC + 1, 'air')
    W.set(318, F + 67, ZC + 1, 'ladder[facing=north]')
    W.set(318, F + 68, ZC + 1, 'ladder[facing=north]')
    W.set(319, F + 66, ZC + 2, 'bricks')
    W.set(318, F + 74, ZC + 1, 'ladder[facing=north]')
    # couronnement : garde-corps de pierre, pinacles, croix
    for x in range(313, 323):
        for z in range(ZC - 6, ZC + 6):
            for y, r, R2 in ((F + 75, 3.6, 2.7), (F + 67, 5.1, 4.2)):
                q = max(abs(x + 0.5 - 317.5), abs(z + 0.5 - ZC),
                    (abs(x + 0.5 - 317.5) + abs(z + 0.5 - ZC)) * 0.7071)
                if R2 < q <= r and W.air(x, y, z):
                    W.set(x, y, z, 'calcite_wall')
    for sx_ in (311, 324):
        for sg in (-1, 1):
            flamme(W, sx_ + 0.5, F + 41, ZC + sg * 7.2, 2.4, view=1.2)
    for a in range(4):
        flamme(W, 317.5 + 4.2 * (1 if a % 2 else -1), F + 67, ZC + 4.0 * (1 if a // 2 else -1), 2.2,
            view=1.2)
    # parapet de la terrasse h41
    for x in range(308, 328):
        for z in range(ZC - 12, ZC + 12):
            if W.nm(x, F + 40, z) == 'polished_granite' and W.air(x, F + 41,
                z) and any((W.air(x + i, F + 40, z + j) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))):
                W.set(x, F + 41, z, 'calcite_wall' if (x + z) % 2 else 'brick_wall')


SAINTS = [('red_wool', 'blue_wool'), ('blue_wool', 'white_wool'), ('green_wool', 'red_wool'),
    ('brown_wool', 'yellow_wool'), ('purple_wool', 'white_wool'), ('white_wool', 'red_wool')]


def dedans(W, s):
    F = YF
    r = random.Random(1512)
    Zc = ZC
    # cellule a k cases de l'axe, cote sg
    zz = lambda k, sg: ZC + k if sg > 0 else ZC - 1 - k
    # clotures et autels des chapelles basses
    pal = [('red_terracotta', 'blue_terracotta', 'lapis_block', 'blue_terracotta', 'red_wool'),
        ('blue_wool', 'red_terracotta', 'green_terracotta', 'red_terracotta', 'blue_wool'), ('green_wool',
        'lapis_block', 'red_terracotta', 'lapis_block', 'yellow_wool'), ('purple_wool', 'green_terracotta',
        'blue_terracotta', 'green_terracotta', 'white_wool')]
    for i in range(N):
        cx = P0 + 7 * i + 3
        for sg in (-1, 1):
            if sg > 0 and i in (0, 5):
                continue
            if sg < 0 and i in (3, 8, 10):
                continue
            z = zz(12, sg)
            autel(W, cx, F + 1, z, 'north' if sg > 0 else 'south', pal[(i * 2 + (sg > 0)) % 4])
            for k in (-2, -1, 1, 2):
                for h in (1, 2):
                    W.set(cx + k, F + h, zz(9, sg), 'iron_bars' if h == 1 or abs(k) == 2 else 'air')
            W.set(cx, F + 9, zz(11, sg), 'lantern[hanging=true]') if W.solid(cx, F + 10,
                zz(11, sg)) else None
            if i % 2 == 0:
                W.set(cx + 2, F + 1, zz(11, sg),
                    'spruce_stairs[facing=%s]' % ('south' if sg < 0 else 'north'))
            W.set(cx - 2, F + 1, zz(12, sg), 'candle[candles=4,lit=true]')
    for ang in (-72, -36, 0, 36, 72):
        a = math.radians(ang)
        x = XA + 12.1 * math.cos(a)
        z = ZC + 12.1 * math.sin(a)
        ix_, iz_ = (math.floor(x), math.floor(z))
        W.set(ix_, F + 1, iz_, 'polished_calcite')
        W.set(ix_, F + 2, iz_, 'candle[candles=3,lit=true]')
        fa = -a - math.pi / 2
        statue(W, XA + 11.6 * math.cos(a), F + 2.05, ZC + 11.6 * math.sin(a), fa,
            'blue_wool' if ang == 0 else 'polished_calcite', 'white_wool' if ang == 0 else None,
            'white_terracotta', 0.9, True)
    # fut engage des piles, chapiteaux
    for i in range(1, N + 1):
        for sg in (-1, 1):
            x = P0 + 7 * i
            z = ZC + sg * 8.86
            for h0, h1 in ((1, 11), (13, 18)):
                W.disp('lapis_block' if i % 2 else 'cyan_terracotta', (x, F + (h0 + h1) / 2 + 0.5, z),
                    (0.7, h1 - h0 + 1, 0.4), view=0.7)
            W.disp('raw_gold_block', (x, F + 18.5, z), (1.5, 0.7, 0.6), view=0.7)
            W.disp('polished_andesite', (x, F + 1.4, z), (1.3, 0.8, 0.6), view=0.7)
    # ogives et doubleaux : nervures dorees continues, juste sous les voutains
    pf = [0, 0.1, 0.2, 0.32, 0.45, 0.58, 0.7, 0.8, 0.88, 0.95, 1.0]
    hh = lambda t: F + float(arch(np.array(9 * t), 9.0, 17.6, 29.4)) - 0.02

    def nerf(Q, l, k='raw_gold_block'):
        dx, dz = (Q[-1][0] - Q[0][0], Q[-1][2] - Q[0][2])
        n = math.hypot(dx, dz)
        nn = (-dz / n, 0, dx / n)
        for p, q in zip(Q, Q[1:]):
            e = [(v - u) * 0.05 for u, v in zip(p, q)]
            W.beam([u - w for u, w in zip(p, e)], [v + w for v, w in zip(q, e)], l, l, k, nn, view=1.0)

    for i in range(N):
        mx = P0 + 7 * i + 3.5
        for sx in (-1, 1):
            for sg in (-1, 1):
                nerf([(mx + sx * 3.5 * t, hh(t), ZC + sg * 9 * t) for t in pf], 0.42)
        W.disp('gold_block', (mx, F + 29.2, ZC), (1.1, 0.5, 1.1), yaw(math.pi / 4), view=1.0)
    for i in range(N + 1):
        for sg in (-1, 1):
            nerf([(P0 + 7 * i, hh(t) - 0.06, ZC + sg * 9 * t) for t in pf], 0.6)
    for jj in range(5):
        for e2 in (-18, 18):
            t0 = math.radians(-72 + 36 * jj + e2)
            if jj and e2 < 0:
                continue
            nerf([(XA + 9 * t * math.cos(t0), hh(t), ZC + 9 * t * math.sin(t0)) for t in pf], 0.42)
    # jube (x 365..371)
    J0, J1 = (365, 371)
    C = 'polished_calcite'
    B = 'polished_calcite_bricks'
    PL = 'calcite_pillar'
    W.fill(J0, F + 1, ZC - 9, J1, F + 8, ZC + 8, 'air')
    W.fill(J0, F + 7, ZC - 9, J1, F + 7, ZC + 8, B)
    # cellules des supports (relatives a ZC)
    colz = [-9, -5, -2, 1, 4, 8]
    for z in colz:
        for x in (J0,):
            W.fill(x, F + 1, ZC + z, x, F + 6, ZC + z, PL)
            W.set(x, F + 1, ZC + z, C)
    W.fill(J0, F + 1, ZC - 5, J0, F + 6, ZC - 5, PL)
    bays = [(-8, -6), (-4, -3), (-1, 0), (2, 3), (5, 7)]
    for a, b in bays:
        for z in range(a, b + 1):
            W.set(J0, F + 6, ZC + z, 'cut_sandstone')
            W.set(J0, F + 7, ZC + z, 'cut_sandstone')
            fc = 'north' if z == a else 'south' if z == b else None
            W.set(J0, F + 5, ZC + z, f'calcite_stairs[half=top,facing={fc}]' if fc
                else 'calcite_slab[type=top]')
        # accolade
        m = (a + b + 1) / 2 + ZC
        for k, (dy, wd) in enumerate(((6.3, 0.9), (7.1, 0.6), (7.8, 0.36), (8.6, 0.2))):
            W.disp(C, (J0 - 0.12, F + dy + 0.3, m), (0.25, 0.8, wd * (1.6 if b - a == 2 else 1.15)),
                view=0.6)
        flamme(W, J0 - 0.12, F + 8.8, m, 1.6 if b - a == 2 else 1.2)
        # remplage flamboyant : arcs en accolade jumeles, meneaux, quatre-feuilles
        X_ = J0 - 0.1
        za, zb = (ZC + a, ZC + b + 1)
        n2 = 2 if b - a >= 2 else 1
        w = (zb - za) / n2
        for q in range(n2):
            m2 = za + w * (q + 0.5)
            for sg in (-1, 1):
                P = [(w * 0.5, 4.4), (w * 0.42, 5.2), (w * 0.2, 5.75), (w * 0.07, 6.3), (0, 7.3)]
                for (u0, v0), (u1, v1) in zip(P, P[1:]):
                    W.beam((X_, F + v0, m2 + sg * u0), (X_, F + v1, m2 + sg * u1), 0.13, 0.2, C, (1, 0, 0),
                        view=0.5)
            for sg in (-1, 1):
                W.disp(C, (X_, F + 6.9, m2 + sg * w * 0.27), (0.16, 0.3, 0.3),
                    (math.sin(math.pi / 8), 0, 0, math.cos(math.pi / 8)), view=0.45)
            W.disp(C, (X_, F + 7.35, m2), (0.2, 0.12, w), view=0.5)
        for q in range(1, n2):
            W.disp(C, (X_, F + 6.4, za + w * q), (0.2, 3.2, 0.14), view=0.5)
    # niches et statues de facade, Adam et Eve
    for k, z in enumerate(colz):
        statue(W, J0 - 0.32, F + 2.6, ZC + z + 0.5, 'west', mant=None, s=0.85)
        W.disp(C, (J0 - 0.3, F + 2.45, ZC + z + 0.5), (0.6, 0.3, 0.7))
        W.disp(C, (J0 - 0.32, F + 4.3, ZC + z + 0.5), (0.6, 0.25, 0.7))
        flamme(W, J0 - 0.32, F + 4.4, ZC + z + 0.5, 1.1)
        flamme(W, J0 + 0.5, F + 9, ZC + z + 0.5, 2.6 if k in (0, 5) else 2.0, w=0.5)
    for z, rb in ((-2, 'white_terracotta'), (1, 'white_terracotta')):
        statue(W, J0 - 0.35, F + 5.6, ZC + z + 0.5, 'west', rb, rb, rb, 0.95)
    # face vers le choeur
    W.fill(J1, F + 1, ZC - 9, J1, F + 6, ZC + 8, B)
    for z in (-1, 0):
        W.fill(J1, F + 1, ZC + z, J1, F + 3, ZC + z, 'air')
    for sg in (-1, 1):
        for k in (6, 7):
            W.fill(J1, F + 1, zz(k, sg), J1, F + 3, zz(k, sg), 'air')
        # cloisons des passages
        W.fill(J0 + 1, F + 1, zz(5, sg), J1 - 1, F + 6, zz(5, sg), B)
        W.fill(J0 + 1, F + 1, zz(8, sg), J1 - 1, F + 6, zz(8, sg), B)
        for k in (2, 3, 4):
            if k == 3:
                W.set(J1 - 1, F + 1, zz(k, sg), C)
                W.set(J1 - 1, F + 2, zz(k, sg), 'candle[candles=3,lit=true]')
        statue(W, J1 - 0.35, F + 3, ZC + sg * 3.5, 'west', 'red_wool' if sg > 0 else 'blue_wool',
            'white_wool', 'white_terracotta', 0.9, True)
        # grilles des portes laterales
        for k in (6, 7):
            f = 'east'
            W.set(J0 + 1, F + 1, zz(k, sg), 'air')
        W.set(J0, F + 4, zz(6, sg), 'iron_bars')
        W.set(J0, F + 4, zz(7, sg), 'iron_bars')
    # voute interieure du jube : ogives en etoile
    for x in range(J0 + 1, J1):
        for k in range(0, 5):
            for sg in (-1, 1):
                m = (x - J0 + k) % 3
                W.set(x, F + 6, zz(k, sg), 'calcite_slab[type=top]' if m else 'chiseled_quartz_block')
    for sg in (-1, 1):
        W.set(J0 + 3, F + 5, zz(2, sg), 'lantern[hanging=true]')
    # escalier du jube, dans la masse nord
    W.fill(J0 + 1, F + 1, ZC - 9, J1 - 1, F + 6, ZC - 9, B)
    for k in range(1, 7):
        x = J0 + k - 0
        W.set(x if x < J1 else J1 - 1, F + k, ZC - 9, 'calcite_stairs[facing=east]') if x < J1 else None
        W.fill(x, F + k + 1, ZC - 9, x, F + 7, ZC - 9, 'air') if x < J1 else None
    W.set(J0, F + 1, ZC - 9, 'air')
    W.set(J0, F + 2, ZC - 9, 'air')
    W.set(J1 - 1, F + 6, ZC - 9, 'calcite_stairs[facing=east]')
    W.set(J1, F + 7, ZC - 9, 'calcite_slab')
    W.fill(J1 - 1, F + 7, ZC - 9, J1 - 1, F + 8, ZC - 9, 'air')
    # tribune du jube : garde-corps ajoure
    for z in range(ZC - 9, ZC + 9):
        W.set(J0, F + 8, z, 'calcite_wall')
        if z != ZC - 9:
            W.set(J1, F + 8, z, 'calcite_wall')
        if (z - ZC) % 2 == 0:
            W.disp(C, (J0 + 0.02, F + 8.5, z + 0.5), (0.12, 0.5, 0.5),
                (math.sin(math.pi / 8), 0, 0, math.cos(math.pi / 8)), view=0.5)
    # crucifix, Vierge et saint Jean
    x, z = (J0 + 0.5, ZC)
    W.disp('dark_oak_log', (x, F + 12, z), (0.22, 6.4, 0.22), view=0.8)
    W.disp('dark_oak_log', (x, F + 13.8, z), (0.22, 0.22, 2.8), view=0.8)
    W.disp('white_terracotta', (x - 0.2, F + 13, z), (0.2, 1.5, 0.34), view=0.8)
    W.disp('white_terracotta', (x - 0.2, F + 13.75, z), (0.16, 0.18, 2.2), view=0.8)
    W.disp('brown_terracotta', (x - 0.22, F + 14.1, z), (0.26, 0.32, 0.28), view=0.8)
    W.disp('white_wool', (x - 0.22, F + 12.7, z), (0.24, 0.4, 0.4), view=0.8)
    statue(W, x, F + 9, z - 2.6, 'west', 'blue_wool', 'blue_wool', 'white_terracotta', 1.1, True)
    statue(W, x, F + 9, z + 2.6, 'west', 'red_wool', 'green_wool', 'white_terracotta', 1.1, True)

    # cloture du choeur
    def clot(x, z, ox, oz, i, sect):
        """panneau de cloture en (x,z), exterieur vers (ox,oz)"""
        pil = i % 3 == 0
        fo = {(0, -1): 'north', (0, 1): 'south', (1, 0): 'east', (-1, 0): 'west'}[ox, oz]
        fi = OPP[fo]
        W.set(x, F + 1, z, C)
        W.set(x, F + 2, z, B)
        if pil:
            W.fill(x, F + 3, z, x, F + 6, z, PL)
            flamme(W, x + 0.5, F + 7, z + 0.5, 2.2, w=0.42)
            if sect != 'portes':
                a, b = (x + 0.5 + ox * 0.85, z + 0.5 + oz * 0.85)
                W.disp(C, (a, F + 3.15, b), (0.7, 0.3, 0.7))
                cu = SAINTS[i // 3 % 6]
                statue(W, a, F + 3.3, b, fo, cu[0], cu[1], 'white_terracotta', 0.95)
                W.disp(C, (a, F + 5.35, b), (0.75, 0.25, 0.75))
                flamme(W, a, F + 5.5, b, 1.3)
        else:
            if sect == 'stalles':
                col = ('red_terracotta', 'green_terracotta')[i // 3 % 2]
                W.set(x, F + 3, z, col)
                W.set(x, F + 4, z, col)
                W.set(x, F + 5, z, 'chiseled_quartz_block')
                if i % 3 == 1:
                    a, b = (x + 0.5 - ox * 0.62, z + 0.5 - oz * 0.62)
                    statue(W, a + (0.5 if oz else 0), F + 4.0, b + (0.5 if ox else 0), fi, 'white_wool',
                        'gold_block' if i % 2 else 'white_wool', 'white_terracotta', 0.7, True)
            else:
                W.set(x, F + 3, z, 'calcite_wall')
                W.set(x, F + 4, z, 'calcite_wall')
                W.set(x, F + 5, z, 'calcite_slab[type=top]')
            W.set(x, F + 6, z, 'calcite_slab[type=bottom]')
            W.disp(C, (x + 0.5, F + 6.75, z + 0.5), (0.5 if oz else 0.14, 0.5, 0.5 if ox else 0.14),
                (0, 0, math.sin(math.pi / 8), math.cos(math.pi / 8)) if oz else (math.sin(math.pi / 8), 0,
                0, math.cos(math.pi / 8)), view=0.45)

    for x in range(372, 407):
        for sg in (-1, 1):
            i = x - 372
            sect = 'stalles' if x < 394 else 'choeur'
            if x in (397, 398):
                W.fill(x, F + 1, zz(5, sg), x, F + 3, zz(5, sg), 'air')
                W.set(x, F + 4, zz(5, sg), 'calcite_stairs[half=top,facing=%s]' % ('west' if x == 397
                    else 'east'))
                W.set(x, F + 5, zz(5, sg), B)
                W.set(x, F + 6, zz(5, sg), 'calcite_slab')
                continue
            clot(x, zz(5, sg), 0, sg, i, sect)
    done = set()
    for k in range(0, 181, 4):
        a = math.radians(k - 90)
        x = math.floor(XA + 5.5 * math.cos(a))
        z = math.floor(ZC + 5.5 * math.sin(a))
        if (x, z) in done or x < 407:
            continue
        done.add((x, z))
        ox, oz = (1, 0) if abs(math.cos(a)) > 0.7 else (0, 1 if math.sin(a) > 0 else -1)
        clot(x, z, ox, oz, len(done) * 1, 'choeur')
    # pavement noir et blanc
    for x in range(372, 413):
        for z in range(ZC - 5, ZC + 5):
            if x >= 407 and math.hypot(x + 0.5 - XA, z + 0.5 - ZC) >= 5:
                continue
            W.set(x, F, z, 'smooth_quartz' if (x + z) % 2 else 'polished_blackstone')
            if x >= 400 and W.air(x, F + 1, z):
                W.set(x, F + 1, z, 'smooth_quartz' if (x + z) % 2 else 'polished_blackstone')
            elif x == 399 and abs(z + 0.5 - ZC) < 5:
                W.set(x, F + 1, z, 'smooth_quartz_stairs[facing=east]')
    # 120 stalles : deux rangs, dais
    for x in range(373, 393):
        for sg in (-1, 1):
            f = 'south' if sg > 0 else 'north'
            W.set(x, F + 1, zz(4, sg), 'dark_oak_planks')
            W.set(x, F + 2, zz(4, sg), f'dark_oak_stairs[facing={f}]')
            if (x - 373) % 7 != 6:
                W.set(x, F + 1, zz(3, sg), f'dark_oak_stairs[facing={f}]')
            else:
                W.set(x, F + 1, zz(3, sg), 'dark_oak_slab')
            if x % 2:
                W.disp('dark_oak_planks', (x + 0.0, F + 2.75, ZC + sg * 4.5), (0.08, 0.5, 0.9), view=0.35)
    # lutrin, maitre-autel, trone episcopal
    W.set(382, F + 1, ZC, 'lectern[facing=west]')
    W.set(382, F + 1, ZC - 1, 'lectern[facing=west]')
    for z in range(ZC - 2, ZC + 2):
        W.set(405, F + 2, z, C)
        W.set(405, F + 3, z, 'white_carpet')
    for z in (ZC - 2, ZC + 1):
        W.set(406, F + 2, z, C)
        W.set(406, F + 3, z, 'candle[candles=4,lit=true]')
    W.fill(406, F + 2, ZC - 1, 406, F + 2, ZC, C)
    W.fill(406, F + 3, ZC - 1, 406, F + 4, ZC, 'gold_block')
    W.disp('lapis_block', (405.97, F + 4, ZC), (0.05, 1.6, 1.6))
    statue(W, 405.85, F + 3.1, ZC, 'west', 'blue_wool', 'red_wool', 'white_terracotta', 0.9, True)
    W.set(401, F + 2, ZC + 3, 'dark_oak_stairs[facing=south]')
    W.fill(401, F + 2, ZC + 4, 401, F + 4, ZC + 4, 'dark_oak_planks')
    W.disp('red_wool', (401.5, F + 3.4, ZC + 3.98), (1, 1.8, 0.05))
    for sg in (-1, 1):
        for x in (402, 408):
            W.set(x, F + 2, zz(2, sg), 'calcite_wall')
            W.set(x, F + 3, zz(2, sg), 'candle[candles=1,lit=true]')
    # sainte Cecile au-dessus de l'entree du choeur
    statue(W, 372.3, F + 4.4, ZC, 'east', 'gold_block', 'red_wool', 'white_terracotta', 1.1, True)
    W.disp(C, (372.3, F + 4.2, ZC), (0.8, 0.3, 0.8))
    # lustres de cire dans la nef et le choeur, eclairage
    for x in (337, 351, 381, 395):
        W.disp('waxed_copper_block', (x + 0.5, F + 20.5, ZC), (0.06, 18.0, 0.06), view=0.7)
        for a in range(8):
            t = a * math.pi / 4
            px, pz = (math.floor(x + 0.5 + 1.9 * math.cos(t)), math.floor(ZC + 1.9 * math.sin(t)))
            W.set(px, F + 10, pz, 'dark_oak_fence')
            W.set(px, F + 11, pz, 'candle[candles=4,lit=true]')
        for a in range(4):
            W.disp('dark_oak_log', (x + 0.5, F + 10.9, ZC), (0.2, 0.2, 4.0), yaw(a * math.pi / 4), view=0.7)
        for a in range(8):
            t = a * math.pi / 4
            px, pz = (math.floor(x + 0.5 + 1.7 * math.cos(t)), math.floor(ZC + 1.7 * math.sin(t)))
            W.set(px, F + 10, pz, 'barrier') if False else None
    for x in range(326, 420, 6):
        for z in (-7, 0, 6):
            for h in (4, 16, 24):
                if W.air(x, F + h, ZC + z):
                    W.set(x, F + h, ZC + z, 'light[level=13]')
    # Jugement dernier
    jugement(W)


def jugement(W):
    """peinture murale de 1474-1484, restituee avec sa partie centrale detruite en 1693"""
    F = YF
    x = 323
    r = random.Random(1474)
    # surface : mur (x=323, |z|<3) et deux piliers ronds
    surf = {}
    for z in range(ZC - 10, ZC + 10):
        for X_ in range(328, 321, -1):
            if W.gi(X_ - 1, F + 6, z) != 0 and W.gi(X_, F + 6, z) == 0:
                surf[z] = X_ - 1
                break

    def reg(h, z):
        c = abs(z + 0.5 - ZC)
        if h <= 1:
            return r.choice(('black_terracotta', 'gray_terracotta'))
        # enfer : sept compartiments de supplices
        if h <= 4:
            if h == 2 and r.random() < 0.5:
                return r.choice(('orange_terracotta', 'red_terracotta', 'red_nether_bricks'))
            return 'smooth_sandstone' if (z - ZC) % 3 == 0 and h == 4 else r.choice(('black_terracotta',
                'brown_terracotta', 'red_terracotta', 'gray_terracotta', 'green_terracotta'))
        # cartels en francais des peches
        if h == 5:
            return 'smooth_sandstone'
        if h <= 8:
            return r.choice(('green_terracotta', 'lime_terracotta', 'brown_terracotta',
                'light_gray_terracotta')) if h < 7 else r.choice(('light_gray_terracotta',
                'cyan_terracotta', 'light_blue_terracotta'))
        if h == 9:
            return 'white_terracotta'
        # elus et apotres
        if h <= 11:
            return r.choice(('white_terracotta', 'white_terracotta', 'yellow_terracotta',
                'smooth_sandstone'))
        if h == 12:
            return 'gold_block' if c < 3 else 'light_blue_terracotta'
        if h <= 16:
            return 'gold_block' if c < 1.2 and h < 16 else r.choice(('lapis_block', 'blue_terracotta',
                'light_blue_terracotta'))
        return None

    for z, X_ in surf.items():
        for h in range(1, 17):
            q = reg(h, z)
            if q and W.gi(X_ + 1, F + h, z) == 0 or (q and h < 17):
                W.set(X_, F + h, z, q)

    def fig(z, h, robe, mant, s=0.5, halo=False, peau='white_terracotta'):
        X_ = surf.get(math.floor(z))
        if X_ is None:
            return
        W.disp(robe, (X_ + 1.02, F + h + 0.45 * s, z), (0.06, 0.9 * s, 0.44 * s), view=0.45)
        W.disp(mant, (X_ + 1.03, F + h + 1.08 * s, z), (0.07, 0.44 * s, 0.56 * s), view=0.45)
        W.disp(peau, (X_ + 1.04, F + h + 1.44 * s, z), (0.08, 0.28 * s, 0.26 * s), view=0.45)
        if halo:
            W.disp('gold_block', (X_ + 1.02, F + h + 1.46 * s, z), (0.05, 0.46 * s, 0.46 * s), view=0.45)

    # Christ juge
    fig(ZC, 13.2, 'red_wool', 'red_wool', 1.5, True)
    # apotres
    for k in range(12):
        z = ZC + (1.2 + k // 2 * 1.25) * (1 if k % 2 else -1)
        fig(z, 12.1, ('white_wool', 'blue_wool', 'red_wool', 'green_wool')[k % 4], ('red_wool',
            'white_wool', 'white_wool', 'yellow_wool')[k % 4], 0.75, True)
    # bienheureux
    for k in range(18):
        fig(ZC - 8.7 + k * 1.02, 10.05, 'white_wool', ('white_wool', 'yellow_wool',
            'light_blue_wool')[k % 3], 0.7, True)
    # ressuscites
    for k in range(20):
        fig(ZC - 9 + k * 0.95, 6.2 + k % 3 * 0.5, 'white_terracotta', 'white_terracotta', 0.62)
    for k in range(18):
        fig(ZC - 8.8 + k * 1.03, 2.4 + k % 2 * 0.8, 'white_terracotta',
            'orange_terracotta' if k % 3 else 'white_terracotta', 0.55)
    # demons
    for k in range(9):
        fig(ZC - 8.2 + k * 2.05, 2.2, 'black_wool', 'green_terracotta', 0.8, peau='green_terracotta')
    for k in (-1, 1):
        # anges buccinateurs
        for q in (0, 1):
            fig(ZC + k * (2.6 + q * 2), 15, 'white_wool', 'yellow_wool', 0.9, True)


def portail(W, s):
    # 672
    F = YF
    C = 'polished_calcite'
    zS = ZC + 13
    cx = 361
    # passage a travers le mur
    for z in range(ZC + 13, ZC + 17):
        for x in range(cx - 1, cx + 2):
            W.fill(x, F + 1, z, x, F + (5 if x == cx else 4), z, 'air')
        for x in (cx - 2, cx + 2):
            W.fill(x, F + 1, z, x, F + 5, z, 'calcite_pillar')
        W.set(cx - 1, F + 5, z, 'calcite_stairs[half=top,facing=west]')
        W.set(cx + 1, F + 5, z, 'calcite_stairs[half=top,facing=east]')
    for x, hg in ((cx - 1, 'left'), (cx + 1, 'right')):
        for h, hf in ((1, 'lower'), (2, 'upper')):
            W.set(x, F + h, ZC + 14, f'dark_oak_door[facing=north,half={hf},hinge={hg},open=true]')
    for x in range(cx - 1, cx + 2):
        W.set(x, F + 4, ZC + 14, 'calcite_wall')
    for x in (cx - 1, cx + 1):
        W.set(x, F + 3, ZC + 14, 'calcite_wall')
    # baldaquin (1515-1540) : quatre piles, voute, gables flamboyants
    x0, x1, z0, z1 = (cx - 5, cx + 5, ZC + 17, ZC + 24)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            g = int(s.T[z - Z0, x - X0])
            for y in range(min(g, F) - 1, F):
                W.set(x, y, z, 'polished_calcite_bricks' if x in (x0, x1) or z in (z0, z1) else 'stone')
            W.set(x, F, z, 'polished_andesite' if (x + z) % 2 else 'smooth_stone')
            W.fill(x, F + 1, z, x, F + 16, z, 'air')
    for x in (x0, x1 - 1):
        for z in (z0, z1 - 1):
            W.fill(x, F + 1, z, x + 1, F + 13, z + 1, C)
            for h in (4, 8, 12):
                for a, b in ((x, z), (x + 1, z), (x, z + 1), (x + 1, z + 1)):
                    W.set(a, F + h, b, 'chiseled_quartz_block')
            for h in (2, 6, 10):
                for sx, ox, f in ((x - 0.12, -1, 'west'), (x + 2.12, 1, 'east')):
                    W.disp('calcite_pillar', (sx, F + h + 1.6, z + 1), (0.2, 3.2, 0.5), view=0.7)
            if z == z1 - 1:
                statue(W, x + 1, F + 5.2, z1 + 1.25, 'south', s=1.15)
                W.disp(C, (x + 1, F + 5, z1 + 1.25), (0.9, 0.35, 0.6))
                W.disp(C, (x + 1, F + 7.4, z1 + 1.25), (0.9, 0.35, 0.6))
                flamme(W, x + 1, F + 7.5, z1 + 1.2, 1.8)
            flamme(W, x + 1, F + 14, z + 1, 5.5, w=0.9, view=1.2)
    for x in range(x0 + 2, x1 - 1):
        c = abs(x - cx)
        hh = int(arch(np.array(c + 0.0), 3.5, 8, 12.6))
        for z in range(z0, z1 + 1):
            top = F + 13
            if z in (z0, z0 + 1, z1 - 1, z1):
                W.fill(x, F + hh, z, x, top, z, 'polished_calcite_bricks')
            else:
                W.fill(x, F + min(hh + 1, 13), z, x, top, z, C if (x + z) % 3 else 'chiseled_quartz_block')
        W.set(x, F + hh - 1, z1, 'calcite_wall') if c < 3 else None
    for z in range(z0 + 2, z1 - 1):
        c = abs(z + 0.5 - (z0 + z1 + 1) / 2)
        hh = int(arch(np.array(c), 2.0, 8, 11.6))
        for x in (x0, x0 + 1, x1 - 1, x1):
            W.fill(x, F + hh, z, x, F + 13, z, 'polished_calcite_bricks')
    for x in range(x0, x1 + 1):
        for z in (z0, z1):
            W.set(x, F + 14, z, 'calcite_wall') if W.air(x, F + 14, z) else None
    for z in range(z0, z1 + 1):
        for x in (x0, x1):
            W.set(x, F + 14, z, 'calcite_wall') if W.air(x, F + 14, z) else None
    for k, (dy, wd) in enumerate(((13.5, 5), (14.6, 3.6), (15.7, 2.4), (16.8, 1.3), (18, 0.6))):
        W.disp(C, (cx + 0.5, F + dy, z1 + 0.7), (wd, 1.15, 0.35), view=1.0)
    flamme(W, cx + 0.5, F + 18.4, z1 + 0.7, 3, w=0.7, view=1.2)
    statue(W, cx + 0.5, F + 13.4, z1 + 1.1, 'south', 'polished_calcite', s=1.2, halo=False)
    W.set(cx, F + 11, z0 + 4, 'lantern[hanging=true]') if W.solid(cx, F + 12, z0 + 4) else None
    # degres vers l'est jusqu'a la porte Dominique de Florence
    xa, xb = (x1 + 1, 391)
    za, zb = (z0 + 1, z1)
    g1 = int(s.T[ZC + 21 - Z0, xb + 2 - X0])
    n = 2 * (F - g1)
    L_ = xb - xa
    for x in range(xa, xb + 1):
        # dessus = (t2/2)+1
        t2 = 2 * F - round(n * (x - xa + 1) / (L_ + 1))
        y, hlf = divmod(t2, 2)
        for z in range(za, zb + 1):
            for q in range(min(int(s.T[z - Z0, x - X0]), y) - 1, y + 1):
                W.set(x, q, z, 'polished_calcite_bricks' if z in (za, zb) else 'stone_bricks')
            W.fill(x, y + 1, z, x, y + 8, z, 'air')
            if hlf:
                W.set(x, y + 1, z, 'stone_brick_slab' if z not in (za, zb) else 'calcite_slab')
        W.set(x, y + 1 + hlf, zb, 'calcite_wall') if x % 2 else W.set(x, y + 1, zb, 'polished_calcite')
        W.set(x, y + 2 if not x % 2 else y + 1 + hlf, zb, 'calcite_wall')
    # porte Dominique de Florence (v. 1400) et sa tour ronde
    g = g1
    xw = 392
    for x in range(xw, xw + 3):
        for z in range(ZC + 15, ZC + 29):
            W.fill(x, g - 2, z, x, g + 11, z, 'mushroom_stem' if (x + z) % 5 else 'calcite')
        for z in range(za + 1, zb):
            c = abs(z + 0.5 - (za + zb + 1) / 2)
            hh = int(arch(np.array(c), 2.6, 3.6, 7.2))
            W.fill(x, g + 1, z, x, g + hh, z, 'air')
    for z in range(ZC + 15, ZC + 29):
        W.set(xw, g + 12, z, 'calcite_wall')
        W.set(xw + 2, g + 12, z, 'calcite_wall')
    for z in (za, zb):
        flamme(W, xw + 3.1, g + 9, z + 0.5, 3.4, w=0.6, view=1.0)
        statue(W, xw + 3.3, g + 3.6, z + 0.5, 'east', s=1.0)
        W.disp(C, (xw + 3.3, g + 3.4, z + 0.5), (0.6, 0.3, 0.8))
    for k, (dy, wd) in enumerate(((8.6, 4.4), (9.6, 3.2), (10.6, 2), (11.6, 0.9))):
        W.disp(C, (xw + 3.05, g + dy, (za + zb + 1) / 2), (0.25, 1.05, wd), view=0.9)
    cx2, cz2 = (xw + 1, ZC + 30)
    for x in range(cx2 - 4, cx2 + 5):
        for z in range(cz2 - 4, cz2 + 5):
            q = math.hypot(x - cx2, z - cz2)
            if q <= 3.7:
                gg = int(s.T[z - Z0, x - X0])
                W.fill(x, gg - 2, z, x, g + 13, z, [('bricks', 9), ('granite', 1)])
                if q < 2.6:
                    W.fill(x, g + 1, z, x, g + 12, z, 'air')
                    W.set(x, g + 6, z, 'spruce_planks')
            if q <= 4.3:
                h = 14 + (4.3 - q) * 1.0
                y = int(h * 2) / 2
                W.set(x, g + int(y), z, 'waxed_exposed_cut_copper_slab[type=%s]' % ('bottom' if y % 1
                    else 'top')) if q > 1 else W.fill(x, g + 14, z, x, g + 17, z,
                    'waxed_exposed_cut_copper')
    W.fill(cx2 - 4, g + 1, cz2, cx2 - 2, g + 2, cz2, 'air')
    W.set(cx2 - 3, g + 1, cz2, 'dark_oak_door[facing=east,half=lower]')
    W.set(cx2 - 3, g + 2, cz2, 'dark_oak_door[facing=east,half=upper]')
    for y in range(g + 1, g + 7):
        W.set(cx2 + 2, y, cz2, 'ladder[facing=west]')
    W.set(cx2, g + 5, cz2, 'lantern[hanging=true]')


def sacristies(W, s):
    F = YF
    for x0, x1, z0, z1, nom in ((373, 388, 620, 644, 'sacristie'), (390, 407, 621, 644, 'tresor')):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if W.gi(x, F + 1, z) and z > 640:
                    continue
                bord = x in (x0, x1) or z == z0
                g = int(s.T[z - Z0, x - X0])
                for y in range(min(g, F) - 2, F):
                    W.set(x, y, z, 'bricks')
                W.set(x, F, z, 'polished_andesite' if (x + z) % 2 else 'terracotta')
                for h in range(1, 15):
                    if bord:
                        W.set(x, F + h, z, [('bricks', 12), ('granite', 1)])
                    elif h == 7:
                        W.set(x, F + h, z, 'dark_oak_planks')
                    elif z <= 643 and W.gi(x, F + h, z) == 0 or z < 642:
                        W.set(x, F + h, z, 'air')
        # voute de la salle basse
        for x in range(x0 + 1, x1):
            for z in range(z0 + 1, z1 - 2):
                u = abs((x - x0) % 5 - 2.5)
                v = abs((z - z0) % 6 - 3)
                if u > 1.6 and v > 2:
                    W.set(x, F + 6, z, 'calcite_stairs[half=top,facing=%s]' % ('east' if (x - x0) % 5 > 2
                        else 'west'))
        for x in range(x0 - 1, x1 + 2):
            for z in range(z0 - 1, z1 - 1):
                k = min(x - x0 + 1, x1 + 1 - x, z - z0 + 1)
                if W.gi(x, F + 15 + k // 2, z) == 0 and k >= 0:
                    if W.solid(x, F + 12, z) and z > 640:
                        continue
                    W.set(x, F + 14 + k // 2 + (0 if k % 2 else 0), z,
                        W.pick([('waxed_exposed_cut_copper_slab', 8), ('granite_slab',
                        3)]) + ('[type=bottom]' if k % 2 == 0 else '[type=top]')) if k else W.set(x, F + 14,
                        z, 'granite_slab[type=top]')
        for x in range(x0 + 3, x1 - 1, 4):
            for h in (3, 4, 10, 11):
                W.set(x, F + h, z0, 'glass_pane')
            W.set(x, F + 5, z0, 'mushroom_stem')
            W.set(x, F + 12, z0, 'mushroom_stem')
            W.set(x, F + 2, z0, 'mushroom_stem')
            W.set(x, F + 9, z0, 'mushroom_stem')
        # mobilier : chapiers, coffres, chasses
        for z in range(z0 + 2, 638, 2):
            for x, f in ((x0 + 1, 'east'), (x1 - 1, 'west')):
                W.set(x, F + 1, z, 'barrel[facing=up]' if nom == 'sacristie' else f'chest[facing={f}]')
                W.set(x, F + 1, z + 1, 'dark_oak_planks')
                W.set(x, F + 2, z + 1, 'gold_block' if nom == 'tresor' and z % 4 == 0
                    else 'candle[candles=2,lit=true]')
                W.set(x, F + 8, z, 'bookshelf')
                W.set(x, F + 9, z, 'bookshelf')
                W.set(x, F + 8, z + 1, f'chest[facing={f}]')
        mx = (x0 + x1) // 2
        for z in (626, 634):
            W.set(mx, F + 1, z, 'dark_oak_planks')
            W.set(mx + 1, F + 1, z, 'dark_oak_planks')
            W.set(mx, F + 2, z, 'red_carpet')
            W.set(mx + 1, F + 2, z, 'red_carpet')
            for q in (6, 14):
                W.set(mx, F + q - (0 if q == 14 else 0), z + 3, 'lantern[hanging=true]') if W.solid(mx,
                    F + q + 1, z + 3) else W.set(mx, F + 1, z + 3, 'lantern')
        # escalier vers la salle haute
        for k in range(1, 8):
            x = x1 - 2
            z = z0 + 1 + k
            W.set(x, F + k, z, 'spruce_stairs[facing=south]')
            W.fill(x, F + k + 1, z, x, F + k + 3, z, 'air')
            for q in range(1, k):
                W.set(x, F + q, z, 'spruce_planks')
        # porte vers la chapelle
        cx = P0 + 7 * (8 if nom == 'sacristie' else 10) + 3
        for z in range(642, 648):
            W.fill(cx, F + 1, z, cx, F + 2, z, 'air')
        W.set(cx, F + 1, 645, 'dark_oak_door[facing=north,half=lower]')
        W.set(cx, F + 2, 645, 'dark_oak_door[facing=north,half=upper]')
