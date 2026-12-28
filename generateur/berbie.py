"""Palais de la Berbie : donjon, ailes, chapelles, tribunal, salles."""
from kit import *
PEINT = ('red_terracotta', 'white_terracotta', 'red_terracotta', 'yellow_terracotta')
# niveau de la cour
CO = 90


def perron(W, x, z, d):
    """trois marches devant une tourelle d'escalier dont le seuil est a 93"""
    for k in (-1, 0, 1):
        W.fill(x + k, 91, z + d, x + k, 96, z + 4 * d, 'air')
        W.set(x + k, 91, z + d, 'smooth_sandstone')
        W.set(x + k, 92, z + d, 'smooth_sandstone_slab')
        W.set(x + k, 91, z + 2 * d, 'smooth_sandstone')
        W.set(x + k, 91, z + 3 * d, 'smooth_sandstone_slab')


def build(W, s):
    T = s.T
    AI = 91

    # nivellement : place d'armes (81), cour (90)
    def sol_(x0, z0, x1, z1, y, mat, haut=40):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                g = g_(s, x, z)
                W.fill(x, min(g, y) - 1, z, x, y - 1, z, 'dirt')
                W.set(x, y, z, mat)
                W.fill(x, y + 1, z, x, y + haut, z, 'air')

    for z in range(508, 552):
        a = 336 + (0 if z > 520 else 0)
        b = 425 if z >= 512 else 408
        sol_(a, z, b, z, 81, 'grass_block')
    pave = [('cobblestone', 5), ('andesite', 2), ('gravel', 1), ('mossy_cobblestone', 1), ('stone', 1)]
    sol_(394, 564, 440, 584, CO, pave)
    sol_(394, 584, 411, 598, CO, pave) if False else None

    # place d'armes : enceinte, chemin de ronde, tour de la riviere
    def courtine(pts, ytop, ep=2, merlon=1):
        for (ax, az), (bx, bz) in zip(pts, pts[1:]):
            n = int(max(abs(bx - ax), abs(bz - az)))
            for i in range(n + 1):
                x, z = (round(ax + (bx - ax) * i / n), round(az + (bz - az) * i / n))
                hor = abs(bx - ax) >= abs(bz - az)
                for e in range(ep + 1):
                    xx, zz = (x, z + e * merlon) if hor else (x + e * merlon, z)
                    W.fill(xx, min(g_(s, xx, zz), 78) - 2, zz, xx, ytop, zz, BRQ) if False else None
                    for y in range(min(g_(s, xx, zz), 80) - 2, ytop + 1):
                        W.set(xx, y, zz, BRQ)
                    W.fill(xx, ytop + 1, zz, xx, ytop + 4, zz, 'air')
                    if e == 0:
                        W.set(xx, ytop + 1, zz, BRQ)
                        if i % 4 < 2:
                            W.set(xx, ytop + 2, zz, BRQ)
                    elif e == ep:
                        W.set(xx, ytop, zz, BRQ)

    courtine([(336, 511), (368, 508), (408, 507)], 86)
    courtine([(408, 507), (428, 511)], 88)
    courtine([(334, 519), (334, 548), (336, 560)], 87)
    # contreforts sur la riviere
    for x in range(344, 408, 9):
        for z in range(504, 508):
            for y in range(g_(s, x, z) - 2, 85 - (508 - z) * 2):
                W.set(x, y, z, BRQ)
                W.set(x + 1, y, z, BRQ)
    cyl(W, s, 335.5, 517.5, 4.6, 92, fruit=1.2)
    cyl(W, s, 335.5, 517.5, 3.2, 92, 'air', y0=83)
    creneaux(W, anneau(335.5, 517.5, 4.6), 93)
    cone(W, 335.5, 517.5, 3.4, 94, 2.2)
    cyl(W, s, 335.5, 517.5, 3.4, 93, BRQ, y0=93, ri=2.4)
    W.fill(333, 83, 515, 337, 83, 519, 'terracotta')
    W.fill(334, 88, 515, 336, 88, 519, 'spruce_planks')
    W.fill(338, 84, 517, 341, 85, 517, 'air')
    W.set(339, 84, 517, 'dark_oak_door[facing=west,half=lower]')
    W.set(339, 85, 517, 'dark_oak_door[facing=west,half=upper]')
    for y in range(84, 90):
        W.set(335, y, 519, 'ladder[facing=north]')
    for x, z, n in ((331, 517, (1, 0)), (335, 513, (0, 1))):
        archere(W, x, z, n, 2, 85)
        archere(W, x, z, n, 2, 90, 2)
    W.set(334, 84, 515, 'barrel[facing=up]')
    W.set(336, 84, 515, 'hay_block')
    W.set(335, 87, 516, 'lantern[hanging=true]')
    # escaliers vers le chemin de ronde
    for x0, z0 in ((341, 518),):
        pass
    for k in range(5):
        W.set(337 + k * 1, 82 + k, 514, 'stone_brick_stairs[facing=east]')
        W.fill(337 + k, 82, 514, 337 + k, 81 + k, 514, 'stone_bricks')
        W.set(337, 82 + k, 524 + k, 'stone_brick_stairs[facing=south]')
        W.fill(337, 82, 524 + k, 337, 81 + k, 524 + k, 'stone_bricks')
    W.fill(342, 82, 513, 342, 86, 514, BRQ)
    W.fill(337, 82, 529, 337, 86, 529, BRQ)
    for q in range(338, 343):
        W.fill(q, 87, 513, q, 88, 513, 'air')
    # mur de soutenement au sud-ouest
    for x in range(336, 372):
        for z in (549, 550):
            g = g_(s, x, z)
            for y in range(79, max(g, 83) + 2):
                W.set(x, y, z, BRQ)
        if x % 3:
            W.set(x, max(g_(s, x, 550), 83) + 2, 550, 'brick_wall')
    pavillon(W, s)
    # tour Sainte-Catherine (donjon) x371..396 z545..560
    top = 131
    bloc(W, s, 371, 545, 396, 560, top - 1)
    for cx, cz, r in ((372.5, 546.5, 4.6), (372.5, 558.5, 4.6), (395.5, 547.5, 5.2)):
        cyl(W, s, cx, cz, r, top - 1, fruit=0.9)
    # masse de liaison et tourelle d'escalier
    bloc(W, s, 392, 560, 398, 566, 124)
    # tour Saint-Michel x372..393 z561..577
    bloc(W, s, 373, 561, 392, 577, 125)
    for cx, cz, r in ((374.0, 576.0, 4.2), (391.8, 576.2, 4.6), (374.0, 563.0, 3.6), (393.0, 564.5, 2.6)):
        cyl(W, s, cx, cz, r, 125, fruit=0.7)
    cyl(W, s, 393.6, 570.3, 1.9, 125)
    # aile nord x397..440 z551..565
    bloc(W, s, 397, 551, 440, 565, 113)
    for x in range(402, 436, 7):
        cyl(W, s, x + 0.5, 551.0, 2.6, 109, fruit=0.8)
        for u in range(x - 2, x + 4):
            for v in range(548, 551):
                if W.solid(u, 109, v):
                    W.set(u, 110, v, W.pick(TUILE) + '[type=bottom]')
    cyl(W, s, 441.0, 552.5, 5.2, 118, fruit=0.8)
    # tourelles rondes sur cour de l'aile nord
    for x in (405.5, 420.5):
        cyl(W, s, x, 566.4, 2.5, 112, y0=CO - 2)
        cone(W, x, 566.4, 3.2, 113, 0.6, False)
    # courtine est, batiment sud-est (aula, turris), courtine sud, porte
    bloc(W, s, 438, 558, 440, 584, 105)
    bloc(W, s, 411, 583, 441, 595, 117)
    for cx, cz in ((440.5, 584.5), (440.5, 594.5)):
        cyl(W, s, cx, cz, 3.4, 119, fruit=0.6)
    bloc(W, s, 393, 583, 411, 592, 106)
    bloc(W, s, 392, 577, 400, 592, 108)
    # =========== interieurs
    MU = 'white_terracotta'
    # escalier : tourelle octogonale dans l'angle de la cour (395,568), 91 -> 123
    for x in range(391, 400):
        for z in range(564, 573):
            q = max(abs(x - 395), abs(z - 568), (abs(x - 395) + abs(z - 568)) * 0.72)
            if q <= 3.05:
                for y in range(CO - 1, 127):
                    W.set(x, y, z, BRQ)
    cone(W, 395.5, 568.5, 3.9, 127, 1.5)
    spiral(W, 395, 568, AI, 8, 'smooth_sandstone', start='north', core='mushroom_stem')
    perron(W, 395, 571, 1)
    AI += 2
    W.fill(395, AI, 570, 395, AI + 1, 571, 'air')
    porte(W, 395, 571, (0, -1), 2, AI)
    for y, z in ((AI + 2, 571),):
        for k in (-1, 0, 1):
            W.set(395 + k, AI + 2, 571, 'mushroom_stem')
        for k in (-1, 1):
            W.set(395 + k, AI, 571, 'mushroom_stem')
            W.set(395 + k, AI + 1, 571, 'mushroom_stem')
        for sg in (-1, 1):
            W.beam((395.5 + sg * 1.2, AI + 2.2, 572.1), (395.5, AI + 4.2, 572.1), 0.2, 0.2, 'mushroom_stem',
                (0, 0, 1))
    AI -= 2
    for q in range(5):
        y = AI + 6 + q * 6
        W.set(395, y, 571, 'glass_pane')
        W.set(395, y + 1, 571, 'mushroom_stem')
        W.set(395, y - 1, 571, 'mushroom_stem')
    NIV = [91, 99, 107, 115, 123]
    for L in NIV:
        zf = 561 if L >= 91 else 561
        W.fill(395, L, 555, 395, L + 1, 566, 'air')
        W.fill(395, L - 1, 555, 395, L - 1, 566, 'smooth_sandstone')
        W.set(395, L + 1, 561, 'air')
        W.fill(393, L, 555, 395, L + 1, 555, 'air')
        if L < 123:
            W.fill(391, L, 566, 395, L + 1, 566, 'air')
            W.set(392, L, 566, 'dark_oak_door[facing=west,half=lower]')
            W.set(392, L + 1, 566, 'dark_oak_door[facing=west,half=upper]')
        if L <= 107:
            W.fill(395, L, 564, 399, L + 1, 564, 'air')
            W.set(397, L, 564, 'dark_oak_door[facing=east,half=lower]')
            W.set(397, L + 1, 564, 'dark_oak_door[facing=east,half=upper]')
        W.set(394, L, 555, 'dark_oak_door[facing=west,half=lower]')
        W.set(394, L + 1, 555, 'dark_oak_door[facing=west,half=upper]')
        lum(W, 395, L + 1, 559, 10)
    # tour Sainte-Catherine : 5 salles superposees (murs de 4 m)
    a, b, c, d = (375, 392, 549, 556)
    for i, L in enumerate(NIV):
        salle(W, a, c, b, d, L, 7, ('stone_bricks', 'terracotta', carreaux, 'polished_granite',
            'spruce_planks')[i], 'ogive' if i < 4 else None, 2, 1, MU if i else 'bricks',
            mur=PEINT if i in (1, 2) else None)
        for x in (379, 388):
            if i == 0:
                archere(W, x, 543, (0, 1), 6, L + 2)
            else:
                baie(W, x, 545, (0, 1), 4, L + 1, 4 if i < 4 else 3, 1 if i == 1 else 3, siege=True)
        baie(W, 371, 552, (1, 0), 4, L + 1, 3, 1) if i else None
        for x in (379, 388):
            pend(W, x, 552, L)
        eclaire(W, a, c, b, d, L + 1)
    # cellier du donjon, reserves de siege
    L = 91
    for x in range(a, b, 2):
        W.set(x, L, d, 'barrel[facing=north]')
        W.set(x + 1, L, d, 'barrel[facing=north]')
        W.set(x, L + 1, d, 'barrel[facing=north]') if x % 4 else None
    for x in (a, a + 1):
        for z in (c, c + 1):
            W.set(x, L, z, 'hay_block')
            W.set(x, L + 1, z, 'hay_block') if z == c else None
    W.set(383, L, c, 'water_cauldron[level=3]')
    W.set(385, L, c, 'decorated_pot')
    W.set(386, L, c, 'decorated_pot')
    # tresor et chartrier
    L = 99
    for x in range(a, b + 1):
        if x in (378, 379, 380, 387, 388, 389):
            continue
        W.fill(x, L, d, x, L + 2, d, 'bookshelf')
        if x % 3 == 0:
            W.set(x, L, c, 'chest[facing=south]')
    longue_table(W, 380, 386, 552, L, nappe=None)
    W.set(383, L + 1, 552, 'lectern[facing=south]') if False else None
    for z in (551, 553):
        W.disp('gold_block', (376, L + 0.4, z + 0.5), (0.5, 0.35, 0.5), view=0.4)
    # chambre haute de l'eveque
    L = 107
    cheminee(W, a, 552, (1, 0), L, 6, 3)
    lit_dais(W, 390, 550, 'north', L, 'red') if False else lit_dais(W, 390, c + 1, 'north', L, 'red')
    W.set(386, L, c, 'chest[facing=south]')
    W.set(385, L, c, 'chest[facing=south]')
    W.set(383, L, d, 'lectern[facing=north]')
    W.fill(376, L, d, 378, L + 1, d, 'bookshelf')
    for x, cl in ((384.5, 'red_wool'), (379, 'blue_wool')):
        tenture(W, x, L + 3.0, d + 0.94, 'north', 4.4, 3, cl)
    for z in (551, 553):
        W.set(379, L, z, 'dark_oak_stairs[facing=east]')
    W.set(381, L, 552, 'spruce_fence')
    W.set(381, L + 1, 552, 'red_carpet')
    # salle d'armes
    L = 115
    for x in range(a + 1, b, 2):
        e = W.ent({'id': 'minecraft:armor_stand', 'Pos': [Do(x + 0.5), Do(L), Do(d + 0.5)],
            'Rotation': [180.0, 0.0], 'NoBasePlate': By(1), 'ShowArms': By(1), 'Invulnerable': By(1),
            'equipment': {'chest': {'id': 'minecraft:chainmail_chestplate', 'count': 1},
            'head': {'id': 'minecraft:iron_helmet', 'count': 1},
            'legs': {'id': 'minecraft:chainmail_leggings', 'count': 1},
            'mainhand': {'id': 'minecraft:iron_sword', 'count': 1}},
            'Tags': ['albi']}) if x % 4 == 0 else None
    for x in range(a, b + 1, 3):
        W.set(x, L, c, 'barrel[facing=up]')
        W.set(x, L + 1, c, 'target' if x % 2 else 'air')
    W.set(383, L, 552, 'anvil')
    W.set(384, L, 552, 'smithing_table')
    W.set(381, L, 552, 'grindstone[face=floor]')
    # corps de garde sous la terrasse
    L = 123
    for x in (377, 381, 385):
        lit_ = [W.set(x, L, c, 'brown_bed[part=head,facing=north]'), W.set(x, L, c + 1,
            'brown_bed[part=foot,facing=north]')]
    longue_table(W, 378, 382, 555, L, nappe=None, bancs=False)
    # montee a la terrasse
    for k in range(8):
        x = 391 - k
        W.set(x, L + k, d, 'spruce_stairs[facing=west]')
        W.fill(x, L + k + 1, d, x, min(L + k + 3, top), d, 'air')
        for q in range(0, k):
            W.set(x, L + q, d, 'spruce_planks')
    W.fill(384, top, d, 391, top + 1, d, 'air')
    per = []
    for x in range(364, 404):
        for z in range(538, 566):
            if W.solid(x, top - 1, z) and z <= 561 and W.air(x, top,
                z) and any((not W.solid(x + i, top - 1, z + j) for i, j in ((1, 0), (-1, 0), (0, 1),
                (0, -1)))):
                per.append((x, z))
    # encorbellement, machicoulis et merlons
    cx, cz = (383.5, 552.5)
    for x, z in per:
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            u, v = (x + i, z + j)
            if W.gi(u, top - 1, v) == 0 and v <= 561:
                W.set(u, top - 1, v, 'brick_stairs[half=top,facing=%s]' % {(1, 0): 'west', (-1, 0): 'east',
                    (0, 1): 'north', (0, -1): 'south'}[i, j])
                W.set(u, top, v, BRQ)
                if (u + v) % 4 < 2:
                    W.set(u, top + 1, v, BRQ)
                    W.set(u, top + 2, v, 'granite_slab')
                else:
                    W.set(u, top + 1, v, 'brick_slab')
    for x in range(366, 403):
        for z in range(540, 561):
            if W.solid(x, top - 1, z) and W.gi(x, top, z) == 0 and (not (384 <= x <= 391 and z == d)):
                W.set(x, top - 1, z, 'polished_granite')
    # guerite et mat de banniere
    W.disp('dark_oak_log', (377, top + 5, 552.5), (0.2, 10, 0.2), view=1.5)
    W.disp('red_wool', (379.3, top + 8.6, 552.5), (4.4, 2.2, 0.06), view=1.5)
    W.disp('gold_block', (379.3, top + 8.6, 552.5), (0.6, 1.6, 0.1), view=1.5)
    W.disp('gold_block', (379.3, top + 8.9, 552.5), (1.6, 0.4, 0.1), view=1.5)
    # tour Saint-Michel : tribunal, salle d'audience, chapelle, garde
    a, b, c, d = (376, 390, 564, 573)
    # geoles
    salle(W, a, c, b, d, 83, 6, 'cobblestone', 'berceau', 1, 1, 'stone_bricks')
    for x in (379, 383, 387):
        W.fill(x, 83, 569, x, 87, 573, 'stone_bricks')
    W.fill(376, 83, 569, 390, 87, 569, 'stone_bricks')
    for x in (377, 381, 385, 389):
        W.set(x, 83, 569, 'iron_door[facing=south,half=lower]')
        W.set(x, 84, 569, 'iron_door[facing=south,half=upper]')
        W.set(x, 83, 573, 'hay_block')
        W.set(x + (1 if x < 389 else -1), 83, 572, 'cobweb') if x % 2 else None
        W.set(x, 85, 573, 'iron_bars')
        W.set(x + (1 if x < 389 else -1), 83, 569, 'stone_bricks')
        W.set(x, 85, 568, 'stone_button[face=wall,facing=north]') if False else W.set(x + (1 if x < 389
            else -1), 84, 568, 'lever[face=wall,facing=north]')
    W.set(383, 86, 566, 'lantern[hanging=true]') if W.solid(383, 87, 566) else W.set(383, 83, 566,
        'lantern')
    eclaire(W, a, c, b, 568, 84, 5, 8)
    for y in range(83, 91):
        W.set(a, y, c, 'ladder[facing=south]')
    # tribunal de l'Officialite
    salle(W, a, c, b, d, 91, 7, carreaux, 'ogive', 2, 1, MU, mur=PEINT)
    W.set(a, 90, c, 'spruce_trapdoor[facing=south,half=top,open=false]')
    for x in range(379, 388):
        W.set(x, 91, 573, 'dark_oak_planks')
        W.set(x, 91, 572, 'dark_oak_slab')
    for x in (381, 383, 385):
        W.set(x, 92, 573, 'dark_oak_stairs[facing=south]')
        W.fill(x, 93, 573, x, 94, 573, 'dark_oak_planks')
    W.disp('gold_block', (383.5, 96, 573.95), (0.2, 1.6, 0.08), view=0.5)
    W.disp('gold_block', (383.5, 96.3, 573.95), (1.0, 0.2, 0.08), view=0.5)
    for x in range(380, 388):
        W.set(x, 91, 570, 'dark_oak_fence') if x not in (383, 384) else None
    for x in range(379, 389, 2):
        for z in (566, 568):
            W.set(x, 91, z, 'spruce_stairs[facing=north]')
    W.set(378, 91, 571, 'lectern[facing=north]')
    W.set(389, 91, 571, 'lectern[facing=north]')
    # grande salle d'audience
    salle(W, a, c, b, d, 99, 7, carreaux, 'ogive', 2, 1, MU, mur=PEINT)
    cheminee(W, a, 568, (1, 0), 99, 6, 3)
    for z in range(566, 572):
        W.set(b, 99, z, 'dark_oak_slab')
    W.set(b, 100, 568, 'dark_oak_stairs[facing=east]')
    W.set(b, 100, 569, 'dark_oak_stairs[facing=east]')
    tenture(W, b + 0.94, 102.4, 569, 'west', 3.4, 3.4, 'red_wool')
    longue_table(W, 380, 386, 569, 99, nappe='red_carpet')
    tenture(W, 380, 102.6, 563.06 + 1, 'south', 4, 2.6, 'blue_wool')
    for x in (379, 386):
        baie(W, x, 577, (0, -1), 4, 100, 5, 3, siege=True)
        baie(W, x, 577, (0, -1), 4, 92, 4, 3)
    # chapelle Saint-Michel
    salle(W, a, c, b, d, 107, 7, carreaux, 'ogive', 3, 1, 'light_blue_terracotta', rib='smooth_sandstone',
        mur=('red_terracotta', 'white_terracotta', 'lapis_block', 'gold_block'))
    autel(W, a + 1, 107, 569, 'east', ('red_terracotta', 'blue_terracotta', 'lapis_block', 'red_terracotta',
        'red_wool'))
    statue(W, a + 0.6, 110.2, 569.5, 'east', 'gold_block', 'red_wool', 'white_terracotta', 1.0, True)
    for x in range(382, 389, 2):
        for z in (566, 567, 571, 572):
            W.set(x, 107, z, 'dark_oak_stairs[facing=west]') if z != 566 or x < 388 else None
    for x in (379, 386):
        baie(W, x, 577, (0, -1), 4, 108, 5, 3, 'blue_stained_glass_pane')
    baie(W, 373, 569, (1, 0), 3, 111, 2, 1, 'red_stained_glass_pane') if False else None
    # salle de guet
    salle(W, a, c, b, d, 115, 9, 'spruce_planks', None)
    for x in range(377, 391, 3):
        archere(W, x, 577, (0, -1), 4, 117, 2)
    for x in (378, 382, 386):
        W.set(x, 115, c, 'gray_bed[part=head,facing=north]')
        W.set(x, 115, c + 1, 'gray_bed[part=foot,facing=north]')
    longue_table(W, 379, 383, 570, 115, nappe=None)
    W.set(389, 115, 573, 'chest[facing=west]')
    W.set(388, 115, 573, 'barrel[facing=up]')
    for i, L in enumerate((91, 99, 107, 115)):
        for x in (379, 387):
            pend(W, x, 568, L)
        eclaire(W, a, c, b, d, L + 1)
        if i:
            baie(W, 393, 574, (-1, 0), 3, L + 1, 3, 1)
    # toit bas de tuiles debordant sur les tours rondes
    for x in range(366, 400):
        for z in range(560, 584):
            if z <= 561 and x < 397:
                continue
            ins = W.solid(x, 125, z)
            if ins or (W.gi(x, 125, z) == 0 and any((W.solid(x + i, 125, z + j) for i in (-1, 0,
                1) for j in (-1, 0, 1))) and (z > 561) and (W.gi(x, 126, z) == 0)):
                if abs(x - 395) <= 3 and abs(z - 568) <= 3:
                    continue
                k = min(x - 369, 396 - x, z - 558, 581 - z)
                h = 126 + max(0, k) * 0.35
                f = math.floor(h * 2) / 2
                W.set(x, int(f), z, W.pick(TUILE) + ('[type=bottom]' if f % 1 == 0 else '[type=double]'))
                if ins:
                    W.fill(x, 126, z, x, int(f) - 1, z, 'bricks') if f >= 127 else None
    # aile nord : celliers et cuisine (91), grande salle et logis (99), galerie d'Amboise (107)
    a, b, c, d = (399, 437, 554, 562)
    W.fill(397, 91, 551, 440, 113, 565, [('bricks', 9), ('granite', 1)]) if False else None
    # cuisine
    salle(W, 399, c, 411, d, 91, 7, 'stone_bricks', 'ogive', 2, 1, 'bricks')
    cheminee(W, 405, c, (0, 1), 91, 6, 5, conduit=121)
    longue_table(W, 403, 407, 560, 91, nappe=None, bancs=False)
    for x, q in ((399, 'smoker[facing=south,lit=true]'), (400, 'water_cauldron[level=3]'),
        (401, 'barrel[facing=up]'), (409, 'barrel[facing=south]'), (410, 'barrel[facing=south]'),
        (411, 'crafting_table')):
        W.set(x, 91, c, q)
    W.set(410, 92, c, 'barrel[facing=south]')
    W.fill(411, 91, 558, 411, 92, 560, 'spruce_planks')
    W.set(411, 93, 559, 'decorated_pot[facing=west]')
    # cellier a vin et pastel
    salle(W, 414, c, 426, d, 91, 7, 'cobblestone', 'ogive', 2, 1, 'bricks')
    for x in range(414, 427, 1):
        if x in (419, 420):
            continue
        W.set(x, 91, c, 'barrel[facing=south]')
        W.set(x, 92, c, 'barrel[facing=south]') if x % 3 else None
    porte(W, 412, 558, (1, 0), 2, 91)
    # passage vers la place d'armes
    salle(W, 429, c, 437, d, 91, 7, 'stone_bricks', 'ogive', 1, 1, 'bricks')
    porte(W, 427, 558, (1, 0), 2, 91)
    # escalier 91 -> 82
    for k in range(9):
        x = 436 - k
        W.set(x, 90 - k, 555, 'stone_brick_stairs[facing=east]')
        W.fill(x, 91 - k, 554, x, 94 - k if k > 2 else 97, 555, 'air')
        W.set(x, 90 - k, 554, 'stone_brick_stairs[facing=east]')
        W.set(x, 89 - k, 554, 'stone_bricks')
        W.set(x, 89 - k, 555, 'stone_bricks')
    W.fill(426, 82, 553, 427, 84, 555, 'air')
    W.fill(426, 81, 544, 427, 81, 555, 'stone_bricks')
    W.fill(426, 82, 546, 427, 84, 553, 'air')
    for q in range(429, 437):
        W.set(q, 91, 556, 'stone_brick_wall')
    for z in range(545, 550):
        W.fill(425, 82, z, 428, 85, z, 'air')
    W.fill(424, 81, 540, 429, 81, 548, 'gravel')
    for x in (401, 408, 416, 423, 433):
        porte(W, x, 565, (0, -1), 3, 91) if x in (408, 423, 433) else baie(W, x, 565, (0, -1), 3, 92, 3, 1)
    # grande salle
    salle(W, 399, c, 419, d, 99, 7, carreaux, None, poutre='dark_oak', mur=PEINT)
    cheminee(W, 409, c, (0, 1), 99, 6, 5, conduit=121)
    longue_table(W, 403, 415, 558, 99)
    W.fill(419, 99, 556, 419, 99, 560, 'dark_oak_slab')
    W.set(419, 100, 558, 'dark_oak_stairs[facing=east]')
    for x, cl in ((402.5, 'blue_wool'), (416, 'red_wool')):
        tenture(W, x, 102.2, 554.06, 'south', 4, 3, cl)
    # chambre de parement
    salle(W, 422, c, 430, d, 99, 7, 'polished_granite', None, poutre='oak', mur=PEINT)
    cheminee(W, 426, c, (0, 1), 99, 6, 3, conduit=121)
    lit_dais(W, 429, 559, 'east', 99, 'blue') if False else lit_dais(W, 422 + 1, 561, 'south', 99, 'blue')
    W.set(430, 99, 556, 'chest[facing=west]')
    W.set(430, 99, 557, 'chest[facing=west]')
    W.set(430, 99, 559, 'lectern[facing=west]')
    tenture(W, 430.94, 102.2, 560, 'west', 3, 3, 'green_wool')
    # etude, bibliotheque de l'eveque
    salle(W, 433, c, 437, d, 99, 7, 'terracotta', None, poutre='oak', mur=PEINT)
    for z in range(c, d + 1):
        W.fill(437, 99, z, 437, 102, z, 'bookshelf') if z not in (558,) else None
    W.set(434, 99, c, 'lectern[facing=south]')
    W.set(435, 99, d, 'dark_oak_stairs[facing=south]')
    W.set(433, 99, 561, 'cartography_table')
    porte(W, 420, 560, (1, 0), 2, 99)
    porte(W, 431, 560, (1, 0), 2, 99)
    for x in (402, 408, 415, 425, 435):
        baie(W, x, 565, (0, -1), 3, 100, 4, 3, siege=False)
    for x in (405, 412, 419, 426, 433):
        baie(W, x - 0, 551, (0, 1), 3, 100, 4, 1)
    # galerie d'Amboise
    salle(W, 399, c, 437, d, 107, 7, lambda i, j: 'polished_andesite' if (i + j) % 2 else 'terracotta',
        None, poutre='dark_oak')
    for x in range(399, 438):
        W.set(x, 113, 558, 'lapis_block' if x % 2 else 'gold_block')
        if x % 4 == 0:
            for z in (553, 563):
                W.fill(x, 109, z - 1 if z < 558 else z, x, 111, z if z < 558 else z + 2, 'air')
                W.set(x, 109, 551 if z < 558 else 565, 'mushroom_stem')
                W.set(x, 110, 551 if z < 558 else 565, 'glass_pane')
                W.set(x, 111, 551 if z < 558 else 565, 'glass_pane')
        if x % 8 == 2:
            W.set(x, 107, d, 'spruce_stairs[facing=south]')
            W.set(x, 107, c, 'spruce_stairs[facing=north]')
    for x in range(403, 436, 8):
        tenture(W, x + 0.5, 110, 562.94, 'north', 2.4, 2.4, ('red_wool', 'green_wool', 'blue_wool')[x % 3])
    for L in (91, 99, 107):
        for x in range(402, 438, 8):
            pend(W, x, 558 if L < 107 else 557, L)
        eclaire(W, 399, c, 437, d, L + 1)
    # du palier de la vis a la grande salle et a la galerie
    for L in (99, 107):
        W.fill(399, L, 563, 399, L + 1, 564, 'air')
    toit(W, 397, 551, 440, 565, 114, 'x')
    # tour nord-est
    cyl(W, s, 441.0, 552.5, 3.2, 117, 'air', y0=91)
    for L in (91, 99, 107):
        for x in range(438, 445):
            for z in range(549, 557):
                if math.hypot(x + 0.5 - 441, z + 0.5 - 552.5) < 3.2:
                    W.set(x, L - 1, z, 'spruce_planks')
        lum(W, 441, L + 1, 552)
        W.set(442, L, 554, 'barrel[facing=up]')
        if L > 91:
            W.fill(436, L, 556, 440, L + 1, 556, 'air') if False else None
    for L in (91, 99, 107):
        W.fill(437, L, 555, 440, L + 1, 555, 'air')
    for y in range(91, 118):
        W.set(443, y, 552, 'ladder[facing=west]')
    for L in (94, 102, 110):
        archere(W, 445, 552, (-1, 0), 2, L)
        archere(W, 441, 547, (0, 1), 2, L)
    W.fill(438, 117, 549, 443, 117, 556, 'air') if False else None
    creneaux(W, anneau(441.0, 552.5, 5.2), 119)
    cyl(W, s, 441.0, 552.5, 3.2, 118, 'spruce_planks', y0=118)
    W.set(443, 118, 552, 'ladder[facing=west]')
    cyl(W, s, 441.0, 552.5, 3.0, 121, 'air', y0=119)
    for a_, b_ in ((438, 549), (443, 549), (438, 555), (443, 555)):
        W.fill(a_, 119, b_, a_, 122, b_, 'dark_oak_fence') if W.air(a_, 119, b_) else None
    cone(W, 441.0, 552.5, 5.4, 123, 1.1)
    # courtine est + galerie de bois et ecurie
    for z in range(558, 584):
        W.set(440, 106, z, BRQ)
        W.set(440, 107, z, BRQ) if z % 4 < 2 else None
    for z in range(566, 583):
        for x in range(434, 438):
            W.set(x, 96 if x > 435 else 95, z,
                W.pick(TUILE) + ('[type=bottom]' if x % 2 == 0 else '[type=top]'))
            W.fill(x, 91, z, x, 94, z, 'air')
        if z % 4 == 2:
            W.fill(434, 91, z, 434, 94, z, 'dark_oak_log')
            W.set(435, 91, z, 'spruce_fence')
            W.set(436, 91, z, 'spruce_fence')
        elif z % 4 == 0:
            W.set(437, 91, z, 'hay_block')
            W.set(436, 91, z, 'water_cauldron[level=3]') if z % 8 == 0 else None
    # puits de la cour
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            if i or j:
                W.set(413 + i, 91, 574 + j, 'mushroom_stem')
            else:
                W.fill(413, 82, 574, 413, 88, 574, 'water')
                W.fill(413, 89, 574, 413, 91, 574, 'air')
    for j in (-1, 1):
        W.fill(413, 92, 574 + j, 413, 93, 574 + j, 'dark_oak_fence')
    W.fill(413, 94, 573, 413, 94, 575, 'dark_oak_log[axis=z]')
    W.set(413, 93, 574, 'iron_chain[axis=y]')
    # batiment sud-est : chapelle Notre-Dame (rdc), aula (etage) ; turris a l'ouest
    salle(W, 425, 586, 437, 592, 91, 8, carreaux, 'ogive', 3, 1, 'blue_terracotta', rib='gold_block',
        mur=('red_terracotta', 'smooth_sandstone', 'lapis_block', 'gold_block'))
    autel(W, 436, 91, 589, 'west', ('blue_terracotta', 'lapis_block', 'red_terracotta', 'lapis_block',
        'blue_wool'))
    statue(W, 437.4, 94.2, 589.5, 'west', 'blue_wool', 'white_wool', 'white_terracotta', 1.05, True)
    for x in (427, 429, 431):
        for z in (587, 591):
            W.set(x, 91, z, 'dark_oak_stairs[facing=east]')
    for x in (427, 431, 435):
        baie(W, x, 595, (0, -1), 3, 93, 4, 1, 'blue_stained_glass_pane')
    porte(W, 426, 583, (0, 1), 3, 91)
    W.set(425, 91, 592, 'cauldron')
    salle(W, 425, 586, 437, 592, 107, 9, carreaux, None, poutre='dark_oak', mur=PEINT)
    salle(W, 425, 586, 437, 592, 100, 6, 'spruce_planks', None, poutre='oak')
    for x in (427, 431, 435):
        baie(W, x, 595, (0, -1), 3, 108, 5, 3, siege=True)
        baie(W, x, 595, (0, -1), 3, 101, 3, 1)
    for x in (429, 433):
        baie(W, x, 583, (0, 1), 3, 108, 5, 3)
    baie(W, 441, 589, (-1, 0), 4, 108, 5, 3)
    longue_table(W, 429, 434, 589, 107, nappe='red_carpet')
    W.set(437, 107, 589, 'dark_oak_stairs[facing=east]')
    tenture(W, 427, 111, 586.06, 'south', 3, 3, 'red_wool')
    for x in range(426, 437, 2):
        W.set(x, 100, 592, 'chest[facing=north]' if x % 4 else 'barrel[facing=up]')
    W.set(431, 100, 588, 'spruce_fence')
    W.set(431, 101, 588, 'brown_carpet')
    W.set(430, 100, 588, 'spruce_stairs[facing=west]')

    # turris (6,18 x 5,45 m) et son pavement a 49 compartiments
    def pav49(i, j):
        if i % 2 == 0 and j % 2 == 0:
            return ('brown_glazed_terracotta', 'yellow_glazed_terracotta', 'green_glazed_terracotta',
                'polished_blackstone')[(i // 2 + j // 2) % 4]
        return 'yellow_terracotta' if (i + j) % 2 else 'brown_terracotta'

    for i, (L, h) in enumerate(((91, 7), (99, 7), (107, 7), (115, 7))):
        salle(W, 415, 587, 420, 591, L, h, ('stone_bricks', 'terracotta', pav49,
            'spruce_planks')[i] if i != 2 else pav49, 'ogive' if i in (0, 2) else None, 1, 1, MU,
            mur=PEINT if i else None)
    bloc(W, s, 412, 584, 423, 594, 125, y0=118)
    W.fill(415, 118, 587, 420, 121, 591, 'air')
    lit_dais(W, 415, 590, 'south', 99, 'green') if False else None
    W.set(415, 99, 587, 'chest[facing=south]')
    W.set(420, 99, 591, 'bookshelf')
    W.set(420, 100, 591, 'bookshelf')
    W.set(419, 99, 591, 'lectern[facing=north]')
    W.set(415, 107, 591, 'dark_oak_stairs[facing=south]')
    W.set(420, 107, 587, 'chest[facing=west]')
    tenture(W, 417.5, 111, 591.94, 'north', 3, 2.6, 'blue_wool')
    W.set(415, 115, 587, 'gray_bed[part=head,facing=north]')
    W.set(415, 115, 588, 'gray_bed[part=foot,facing=north]')
    for L in (99, 107, 115):
        baie(W, 417, 595, (0, -1), 4, L + 1, 3, 1 if L != 107 else 3)
    # galerie-escalier entre turris et aula (vis nord)
    for x in range(420, 428):
        for z in range(578, 585):
            if math.hypot(x + 0.5 - 423.5, z + 0.5 - 581.5) <= 3.3:
                for y in range(CO - 1, 119):
                    W.set(x, y, z, BRQ)
    cone(W, 423.5, 581.5, 3.9, 119, 1.1)
    spiral(W, 423, 581, AI, 6, 'stone_brick', start='south')
    perron(W, 423, 578, -1)
    W.fill(423, 93, 578, 423, 94, 579, 'air')
    porte(W, 423, 578, (0, 1), 2, 93)
    W.fill(423, 91, 583, 423, 92, 583, 'air') if False else None
    # couloir z=584 : est vers l'aula, ouest vers la turris
    for L in (91, 99, 107, 115):
        W.fill(423, L, 583, 423, L + 1, 584, 'air')
        W.fill(420, L, 585, 423, L + 1, 585, 'air')
        W.fill(423, L, 584, 423, L + 1, 585, 'air')
        W.fill(420, L, 585, 420, L + 1, 586, 'air')
        if L in (99, 107):
            W.fill(423, L, 585, 425, L + 1, 585, 'air')
            W.fill(425, L, 585, 425, L + 1, 586, 'air')
        if L == 99:
            W.set(424, L, 585, 'stone_brick_stairs[facing=east]')
            W.set(425, 99, 585, 'stone_bricks')
            W.set(425, 99, 586, 'spruce_planks')
            W.fill(425, 100, 585, 425, 102, 586, 'air')
            W.set(424, 101, 585, 'air')
        if L >= 107:
            W.fill(419, L, 586, 420, L + 1, 587, 'air')
        W.set(422, L, 585, 'dark_oak_door[facing=west,half=lower]')
        W.set(422, L + 1, 585, 'dark_oak_door[facing=west,half=upper]')
    for L in (91, 99, 107, 115):
        lum(W, 423, L + 1, 584, 10)
        pend(W, 418, 589, L)
        eclaire(W, 415, 587, 420, 591, L + 1)
    for L in (91, 100, 107):
        pend(W, 428, 589, L)
        pend(W, 433, 589, L)
        eclaire(W, 425, 586, 437, 592, L + 1)
    toit(W, 424, 583, 441, 595, 118, 'x')
    creneaux(W, perim(412, 584, 423, 594), 126)
    W.fill(413, 125, 585, 422, 125, 593, 'polished_granite')
    toit(W, 414, 586, 421, 592, 127, 'x', deb=0)
    for y in range(115, 126):
        W.set(420, y, 587, 'ladder[facing=west]')
    W.set(421, 121, 587, 'bricks')
    for x in range(414, 422):
        for z in range(586, 593):
            if x in (414, 421) and z in (586, 592):
                W.set(x, 126, z, 'dark_oak_fence')
    # courtine sud : porte fortifiee, galerie
    for z in range(583, 593):
        for x in range(402, 406):
            hh = 6 if x in (403, 404) else 5
            W.fill(x, 91, z, x, 90 + hh, z, 'air')
            W.set(x, 90, z, pave)
        for x in (401, 406):
            W.fill(x, 91, z, x, 94, z, 'mushroom_stem') if z in (583, 592, 588) else None
    for x in range(402, 406):
        W.set(x, 95, 590, 'iron_bars')
        W.set(x, 94, 590, 'iron_bars')
    for k, f in ((402, 'left'), (405, 'right')):
        pass
    for x in range(400, 408):
        W.set(x, 103, 593, 'brick_stairs[half=top,facing=north]')
        W.set(x, 104, 593, BRQ)
        W.set(x, 105, 593, BRQ) if x % 3 else None
    for x in range(393, 412):
        W.set(x, 107, 592, BRQ)
        W.set(x, 108, 592, BRQ) if x % 4 < 2 else None
    salle(W, 403, 585, 409, 590, 99, 6, 'spruce_planks', None)
    W.fill(410, 99, 588, 414, 100, 588, 'air')
    porte(W, 411, 588, (1, 0), 2, 99)
    W.set(404, 99, 590, 'grindstone[face=floor]')
    W.set(406, 99, 590, 'chest[facing=north]')
    W.set(409, 99, 585, 'barrel[facing=up]')
    for x in (404, 408):
        archere(W, x, 592, (0, -1), 2, 100)
    pend(W, 406, 587, 99)
    eclaire(W, 403, 585, 409, 590, 100)
    salle(W, 394, 580, 399, 590, 91, 6, 'stone_bricks', None)
    porte(W, 400, 582, (-1, 0), 1, 91) if False else None
    W.fill(397, 91, 576, 397, 92, 579, 'air')
    W.set(397, 91, 578, 'dark_oak_door[facing=south,half=lower]')
    W.set(397, 92, 578, 'dark_oak_door[facing=south,half=upper]')
    W.set(394, 91, 590, 'gray_bed[part=head,facing=south]')
    W.set(394, 91, 589, 'gray_bed[part=foot,facing=south]')
    W.set(399, 91, 590, 'chest[facing=west]')
    W.set(396, 91, 590, 'barrel[facing=up]')
    cheminee(W, 394, 584, (1, 0), 91, 5, 1, conduit=111)
    pend(W, 397, 585, 91, 8)
    eclaire(W, 394, 580, 399, 590, 92)
    W.set(399, 91, 586, 'spruce_stairs[facing=east]')
    W.set(398, 91, 584, 'spruce_fence')
    W.set(398, 92, 584, 'spruce_pressure_plate')
    toit(W, 392, 577, 400, 592, 109, 'z')
    # fenetres sur cour (aile nord : croisees de pierre) deja faites ; fenetres de la courtine sud
    for x in (396, 408):
        baie(W, x, 583, (0, 1), 2, 100, 3, 1)


def pavillon(W, s):
    """loggia adossee au donjon, face au parterre"""
    bloc(W, s, 348, 541, 368, 543, 86, 'air', y0=82)
    for x in range(346, 369):
        for z in range(543, 549):
            W.set(x, 81, z, 'coarse_dirt')
            W.fill(x, 82, z, x, 88, z, 'air')
            h = 86 + (z - 543) * 0.5
            f = math.floor(h)
            W.set(x, f, z, W.pick(TUILE) + ('[type=bottom]' if h == f else '[type=top]'))
            if z == 548:
                W.fill(x, 82, z, x, 88, z, BRQ)
        W.set(x, 85, 543, 'dark_oak_log[axis=x]')
    for z in range(543, 549):
        for x in (346, 368):
            W.fill(x, 82, z, x, 85 + (z - 543) // 2, z, BRQ)
