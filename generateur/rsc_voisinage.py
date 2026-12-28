"""Rue Sainte-Cécile : maison Lamarque, escalier du cloître, maisons voisines."""
# Lamarque house, cloister stairs, neighbours
from rsc_facades import *
STN = 'mushroom_stem'


def arc(W, X, s, zc, yc, r0, r1, a0, a1, n, d, st, key=None, lift=0):
    """ring of radial voussoirs on a facade x=X"""
    rm = (r0 + r1) / 2
    da = (a1 - a0) / n
    for i in range(n):
        a = math.radians(a0 + da * (i + 0.5))
        z = zc + rm * math.cos(a)
        y = yc + rm * math.sin(a)
        w = 2 * rm * math.sin(math.radians(da) / 2) * 1.06
        k = key and i == n // 2
        h = (r1 - r0) * (1.25 if k else 1)
        c = (X + s * (d / 2 - 0.02 + lift + (0.02 if k else 0)), y, z)
        q = qaxis('x', math.atan2(math.cos(a), math.sin(a)))
        W.disp(key if k else st, c, (d, h, w), q, pos=(X + s * 0.5, y, z))


def stonequoins(W, X, s, z0, z1, y0, y1, k=2, e=0.2, d=0.035):
    p = (X + s * 0.4, (y0 + y1) / 2, (z0 + z1) / 2)
    xa, xb = sorted((X, X + s * d))
    for y in [y0 + 0.02 + (y1 - y0 - 0.24) * i / (k - 1) for i in range(k)]:
        box(W, xa, y, z0 - e, xb, y + 0.2, z0, STN, pos=p)
        box(W, xa, y, z1, xb, y + 0.2, z1 + e, STN, pos=p)


def genoise(W, X, s, z0, z1, y0, n=4, h=0.32, p=0.13):
    for i in range(n):
        xa, xb = sorted((X, X + s * (p * (i + 1))))
        tiles(W, xa, y0 + i * h, z0, xb, y0 + (i + 1) * h - 0.05, z1, 'bricks', step=2.0,
            pos=(X + s * 0.9, y0 - 0.2, None))
        xa, xb = sorted((X, X + s * (p * (i + 1) - 0.07)))
        tiles(W, xa, y0 + (i + 1) * h - 0.05, z0, xb, y0 + (i + 1) * h, z1, 'brown_terracotta', step=4.0,
            pos=(X + s * 0.9, y0 - 0.2, None))


def lam(W):
    X = 3.0
    s = -1
    Z = lambda t: -8.0 + t
    # volumes : corps de logis 7x8 + aile 8x5 + cour 8x3 (emprise cadastrale en L)
    W.fill(4, 63, -7, 8, 63, -2, [('terracotta', 3), ('bricks', 2)])
    W.fill(10, 63, -4, 16, 63, -2, [('terracotta', 3), ('bricks', 2)])
    W.fill(9, 63, -4, 9, 63, -2, 'terracotta')
    for y in range(64, 77):
        W.fill(3, y, -8, 3, y, -1, LB)
        W.fill(3, y, -8, 9, y, -8, LB)
        W.fill(3, y, -1, 17, y, -1, LB)
        W.fill(9, y, -8, 9, y, -5, LB)
        W.fill(9, y, -5, 17, y, -5, LB)
        W.fill(17, y, -5, 17, y, -1, LB)
    # floors
    for y, m in ((67, 'spruce_planks'), (71, 'oak_planks'), (75, 'spruce_planks')):
        W.fill(4, y, -7, 8, y, -2, m)
        W.fill(9, y, -4, 16, y, -2, m)
    # shopfront: 5 m opening, 3 m high, sign board above
    for z in (-7, -6, -5, -3):
        W.fill(3, 64, z, 3, 65, z, 'glass_pane')
    W.fill(3, 66, -7, 3, 66, -3, 'glass_pane')
    W.set(3, 64, -4, 'dark_oak_door[facing=east,half=lower,hinge=left]')
    W.set(3, 65, -4, 'dark_oak_door[facing=east,half=upper,hinge=left]')
    FR = 'warped_planks'
    for t in (1.0, 6.0):
        beam(W, (X, 64, Z(t)), (X, 67.0, Z(t)), 0.2, 0.1, '-x', TB)
    for t in (2.0, 3.0, 4.0, 5.0):
        beam(W, (3.44, 64, Z(t)), (3.44, 66.4, Z(t)), 0.08, 0.08, '-x', TB, out=0.7)
    tiles(W, 2.93, 64, Z(1.1), 3.44, 64.45, Z(4.0), 'dark_oak_planks', pos=(2.6, 64.5, None))
    tiles(W, 2.93, 64, Z(5.0), 3.44, 64.45, Z(5.9), 'dark_oak_planks', pos=(2.6, 64.5, None))
    tiles(W, 2.88, 66.42, Z(0.9), 3.02, 67.12, Z(6.1), 'dark_oak_planks', pos=(2.4, 66.7, None))
    beam(W, (2.88, 66.42, Z(0.9)), (2.88, 66.42, Z(6.1)), 0.08, 0.05, '-x', TB)
    beam(W, (2.88, 67.12, Z(0.9)), (2.88, 67.12, Z(6.1)), 0.08, 0.05, '-x', TB)
    W.text((2.85, 66.62, Z(3.5)), 90, [{'text': 'AUX DÉLICES', 'color': '#c9b27c', 'bold': True}],
        scale=1.35)
    # auvent de toile bleue a la place du store
    for i in range(5):
        c = (2.35, 66.12, Z(1.55 + i * 0.98))
        W.disp('clay', c, (1.35, 0.035, 0.96), qaxis('z', math.radians(27)), pos=(1.9, 66.7, c[2]))
        box(W, 1.72, 65.68, c[2] - 0.48, 1.745, 65.84, c[2] + 0.48, 'clay', pos=(1.5, 65.6, c[2]))
    for t in (1.1, 5.95):
        beam(W, (2.98, 65.1, Z(t)), (1.76, 65.8, Z(t)), 0.035, 0.035, '+z', 'black_concrete', out=0)
    # tableau des specialites a droite de la devanture
    tiles(W, 2.93, 64.55, Z(6.25), 3.0, 66.95, Z(7.05), 'clay', pos=(2.6, 65.6, None))
    for a, b, c_, d_ in ((64.5, 64.58, 6.2, 7.1), (66.92, 67.0, 6.2, 7.1), (64.5, 67.0, 6.2, 6.27),
        (64.5, 67.0, 7.03, 7.1)):
        box(W, 2.9, a, Z(c_), 2.99, b, Z(d_), TB, pos=(2.6, 65.6, Z(6.6)))
    W.text((2.915, 65.2, Z(6.65)), 90, "SPÉCIALITÉS\nD'ALBI\n\nJanots\nGimblettes\nCroquants\nGuimauves\nNougats\nCalissons\nPâtes de fruits\nÉpices",
        scale=0.38, width=120, color='#22303c')
    # balcony (6.4 m), wrought iron rail, flower boxes
    W.fill(2, 67, -8, 2, 67, -3, 'smooth_stone_slab[type=top]')
    for t in (0.3, 1.9, 3.5, 5.1):
        beam(W, (3.0, 66.95, Z(t + 0.3)), (2.1, 67.46, Z(t + 0.3)), 0.05, 0.05, '+z', 'black_concrete',
            out=0)
    IR = 'mangrove_planks'
    za, zb = (Z(0.02), Z(5.98))
    box(W, 2.05, 68.98, za, 2.12, 69.05, zb, IR, pos=(1.7, 69, -5))
    box(W, 2.06, 68.12, za, 2.11, 68.16, zb, IR, pos=(1.7, 69, -5))
    k = 34
    for i in range(k + 1):
        z = za + (zb - za) * i / k
        box(W, 2.07, 68.0, z - 0.013, 2.1, 69.0, z + 0.013, IR, pos=(1.7, 68.5, z), view=1.6)
    for z in (za, zb):
        box(W, 2.05, 68.98, z - 0.03, 3.0, 69.05, z + 0.03, IR, pos=(2.5, 69.2, z))
        box(W, 2.05, 68.12, z - 0.02, 3.0, 68.16, z + 0.02, IR, pos=(2.5, 69.2, z))
        for i in range(1, 6):
            box(W, 2.07 + i * 0.16, 68.0, z - 0.013, 2.1 + i * 0.16, 69.0, z + 0.013, IR,
                pos=(2.5, 68.5, z), view=1.6)
    for t in (0.6, 2.1, 3.4):
        box(W, 1.86, 68.98, Z(t), 2.1, 69.18, Z(t + 0.75), 'terracotta', pos=(1.6, 69.4, Z(t + 0.4)))
        for j in range(3):
            W.disp('flowering_azalea_leaves' if j != 1 else 'azalea_leaves', (1.98, 69.28,
                Z(t + 0.13 + j * 0.25)), (0.22, 0.22, 0.25), pos=(1.6, 69.5, Z(t + 0.13 + j * 0.25)))
    box(W, 2.1, 69.02, za + 0.0, 2.34, 69.2, za + 0.0 + 0.24, 'terracotta', pos=(1.8, 69.4, za))
    # loggia: arch radius 2.0, springing 5.5 m, crown 7.5 m ; 2 m deep, two arched doors
    zc = -4.0
    yc = 69.5
    for x in (3, 4):
        W.fill(x, 68, -6, x, 69, -3, 'air')
        W.fill(x, 70, -6, x, 70, -3, 'air')
        W.set(x, 70, -6, LB[:-1] + '_stairs[facing=north,half=top]')
        W.set(x, 70, -3, LB[:-1] + '_stairs[facing=south,half=top]')
        for z in (-5, -4):
            W.set(x, 71, z, 'mud_brick_slab[type=top]')
    for x in (4,):
        for y in (68, 69, 70):
            W.set(x, y, -7, LB)
            W.set(x, y, -2, LB)
    W.fill(5, 68, -7, 5, 70, -2, 'bricks')
    W.fill(3, 67, -6, 4, 67, -3, 'terracotta')
    for z, h in ((-6, 'left'), (-3, 'right')):
        W.set(5, 68, z, f'dark_oak_door[facing=east,half=lower,hinge={h}]')
        W.set(5, 69, z, f'dark_oak_door[facing=east,half=upper,hinge={h}]')
        arc(W, 5.0, -1, z + 0.5, 69.55, 0.5, 0.72, 0, 180, 9, 0.05, 'bricks')
    arc(W, X, -1, zc, yc, 2.0, 2.42, 0, 180, 23, 0.075, 'bricks', key=STN)
    for z in (zc - 2.21, zc + 2.21):
        tiles(W, 2.93, 68.0, z - 0.21, 3.0, 69.5, z + 0.21, 'bricks', pos=(2.6, 68.8, None))
    # second floor: small stone-framed window + grey shutters 1.35 x 2.1 m
    W.set(3, 73, -7, 'glass_pane')
    box(W, 2.99, 73, -7.0, 3.4, 74, -6.76, STN, pos=(2.6, 73.5, -6.5))
    box(W, 2.99, 73, -6.24, 3.4, 74, -6.0, STN, pos=(2.6, 73.5, -6.5))
    box(W, 2.965, 73.92, -7.12, 3.3, 74.14, -5.88, STN, pos=(2.6, 73.5, -6.5))
    box(W, 2.93, 72.86, -7.1, 3.3, 73.03, -5.9, STN, pos=(2.6, 73.5, -6.5))
    for z in (-5, -4):
        W.fill(3, 73, z, 3, 74, z, 'glass_pane')
    shutter(W, X, -1, -4.68, -4.01, 73.05, 75.12, 'gray_concrete_powder')
    shutter(W, X, -1, -3.99, -3.32, 73.05, 75.12, 'gray_concrete_powder')
    stonequoins(W, X, -1, -4.7, -3.3, 73.0, 75.15, k=3)
    box(W, 2.92, 72.9, -4.85, 3.0, 73.02, -3.15, STN, pos=(2.6, 73.5, -4))
    box(W, 2.96, 75.14, -4.15, 3.0, 75.42, -3.85, STN, pos=(2.6, 74.5, -4))
    # genoise + deep timber eave
    genoise(W, X, -1, -8.0, 0.0, 75.45)
    # south return
    for i in range(4):
        tiles(W, 3.0 - 0.13 * (i + 1), 75.45 + i * 0.32, 0, 17.0, 75.45 + (i + 1) * 0.32 - 0.05,
            0.13 * (i + 1), 'bricks', step=2.4, pos=(None, 75.2, 0.9))
    # roof : eave 13 m, rising east to 17 m (LiDAR)
    for x in range(2, 19):
        h = 77.0 + 0.5 * max(0, (x - 1) // 2)
        y = int(h)
        t = 'bottom' if h == y else 'top'
        zr = (-8, 0) if x <= 9 else (-5, 0)
        for z in range(zr[0], zr[1] + 1):
            W.set(x, y, z, W.pick(RO) + f'[type={t}]')
        for z in (-8, -1) if x <= 9 else (-5, -1):
            if 3 <= x <= 17:
                for yy in range(76, y):
                    W.set(x, yy, z, LB)
        if 3 <= x <= 17 and x in (9, 17):
            for z in range(-8 if x == 9 else -5, 0):
                for yy in range(76, y):
                    if x == 17 or z <= -5:
                        W.set(x, yy, z, LB)
    for z in range(-8, 0):
        W.set(3, 76, z, LB)
    rafters(W, 3.0, 2.02, 77.0, 76.93, -7.8, 0.8, step=0.62)
    for i in range(14):
        x = 3.4 + i * 1.05
        h = 77.0 + 0.25 * max(0, x - 2)
        box(W, x - 0.06, h - 0.14, -0.1, x + 0.06, h - 0.02, 0.98, TB, pos=(x, h - 0.6, 0.7))
    # south flank above the portal: tall arched window
    for y in (69, 70):
        W.set(5, y, -1, 'glass_pane')
    for i, a in enumerate(range(9)):
        an = math.radians(10 + 20 * i)
        W.disp('bricks', (5.5 + 0.62 * math.cos(an), 70.95 + 0.62 * math.sin(an), 0.02), (0.22, 0.24, 0.06),
            qaxis('z', an - math.pi / 2), pos=(5.5, 71, 0.5))
    # courtyard faces : small windows
    for y in (69, 73):
        W.set(7, y, -8, 'air')
        W.set(7, y, -8, LB)
    for y in (68, 69, 72, 73):
        W.set(12, y, -5, 'glass_pane')
        W.set(15, y, -5, 'glass_pane')
    for y in (68, 69, 72, 73):
        W.set(17, y, -3, 'glass_pane')
    W.set(10, 64, -5, 'spruce_door[facing=south,half=lower,hinge=left]')
    W.set(10, 65, -5, 'spruce_door[facing=south,half=upper,hinge=left]')
    W.fill(10, 64, -9, 16, 67, -9, LB)
    for x in range(10, 17):
        W.set(x, 68, -9, 'mud_brick_slab')
    W.fill(10, 63, -8, 17, 63, -6, [('cobblestone', 3), ('gravel', 1), ('mossy_cobblestone', 1)])


STEP = lambda x: 64 + 0.5 * (x - 3) if x <= 11 else 68


def stairs(W):
    """portal and stairs up to the cloister of Saint-Salvi (+4 m)"""
    PW = [('mud_bricks', 12), ('packed_mud', 1)]
    # portal wall
    W.fill(3, 64, 0, 3, 68, 3, PW)
    for z in (1, 2):
        W.fill(3, 64, z, 3, 66, z, 'air')
        W.set(3, 67, z, 'mud_brick_slab[type=top]')
    for z in range(0, 4):
        W.set(3, 69, z, ['mossy_cobblestone_slab', 'andesite_slab', 'cobblestone_slab'])
    tiles(W, 2.88, 68.84, -0.02, 3.02, 69.02, 4.0, 'andesite', pos=(2.5, 69.2, None))
    # flat arch : fan of bricks on edge, white keystone (photo 4)
    for i in range(-11, 12):
        if abs(i) < 2:
            continue
        W.disp(W.pick([('terracotta', 5), ('granite', 2), ('packed_mud', 2), ('brown_terracotta', 1)]),
            (2.975, 67.82, 2.0 + i * 0.123), (0.08, 0.62, 0.098), qaxis('x', math.radians(i * 2.5)),
            pos=(2.5, 67.8, 2.0 + i * 0.123))
    W.disp(STN, (2.965, 67.86, 2.0), (0.1, 0.74, 0.3), pos=(2.5, 67.8, 2))
    for y, z in ((64.9, 0.72), (66.3, 0.7), (65.6, 3.1), (66.9, 3.1)):
        box(W, 2.955, y, z - 0.05, 3.0, y + 0.36, z + 0.28, 'andesite', pos=(2.5, y, z))
    beam(W, (3.02, 64, 1.05), (3.02, 67.5, 1.05), 0.05, 0.08, '-x', 'dark_prismarine', lift=-0.09)
    beam(W, (3.02, 64, 2.95), (3.02, 67.5, 2.95), 0.05, 0.08, '-x', 'dark_prismarine', lift=-0.06)
    r = W.rng
    for i in range(22):
        z = r.choice([r.uniform(0.05, 0.75), r.uniform(3.15, 3.8)])
        y = r.uniform(64.1, 67.2)
        w = r.uniform(0.1, 0.24)
        h = r.uniform(0.06, 0.13)
        box(W, 2.97, y, z - w / 2, 3.0, y + h, z + w / 2,
            r.choice(['andesite', 'stone', 'bricks', 'granite']), pos=(2.5, y, z), view=1.6)
    # open door leaf against the right wall
    for i in range(2):
        box(W, 4.0 + i * 0.8, 64.5, 3.02 - 0.12, 4.8 + i * 0.8 - 0.02, 67.4, 3.02 - 0.04, 'dark_oak_planks',
            pos=(4.8, 66.5, 2.2))
    # steps (0.5 m pitch per metre, as measured) with nosing
    for x in range(4, 18):
        h = STEP(x)
        for z in range(0, 4):
            top = int(math.floor(h))
            for y in range(63, top):
                W.set(x, y, z, 'stone_bricks')
            if h > top:
                W.set(x, top, z, [('stone_brick_slab', 4), ('cobblestone_slab', 2),
                    ('mossy_stone_brick_slab', 1)])
            else:
                W.set(x, top - 1, z, [('stone_bricks', 4), ('cobblestone', 2), ('mossy_stone_bricks', 1)])
    # half treads so that each riser is ~0.25 m
    for x in range(4, 12):
        h = STEP(x)
        box(W, x + 0.5, h, 0, x + 1.0, h + 0.25, 3.0, 'stone_bricks', pos=(x + 0.5, h + 0.7, 1.5))
    # sloped tile parapet on the right
    L = math.hypot(6, 3)
    for i in range(6):
        c = (4.5 + i, 65.35 + 0.5 * i, 3.42)
        W.disp('terracotta', c, (math.hypot(1, 0.5) + 0.01, 0.95, 0.5), qaxis('z', math.atan2(0.5, 1)),
            pos=(c[0], c[1] + 0.9, 2.8))
    # building bridging the passage (x 8..17)
    for y in range(64, 77):
        W.fill(8, y, 0, 8, y, 3, PW if y < 72 else LB)
        W.fill(17, y, 0, 17, y, 3, LB)
    for x in range(8, 18):
        for z in (0, 1, 2, 3):
            W.set(x, 71, z, 'mud_bricks')
    W.fill(9, 72, 0, 16, 72, 3, 'spruce_planks')
    for x in (8, 17):
        b = int(STEP(x)) if x == 8 else 68
        for z in (1, 2):
            for y in range(b, b + 4 if x == 8 else 71):
                W.set(x, y, z, 'air')
        if x == 8:
            W.set(8, 69, 1, 'mud_brick_stairs[facing=north,half=top]')
            W.set(8, 69, 2, 'mud_brick_stairs[facing=south,half=top]')
            for z in (1, 2):
                W.set(8, 66, z, 'stone_brick_slab')
        else:
            W.set(17, 70, 1, 'mud_brick_stairs[facing=north,half=top]')
            W.set(17, 70, 2, 'mud_brick_stairs[facing=south,half=top]')
    arc(W, 8.0, -1, 2.0, 68.9, 1.02, 1.32, 0, 180, 13, 0.07, 'bricks')
    # barrel vault inside the passage
    for x in range(9, 17):
        W.set(x, 70, 0, 'mud_brick_stairs[facing=north,half=top]')
        W.set(x, 70, 3, 'mud_brick_stairs[facing=south,half=top]')
    for x in (10, 14):
        W.set(x, 70, 1, 'lantern[hanging=true]')
    # facade over the passage: shuttered window + small one (photo 4)
    for y in (73, 74):
        W.set(8, y, 2, 'glass_pane')
    casement(W, 8.0, -1, 2, 3, 73, 75, cols=4, rows=4, reveal=False)
    shutter(W, 8.0, -1, 1.05, 1.95, 72.95, 75.02, 'gray_concrete_powder', straps=2, lift=0.03)
    W.set(8, 75, 1, 'glass_pane')
    for x in range(7, 19):
        for z in range(1, 4):
            W.set(x, 77, z, W.pick(RO) + '[type=bottom]')
    rafters(W, 8, 7.02, 76.98, 76.93, 0.9, 3.8, step=0.6)


def cloister(W):
    G = 68
    for x in range(18, 33):
        for z in range(-8, 12):
            for y in range(63, G - 1):
                W.set(x, y, z, 'dirt')
            e = x in (18, 19, 20, 30, 31, 32) or z in (-8, -7, -6, 9, 10, 11)
            W.set(x, G - 1, z, [('stone_bricks', 3), ('andesite', 2),
                ('terracotta', 1)] if e else 'grass_block')
    # murs de clôture
    for x in range(18, 33):
        for y in range(63, 74):
            for z in (-9, 12):
                W.set(x, y, z, LB)
    for z in range(-9, 13):
        for y in range(63, 74):
            W.set(33, y, z, LB)
            if not (z in (1, 2) and 68 <= y <= 70) and (z > 3 or z < 0 or y < 77) and W.air(17, y, z):
                W.set(17, y, z, LB)
    # galerie : colonnettes geminees, arcs, toit en appentis
    cols = [(21, z) for z in range(-5, 9, 2)] + [(29, z) for z in range(-5, 9, 2)] + [(x,
        -5) for x in range(23, 29, 2)] + [(x, 8) for x in range(23, 29, 2)]
    for x in range(21, 30):
        for z in range(-5, 9):
            if x in (21, 29) or z in (-5, 8):
                W.set(x, G, z, 'smooth_sandstone_slab')
                W.set(x, G + 3, z, LB)
                if (x, z) in cols or (x in (21, 29) and z in (-5, 8)):
                    W.set(x, G, z, 'smooth_sandstone')
                    W.fill(x, G + 1, z, x, G + 2, z, 'sandstone_wall')
                else:
                    W.set(x, G + 2, z, 'air')
    for z in (1, 2):
        W.set(21, G, z, 'air')
    W.set(21, G + 1, 1, 'air')
    W.set(21, G + 2, 1, 'air')
    for x in range(18, 33):
        for z in range(-8, 12):
            d = max(21 - x, x - 29, -5 - z, z - 8)
            if d >= 0:
                t = ['bottom', 'top', 'bottom', 'top'][min(d, 3)]
                y = G + 4 + d // 2
                W.set(x, y, z, W.pick(RO) + f'[type={t}]')
    # jardin
    for x in range(22, 29):
        W.set(x, G - 1, 1, 'gravel') if x != 25 else None
    for z in range(-4, 8):
        W.set(25, G - 1, z, 'gravel')
    for x in range(22, 29):
        W.set(x, G - 1, 2, 'gravel')
    fl = ['poppy', 'cornflower', 'lily_of_the_valley', 'oxeye_daisy', 'azure_bluet', 'allium', 'fern',
        'short_grass', 'short_grass']
    for x in range(22, 29):
        for z in range(-4, 8):
            if W.get(x, G - 1, z)[0].endswith('grass_block') and W.rng.random() < 0.45:
                W.set(x, G, z, fl)
    for x, z in ((23, -3), (27, -3), (23, 6), (27, 6)):
        W.fill(x, G, z, x, G + 3, z, 'oak_log')
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for y in (G + 3, G + 4):
                    if (dx or dz or y > G + 3) and (not (abs(dx) + abs(dz) == 2 and y == G + 4)):
                        W.set(x + dx, y, z + dz, 'oak_leaves[persistent=true]')
    W.set(25, G - 1, 1, 'water')
    W.set(25, G - 1, 2, 'water')
    for x in (24, 26):
        for z in (0, 1, 2, 3):
            W.set(x, G, z, 'stone_brick_wall') if z in (0, 3) else W.set(x, G - 1, z, 'stone_bricks')


# neighbours (volumes and street fronts only)
def neighbours(W):
    # n 8 : enduit, 9 m, encorbellements
    P = 'stripped_poplar_log'
    for y in range(64, 80):
        W.fill(-18, y, -18, -18, y, -10, BR)
        W.fill(-18, y, -18, -5, y, -18, BR if y < 77 else BR)
        if y >= 68:
            W.fill(-4, y, -18, -4, y, -10, P) if y < 78 else None
    for y in range(68, 78):
        W.fill(-18, y, -18, -4, y, -18, P)
    for y in (68, 72, 76):
        W.fill(-17, y, -17, -5, y, -10, 'spruce_planks')
    W.fill(-5, 64, -18, -5, 67, -10, 'dark_oak_planks')
    for z in (-18, -14, -10):
        W.fill(-5, 64, z, -5, 67, z, TB)
    for z in (-13, -12, -11, -17, -16, -15):
        W.fill(-5, 64, z, -5, 66, z, 'glass_pane')
    for z in range(-17, -9):
        W.set(-6, 64, z, 'dark_oak_planks')
        W.set(-6, 65, z, 'dark_oak_planks')
        W.set(-6, 66, z, 'dark_oak_planks')
    X = -3.0
    for i in range(12):
        z = -17.8 + i * 0.7
        box(W, -4, 67.68, z - 0.09, -2.9, 67.95, z + 0.09, TB, pos=(-3.4, 67.3, z))
        box(W, -3.02, 72.0, z - 0.08, -2.72, 72.2, z + 0.08, P, pos=(-2.6, 71.8, z))
    beam(W, (X, 72.3, -18), (X, 72.3, -9), 0.2, 0.3, '+x', P, maxl=1)
    beam(W, (X, 68.1, -18), (X, 68.1, -9), 0.2, 0.05, '+x', TB)
    for z in (-17.8, -13.9, -9.2):
        beam(W, (-4, 66.0, z), (-3.1, 67.68, z), 0.2, 0.2, '+z', TB, lift=-0.1)
    SG = 'light_gray_concrete_powder'
    for z in (-12, -17, -15):
        for y in (69, 70):
            W.set(-4, y, z, 'glass_pane')
        casement(W, X, 1, z, z + 1, 69, 71, cols=2, rows=3)
        if z == -12:
            for a in (-0.72, 1.04):
                shutter(W, X, 1, z + a, z + a + 0.68, 68.95, 71.05, 'poplar_planks', straps=2,
                    iron='stripped_poplar_log', battens=True)
        else:
            shutter(W, X, 1, z + 0.0, z + 0.49, 68.95, 71.05, 'poplar_planks', straps=2,
                iron='stripped_poplar_log', battens=True)
            shutter(W, X, 1, z + 0.51, z + 1.0, 68.95, 71.05, 'poplar_planks', straps=2,
                iron='stripped_poplar_log', battens=True)
    for y in (73, 74):
        W.set(-4, y, -12, 'glass_pane')
    casement(W, X, 1, -12, -11, 73, 75, cols=2, rows=3, wood='stripped_poplar_log')
    shutter(W, X, 1, -16.0, -15.51, 73.0, 75.0, 'poplar_planks', straps=2, iron='stripped_poplar_log',
        battens=True)
    shutter(W, X, 1, -15.49, -15.0, 73.0, 75.0, 'poplar_planks', straps=2, iron='stripped_poplar_log',
        battens=True)
    for z in range(-18, -9):
        dy = 0 if z > -14 else -1
        for x in range(-19, -2):
            y, t = WPROF[x]
            W.set(x, y + dy, z, W.pick(RO) + f'[type={t}]')
            for yy in range(y + dy + 1, 81):
                if (x, yy, z) in W.B and x >= -18:
                    W.set(x, yy, z, 'air')
    gable(W, -18, -18, -4, 77, P, -1)
    gable(W, -13, -18, -4, 77, P, 0)
    W.fill(-4, 77, -13, -4, 77, -10, P)
    rafters(W, -4, -2.02, 77.93, 77.44, -12.8, -9.2)
    rafters(W, -4, -2.02, 76.93, 76.44, -17.8, -14.2)
    # rang brique est (n 5-9) : 13 m, H 16.3
    for y in range(64, 80):
        W.fill(3, y, -21, 3, y, -9, LB)
        W.fill(9, y, -21, 9, y, -9, LB)
        W.fill(3, y, -21, 9, y, -21, LB)
        W.fill(4, y, -9, 9, y, -9, LB)
    W.fill(4, 79, -20, 8, 79, -10, 'spruce_planks')
    for z in range(-21, -8):
        for x in range(2, 11):
            h = 80 + 0.5 * ((x - 2) // 2) if x < 7 else 80 + 0.5 * ((10 - x) // 2)
            y = int(h)
            W.set(x, y, z, W.pick(RO) + f"[type={('bottom' if h == y else 'top')}]")
            if x in (5, 6, 7) and z in (-21, -9) and (h > 80):
                W.set(x, 80, z, LB)
    genoise(W, 3.0, -1, -21, -8, 78.7)
    for y in (68.0, 72.0, 75.9):
        tiles(W, 2.88, y - 0.12, -21, 3.0, y + 0.08, -8, 'bricks', step=2.6, pos=(2.4, y + 0.3, None))
    for i, z in enumerate((-20, -17, -14, -11)):
        W.fill(3, 64, z - 0, 3, 66, z + 1, 'glass_pane')
        W.fill(4, 64, z, 4, 66, z + 1, 'dark_oak_planks')
        arc(W, 3.0, -1, z + 1.0, 66.3, 1.05, 1.35, 20, 160, 9, 0.06, 'bricks')
        for y0 in (69, 73, 76):
            h = 2 if y0 != 76 else 1
            for y in range(y0, y0 + h):
                W.set(3, y, z, 'glass_pane')
            casement(W, 3.0, -1, z, z + 1, y0, y0 + h, cols=4, rows=4 if h == 2 else 2, reveal=False)
            shutter(W, 3.0, -1, z - 0.72, z - 0.04, y0 - 0.05, y0 + h + 0.05, 'gray_concrete_powder',
                straps=2)
            shutter(W, 3.0, -1, z + 1.04, z + 1.72, y0 - 0.05, y0 + h + 0.05, 'gray_concrete_powder',
                straps=2)
            box(W, 2.94, y0 + h + 0.05, z + 0.36, 3.0, y0 + h + 0.42, z + 0.64, STN,
                pos=(2.5, y0 + 1, z + 0.5))
            box(W, 2.9, y0 - 0.14, z - 0.1, 3.0, y0 - 0.02, z + 1.1, STN, pos=(2.5, y0 + 1, z + 0.5))
    # maison sud du portail (parcelle 7), murs aveugles en brique
    PW = [('mud_bricks', 14), ('packed_mud', 1)]
    for y in range(64, 77):
        W.fill(3, y, 4, 3, y, 13, PW)
        W.fill(17, y, 4, 17, y, 13, PW) if y < 77 else None
        W.fill(3, y, 13, 17, y, 13, PW)
        W.fill(3, y, 4, 17, y, 4, PW)
    for x in range(2, 19):
        h = 77 + 0.5 * ((x - 2) // 2) if x < 10 else 77 + 0.5 * ((18 - x) // 2)
        y = int(h)
        for z in range(4, 15):
            W.set(x, y, z, W.pick(RO) + f"[type={('bottom' if h == y else 'top')}]")
        for z in (4, 13):
            for yy in range(77, y):
                W.set(x, yy, z, LB)
    rafters(W, 3.0, 2.02, 77.0, 76.93, 4.3, 13.8, step=0.7)
    for z in (7, 11):
        for y in (69, 70, 73, 74):
            W.set(3, y, z, 'glass_pane')
        for y0 in (69, 73):
            shutter(W, 3.0, -1, z - 0.0, z + 0.49, y0 - 0.02, y0 + 2.02, 'gray_concrete_powder')
            shutter(W, 3.0, -1, z + 0.51, z + 1.0, y0 - 0.02, y0 + 2.02, 'gray_concrete_powder')
            stonequoins(W, 3.0, -1, z, z + 1, y0, y0 + 2, k=3)
    W.set(3, 64, 9, 'spruce_door[facing=east,half=lower]')
    W.set(3, 65, 9, 'spruce_door[facing=east,half=upper]')
    W.set(4, 64, 9, 'mud_bricks')
    W.set(4, 65, 9, 'mud_bricks')
