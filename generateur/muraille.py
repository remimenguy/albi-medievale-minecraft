"""enceinte de la Berbie, cote ville : courtine est, tour d'angle sur le Tarn, chatelet d'entree du jardin, terrasse haute"""
from kit import *
import campagne as C
from jardins import MUR, ALLEE, ROSE, BUIS, FL, LV
# sol du passage, dalle du chemin de ronde, axe de la porte
F = 88
WK = 95
ZC = 528


def est(W, s):
    T = s.T
    r = random.Random(1282)
    g = lambda x, z: int(T[z - Z0, x - X0])

    def niv(x, z, y, mat, h=8):
        q = g(x, z)
        W.fill(x, min(q, y) - 2, z, x, y - 1, z, 'dirt')
        W.set(x, y, z, mat)
        W.fill(x, y + 1, z, x, max(y + h, q + 4), z, 'air')
        T[z - Z0, x - X0] = y
        s.half[z - Z0, x - X0] = False
        s.pav[z - Z0, x - X0] = False

    jd = lambda x, z: s.jardin.__setitem__((z - Z0, x - X0), True)
    # terrasse haute, entre le clos des simples et la courtine
    H = 86
    for x in range(440, 446):
        for z in range(512, 549):
            if W.solid(x, H + 4, z) and W.solid(x, H + 6, z):
                continue
            niv(x, z, H, ALLEE)
            jd(x, z)
    # mur de soutenement, balustrade
    for z in range(513, 547):
        if 527 <= z <= 529 or W.solid(439, H + 4, z):
            continue
        W.fill(439, 82, z, 439, H, z, MUR)
        W.set(439, H + 1, z, 'stone_brick_wall' if z % 5 else 'chiseled_stone_bricks')
        W.set(439, H + 2, z, 'air' if z % 5 else r.choice(('potted_poppy', 'potted_allium', 'lantern',
            'potted_oxeye_daisy')))
        W.fill(439, H + 3, z, 439, H + 5, z, 'air')
        T[z - Z0, 439 - X0] = H
        if r.random() < 0.4 and W.gi(438, H, z) == 0:
            W.set(438, H, z, ROSE if r.random() < 0.45 else 'oak_leaves' + LV)

    def fleur(x, y, z, c):
        f = r.choice(FL[c])
        W.set(x, y - 1, z, 'grass_block')
        if f in ('rose', 'pivoine'):
            f = 'rose_bush' if f == 'rose' else 'peony'
            W.set(x, y, z, f + '[half=lower]')
            W.set(x, y + 1, z, f + '[half=upper]')
        else:
            W.set(x, y, z, f)

    for z in range(514, 547):
        if 525 <= z <= 531 or W.gi(440, H + 1, z) != 0 or g(440, z) != H:
            continue
        if z % 6 == 0:
            W.set(440, H + 1, z, BUIS)
            W.set(440, H + 2, z, BUIS)
        else:
            fleur(440, H + 1, z, ('rouge', 'blanc', 'bleu', 'rose')[z // 6 % 4])
    # courtine : talus, archeres, machicoulis, merlons
    for z in range(513, 554):
        gr = min(g(449, z), g(450, z))
        for x in (446, 447, 448):
            W.fill(x, min(g(x, z), gr) - 3, z, x, WK - 1, z, BRQ)
            W.set(x, WK, z, 'stone_bricks' if x < 448 else BRQ)
            W.fill(x, WK + 1, z, x, WK + 7, z, 'air')
            T[z - Z0, x - X0] = min(g(x, z), gr)
            s.pav[z - Z0, x - X0] = False
        if z > 551:
            continue
        for y in range(gr - 2, gr + (3 if z % 9 in (0, 1) and abs(z - ZC) > 8 else 1) + 1):
            W.set(449, y, z, [('cobblestone', 4), ('stone_bricks', 3), ('andesite', 2),
                ('mossy_cobblestone', 1)] if y < gr + 2 else BRQ)
        # contreforts
        if z % 9 in (0, 1) and abs(z - ZC) > 8:
            W.fill(449, gr + 2, z, 449, WK - 1, z, BRQ)
        s.pav[z - Z0, 449 - X0] = False
        W.set(449, WK - 1, z, 'brick_stairs[half=top,facing=west]') if W.gi(449, WK - 1, z) == 0 else None
        W.set(449, WK, z, BRQ)
        W.set(449, WK + 1, z, BRQ)
        if z % 4 < 2:
            W.set(449, WK + 2, z, BRQ)
            W.set(449, WK + 3, z, 'granite_slab')
        if z % 2:
            W.set(448, WK, z, 'spruce_trapdoor[facing=east,half=top,open=false]') if False else None
    for z in (518, 541, 547):
        archere(W, 448, z, (-1, 0), 3, g(450, z) + 4, 2)
        W.fill(448, g(450, z) + 4, z, 448, g(450, z) + 5, z, 'iron_bars')
    # porterie : arc brise en pierre claire, gable, loggia, deux echauguettes
    CB = 'polished_calcite_bricks'
    TOP = 99
    for x in range(446, 450):
        for z in range(ZC - 3, ZC + 4):
            q = g(x, z)
            W.fill(x, min(q, F) - 4, z, x, F - 1, z, PIEB_)
            W.fill(x, F, z, x, WK - 1, z, BRQ)
            W.set(x, WK, z, 'spruce_planks' if x in (447, 448) else BRQ)
            W.fill(x, WK + 1, z, x, TOP + 9, z, 'air')
            s.pav[z - Z0, x - X0] = False
    for z in range(ZC - 3, ZC + 4):
        W.fill(449, WK - 1, z, 449, WK - 1, z, BRQ)
    # passage et palier
    for x in range(444, 455):
        for z in range(ZC - 1, ZC + 2):
            W.fill(x, F - 3, z, x, F - 1, z, 'stone')
            W.set(x, F, z, ('cobblestone', 'andesite', 'cobblestone', 'stone_bricks')[(x * 3 + z) % 4])
            W.fill(x, F + 1, z, x, F + (4 if z == ZC else 3) if 446 <= x <= 449 else F + 5, z, 'air')
            T[z - Z0, x - X0] = F
            if 446 <= x <= 449 and z != ZC:
                W.set(x, F + 4, z, ('polished_calcite_brick_stairs' if x in (446,
                    449) else 'brick_stairs') + '[half=top,facing=%s]' % ('north' if z < ZC else 'south'))
    # piedroits et claveaux
    for x in (446, 449):
        for z in (ZC - 2, ZC + 2):
            W.fill(x, F + 1, z, x, F + 3, z, CB)
            W.set(x, F + 4, z, CB)
        W.fill(x, F + 5, ZC - 1, x, F + 5, ZC + 1, CB)
    # gable detache de la facade, sur colonnettes
    for sg in (-1, 1):
        z = ZC + 2 * sg
        f = 'north' if sg < 0 else 'south'
        o = 'south' if sg < 0 else 'north'
        W.set(450, F + 1, z, 'chiseled_stone_bricks')
        W.fill(450, F + 2, z, 450, F + 3, z, 'calcite_pillar[axis=y]')
        for k, (dz, y) in enumerate(((2, F + 4), (1, F + 5))):
            W.set(450, y, ZC + dz * sg, f'polished_calcite_stairs[facing={o}]')
            W.set(450, y - 1, ZC + dz * sg, f'polished_calcite_stairs[half=top,facing={f}]') if k else None
        # pinacles
        W.disp('polished_calcite', (450.5, F + 5.3, z + 0.5), (0.22, 1.5, 0.22), yaw(0.785), view=0.9)
        W.disp('polished_calcite', (450.5, F + 6.2, z + 0.5), (0.12, 0.7, 0.12), view=0.9)
    W.set(450, F + 5, ZC, 'polished_calcite')
    W.disp('polished_calcite', (450.5, F + 6.45, ZC + 0.5), (0.26, 0.9, 0.26), yaw(0.785), view=1)
    W.disp('polished_calcite', (450.5, F + 6.7, ZC + 0.5), (0.16, 0.16, 0.7), view=1)
    W.disp('gold_block', (450.5, F + 7.1, ZC + 0.5), (0.16, 0.3, 0.16), yaw(0.785), view=1)
    W.set(448, F + 4, ZC, 'iron_bars')
    W.set(447, F + 4, ZC, 'lantern[hanging=true]')
    # vantaux ouverts
    for sg in (-1, 1):
        for y in (1, 2, 3):
            W.disp('dark_oak_planks', (447.5, F + y + 0.5, ZC + 0.5 + sg * 1.43), (1.5, 1, 0.1), view=0.7)
        for y in (1.5, 3.1):
            W.disp('iron_block', (447.5, F + y, ZC + 0.5 + sg * 1.36), (1.4, 0.08, 0.04), view=0.6)
    # galerie du chemin de ronde : lancettes cote ville, loggia de bois cote jardin, toit aigu
    for z in range(ZC - 3, ZC + 4):
        k = abs(z - ZC)
        W.fill(449, WK + 1, z, 449, TOP - 1, z, BRQ)
        if k == 2:
            W.fill(449, WK + 1, z, 449, WK + 2, z, 'light_gray_stained_glass_pane')
            W.set(449, WK, z, CB)
            W.set(449, WK + 3, z, CB)
        elif k in (1, 3):
            W.fill(449, WK + 1, z, 449, WK + 2, z, CB) if k == 1 else None
        W.set(446, WK + 1, z, 'spruce_fence')
        W.set(446, TOP - 1, z, 'stripped_spruce_log[axis=z]')
        if k in (1, 3):
            W.fill(446, WK + 1, z, 446, TOP - 2, z, 'stripped_spruce_log')
        elif k == 2 or k == 0:
            W.set(446, TOP - 2, z, 'air')
        for x, y in ((445, TOP), (446, TOP), (447, TOP + 1), (448, TOP + 1), (449, TOP), (450, TOP)):
            c = W.pick(COUV[0] or TUILE)
            if x in (445, 450):
                W.set(x, y - 1, z, c + '[type=top]') if W.gi(x, y - 1, z) == 0 else None
            elif x in (446, 449):
                W.set(x, y, z, c + '[type=double]')
            else:
                W.set(x, y, z, c + '[type=double]')
                W.set(x, y + 1, z, c + '[type=bottom]')
    # pignons, passages du chemin de ronde
    for z in (ZC - 3, ZC + 3):
        for x in (447, 448):
            W.fill(x, WK + 1, z, x, WK + 2, z, 'air')
            W.set(x, WK + 3, z, 'stripped_spruce_log[axis=x]')
            W.set(x, TOP, z, BRQ)
    for z in range(ZC - 2, ZC + 3):
        for x in (447, 448):
            W.set(x, TOP, z, 'air')
    W.fill(449, WK + 1, ZC, 449, WK + 3, ZC, CB)
    W.set(450, WK, ZC, 'polished_calcite_slab[type=top]') if W.gi(450, WK, ZC) == 0 else None
    statue(W, 450.45, WK + 1.0, ZC + 0.5, 'east', 'blue_wool', 'white_wool', 'white_terracotta', 0.92, True,
        view=0.8)
    W.set(447, TOP - 1, ZC, 'stripped_spruce_log[axis=x]')
    W.set(448, TOP - 1, ZC, 'stripped_spruce_log[axis=x]')
    W.set(447, TOP - 2, ZC, 'lantern[hanging=true]')
    for x in (450.45,):
        for sg in (-1, 1):
            W.disp('spruce_log', (445.6, TOP - 0.6, ZC + 0.5 + sg * 2.9), (0.8, 0.14, 0.14), view=0.6)
    # echauguettes en encorbellement, fleches aigues
    for sg in (-1, 1):
        cz = ZC + 0.5 + sg * 4
        zc = ZC + sg * 4
        cx = 450.5
        for y, rr in ((F + 4, 0.6), (F + 5, 1.1), (F + 6, 1.6)):
            cyl(W, s, cx, cz, rr, y, CB if y == F + 5 else BRQ, y0=y)
        cyl(W, s, cx, cz, 1.6, TOP, y0=min(WK, F + 7))
        W.fill(450, WK + 1, zc, 450, WK + 3, zc, 'air')
        W.set(450, WK, zc, 'spruce_planks')
        for a in (449, 450, 451):
            for b in (zc - 1, zc, zc + 1):
                W.set(a, TOP, b, CB)
        cone(W, cx, cz, 1.95, TOP + 1, 3.0)
        W.fill(451, WK + 2, zc, 451, WK + 3, zc, 'iron_bars')
        W.fill(450, WK + 2, zc + sg, 450, WK + 3, zc + sg, 'iron_bars')
        W.fill(446, WK + 1, zc - 1, 448, WK + 3, zc + 1, 'air')
        W.fill(449, WK + 1, zc, 449, WK + 2, zc, 'air')
        for q in (zc - 1, zc, zc + 1):
            for x in (446, 447, 448):
                W.set(x, WK, q, 'stone_bricks')
        W.set(450, WK + 3, zc, 'lantern[hanging=true]') if W.solid(450, WK + 4, zc) else None
        W.set(453, F + 1, ZC + 3 * sg, 'stone_brick_wall')
        W.set(453, F + 2, ZC + 3 * sg, 'lantern') if W.gi(453, F + 2, ZC + 3 * sg) == 0 else None
        for x in (450, 451):
            if W.gi(x, g(x, ZC + 3 * sg) + 1, ZC + 3 * sg) == 0:
                W.set(x, g(x, ZC + 3 * sg) + 1, ZC + 3 * sg,
                    'potted_flowering_azalea_bush' if x == 450 else 'potted_allium')
    W.text((450.02, F + 5.5, ZC + 0.5) if False else (445.94, F + 5.3, ZC + 0.5), 90, 'VERS LA VILLE', 0.6,
        '#5b3a22', 260)
    W.text((451.05, F + 3.25, ZC - 1.5) if False else (450.03, F + 5.62, ZC + 3.2), -90, 'JARDINS', 0.55,
        '#f4e6c2', 300)
    # pied du mur cote rue : pave, plus d'herbe isolee
    for x in range(449, 457):
        for z in range(515, 554):
            y = g(x, z)
            if W.nm(x, y, z) in ('grass_block', 'dirt', 'coarse_dirt') and W.gi(x, y + 1, z) == 0:
                W.set(x, y, z, [('cobblestone', 5), ('andesite', 3), ('gravel', 2),
                    ('mossy_cobblestone', 1)])
                s.pav[z - Z0, x - X0] = x >= 450
    # du passage au clos : deux volees
    for z in range(ZC - 1, ZC + 2):
        for x, y in ((443, 88), (442, 87), (440, 86), (439, 85)):
            W.fill(x, 81, z, x, y - 1, z, MUR)
            W.set(x, y, z, 'stone_brick_stairs[facing=east]')
            W.fill(x, y + 1, z, x, y + 5, z, 'air')
            T[z - Z0, x - X0] = y - 1
        W.set(441, H, z, 'stone_bricks')
        W.fill(441, H + 1, z, 441, H + 5, z, 'air')
        W.fill(438, 85, z, 438, 89, z, 'air')
    for z in (ZC - 2, ZC + 2):
        W.fill(444, H + 1, z, 445, F, z, 'stone_bricks')
        W.set(444, F + 1, z, 'stone_brick_wall')
        W.set(445, F + 1, z, 'stone_brick_wall')
        W.fill(443, H + 1, z, 443, F, z, 'stone_bricks')
        W.set(443, F + 1, z, 'stone_brick_wall')
        W.set(442, H + 1, z, 'stone_bricks')
        W.set(442, H + 2, z, 'stone_brick_wall')
        W.fill(439, 82, z, 439, H + 2, z, 'stone_bricks')
        W.fill(439, H + 3, z, 439, H + 5, z, 'air')
        W.set(439, H + 3, z, 'lantern')
        W.set(440, H + 1, z, 'chiseled_stone_bricks')
        W.set(440, H + 2, z, 'potted_flowering_azalea_bush')
    # pied interieur de la courtine : rosiers grimpants, bancs, escalier du chemin de ronde
    for i in range(9):
        z = 536 + i
        for x in (444, 445):
            W.fill(x, H - 2, z, x, H + i, z, MUR)
            W.set(x, H + 1 + i, z, 'stone_brick_stairs[facing=south]')
            W.fill(x, H + 2 + i, z, x, H + 8 + i, z, 'air')
        T[z - Z0, 444 - X0:446 - X0] = H + i
    for x in (444, 445):
        for z in (545, 546):
            if not W.solid(x, WK + 3, z):
                W.fill(x, H - 2, z, x, WK, z, MUR)
                W.set(x, WK, z, 'stone_bricks')
                W.fill(x, WK + 1, z, x, WK + 4, z, 'air')
    W.set(444, WK + 1, 546, 'stone_brick_wall') if W.gi(444, WK + 1, 546) == 0 else None
    for z in range(514, 536):
        if ZC - 2 <= z <= ZC + 2 or not W.solid(446, H + 2, z) or W.gi(445, H + 1, z) != 0:
            continue
        if z % 5 == 0:
            W.set(445, H + 1, z, 'stone_brick_stairs[facing=east]')
        else:
            fleur(445, H + 1, z, 'rose' if z % 2 else 'rouge')
            if r.random() < 0.55 and W.gi(445, H + 3, z) == 0:
                W.set(445, H + 3, z, ROSE if r.random() < 0.5 else 'oak_leaves' + LV)
    # tour d'angle sur le Tarn
    cx, cz, R = (447.5, 512.5, 4.0)
    cyl(W, s, cx, cz, R, 100, fruit=0.8)
    cyl(W, s, cx, cz, R - 1.4, 100, 'air', y0=91)
    cyl(W, s, cx, cz, R - 1.4, WK, 'spruce_planks', y0=WK)
    cyl(W, s, cx, cz, R - 1.4, 100, 'spruce_planks', y0=100)
    creneaux(W, anneau(cx, cz, R), 101)
    cone(W, cx, cz, R - 0.4, 103, 2.0)
    # passage du rempart du Tarn au travers
    for x in range(443, 453):
        if W.solid(x, 91, 510) or W.solid(x, 91, 511) or x in (443, 444, 451, 452):
            W.fill(x, 91, 510, x, 92, 511, 'air')
        if not W.solid(x, 90, 510):
            W.set(x, 90, 510, 'stone_bricks')
        if not W.solid(x, 90, 511):
            W.set(x, 90, 511, 'stone_bricks')
    W.fill(447, WK + 1, 515, 448, WK + 2, 517, 'air')
    for x in (447, 448):
        for z in (515, 516, 517):
            W.set(x, WK, z, 'stone_bricks') if W.nm(x, WK, z) != 'spruce_planks' else None
    for y in range(91, 101):
        W.set(449, y, 514, 'ladder[facing=west]')
        W.set(450, y, 514, BRQ)
    for x, z, n in ((447, 508, (0, 1)), (451, 512, (-1, 0)), (443, 513, (1, 0))):
        for y in (93, 97):
            if W.solid(x, y, z):
                archere(W, x, z, n, 2, y, 2)
    W.set(446, 91, 513, 'barrel[facing=up]')
    W.set(446, 94, 512, 'lantern[hanging=true]')
    W.set(446, 99, 512, 'lantern[hanging=true]')
    W.set(448, WK + 1, 511, 'chest[facing=south]')
    s.sites += [('Berbie, porterie du jardin', 447, F + 1, 528), ('Berbie, courtine est', 447, WK + 1, 540),
        ('Berbie, tour d’angle', 447, 91, 512)]


PIEB_ = [('cobblestone', 3), ('stone_bricks', 3), ('andesite', 1)]


def ouest(W, s):
    """le mur de la rue haute (z=579) devient une vraie courtine"""
    T = s.T
    for x in range(338, 371):
        z = 579
        g = max(int(T[z + 1 - Z0, x - X0]), int(T[z - Z0, x - X0]))
        if 351 <= x <= 357 or not W.solid(x, int(T[z - Z0, x - X0]) + 2, z) or W.solid(x, g + 12, z):
            continue
        y = g + 4
        while W.nm(x, y, z).endswith('leaves') or W.nm(x, y, z).endswith('slab'):
            W.set(x, y, z, BRQ)
            break
        W.fill(x, g, z, x, g + 6, z, BRQ)
        W.set(x, g + 7, z, BRQ) if x % 4 < 2 else None
        W.set(x, g + 8, z, 'granite_slab') if x % 4 < 2 else None
    g0 = max((int(T[z - Z0, x - X0]) for x in range(330, 338) for z in (579, 580)))
    # raccord jusqu'a la tour voisine : plus de passage libre
    for x in range(330, 338):
        g = min((int(T[z - Z0, x - X0]) for z in (578, 579, 580)))
        W.fill(x, g - 1, 579, x, g0 + 6, 579, BRQ)
        W.set(x, g0 + 7, 579, BRQ) if x % 4 < 2 else None
        W.set(x, g0 + 8, 579, 'granite_slab') if x % 4 < 2 else None
        s.pav[579 - Z0, x - X0] = False
    top = max((int(T[581 - Z0, x - X0]) for x in (353, 354, 355)))
    for x in (351, 352, 356, 357):
        W.fill(x, top - 1, 579, x, top + 7, 579, 'stone_bricks' if x in (352, 356) else BRQ)
        W.set(x, top + 8, 579, BRQ)
    for x in (353, 354, 355):
        W.fill(x, top + 5, 579, x, top + 7, 579, BRQ)
        W.set(x, top + 8, 579, BRQ) if x != 354 else None
    for x in (352, 356):
        if W.gi(x, top + 3, 580) == 0:
            W.set(x, top + 3, 580, '%s_wall_banner[facing=south]' % ('red' if x == 352 else 'yellow'))
