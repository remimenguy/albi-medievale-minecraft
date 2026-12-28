"""Collégiale Saint-Salvi et son cloître."""
from kit import *
PIE = [('cut_sandstone', 3), ('smooth_sandstone', 2), ('mushroom_stem', 3), ('sandstone', 1)]


def build(W, s):
    F = 99
    ZC = 705
    zz = lambda k, sg: ZC + k if sg > 0 else ZC - 1 - k
    # nef 7 travees de 6 m, transept, choeur
    X_0, XT, XC = (500, 542, 551)

    # masses : collateraux, vaisseau, transept, abside
    def corps(x0, x1, z0, z1, y1, pierre):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                for y in range(g_(s, x, z) - 2, y1 + 1):
                    W.set(x, y, z, PIE if y < F + pierre else BRQ)

    corps(X_0 - 1, XT, ZC - 10, ZC + 9, F + 9, 8)
    corps(X_0 - 1, XT, ZC - 6, ZC + 5, F + 18, 8)
    corps(XT, XC, ZC - 14, ZC + 14, F + 18, 10)
    corps(XC, XC + 4, ZC - 6, ZC + 5, F + 17, 9)
    for x in range(XC + 3, XC + 13):
        for z in range(ZC - 8, ZC + 8):
            if math.hypot(x + 0.5 - (XC + 4), z + 0.5 - ZC) <= 6.2:
                for y in range(g_(s, x, z) - 2, F + 18):
                    W.set(x, y, z, PIE if y < F + 9 else BRQ)
    # absidioles
    for sg in (-1, 1):
        cz = ZC + sg * 10
        for x in range(XC, XC + 6):
            for z in range(int(cz) - 5, int(cz) + 5):
                if math.hypot(x + 0.5 - (XC + 1), z + 0.5 - cz) <= 3.6:
                    for y in range(g_(s, x, z) - 2, F + 9):
                        W.set(x, y, z, PIE)
        cone(W, XC + 1, cz, 4.1, F + 9, 0.5, False)
    # interieurs
    sol = lambda i, j: 'polished_andesite' if i % 3 and j % 3 else 'smooth_sandstone'
    # bas-cotes
    for sg in (-1, 1):
        z0, z1 = (ZC + 5, ZC + 7) if sg > 0 else (ZC - 8, ZC - 6)
        salle(W, X_0 + 1, z0, XT - 1, z1, F + 1, 8, sol, 'ogive', 7, 1, 'white_terracotta',
            rib='smooth_sandstone', sp=0.6)
    salle(W, X_0 + 1, ZC - 4, XC + 3, ZC + 3, F + 1, 17, sol, 'ogive', 9, 1, 'white_terracotta',
        rib='smooth_sandstone', sp=0.62, mur=('smooth_sandstone', 'white_terracotta', 'red_terracotta',
        'yellow_terracotta'))
    salle(W, XT + 1, ZC - 12, XC - 1, ZC - 5, F + 1, 17, sol, 'ogive', 1, 1, 'white_terracotta',
        rib='smooth_sandstone', sp=0.62)
    salle(W, XT + 1, ZC + 4, XC - 1, ZC + 11, F + 1, 17, sol, 'ogive', 1, 1, 'white_terracotta',
        rib='smooth_sandstone', sp=0.62)
    for x in range(XC + 3, XC + 10):
        for z in range(ZC - 5, ZC + 5):
            q = math.hypot(x + 0.5 - (XC + 4), z + 0.5 - ZC)
            if q <= 4.6:
                top = F + int(6 + 11 * math.sqrt(max(0, 1 - (q / 4.9) ** 2)))
                W.set(x, F, z, 'smooth_sandstone')
                W.fill(x, F + 1, z, x, top, z, 'air')
                W.set(x, top + 1, z, 'blue_terracotta') if top < F + 17 else None
    # grandes arcades sur piles, triforium aveugle, fenetres hautes
    for i in range(7):
        xp = X_0 + 6 * i
        for sg in (-1, 1):
            k = zz(4, sg)
            for x in range(xp + 1, xp + 7):
                c = abs(x - (xp + 3.5))
                hh = int(arch(np.array(c), 2.6, 4.2, 7.2))
                if x <= XT - 1 and c < 2.1:
                    W.fill(x, F + 1, k, x, F + hh, k, 'air')
            W.set(xp + 3, F + 10, k, 'smooth_sandstone')
            W.set(xp + 4, F + 10, k, 'smooth_sandstone')
            for h in range(12, 16):
                for q in (4, 5):
                    W.set(xp + 3, F + h, zz(q, sg), 'air' if q == 4 else 'light_blue_stained_glass_pane')
                    W.set(xp + 4, F + h, zz(q, sg),
                        'air' if q == 4 else 'yellow_stained_glass_pane' if h % 2
                        else 'blue_stained_glass_pane')
            for q in (8, 9):
                W.fill(xp + 3, F + 4, zz(q, sg), xp + 3, F + 6, zz(q, sg),
                    'air' if q == 8 else 'white_stained_glass_pane') if not (sg > 0 and i in (2,
                    6)) else None
            W.disp('smooth_sandstone', (xp + 0.5 if i else xp + 1.2, F + 5.6, ZC + sg * 3.9), (0.6, 10.0,
                0.4), view=0.6)
            W.disp('polished_calcite', (xp + 0.5 if i else xp + 1.2, F + 10.8, ZC + sg * 3.86), (1.1, 0.5,
                0.6), view=0.6)
            if xp + 1 < XT:
                pend(W, xp + 3, zz(6, sg), F + 1)
    # portail ouest roman, porte vers le cloitre, porte nord sous la tour
    W.fill(X_0 - 1, F + 1, ZC - 1, X_0, F + 3, ZC, 'air')
    porte(W, X_0 - 1, ZC - 1, (1, 0), 2, F + 1, double=True) if False else None
    for z, hg in ((ZC - 1, 'left'), (ZC, 'right')):
        for q, hf in ((1, 'lower'), (2, 'upper')):
            W.set(X_0, F + q, z, f'dark_oak_door[facing=east,half={hf},hinge={hg}]')
        W.set(X_0, F + 3, z, 'smooth_sandstone')
        W.set(X_0 - 1, F + 3, z, f"smooth_sandstone_stairs[half=top,facing={('north' if z < ZC else 'south')}]")
    g = g_(s, X_0 - 3, ZC)
    for k in range(1, 5):
        for z in (ZC - 1, ZC):
            y = F - (k - 1) // 2
            x = X_0 - 1 - k
            if y > g_(s, x, z):
                W.fill(x, g_(s, x, z), z, x, y - 1, z, 'stone_bricks')
                W.set(x, y, z, 'stone_bricks' if k % 2 else 'stone_brick_slab')
            W.fill(x, y + 1, z, x, y + 4, z, 'air')
    porte(W, X_0 + 15, ZC + 9, (0, -1), 2, F + 1)
    porte(W, X_0 + 39, ZC + 9, (0, -1), 2, F + 1)
    porte(W, X_0 + 33, ZC - 10, (0, 1), 2, F + 1)
    # choeur : maitre-autel, stalles, statues ; groupe du Sanhedrin (XVe s.)
    for x in range(XC + 2, XC + 9):
        for z in range(ZC - 4, ZC + 4):
            if math.hypot(max(0, x + 0.5 - (XC + 4)), z + 0.5 - ZC) < 4.6 and W.air(x, F + 1, z):
                W.set(x, F + 1, z, 'smooth_sandstone_slab' if x == XC + 2 else 'smooth_sandstone')
    for z in (ZC - 1, ZC):
        W.set(XC + 6, F + 2, z, 'polished_calcite')
        W.set(XC + 6, F + 3, z, 'white_carpet')
        W.set(XC + 7, F + 2, z, 'polished_calcite')
        W.set(XC + 7, F + 3, z, 'candle[candles=3,lit=true]')
    statue(W, XC + 7.9, F + 4, ZC, 'west', 'gold_block', 'blue_wool', 'white_terracotta', 1.2, True)
    for x in range(XT + 2, XC):
        for sg in (-1, 1):
            W.set(x, F + 1, zz(3, sg), 'dark_oak_stairs[facing=%s]' % ('south' if sg > 0 else 'north'))
    for k in range(7):
        x = XT + 2.2 + k * 0.95
        statue(W, x, F + 1.05, ZC - 11.3, 'south', ('red_wool', 'green_wool', 'brown_wool', 'blue_wool',
            'yellow_wool', 'purple_wool', 'orange_wool')[k], ('white_wool', 'red_wool',
            'yellow_wool')[k % 3], 'white_terracotta', 1.0)
    statue(W, XT + 5, F + 1.05, ZC - 9.4, 'south', 'white_terracotta', 'white_terracotta',
        'white_terracotta', 1.05, True)
    for sg in (-1, 1):
        autel(W, XC - 1, F + 1, int(ZC + sg * 10) if sg > 0 else ZC - 10, 'west',
            ('red_terracotta', 'green_terracotta', 'lapis_block', 'green_terracotta',
            'yellow_wool')) if sg > 0 else None
    for i in (1, 4):
        autel(W, X_0 + 6 * i + 3, F + 1, ZC - 8, 'south',
            ('blue_terracotta', 'red_terracotta', 'lapis_block', 'red_terracotta', 'white_wool'))
    # fonts baptismaux
    W.set(X_0 + 3, F + 1, ZC + 6, 'water_cauldron[level=3]')
    W.set(X_0 + 3, F + 1, ZC - 7, 'smooth_sandstone')
    for x in range(X_0 + 4, XC, 8):
        for z in (ZC - 2,):
            pend(W, x, z, F + 4, 16)
    eclaire(W, X_0 + 1, ZC - 4, XC + 3, ZC + 3, F + 9, 7)
    eclaire(W, X_0 + 1, ZC - 8, XT, ZC - 6, F + 4, 7)
    eclaire(W, X_0 + 1, ZC + 5, XT, ZC + 7, F + 4, 7)
    eclaire(W, XT + 1, ZC - 12, XC - 1, ZC + 11, F + 5, 6)
    # toits
    toit(W, X_0 - 1, ZC - 6, XC + 4, ZC + 5, F + 19, 'x', croupe=False)
    toit(W, XT, ZC - 14, XC, ZC + 14, F + 19, 'z', croupe=False)
    cone(W, XC + 4, ZC, 6.8, F + 18, 0.5, False)
    for x in range(X_0 - 1, XT):
        for sg in (-1, 1):
            for k in range(5, 11):
                h = F + 10 + (10 - k) * 0.5
                f = math.floor(h)
                z = zz(k, sg)
                if W.gi(x, f, z) == 0:
                    W.set(x, f, z, W.pick(TUILE) + ('[type=bottom]' if h == f else '[type=top]'))
                    W.fill(x, F + 10, z, x, f - 1, z, BRQ) if f > F + 10 and k < 10 else None
    # tour nord : base romane en pierre, arcature, etages de brique, « gachole » de guet
    a, b, c, d = (530, 539, 685, 694)
    for x in range(a, b + 1):
        for z in range(c, d + 1):
            bord = x in (a, b) or z in (c, d) or x in (a + 1, b - 1) or (z in (c + 1, d - 1))
            for y in range(g_(s, x, z) - 2, F + 34):
                q = y - F
                if bord or q <= 0 or q in (9, 17, 25, 33):
                    W.set(x, y, z, (PIE if q < 17 else BRQ) if bord or q <= 0 else 'spruce_planks')
                else:
                    W.set(x, y, z, 'air')
    for x in (a, b):
        for z in (c, d):
            W.fill(x, F + 1, z, x, F + 33, z, 'air')
            W.fill(x, F, z, x, F + 33, z, PIE) if False else None
    for y in (9, 17, 25, 33):
        for x in range(a, b + 1):
            for z in range(c, d + 1):
                if (x in (a, b) or z in (c, d)) and (not (x in (a, b) and z in (c, d))):
                    W.set(x, F + y, z, 'polished_granite' if y > 17 else 'smooth_sandstone')
    for y0, h in ((F + 11, 5), (F + 19, 5), (F + 27, 5)):
        for t in (-2, 1):
            for x, z, dx, dz in ((534 + t + (1 if t > 0 else 0), c, 0, 1), (534 + t + (1 if t > 0 else 0),
                d, 0, -1), (a, 689 + t + (1 if t > 0 else 0), 1, 0), (b, 689 + t + (1 if t > 0 else 0), -1,
                0)):
                for q in range(h):
                    for e in (0, 1):
                        W.set(x + dx * e, y0 + q, z + dz * e, 'air')
                    W.set(x + dx, y0 + q, z + dz, 'iron_bars') if y0 < F + 15 else W.set(x + dx, y0 + q,
                        z + dz, 'spruce_trapdoor[facing=%s,half=bottom,open=true]' % {(0, 1): 'north', (0,
                        -1): 'south', (1, 0): 'west', (-1, 0): 'east'}[dx, dz]) if q % 2 else None
    porte(W, 535, 694, (0, -1), 2, F + 1)
    W.fill(533, F + 1, 695, 533, F + 2, 696, 'air')
    W.fill(533, F + 1, 693, 533, F + 2, 696, 'air')
    for y in range(F + 1, F + 38):
        W.set(537, y, 687, 'ladder[facing=south]') if y < F + 34 else None
        W.set(537, y, 686, BRQ) if y < F + 34 else None
    creneaux(W, perim(a, c, b, d), F + 34)
    W.fill(536, F + 34, 686, 536, F + 34, 686, 'air')
    # gachole
    for x in range(535, 540):
        for z in range(685, 690):
            e = x in (535, 539) or z in (685, 689)
            if e:
                W.fill(x, F + 34, z, x, F + 41, z, BRQ)
            else:
                W.fill(x, F + 34, z, x, F + 41, z, 'air')
                W.set(x, F + 38, z, 'spruce_planks')
    for y in range(F + 34, F + 40):
        W.set(537, y, 686 + 1, 'ladder[facing=south]')
        W.set(537, y, 686, BRQ)
    W.fill(535, F + 34, 688, 535, F + 35, 688, 'air')
    for x, z in ((535, 687), (539, 687), (537, 689)):
        W.fill(x, F + 39, z, x, F + 40, z, 'air')
    cone(W, 537.5, 687.5, 3.4, F + 42, 0.8)
    W.set(533, F + 30, 690, 'bell[attachment=ceiling]')
    W.set(533, F + 31, 690, 'dark_oak_log[axis=x]')
    W.set(532, F + 31, 690, 'dark_oak_log[axis=x]')
    W.set(534, F + 31, 690, 'dark_oak_log[axis=x]')
    lum(W, 533, F + 5, 690)
    lum(W, 533, F + 14, 690)
    lum(W, 533, F + 22, 690)
    cloitre(W, s, F)


def cloitre(W, s, F):
    x0, x1, z0, z1 = (512, 541, 715, 745)
    r = random.Random(1270)
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            k = min(x - x0 + 3, x1 - x, z - z0, z1 - z)
            g = g_(s, x, z)
            W.fill(x, min(g, F) - 2, z, x, F - 1, z, 'dirt')
            W.fill(x, F + 1, z, x, F + 8, z, 'air')
            if k < 4:
                W.set(x, F, z, 'smooth_stone' if (x + z) % 2 else 'polished_andesite')
            else:
                W.set(x, F, z, 'grass_block' if abs(x - 526) > 1 and abs(z - 730) > 1 else 'gravel')
    # arcades : colonnettes jumelees et chapiteaux ; toit en appentis
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            k = min(x - x0 + 3, x1 - x, z - z0, z1 - z)
            cx, cz = (x - x0 + 3 == k or x1 - x == k, z - z0 == k or z1 - z == k)
            if k == 4:
                t = z - z0 if cx else x - x0
                coin = cx and cz
                pas = abs(t - (15 if cx else 14)) <= 0
                if pas:
                    W.fill(x, F + 1, z, x, F + 3, z, 'air')
                else:
                    W.set(x, F + 1, z, 'smooth_sandstone')
                    if coin or t % 8 == 4:
                        W.fill(x, F + 2, z, x, F + 4, z, PIE)
                    elif t % 2 == 0:
                        W.fill(x, F + 2, z, x, F + 3, z, 'calcite_wall')
                        W.disp('smooth_sandstone', (x + 0.5, F + 3.8, z + 0.5), (0.8, 0.4, 0.8), view=0.4)
                f = ('north', 'south') if cx else ('west', 'east')
                W.set(x, F + 4, z, 'smooth_sandstone' if coin or t % 2 == 0
                    else 'smooth_sandstone_slab[type=top]')
                W.set(x, F + 5, z, 'bricks')
            if k <= 5 and (not (x < x0 + 1 and k < 3)):
                h = F + 8 - k * 0.5
                f = math.floor(h)
                if W.gi(x, f, z) == 0 or k == 4:
                    W.set(x, f, z, W.pick(TUILE) + ('[type=bottom]' if h == f else '[type=top]'))
            if k == 0 and z != z0:
                W.fill(x, F + 1, z, x, F + 7, z, BRQ)
    for x in (516, 532, 538):
        W.set(x, F + 4, 717, 'lantern[hanging=true]') if W.solid(x, F + 5, 717) else W.set(x, F + 1, 716,
            'lantern')
    for x, z in ((520, 743), (530, 743), (539, 725), (539, 737)):
        W.set(x, F + 1, z, 'lantern')
    # jardin de simples, puits
    for x in range(518, 536):
        for z in range(721, 740):
            if W.nm(x, F, z) == 'grass_block' and r.random() < 0.22:
                W.set(x, F + 1, z, r.choice(('oxeye_daisy', 'cornflower', 'allium', 'fern', 'azure_bluet',
                    'poppy')))
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            W.set(526 + i, F + 1, 730 + j, 'smooth_sandstone' if i or j else 'air')
            W.fill(526, F - 5, 730, 526, F, 730, 'water') if not (i or j) else W.set(526 + i, F, 730 + j,
                'smooth_sandstone')
    for i in (-1, 1):
        W.fill(526 + i, F + 2, 730, 526 + i, F + 3, 730, 'dark_oak_fence')
    W.fill(525, F + 4, 730, 527, F + 4, 730, 'dark_oak_log[axis=x]')
    for y in range(F + 1, F + 5):
        W.set(531, y, 735, 'oak_log')
    feuilles(W, 531, F + 6, 735, 2.4, 'oak_leaves')
    # logis des chanoines : refectoire et salle capitulaire (est), dortoir a l'etage
    a, b, c, d = (542, 560, 721, 751)
    bloc(W, s, a, c, b, d, F + 12, y0=None)
    salle(W, a + 2, c + 2, b - 2, 734, F + 1, 6, 'polished_andesite', 'ogive', 2, 2, 'white_terracotta',
        mur=('red_terracotta', 'white_terracotta', 'red_terracotta', 'yellow_terracotta'))
    salle(W, a + 2, 737, b - 2, d - 2, F + 1, 6, 'terracotta', None)
    salle(W, a + 2, c + 2, b - 2, d - 2, F + 8, 5, 'spruce_planks', None)
    W.fill(541, F + 1, 728, 543, F + 2, 728, 'air')
    porte(W, 541, 728, (1, 0), 3, F + 1)
    W.fill(541, F + 1, 740, 543, F + 2, 740, 'air')
    porte(W, 541, 740, (1, 0), 3, F + 1)
    W.fill(550, F + 1, 735, 550, F + 2, 736, 'air')
    for z in range(724, 734):
        for x, f in ((a + 2, 'west'), (b - 2, 'east')):
            W.set(x, F + 1, z, f'dark_oak_stairs[facing={f}]') if z not in (728,) else None
    W.set(551, F + 1, 728, 'lectern[facing=north]')
    longue_table(W, 739, 748, 549, F + 1, 'z')
    longue_table(W, 739, 748, 555, F + 1, 'z')
    for k in range(7):
        x = 545 + k
        W.set(x, F + 1 + k, c + 2, 'spruce_stairs[facing=east]')
        W.fill(x, F + 2 + k, c + 2, x, min(F + 4 + k, F + 11), c + 2, 'air')
        for q in range(k):
            W.set(x, F + 1 + q, c + 2, 'spruce_planks')
    for z in range(727, 749, 3):
        for x, f in ((a + 2, 'west'), (b - 2, 'east')):
            dx = 1 if f == 'west' else -1
            W.set(x, F + 8, z, f'white_bed[part=head,facing={f}]')
            W.set(x + dx, F + 8, z, f'white_bed[part=foot,facing={f}]')
            W.set(x, F + 8, z + 1, 'chest[facing=%s]' % OPP[f])
    for z in (726, 732, 739, 745):
        baie(W, b, z, (-1, 0), 2, F + 2, 3, 1)
        baie(W, b, z, (-1, 0), 2, F + 9, 2, 1)
    for z in (727, 740, 746):
        pend(W, 551, z, F + 1)
        pend(W, 551, z, F + 8)
    eclaire(W, a + 2, c + 2, b - 2, d - 2, F + 3)
    eclaire(W, a + 2, c + 2, b - 2, d - 2, F + 9)
    toit(W, a, c, b, d, F + 13, 'z')


def feuilles(W, x, y, z, r, st, rnd=None):
    st += '[persistent=true]'
    R_ = rnd or W.rng
    for i in range(-math.ceil(r), math.ceil(r) + 1):
        for j in range(-math.ceil(r), math.ceil(r) + 1):
            for k in range(-math.ceil(r), math.ceil(r) + 1):
                q = math.sqrt(i * i + (j * 1.25) ** 2 + k * k)
                if q <= r - R_.random() * 0.7 and W.gi(x + i, y + j, z + k) == 0:
                    W.set(x + i, y + j, z + k, st)
