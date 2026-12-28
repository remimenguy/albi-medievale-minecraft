"""Rue Sainte-Cécile, première carte : façades mesurées sur photos redressées."""
# Exterior shell. x: east+, z: south+. Street level = y 64. Heights = metres measured on the rectified photos.
import math
from nbt import *
TB = 'dark_oak_log'
TU = 'stripped_dark_oak_log'
BR = 'bricks'
LB = 'mud_bricks'


def beam(W, p1, p2, w, d, n, st=TU, out=0.35, maxl=2.0, lift=0.0, view=2.5):
    """timber lying on a facade. p1,p2 = 3D points on the facade plane; n = outward normal ('+x','-x','+z','-z')"""
    d3 = [p2[i] - p1[i] for i in range(3)]
    L = math.sqrt(sum((v * v for v in d3)))
    k = max(1, math.ceil(L / maxl - 1e-06))
    s = 1 if n[0] == '+' else -1
    if n[1] == 'x':
        q = qaxis('x', math.atan2(d3[2], d3[1]))
        sz = (d, L / k, w)
    else:
        q = qaxis('z', math.atan2(-d3[0], d3[1]))
        sz = (w, L / k, d)
    for i in range(k):
        c = [p1[j] + d3[j] * (i + 0.5) / k for j in range(3)]
        a = 0 if n[1] == 'x' else 2
        c[a] += s * (d / 2 - 0.02 + lift)
        pos = list(c)
        pos[a] += s * out
        W.disp(st, c, sz, q, pos=pos, view=view)


def box(W, x0, y0, z0, x1, y1, z1, st, pos=None, view=2.5):
    W.disp(st, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), pos=pos,
        view=view)


def tiles(W, x0, y0, z0, x1, y1, z1, st, step=1.0, pos=None):
    """box split so that the texture keeps a 1 m scale"""

    def cuts(a, b):
        k = max(1, round((b - a) / step))
        return [(a + (b - a) * i / k, a + (b - a) * (i + 1) / k) for i in range(k)]

    for a, b in cuts(x0, x1):
        for c, d in cuts(y0, y1):
            for e, f in cuts(z0, z1):
                p = None
                if pos:
                    p = (pos[0] if pos[0] is not None else (a + b) / 2,
                        pos[1] if pos[1] is not None else (c + d) / 2,
                        pos[2] if pos[2] is not None else (e + f) / 2)
                box(W, a, c, e, b, d, f, st, pos=p)


def casement(W, X, s, z0, z1, y0, y1, cols=4, rows=5, reveal=True, wood='white_concrete', depth=0.12):
    """white 2-leaf casement with small panes, set 0.42 m behind the facade plane X (normal s along x)"""
    x = X - s * depth
    p = (X + s * 0.3, (y0 + y1) / 2, (z0 + z1) / 2)

    def b(ya, yb, za, zb, t=0.05):
        xa, xb = sorted((x - s * 0.0, x + s * t))
        box(W, xa, ya, za, xb, yb, zb, wood, pos=p, view=1.6)

    f = 0.07
    b(y0, y1, z0, z0 + f)
    b(y0, y1, z1 - f, z1)
    b(y0, y0 + f, z0, z1)
    b(y1 - f, y1, z0, z1)
    m = (z0 + z1) / 2
    b(y0, y1, m - 0.05, m + 0.05, 0.07)
    for i in range(1, cols):
        if i * 2 != cols:
            zc = z0 + (z1 - z0) * i / cols
            b(y0, y1, zc - 0.014, zc + 0.014, 0.035)
    for i in range(1, rows):
        yc = y0 + (y1 - y0) * i / rows
        b(yc - 0.014, yc + 0.014, z0, z1, 0.035)
    if reveal:
        xa, xb = sorted((X - s * 0.0, X - s * depth))
        for za, zb in ((z0 - 0.0, z0 + 0.035), (z1 - 0.035, z1 + 0.0)):
            box(W, xa, y0, za, xb, y1, zb, wood, pos=p, view=1.6)


def shutter(W, X, s, z0, z1, y0, y1, st, straps=3, iron='black_concrete', lift=0.02, battens=False):
    p = (X + s * 0.5, (y0 + y1) / 2, (z0 + z1) / 2)
    xa, xb = sorted((X + s * lift, X + s * (lift + 0.06)))
    tiles(W, xa, y0, z0, xb, y1, z1, st, step=1.0, pos=p)
    for i in range(straps):
        y = y0 + (y1 - y0) * ((i + 0.5) / straps if straps < 3 else 0.09 + 0.41 * i)
        xa, xb = sorted((X + s * (lift + 0.05), X + s * (lift + 0.085)))
        if battens:
            box(W, xa, y - 0.06, z0 + 0.03, xb, y + 0.06, z1 - 0.03, iron, pos=p)
        else:
            box(W, xa, y - 0.022, z0 + 0.04, xb, y + 0.022, z1 - 0.1, iron, pos=p)


# street
STREET = [('cobblestone', 46), ('andesite', 26), ('stone', 8), ('tuff', 14), ('mossy_cobblestone', 2),
    ('gravel', 4)]


def street(W):
    for z in range(-26, 17):
        for x in range(-5, 3):
            W.set(x, 63, z, STREET)
        # caniveau central
        W.set(-1, 63, z, [('stone_bricks', 5), ('cracked_stone_bricks', 2), ('mossy_stone_bricks', 2)])
    for x in range(-22, -5):
        # rue transversale au nord
        for z in range(-25, -18):
            W.set(x, 63, z, STREET)
    for x in range(-20, -5):
        for z in range(6, 9):
            W.set(x, 63, z, [('coarse_dirt', 3), ('gravel', 2), ('cobblestone', 2)])
    for x in range(-24, -18):
        for z in range(-18, 9):
            W.set(x, 63, z, [('coarse_dirt', 4), ('gravel', 2), ('dirt_path', 3)])


# roofs of the west row (LiDAR profile)
RO = [('waxed_exposed_cut_copper_slab', 8), ('granite_slab', 2), ('polished_granite_slab', 2),
    ('waxed_cut_copper_slab', 1)]
WPROF = {-2: (77, 'top'), -3: (77, 'top'), -4: (78, 'bottom'), -5: (78, 'bottom'), -6: (78, 'top'),
    -7: (78, 'top'), -8: (79, 'bottom'), -9: (79, 'bottom'), -10: (79, 'bottom'), -11: (78, 'top'),
    -12: (78, 'top'), -13: (78, 'bottom'), -14: (78, 'bottom'), -15: (77, 'top'), -16: (77, 'top'),
    -17: (77, 'bottom'), -18: (77, 'bottom'), -19: (76, 'top')}


def westroof(W, z0, z1, xf, dy=0):
    for z in range(z0, z1 + 1):
        for x in range(-19, xf + 1):
            y, t = WPROF[x]
            W.set(x, y + dy, z, W.pick(RO) + f'[type={t}]')
    # faitage
    for z in range(z0, z1 + 1):
        W.disp('terracotta', (-8.5, 79.55 + dy, z + 0.5), (0.34, 0.2, 1.0), pos=(-8.5, 80.2 + dy, z + 0.5))


def gable(W, z, x0, x1, y0, st, dy=0):
    for x in range(x0, x1 + 1):
        y, t = WPROF[x]
        for yy in range(y0, y + dy):
            W.set(x, yy, z, st)


def rafters(W, x0, x1, y0, y1, z0, z1, step=0.8, st=TB, w=0.11, h=0.13):
    """visible rafters under an eave overhang running in x"""
    k = int(round((z1 - z0) / step))
    L = math.hypot(x1 - x0, y1 - y0)
    q = qaxis('z', math.atan2(-(x1 - x0), y1 - y0))
    for i in range(k + 1):
        z = z0 + (z1 - z0) * i / k
        c = ((x0 + x1) / 2, (y0 + y1) / 2, z)
        W.disp(st, c, (h, L, w), q, pos=(c[0], c[1] - 0.35, c[2]))


# N 10
def n10(W):
    # t = metres north of the party line 12/10
    Z = lambda t: -1.0 - t
    xb = -18
    W.fill(-17, 63, -8, -6, 63, -3, [('bricks', 3), ('terracotta', 2), ('granite', 1)])
    for y in range(64, 68):
        W.fill(-18, y, -9, -5, y, -9, BR)
        W.fill(-18, y, -9, -18, y, -2, BR)
        W.fill(-18, y, -2, -5, y, -2, 'packed_mud')
    for y in range(68, 78):
        W.fill(-18, y, -9, -4, y, -9, BR)
        W.fill(-18, y, -9, -18, y, -2, BR)
        W.fill(-18, y, -2, -4, y, -2, BR if y > 75 else 'packed_mud')
        W.fill(-4, y, -9, -4, y, -2, BR)
    for z in (-9, -2):
        gable(W, z, -18, -4, 77, BR)
    for y, m in ((67, 'spruce_planks'), (71, 'oak_planks'), (75, 'spruce_planks')):
        W.fill(-17, y, -8, -5 if y > 67 else -6, y, -3, m)
    W.fill(-4, 67, -9, -4, 67, -2, 'dark_oak_slab[type=top]')
    # return wall of the jetty seen from the south (z=-2 column, x=-4): clear brick
    # ground floor front (x=-5)
    W.fill(-5, 64, -9, -5, 67, -2, 'dark_oak_planks')
    for z in (-9, -5, -2):
        W.fill(-5, 64, z, -5, 67, z, TB)
    for z in (-4, -3):
        W.fill(-5, 64, z, -5, 66, z, 'glass_pane')
    for z in (-7, -6):
        W.fill(-5, 64, z, -5, 66, z, 'air')
        W.set(-5, 63, z, 'terracotta')
    W.fill(-6, 64, -8, -6, 67, -8, 'dark_oak_planks')
    W.fill(-6, 64, -7, -6, 67, -6, 'dark_oak_planks')
    W.fill(-6, 64, -5, -6, 66, -5, TB)
    for z, h in ((-6, 'left'), (-7, 'right')):
        W.set(-6, 64, z, f'spruce_door[facing=west,half=lower,hinge={h}]')
        W.set(-6, 65, z, f'spruce_door[facing=west,half=upper,hinge={h}]')
    X = -4.0
    # brick sill of the shop window, stone bases of the posts
    tiles(W, -4.46, 64, Z(2.98), X + 0.1, 64.32, Z(1.0), 'bricks', pos=(X + 0.4, 64.5, None))
    box(W, -4.5, 64.32, Z(3.0), X + 0.16, 64.4, Z(1.0), 'terracotta', pos=(X + 0.4, 64.6, Z(2)))
    for a, b in ((-0.08, 1.0), (3.0, 4.0), (7.0, 8.0)):
        box(W, -4.95, 64, Z(b) - 0.03, X + 0.1, 64.42, Z(a) + 0.03, 'andesite',
            pos=(X + 0.5, 64.6, Z((a + b) / 2)))
    # window frame, fascia
    for t in (1.04, 1.98, 2.96):
        beam(W, (-4.44, 64.4, Z(t)), (-4.44, 67, Z(t)), 0.08, 0.07, '+x', TB, out=0.5)
    beam(W, (X, 67.04, Z(0)), (X, 67.04, Z(8)), 0.16, 0.07, '+x', TB)
    beam(W, (X, 67.36, Z(0)), (X, 67.36, Z(8)), 0.24, 0.12, '+x', TB)
    # brackets carrying the jetty
    for t in (0.18, 3.12, 3.9, 7.82):
        beam(W, (X, 65.8, Z(t)), (X + 0.84, 67.3, Z(t)), 0.2, 0.2, '+z', TB, lift=-0.08)
    # jetty underside: boards + joists, with heads visible under the sill beam
    for i in range(11):
        t = 0.12 + i * 0.776
        box(W, -4.0, 67.3, Z(t) - 0.09, -2.86, 67.51, Z(t) + 0.09, TB, pos=(-3.4, 66.9, Z(t)))
    beam(W, (-3.35, 67.22, Z(0)), (-3.35, 67.22, Z(8)), 0.18, 0.18, '+x', TB)
    # upper floors (x=-4, face x=-3)
    X = -3.0
    for z in (-3, -6):
        for y in (69, 70, 73, 74):
            W.set(-4, y, z, 'glass_pane')
    for t0 in (1, 4):
        for y0, y9 in ((69, 70.92), (73, 74.95)):
            casement(W, X, 1, Z(t0 + 1), Z(t0), y0, y9)
            beam(W, (X, y0 - 0.06, Z(t0 - 0.18)), (X, y0 - 0.06, Z(t0 + 1.18)), 0.14, 0.13, '+x', TB)

    def B(t1, y1, t2, y2, w, st=TU, d=0.06, lift=0):
        beam(W, (X, y1, Z(t1)), (X, y2, Z(t2)), w, d, '+x', st, lift=lift)

    # sabliere basse
    B(0, 67.86, 8, 67.86, 0.36, TB, 0.09)
    for f0, f1, k in ((68.04, 70.95, 0), (71.5, 75.0, 1)):
        B(0.11, f0, 0.11, f1, 0.22, TB, 0.075)
        B(7.89, f0, 7.89, f1, 0.22, TB, 0.075)
        B(0.46, f0, 0.62, f1, 0.14)
        w0 = 69 if k == 0 else 73
        B(0.92, f0, 0.92, f1, 0.15)
        B(2.08, f0, 2.08, f1, 0.15)
        B(1.5, f0, 1.5, w0 - 0.1, 0.13)
        B(3.92, f0, 3.92, f1, 0.15)
        B(5.08, f0, 5.08, f1, 0.15)
        B(4.5, f0, 4.5, w0 - 0.1, 0.13)
        B(2.72, f0, 2.26, f1, 0.16)
        B(2.98, f0, 2.92, f1, 0.13)
        B(3.2, f0, 3.2, f1, 0.13)
        B(3.34, f0, 3.78, f1, 0.15, lift=0.012)
        B(6.35, f0, 5.32, f1, 0.17, lift=0.012)
        B(6.62, f0, 6.62, f1, 0.14)
        B(6.8, f0, 7.66, f1, 0.15)
    B(0, 71.05, 8, 71.05, 0.2, TB, 0.09)
    B(0, 71.42, 8, 71.42, 0.17, TB, 0.075)
    for t0 in (1, 4):
        B(t0 - 0.2, 71.03, t0 + 1.2, 71.03, 0.2, TB, 0.15)
    B(0, 75.12, 8, 75.12, 0.2, TB, 0.085)
    for t0 in (1, 4):
        B(t0 - 0.15, 75.04, t0 + 1.15, 75.04, 0.16, TB, 0.13)
    # attic band : studs, braces, dark openings
    for t in (2, 3, 5, 6):
        W.set(-4, 76, int(Z(t + 1)), 'dark_oak_planks')
    for t in (0.11, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 7.89):
        B(t, 75.2, t, 77.95, 0.15, TB)
    for a, b in ((0.2, 0.92), (4.95, 4.05), (7.08, 7.8)):
        B(a, 75.25, b, 77.9, 0.13)
    B(0, 77.02, 8, 77.02, 0.12, TB, 0.05)
    B(0, 75.98, 8, 75.98, 0.1, TB, 0.05)
    # jetty return (south side), z=-1 plane
    for y1, y2 in ((68.04, 70.95), (71.5, 75.0), (75.2, 77.4)):
        beam(W, (-3.1, y1, -1.0), (-3.1, y2, -1.0), 0.2, 0.06, '+z', TB)
        beam(W, (-3.9, y1, -1.0), (-3.42, y2, -1.0), 0.13, 0.05, '+z', TU)
    for y in (67.86, 71.2, 75.12):
        beam(W, (-4, y, -1.0), (-3.0, y, -1.0), 0.24, 0.07, '+z', TB)
    westroof(W, -9, -2, -3)
    rafters(W, -4, -2.02, 77.93, 77.44, -8.8, -2.2)
    # street lantern on its wrought iron bracket (position measured on photo 3)
    zc = Z(2.95)
    IRON = 'black_concrete'
    beam(W, (-3.0, 69.35, zc), (-2.3, 69.35, zc), 0.045, 0.045, '+z', IRON, out=0)
    beam(W, (-3.0, 68.75, zc), (-2.5, 69.33, zc), 0.035, 0.035, '+z', IRON, out=0)
    box(W, -3.0, 68.6, zc - 0.05, -2.95, 69.55, zc + 0.05, IRON, pos=(-2.7, 69.3, zc))
    box(W, -2.37, 69.02, zc - 0.02, -2.33, 69.35, zc + 0.02, IRON, pos=(-2.0, 69.3, zc))
    W.disp('waxed_exposed_copper_lantern[hanging=true]', (-2.35, 68.62, zc), (1.3, 1.3, 1.3),
        pos=(-2.35, 68.3, zc), bright=(15, 15))
    W.set(-3, 68, -4, 'light[level=13]')
    # enseignes : memes emplacements et memes tailles que sur les photos, version medievale
    box(W, -3.9, 66.55, Z(2.05), -3.82, 67.12, Z(1.25), 'dark_oak_planks', pos=(-3.5, 66.8, Z(1.65)))
    W.text((-3.805, 66.73, Z(1.65)), -90, [{'text': 'DRAPIER\n', 'color': '#d8c79a', 'bold': True},
        {'text': 'Laine & Pastel', 'color': '#d8c79a'}], scale=0.41, width=90)
    box(W, -3.02, 69.86, Z(1.62), -2.965, 70.02 - 0.0, Z(1.38), 'white_concrete',
        pos=(-2.7, 69.9, Z(1.5))) if False else None
    plaque(W, -2.93, 68.5, Z(1.5), '10')


def plaque(W, x, y, z, n):
    box(W, x - 0.03, y - 0.085, z - 0.14, x, y + 0.085, z + 0.14, 'white_concrete', pos=(x + 0.3, y, z))
    W.text((x + 0.01, y - 0.07, z), -90, [{'text': n, 'color': '#20304a', 'bold': True}], scale=0.58)


# N 12
def n12(W):
    # t = metres south of the party line
    Z = lambda t: -1.0 + t
    W.fill(-17, 63, -1, -6, 63, 4, [('stone_bricks', 2), ('andesite', 2), ('bricks', 1)])
    for y in range(64, 78):
        W.fill(-18, y, -1, -18, y, 5, BR)
        W.fill(-18, y, 5, -5, y, 5, BR)
        W.fill(-5, y, -1, -5, y, 5, BR)
    gable(W, 5, -18, -5, 77, BR)
    for y, m in ((67, 'spruce_planks'), (71, 'oak_planks'), (75, 'spruce_planks')):
        W.fill(-17, y, -1, -6, y, 4, m)
    X = -4.0

    def B(t1, y1, t2, y2, w, st=TU, d=0.06, lift=0):
        beam(W, (X, y1, Z(t1)), (X, y2, Z(t2)), w, d, '+x', st, lift=lift)

    # right-hand shop window (3 m) + left-hand bay under its dark hood
    for z in (-1, 0, 1):
        for y in (64, 65):
            W.set(-5, y, z, 'glass_pane')
    W.fill(-5, 64, 2, -5, 65, 2, TB)
    W.set(-5, 64, 3, 'spruce_door[facing=west,half=lower,hinge=right]')
    W.set(-5, 65, 3, 'spruce_door[facing=west,half=upper,hinge=right]')
    for y in (64, 65):
        W.set(-5, y, 4, 'glass_pane')
    W.fill(-5, 64, 5, -5, 66, 5, TB)
    W.fill(-5, 66, 3, -5, 66, 4, 'dark_oak_planks')
    tiles(W, -4.46, 64, Z(0.02), X + 0.08, 64.28, Z(2.98), 'bricks', pos=(X + 0.4, 64.5, None))
    box(W, -4.5, 64.28, Z(0.02), X + 0.14, 64.36, Z(2.98), 'terracotta', pos=(X + 0.4, 64.6, Z(1.5)))
    B(0.06, 64.0, 0.06, 67.0, 0.14, TB)
    B(2.98, 64.2, 2.98, 66.1, 0.16, TB, 0.075)
    for t in (1.0, 2.0):
        beam(W, (-4.44, 64.36, Z(t)), (-4.44, 66, Z(t)), 0.06, 0.06, '+x', TB, out=0.5)
    # poitrail
    B(0, 66.2, 3.05, 66.2, 0.24, TB, 0.1)
    B(2.92, 65.45, 2.3, 66.12, 0.17, TB, 0.09, lift=0.0)
    B(0.1, 65.45, 0.62, 66.12, 0.15, TB, 0.09)
    for t in (1.0, 1.53, 2.15):
        B(t, 66.32, t, 67.0, 0.14, TB)
    B(0, 67.13, 7, 67.13, 0.26, TB, 0.085)
    B(0, 67.5, 7, 67.5, 0.14, TB, 0.075)
    for t in (0.6, 1.35, 2.1, 2.7):
        B(t, 67.26, t, 67.43, 0.12, TB)
    f0, f1 = (67.57, 71.08)
    for s_, o in ((0, 0.0),):
        B(0.08, f0, 0.08, f1, 0.15, TB)
        B(0.17, f0, 0.8, f1, 0.14, lift=0.01)
        B(0.96, f0, 0.96, f1, 0.15)
        B(1.46, f0, 1.46, f1, 0.14)
        B(2.84, f0, 2.84, f1, 0.14)
        B(2.15, f0, 2.15, 68.25, 0.13)
        B(3.12, f0, 3.34, f1, 0.17, TB)
        B(3.62, f0, 3.62, f1, 0.13)
        B(3.98, f0, 3.98, f1, 0.14)
        B(5.36, f0, 5.36, f1, 0.14)
        B(4.67, f0, 4.67, 68.25, 0.13)
        B(5.62, f0, 6.2, f1, 0.14, lift=0.01)
        B(6.42, f0, 6.42, f1, 0.13)
        B(6.9, f0, 6.9, f1, 0.18, TB)
    B(0, 71.2, 7, 71.2, 0.22, TB, 0.085)
    # maroon closed shutters with strap hinges, first floor (1.20 x 2.75 m)
    for c in (2.15, 4.67):
        z = Z(c)
        for y in (69, 70):
            W.set(-5, y, math.floor(z), 'glass_pane')
        shutter(W, X, 1, z - 0.61, z - 0.01, 68.3, 71.03, 'stripped_mangrove_log')
        shutter(W, X, 1, z + 0.01, z + 0.61, 68.3, 71.03, 'stripped_mangrove_log')
    # second floor
    f0, f1 = (71.31, 74.92)
    for zi in (1, 4):
        for y in (73, 74):
            W.set(-5, y, zi, 'glass_pane')
    for t0 in (2.0, 5.0):
        casement(W, X, 1, Z(t0), Z(t0 + 1), 73, 75, cols=4, rows=4)
        B(t0 - 0.2, 72.92, t0 + 1.2, 72.92, 0.16, TB, 0.12)
        B(t0 - 0.09, f0, t0 - 0.09, f1, 0.14)
        B(t0 + 1.09, f0, t0 + 1.09, f1, 0.14)
        B(t0 + 0.5, f0, t0 + 0.5, 72.84, 0.12)
        shutter(W, X, 1, Z(t0 - 0.92), Z(t0 - 0.1), 72.95, 75.0, 'poplar_planks', straps=2,
            iron='stripped_poplar_log', lift=0.07, battens=True)
    B(0.08, f0, 0.08, f1, 0.15, TB)
    B(0.22, f0, 1.0, f1, 0.14, lift=0.01)
    B(1.26, f0, 1.26, f1, 0.13)
    B(3.4, f0, 3.4, f1, 0.14)
    B(3.62, f0, 4.0, f1, 0.13)
    B(6.9, f0, 6.9, f1, 0.18, TB)
    B(6.3, f0, 6.62, f1, 0.12)
    B(0, 75.0, 7, 75.0, 0.18, TB, 0.085)
    B(0, 75.5, 7, 75.5, 0.18, TB, 0.075)
    for t in (0.4, 1.1, 1.8, 2.5, 3.2, 3.9, 4.6, 5.3, 6.0):
        B(t, 75.08, t, 75.42, 0.13, TB)
    # attic : posts + St Andrew's crosses
    f0, f1 = (75.59, 77.9)
    for t in (0.08, 1.45, 1.95, 3.3, 3.8, 5.15, 5.65, 6.92):
        B(t, f0, t, f1, 0.14, TB)
    for a, b in ((0.16, 1.38), (3.88, 5.08), (5.73, 6.84)):
        B(a, f0, b, f1, 0.12)
        B(b, f0, a, f1, 0.12, lift=0.012)
    # dark hood of the left bay (0.62 m projection, 2.75 -> 4.0 m) with its zinc edge, big post and brace
    tiles(W, -4, 66.75, Z(3.2), -3.38, 67.98, Z(7.0), TB, pos=(-3.0, 67.3, None))
    box(W, -4, 67.98, Z(3.17), -3.34, 68.03, Z(7.0), 'gray_terracotta', pos=(-3.1, 68.4, Z(5)))
    beam(W, (-3.38, 66.86, Z(3.2)), (-3.38, 66.86, Z(7)), 0.2, 0.05, '+x', TB)
    box(W, -4.0, 64, Z(3.02), -3.66, 66.75, Z(3.36), TB, pos=(-3.3, 65.5, Z(3.0)))
    box(W, -4.04, 64, Z(2.99), -3.62, 64.3, Z(3.39), 'andesite', pos=(-3.3, 64.5, Z(3.0)))
    beam(W, (-3.7, 65.75, Z(3.36)), (-3.7, 66.75, Z(3.98)), 0.16, 0.16, '+x', TB, lift=-0.1)
    beam(W, (-3.7, 65.75, Z(6.9)), (-3.7, 66.75, Z(6.3)), 0.16, 0.16, '+x', TB, lift=-0.1)
    box(W, -4.0, 64, Z(6.72), -3.7, 66.75, Z(7.0), TB, pos=(-3.3, 65.5, Z(6.8)))
    # enseigne en drapeau (0,9 x 1 m) et plaque
    zc = Z(2.3)
    box(W, -3.95, 66.62, zc - 0.05, -3.1, 67.55, zc + 0.05, 'dark_oak_planks', pos=(-3.4, 67.1, zc + 0.4))
    beam(W, (-4, 67.62, zc), (-3.02, 67.62, zc), 0.05, 0.05, '+z', 'black_concrete', out=0.2)
    for yaw, dz in ((0, 0.065), (180, -0.065)):
        W.text((-3.525, 66.78, zc + dz), yaw, [{'text': 'TAVERNE\n', 'color': '#d8c79a', 'bold': True},
            {'text': 'du Pastel', 'color': '#d8c79a'}], scale=0.6, width=90)
    plaque(W, -3.9, 67.98, Z(1.46), '12')
    # south flank
    for y in (67.2, 71.2, 75.0):
        beam(W, (-18, y, 6.0), (-4, y, 6.0), 0.24, 0.06, '+z', TB)
    for y1, y2 in ((67.3, 71.1), (71.3, 74.9), (75.1, 77.0)):
        for i in range(8):
            beam(W, (-17.8 + i * 1.95, y1, 6.0), (-17.8 + i * 1.95, y2, 6.0), 0.17, 0.05, '+z', TU)
        for i in (0, 3, 6):
            beam(W, (-17.7 + i * 1.95, y1, 6.0), (-16.0 + i * 1.95, y2, 6.0), 0.14, 0.04, '+z', TU)
    for x, y in ((-9, 68), (-14, 72), (-8, 72)):
        for yy in (y, y + 1):
            W.set(x, yy, 5, 'glass_pane')
    westroof(W, -1, 5, -4)
    rafters(W, -5, -3.02, 78.0, 77.93, -0.8, 5.8)


def rear(W):
    """rear elevation (not visible on the photos: plain timber frame, small windows)"""
    for z in (-7, -4):
        for y in (69, 70, 73, 74):
            W.set(-18, y, z, 'glass_pane')
    for z in (1, 3):
        for y in (68, 69, 72, 73):
            W.set(-18, y, z, 'glass_pane')
    for z, h in ((-6, 'left'), (2, 'right')):
        W.set(-18, 64, z, f'spruce_door[facing=east,half=lower,hinge={h}]')
        W.set(-18, 65, z, f'spruce_door[facing=east,half=upper,hinge={h}]')
    for y in (67.2, 71.2, 75.1):
        beam(W, (-18, y, -9), (-18, y, -1), 0.24, 0.06, '-x', TB)
    for y in (67.2, 71.2, 75.1):
        beam(W, (-18, y, -1), (-18, y, 6), 0.24, 0.06, '-x', TB)
    for z in (-8.9, -7.15, -5.85, -4.1, -2.9, -1.0, 0.9, 2.1, 2.9, 4.1, 5.9):
        beam(W, (-18, 64, z), (-18, 77, z), 0.18, 0.05, '-x', TU, maxl=3)
    # souche de cheminee mitoyenne
    W.fill(-13, 77, -9, -12, 82, -9, BR)
    W.fill(-13, 77, -2, -12, 82, -2, BR)
    for z in (-9, -2):
        for x in (-13, -12):
            W.set(x, 83, z, 'brick_slab')
