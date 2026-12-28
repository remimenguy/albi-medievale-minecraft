"""jardins de la Berbie : parterres bordes de pierre, fontaine, treille, clos des simples, terrasses fleuries"""
from kit import *
import campagne as C
LV = '[persistent=true]'
BUIS = 'azalea_leaves' + LV
ROSE = 'flowering_azalea_leaves' + LV
MUR = [('stone_bricks', 9), ('cracked_stone_bricks', 1), ('mossy_stone_bricks', 1.4), ('andesite', 1.2)]
ALLEE = [('smooth_sandstone', 10), ('cut_sandstone', 1.2), ('sandstone', 2)]
FL = {'rouge': ['poppy', 'poppy', 'rose'], 'bleu': ['cornflower', 'cornflower', 'allium'],
    'blanc': ['oxeye_daisy', 'lily_of_the_valley', 'azure_bluet', 'oxeye_daisy'], 'rose': ['pivoine',
    'pivoine', 'allium', 'pink_petals[flower_amount=4,facing=east]'], 'or': ['dandelion',
    'wildflowers[flower_amount=4,facing=north]', 'dandelion', 'oxeye_daisy'], 'violet': ['allium', 'allium',
    'cornflower'], 'lavande': ['allium', 'allium', 'allium', 'cornflower']}
FM = {'rouge': ['rose', 'rose', 'rose', 'poppy', 'red_tulip'], 'bleu': ['cornflower', 'cornflower',
    'cornflower', 'blue_orchid'], 'blanc': ['white_tulip', 'oxeye_daisy', 'oxeye_daisy',
    'lily_of_the_valley'], 'rose': ['pivoine', 'pivoine', 'pivoine', 'pink_tulip'], 'or': ['orange_tulip',
    'dandelion', 'torchflower', 'orange_tulip'], 'violet': ['lilas', 'lilas', 'allium']}
P1 = ['bffffbbffffb', 'fbffbggbffbf', 'ffbbgrrgbbff', 'ffbgrCCrgbff', 'ffbbgrrgbbff', 'fbffbggbffbf',
    'bffffbbffffb']
P2 = ['ggbbbbbbbbgg', 'gbffffffffbg', 'bffbbggbbffb', 'bfbrrCCrrbfb', 'bffbbggbbffb', 'gbffffffffbg',
    'ggbbbbbbbbgg']
P3 = ['bbbggffggbbb', 'bffbgffgbffb', 'bfrfbggbfrfb', 'gbfrrCCrrfbg', 'bfrfbggbfrfb', 'bffbgffgbffb',
    'bbbggffggbbb']


def batir(W, s):
    T = s.T
    r = random.Random(1504)
    G = 81
    if not hasattr(s, 'jardin'):
        s.jardin = np.zeros((NZ, NX), bool)

    def niv(x, z, y, mat, h=9):
        """met le sol au niveau y, degage au-dessus"""
        g = int(T[z - Z0, x - X0])
        W.fill(x, min(g, y) - 2, z, x, y - 1, z, 'dirt')
        W.set(x, y, z, mat)
        W.fill(x, y + 1, z, x, max(y + h, g + 4), z, 'air')
        T[z - Z0, x - X0] = y
        s.half[z - Z0, x - X0] = False
        s.jardin[z - Z0, x - X0] = True

    def fleur(x, y, z, c):
        f = r.choice(FL[c])
        if W.nm(x, y - 1, z) not in ('grass_block', 'moss_block', 'dirt'):
            W.set(x, y - 1, z, 'grass_block')
        if f in ('rose', 'pivoine'):
            f = 'rose_bush' if f == 'rose' else 'peony'
            W.set(x, y, z, f + '[half=lower]')
            W.set(x, y + 1, z, f + '[half=upper]')
        else:
            W.set(x, y, z, f)

    def massif(x, z, c):
        """fleurs serrees, a hauteur du buis : tiges hautes en pleine terre, basses sur un coussin de mousse"""
        f = r.choice(FM[c])
        h = {'rose': 'rose_bush', 'pivoine': 'peony', 'lilas': 'lilac'}.get(f)
        if h:
            W.set(x, G, z, 'grass_block')
            W.set(x, G + 1, z, h + '[half=lower]')
            W.set(x, G + 2, z, h + '[half=upper]')
        else:
            W.set(x, G, z, 'dirt')
            W.set(x, G + 1, z, 'moss_block')
            W.set(x, G + 2, z, f)

    def boule(x, y, z, k=2, m=BUIS):
        """if taille sur pied de pierre"""
        W.set(x, y, z, m)
        if k > 1:
            W.set(x, y + 1, z, m)
        if k > 2:
            W.set(x, y + 2, z, m)

    def urne(x, y, z):
        W.set(x, y, z, 'chiseled_stone_bricks')
        W.set(x, y + 1, z, r.choice(('potted_poppy', 'potted_allium', 'potted_oxeye_daisy',
            'potted_cornflower', 'potted_flowering_azalea_bush', 'potted_lily_of_the_valley')))

    def banc(x, y, z, f):
        W.set(x, y, z, f'stone_brick_stairs[facing={f}]')

    def gazon(cs, y):
        """banquette de gazon : coffre de pierre, herbe et fleurs dessus"""
        for x, z in cs:
            W.set(x, y, z, 'grass_block' if (x + z) % 2 else 'moss_block')
            W.disp('stone_bricks', (x + 0.5, y + 0.35, z + 0.5), (1.04, 0.7, 1.04), view=0.7)

    def marche(x0, x1, z0, z1, y0, f):
        """volee droite : y0 = 1re marche ; f = sens de montee"""
        n = z1 - z0 + 1 if f in ('north', 'south') else x1 - x0 + 1
        for i in range(n):
            for k in range(x1 - x0 + 1 if f in ('north', 'south') else z1 - z0 + 1):
                x, z = (x0 + k, z0 + i if f == 'south' else z1 - i) if f in ('north',
                    'south') else (x0 + i if f == 'east' else x1 - i, z0 + k)
                y = y0 + i
                W.fill(x, min(int(T[z - Z0, x - X0]), y) - 2, z, x, y - 1, z, MUR)
                W.set(x, y, z, f'stone_brick_stairs[facing={f}]')
                W.fill(x, y + 1, z, x, y + 6, z, 'air')
                T[z - Z0, x - X0] = y - 1
                s.jardin[z - Z0, x - X0] = True

    def lampe(x, y, z):
        W.set(x, y, z, 'stone_brick_wall')
        W.set(x, y + 1, z, 'lantern')

    # ================================================= grand parterre, niveau 81
    for x in range(337, 426):
        for z in range(511, 549):
            if W.nm(x, G, z) == 'grass_block' and all((W.gi(x, G + k, z) == 0 for k in (1, 2, 3, 4))):
                niv(x, z, G, ALLEE, 3)
    cx, cz = (383, 528)
    FAM = [('rouge', 'blanc'), ('bleu', 'or'), ('rose', 'blanc'), ('violet', 'or')]
    k = 0
    for i, x0 in enumerate((346, 363, 390, 407)):
        for j, z0 in enumerate((518, 530)):
            fa, fb = FAM[(i + 2 * j if i < 2 else 3 - i + 2 * j) % 4]
            P = (P1, P2, P3)[(min(i, 3 - i) + j) % 3]
            for x in range(x0, x0 + 14):
                for z in range(z0, z0 + 9):
                    a, b = (x - x0, z - z0)
                    bx = a in (0, 13)
                    bz = b in (0, 8)
                    if bx and bz:
                        W.set(x, G, z, 'stone_bricks')
                        W.set(x, G + 1, z, 'chiseled_stone_bricks')
                        boule(x, G + 2, z, 1, ROSE if (i + j) % 2 else BUIS)
                    elif bx or bz:
                        W.set(x, G, z, 'stone_bricks')
                        W.set(x, G + 1, z, 'stone_brick_slab')
                    else:
                        c = P[b - 1][a - 1]
                        if c == 'g':
                            W.set(x, G, z, 'calcite')
                        elif c == 'b':
                            W.set(x, G, z, 'grass_block')
                            W.set(x, G + 1, z, ROSE if (x * 5 + z * 3) % 7 == 0 else BUIS)
                        elif c == 'C':
                            W.set(x, G, z, 'grass_block')
                            boule(x, G + 1, z, 2, ROSE)
                        else:
                            massif(x, z, fa if c == 'f' else fb)
    # fontaine dans l'axe du donjon
    for x in range(cx - 7, cx + 8):
        for z in range(cz - 7, cz + 8):
            q = math.hypot(x - cx, z - cz)
            if q > 7.3 or not s.jardin[z - Z0, x - X0] or W.gi(x, G + 1, z) != 0:
                continue
            W.set(x, G, z, 'polished_andesite' if 5.3 < q < 6.5 else 'bricks' if q >= 6.5
                else 'smooth_sandstone' if q > 4.3 else 'stone_bricks')
            if 3.3 < q <= 4.4:
                W.set(x, G + 1, z, 'polished_calcite_bricks')
            elif q <= 3.3:
                W.set(x, G + 1, z, 'water')
    W.fill(cx, G + 1, cz, cx, G + 2, cz, 'polished_calcite_bricks')
    W.fill(cx, G + 3, cz, cx, G + 4, cz, 'calcite_pillar')
    W.set(cx, G + 5, cz, 'polished_calcite_brick_wall')
    for rr, y, m in ((2.6, G + 3.0, 'polished_calcite'), (1.6, G + 4.9, 'polished_calcite')):
        for a in (0, math.pi / 4):
            W.disp(m, (cx + 0.5, y, cz + 0.5), (rr, 0.22, rr), yaw(a), view=1.2)
            W.disp('light_blue_stained_glass', (cx + 0.5, y + 0.13, cz + 0.5), (rr * 0.86, 0.06, rr * 0.86),
                yaw(a), view=1.0)
    for i in range(8):
        a = i * math.pi / 4
        u, v = (math.cos(a), math.sin(a))
        W.beam((cx + 0.5 + u * 1.25, G + 3.05, cz + 0.5 + v * 1.25), (cx + 0.5 + u * 2.1, G + 1.95,
            cz + 0.5 + v * 2.1), 0.12, 0.05, 'light_blue_stained_glass', (-v, 0, u), view=1.0)
        if i % 2 == 0:
            W.beam((cx + 0.5 + u * 0.75, G + 4.95, cz + 0.5 + v * 0.75), (cx + 0.5 + u * 1.1, G + 3.2,
                cz + 0.5 + v * 1.1), 0.1, 0.05, 'light_blue_stained_glass', (-v, 0, u), view=1.0)
    W.disp('gold_block', (cx + 0.5, G + 6.35, cz + 0.5), (0.3, 0.45, 0.3), yaw(0.785), view=1.2)
    for x, z in ((cx - 2, cz + 1), (cx + 2, cz - 2), (cx + 1, cz + 2)):
        W.set(x, G + 2, z, 'lily_pad')
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = (cx + sx * 6, cz + sz * 8)
            gazon([(x, z), (x - sx, z)], G + 1) if s.jardin[z - Z0, x - X0] else None
            W.set(cx + sx * 6, G + 1, cz + sz * 4, 'chiseled_stone_bricks')
            W.set(cx + sx * 6, G + 2, cz + sz * 4, 'lantern')
    # treille contre le rempart
    for x in range(345, 422):
        t = (x - 345) % 6
        for z in (514, 516):
            if t == 0 and s.jardin[z - Z0, x - X0]:
                W.set(x, G + 1, z, 'chiseled_stone_bricks')
                W.fill(x, G + 2, z, x, G + 3, z, 'stone_brick_wall')
                W.set(x, G + 4, z, 'stripped_spruce_log[axis=x]')
            elif s.jardin[z - Z0, x - X0]:
                W.set(x, G + 4, z, 'stripped_spruce_log[axis=x]')
        if s.jardin[515 - Z0, x - X0]:
            if t % 2 == 0:
                W.set(x, G + 4, 515, 'stripped_spruce_log[axis=z]')
        for z in (514, 515, 516, 517):
            if s.jardin[z - Z0, x - X0] and W.gi(x, G + 5, z) == 0 and (z < 517) and (r.random() < 0.62):
                W.set(x, G + 5, z, ROSE if r.random() < 0.3 else 'oak_leaves' + LV)
            if z == 517 and W.gi(x, G + 4, z) == 0 and (r.random() < 0.3):
                W.set(x, G + 4, z, ROSE if r.random() < 0.5 else 'oak_leaves' + LV)
        if t in (2, 4) and s.jardin[514 - Z0, x - X0] and (W.gi(x, G + 1, 514) == 0):
            W.set(x, G, 514, 'grass_block')
            fleur(x, G + 1, 514, r.choice(('rose', 'rouge')))
        if t == 3 and s.jardin[514 - Z0, x - X0]:
            banc(x, G + 1, 514, 'north')
            W.set(x, G + 3, 515, 'lantern[hanging=true]') if (x - 345) % 12 == 3 and W.solid(x, G + 4,
                515) else None
    # loggia au pied du donjon
    for x in range(347, 368):
        for z in range(543, 548):
            W.set(x, G, z, 'terracotta' if (x + z) % 2 else 'smooth_sandstone')
        if x % 4 == 2:
            W.fill(x, G + 1, 543, x, G + 4, 543, 'calcite_pillar[axis=y]')
        elif x % 4 == 0:
            banc(x, G + 1, 547, 'south')
            W.set(x + 1, G + 1, 547, 'potted_flowering_azalea_bush') if x < 366 else None
        if x % 4 != 2 and W.gi(x, G + 1, 542) == 0 and (x % 4 != 0):
            W.set(x, G, 542, 'grass_block')
            fleur(x, G + 1, 542, ('rose', 'blanc', 'violet')[x // 4 % 3])
    for x in (351, 359, 363):
        W.set(x, G + 4, 545, 'lantern[hanging=true]') if W.solid(x, G + 5, 545) else None
    # plates-bandes et ifs au pied des murs sud
    for x in range(369, 425):
        for z in range(538, 549):
            if not s.jardin[z - Z0, x - X0] or W.gi(x, G + 1, z) != 0 or z <= 540:
                continue
            d = min([k for k in range(1, 4) if W.solid(x, G + 2, z + k)] or [9])
            if d == 1:
                W.set(x, G, z, 'grass_block')
                fleur(x, G + 1, z, ('rose', 'blanc', 'rouge', 'violet')[x // 5 % 4]) if x % 5 else boule(x,
                    G + 1, z, 3)
            elif d == 2:
                W.set(x, G, z, 'stone_bricks')
                W.set(x, G + 1, z, 'stone_brick_slab')
    # ================================================= clos des simples, niveau 84
    H = 84
    for x in range(426, 440):
        for z in range(514, 546):
            if any((W.solid(x, H + k, z) and (not W.nm(x, H + k,
                z).endswith(('leaves', '_log', 'dirt', 'grass_block'))) for k in (2, 3, 4))):
                continue
            niv(x, z, H, ALLEE)
    # mur de soutenement et balustrade
    for z in range(513, 549):
        if s.jardin[min(z, 545) - Z0, 424 - X0] or W.nm(425, G, z) != 'air':
            if W.gi(425, G + 4, z) != 0 and (not s.jardin[z - Z0, 425 - X0]):
                continue
            W.fill(425, G - 1, z, 425, H, z, MUR)
            W.set(425, H + 1, z, 'stone_brick_wall' if z % 5 else 'chiseled_stone_bricks')
            W.set(425, H + 2, z, 'air' if z % 5 else r.choice(('potted_poppy', 'potted_allium', 'lantern')))
            T[z - Z0, 425 - X0] = H
            s.jardin[z - Z0, 425 - X0] = True
            if z % 5 in (1, 3) and W.gi(424, G + 1, z) == 0 and s.jardin[z - Z0, 424 - X0]:
                W.set(424, G, z, 'grass_block')
                fleur(424, G + 1, z, 'rose' if z % 2 else 'rouge')
            if r.random() < 0.35 and W.gi(424, H, z) == 0:
                W.set(424, H, z, ROSE if r.random() < 0.4 else 'oak_leaves' + LV)
    marche(423, 425, 527, 529, G + 1, 'east')
    for z in (526, 530):
        W.set(425, H + 1, z, 'chiseled_stone_bricks')
        W.set(425, H + 2, z, 'lantern')
    HB = ['allium', 'oxeye_daisy', 'fern', 'cornflower', 'azure_bluet', 'short_grass', 'dandelion',
        'lily_of_the_valley']
    for i, x0 in enumerate((427, 433)):
        for j, z0 in enumerate((515, 521, 531, 537)):
            for x in range(x0, x0 + 5):
                for z in range(z0, z0 + 5):
                    if not s.jardin[z - Z0, x - X0]:
                        continue
                    e = x in (x0, x0 + 4) or z in (z0, z0 + 4)
                    if e:
                        W.set(x, H, z, 'stone_bricks')
                        W.set(x, H + 1, z, 'stone_brick_slab')
                    elif x == x0 + 2 and z == z0 + 2:
                        W.set(x, H, z, 'grass_block')
                        W.set(x, H + 1, z, 'rose_bush[half=lower]')
                        W.set(x, H + 2, z, 'rose_bush[half=upper]')
                    else:
                        W.set(x, H, z, 'grass_block')
                        W.set(x, H + 1, z, HB[(i * 3 + j * 2 + (x - x0 > 2)) % 8])
    # cloture est et portillon
    for z in range(514, 546):
        x = 439
        if not s.jardin[z - Z0, x - X0] or 527 <= z <= 529:
            continue
        W.set(x, H, z, MUR)
        W.set(x, H + 1, z, MUR)
        W.set(x, H + 2, z, 'stone_brick_wall' if z % 6 else 'chiseled_stone_bricks')
        if z % 6 == 0:
            W.set(x, H + 3, z, 'lantern' if z % 12 == 0 else 'potted_oxeye_daisy')
        elif z % 6 in (2, 3):
            W.set(x, H + 2, z, ROSE)
        T[z - Z0, x - X0] = H
    for z in (526, 530):
        W.fill(439, H + 1, z, 439, H + 3, z, 'stone_bricks')
        W.set(439, H + 4, z, 'stone_brick_slab')
    W.set(432, H + 1, 543, 'beehive[facing=north]')
    W.set(434, H + 1, 543, 'beehive[facing=north]')
    C.puits(W, 436, 528, H) if False else None
    # allee vers la rue
    for z in range(527, 539):
        for x in range(440, 447):
            if (z <= 529 and x <= 444 or 442 <= x <= 444) and W.gi(x, int(T[z - Z0, x - X0]) + 2, z) == 0:
                y = int(T[z - Z0, x - X0])
                W.set(x, y, z, ('gravel', 'andesite', 'stone_bricks', 'gravel')[(x * 3 + z) % 4])
                W.set(x, y + 1, z, 'air')
                s.jardin[z - Z0, x - X0] = True
    # ================================================= terrasses de l'ouest
    NIV = [(551, 556, 88), (558, 563, 91), (565, 570, 94), (572, 577, 97)]
    nat = ('grass_block', 'dirt', 'coarse_dirt', 'air', 'rooted_dirt', 'andesite', 'stone',
        'mossy_cobblestone', 'cobblestone', 'short_grass', 'fern', 'poppy', 'oxeye_daisy', 'azure_bluet',
        'cornflower', 'gravel', 'moss_block', 'podzol')

    def dispo(x, z, y):
        g = int(T[z - Z0, x - X0])
        return all((W.nm(x, q, z) in nat or W.nm(x, q,
            z).endswith(('leaves', '_log', 'dandelion')) for q in range(min(g, y) - 1, max(g, y) + 8)))

    D = {}
    for z0, z1, y in NIV:
        for z in range(z0, z1 + 2):
            yy = y if z <= z1 else y + 3
            for x in range(339, 371):
                if dispo(x, z, yy):
                    D[x, z] = (yy, z > z1)
    for (x, z), (y, m) in D.items():
        # mur de soutenement + balustrade
        if m:
            niv(x, z, y, MUR)
            W.fill(x, y - 5, z, x, y, z, MUR)
            W.set(x, y + 1, z, 'stone_brick_wall' if x % 5 else 'chiseled_stone_bricks')
            W.set(x, y + 2, z, r.choice(('potted_poppy', 'potted_allium', 'potted_oxeye_daisy',
                'lantern'))) if x % 5 == 0 else None
        else:
            niv(x, z, y, 'grass_block')
    for (x, z), (y, m) in D.items():
        if m or (x, z + 1) not in D:
            continue
        # 0..5 depuis le bord nord
        b = z - [a for a, c, _ in NIV if a <= z <= c][0]
        t = [i for i, (a, c, _) in enumerate(NIV) if a <= z <= c][0]
        if b == 2:
            W.set(x, y, z, ALLEE)
        elif b == 3:
            W.set(x, y, z, ALLEE)
        # plate-bande sous le mur
        elif b in (4, 5):
            if b == 4:
                W.set(x, y, z, 'stone_bricks')
                W.set(x, y + 1, z, 'stone_brick_slab')
            else:
                fleur(x, y + 1, z, ('rose', 'bleu', 'rouge',
                    'violet')[(t + x // 6) % 4]) if x % 6 else boule(x, y + 1, z, 3)
        elif b == 0:
            fleur(x, y + 1, z, ('lavande', 'blanc', 'lavande', 'or')[t]) if r.random() < 0.85 else None
        elif r.random() < 0.5:
            W.set(x, y + 1, z, r.choice(('short_grass', 'oxeye_daisy', 'azure_bluet', 'short_grass',
                'dandelion')))
        if b == 5 and r.random() < 0.35 and (W.gi(x, y + 3, z) == 0):
            W.set(x, y + 3, z, ROSE if r.random() < 0.45 else 'oak_leaves' + LV)
    # vergers sur les terrasses 1 et 3, anneau de pierre
    for x in (344, 349, 360, 365):
        for z, y in ((552, 88), (566, 94)):
            if all(((x + i, z + j) in D for i in (-1, 0, 1) for j in (-1, 0,
                1) if z + j >= z - 1 and (x + i, z + j) in D or (i, j) == (0, 0))):
                W.set(x, y + 1, z, 'air')
                C.arbre(W, x, y + 1, z, 'fruit', r)
    # berceau de vigne sur la terrasse 2
    for x in range(341, 369):
        if (x, 560) not in D or (x, 562) not in D or 352 <= x <= 356:
            continue
        y = 91
        if x % 5 == 1:
            for z in (560, 561):
                W.fill(x, y + 1, z, x, y + 3, z, 'spruce_fence') if z == 560 else None
        W.set(x, y + 4, 560, 'stripped_spruce_log[axis=x]')
        for z in (559, 560, 561):
            if W.gi(x, y + 5, z) == 0 and r.random() < 0.7:
                W.set(x, y + 5, z, 'oak_leaves' + LV if r.random() < 0.7 else ROSE)
        if x % 2:
            W.set(x, y + 4, 561, 'stripped_spruce_log[axis=z]')
            W.set(x, y + 4, 559, 'stripped_spruce_log[axis=z]')
    # statue de la Vierge en haut, entre deux ifs
    if (361, 574) in D:
        W.set(361, 98, 574, 'chiseled_stone_bricks')
        statue(W, 361.5, 99, 574.5, 'north', 'polished_calcite', 'light_blue_wool', 'white_terracotta', 1.1,
            True)
        for i in (-2, 2):
            boule(361 + i, 98, 574, 3)
    for x in (345, 366):
        if (x, 574) in D:
            gazon([(x, 574), (x + 1, 574)], 98)
    # degres d'une terrasse a l'autre, puis jusqu'a la rue haute
    for z, y in ((557, 91), (564, 94), (571, 97)):
        marche(353, 355, z - 2, z, y - 2, 'south')
        for x in (352, 356):
            W.fill(x, y - 4, z - 2, x, y - 2, z, MUR)
            W.set(x, y - 1, z - 2, 'chiseled_stone_bricks')
            W.set(x, y - 1, z - 1, 'stone_bricks')
            W.set(x, y, z - 1, 'stone_brick_wall')
            W.set(x, y, z, 'stone_bricks')
            W.set(x, y, z - 2, 'lantern')
            W.set(x, y + 1, z, 'stone_brick_wall')
        for x in range(353, 356):
            W.fill(x, y + 1, z, x, y + 4, z, 'air')
    top = max((int(T[581 - Z0, x - X0]) for x in (353, 354, 355)))
    n = top - 97
    if n > 0:
        marche(353, 355, 578 - n + 1, 578, 98, 'south')
    # mur de cloture sur la rue haute, porte en arc
    for x in range(338, 371):
        z = 579
        g = int(T[z - Z0, x - X0])
        if any((W.solid(x, g + k, z) for k in (2, 3))):
            continue
        if 353 <= x <= 355:
            for q in (578, 579, 580):
                W.set(x, top, q, 'stone_bricks') if q > 578 else None
                W.fill(x, top + 1, q, x, top + 4, q, 'air')
            W.set(x, top + 4, z, 'stone_bricks')
            W.set(x, top + 5, z, 'stone_brick_slab')
            T[z - Z0, x - X0] = top
            if x != 354:
                W.set(x, top + 3, z, 'stone_brick_stairs[half=top,facing=%s]' % ('west' if x == 353
                    else 'east'))
        else:
            W.fill(x, g, z, x, g + 3, z, BRQ)
            W.set(x, g + 4, z, 'stone_brick_slab')
            if x in (352, 356):
                W.fill(x, g, z, x, top + 4, z, 'stone_bricks')
                W.set(x, top + 5, z, 'lantern')
            elif r.random() < 0.25:
                W.set(x, g + 4, z, ROSE)
    # grand degre du parterre a la premiere terrasse
    marche(339, 341, 544, 550, G + 1, 'south')
    for z in range(543, 551):
        y = max(G + 1, z - 544 + G + 2)
        W.fill(342, G, z, 342, y, z, MUR)
        W.set(342, y + 1, z, 'stone_brick_wall')
    W.set(342, G + 3, 543, 'lantern')
    # balustrade au-dessus de la loggia
    for x in range(343, 371):
        if (x, 551) in D:
            W.fill(x, 85, 550, x, 88, 550, MUR)
            W.set(x, 89, 550, 'stone_brick_wall' if x % 5 else 'chiseled_stone_bricks')
            W.set(x, 90, 550, 'air')
    s.sites += [('Berbie, parterre et fontaine', 377, G + 1, 528), ('Berbie, clos des simples', 432, H + 1,
        528), ('Berbie, terrasse haute', 354, 98, 574), ('Berbie, terrasse basse', 347, 89, 553)]


def gens(V):
    for x, y, z, a, p in ((360.5, 82, 516.5, 90, 'cleric'), (372.5, 82, 528.5, 270, 'librarian'),
        (395.5, 82, 528.5, 120, 'farmer'), (431.5, 85, 529.5, 40, 'farmer'), (358.5, 92, 559.5, 200,
        'farmer')):
        V.gens(x, y, z, a, p)
