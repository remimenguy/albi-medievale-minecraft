"""Maisons : gabarits, pans de bois, encorbellements, étages, escaliers, mobilier."""
from core import *
from collections import deque, defaultdict
import toits as TT
N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
DN = {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}
ROOF = [('waxed_exposed_cut_copper_slab', 8), ('granite_slab', 2), ('polished_granite_slab', 2),
    ('waxed_cut_copper_slab', 0.4)]
BRK = [[('bricks', 12), ('granite', 1)], [('bricks', 7), ('mud_bricks', 3)],
    [('mud_bricks', 6), ('bricks', 2)], [('bricks', 9), ('polished_granite', 2), ('mud_bricks', 1)]]
PLA = ['stripped_poplar_log', 'white_terracotta', 'smooth_sandstone', 'packed_mud', 'bone_block',
    'mud_bricks', 'bricks', 'bricks', 'bricks', 'terracotta']
WOOD = ['dark_oak', 'spruce', 'dark_oak', 'oak']
SHUT = ['spruce', 'dark_oak', 'mangrove', 'poplar', 'oak']
STN = 'mushroom_stem'
UP = {3: ['PWP'], 4: ['PWWP'], 5: ['PIWIP', 'PWIWP'], 6: ['PIWWIP', 'PWIIWP', 'PWWIIP'],
    7: ['PWWPWWP', 'PIWPWIP'], 8: ['PIWWWWIP', 'PWWIIWWP'], 9: ['PIWIPIWIP', 'PWWIPIWWP', 'PIWWPWWIP'],
    10: ['PIWWIPIWIP', 'PWWPIIPWWP'], 11: ['PIWWIPIWWIP', 'PWWPIWIPWWP'], 12: ['PIWWIPPIWWIP',
    'PIWIPWWPIWIP'], 13: ['PIWWIPIPIWWIP', 'PWWPIWWWIPWWP']}


def pat(D, L, r, fill):
    if L in D:
        return r.choice(D[L])
    if L < 3:
        return fill * L
    a = r.choice(D[6])
    return a + pat(D, L - 6, r, fill)


GM = {3: ['BDB'], 4: ['BBDB'], 5: ['BBDBB', 'BDBAB'], 6: ['BDBAAB', 'BAABDB'], 7: ['BDBAAAB', 'BAAABDB'],
    8: ['BDBAAAAB'], 9: ['BAABDBAAB', 'BDBAAABAB'], 12: ['BAABDBBBBAAB', 'BAAABDBBAAAB']}
GS = {3: ['BWB'], 4: ['BWBB'], 5: ['BBWBB'], 6: ['BBWBBB', 'BWBBWB'], 7: ['BBBWBBB'], 8: ['BWBBBBWB'],
    9: ['BBWBBBWBB'], 12: ['BWBBBWWBBBWB']}
METIERS = ['drapier', 'forgeron', 'tavernier', 'boulanger', 'tanneur', 'tonnelier', 'epicier', 'potier',
    'pastelier', 'logis', 'logis', 'logis', 'ecurie']
# objets poses contre un mur : (bloc bas, bloc haut)
WALLIT = {'drapier': ['loom', ('barrel[facing=up]', 'white_wool'), ('blue_wool', 'light_blue_wool'),
    ('red_wool', 'yellow_wool'), 'chest[facing=%F]', ('spruce_slab[type=bottom]', None)],
    'forgeron': ['smithing_table', 'blast_furnace[facing=%F]', 'anvil[facing=%S]',
    'grindstone[face=floor,facing=%F]', 'cauldron', ('coal_block', None), 'barrel[facing=up]'],
    'tavernier': [('barrel[facing=%F]', 'barrel[facing=%F]'), ('barrel[facing=%F]', 'barrel[facing=%F]'),
    'barrel[facing=up]', 'cauldron', ('barrel[facing=up]', 'lantern')],
    'boulanger': ['smoker[facing=%F,lit=true]', ('hay_block', None), 'barrel[facing=up]', 'crafting_table',
    ('composter', None), 'chest[facing=%F]'], 'tanneur': ['water_cauldron[level=3]', ('brown_wool', None),
    'barrel[facing=up]', ('stripped_oak_log', 'brown_carpet'), 'cauldron', 'loom'],
    'tonnelier': [('barrel[facing=up]', 'barrel[facing=up]'), 'crafting_table', 'stonecutter[facing=%F]',
    ('oak_log', 'oak_log'), 'barrel[facing=%F]'], 'epicier': ['barrel[facing=up]',
    ('barrel[facing=%F]', 'decorated_pot[facing=%F]'), ('chest[facing=%F]', None), ('melon', None),
    ('barrel[facing=up]', 'red_candle[lit=true]'), ('hay_block', None)],
    'potier': ['decorated_pot[facing=%F]', ('clay', 'decorated_pot[facing=%F]'),
    'furnace[facing=%F,lit=true]', ('terracotta', 'flower_pot'), 'barrel[facing=up]'],
    'pastelier': [('blue_wool', None), 'barrel[facing=up]', ('blue_concrete_powder', None),
    'water_cauldron[level=3]', ('light_blue_wool', 'blue_wool'), 'cartography_table'],
    'ecurie': [('hay_block', 'hay_block'), ('hay_block', None), 'water_cauldron[level=2]',
    'composter[level=5]', 'barrel[facing=up]'], 'logis': ['crafting_table', 'barrel[facing=up]',
    ('bookshelf', 'bookshelf'), 'chest[facing=%F]', ('barrel[facing=up]', 'potted_fern'), 'cauldron',
    'smoker[facing=%F]'], 'salle': [('bookshelf', 'bookshelf'), 'chest[facing=%F]', 'barrel[facing=up]',
    ('spruce_planks', 'decorated_pot[facing=%F]'), 'loom', 'lectern[facing=%F]', 'water_cauldron[level=3]',
    ('barrel[facing=up]', 'candle[candles=3,lit=true]')], 'chambre': ['chest[facing=%F]',
    ('spruce_planks', 'candle[candles=2,lit=true]'), ('bookshelf', None), 'barrel[facing=up]',
    ('spruce_planks', 'potted_poppy')], 'comble': [('hay_block', 'hay_block'), ('hay_block', None),
    'barrel[facing=up]', ('barrel[facing=up]', 'barrel[facing=up]'), ('white_wool', None),
    'composter[level=3]', 'loom', 'chest[facing=%F]']}


class House:
    pass


class Builder:
    def __init__(s, W, T, owner, street):
        s.W = W
        s.T = T
        s.own = owner
        s.street = street
        s.H = {}
        s.jet = {}
        s.n = 0

    def t(s, x, z):
        return int(s.T[z - Z0, x - X0])

    def o(s, x, z):
        return int(s.own[z - Z0, x - X0])

    def plan(s, i, cells, r, h=None, rural=False):
        """1re passe : dimensions, niveau du sol, porte"""
        H = House()
        H.i = i
        H.r = r
        m = set()
        for a, b in cells:
            for u in range(3):
                for v in range(3):
                    m.add((X0 + 3 * b + u, Z0 + 3 * a + v))
        H.m = m
        runs = s.runs(m, i)
        H.runs = runs
        st = [q for q in runs if q[4] == 'S'] or runs
        if not st:
            return None
        H.main = max(st, key=lambda q: (q[4] == 'S', min(q[3], 9), r.random()))
        n, (x, z), t, L, k = H.main
        ps = pat(GM, L, r, 'B')
        H.gp = ps
        H.du = ps.index('D') if 'D' in ps else L // 2
        dx, dz = (x + t[0] * H.du + n[0], z + t[1] * H.du + n[1])
        H.F = s.t(dx, dz)
        A = len(m)
        H.n = h or (1 if A < 30 else r.choice((2, 2, 3)) if A < 60 else r.choice((2, 3, 3, 3, 4)))
        H.E = H.F + 4 * H.n
        H.style = r.choice('TTTTMMB')
        H.wood = r.choice(WOOD)
        H.brk = r.choice(BRK)
        H.pla = r.choice(PLA)
        H.sh = r.choice(SHUT)
        H.sol = H.n >= 2 and r.random() < 0.4
        H.rural = rural
        s.H[i] = H
        return H

    def runs(s, m, i):
        """facades : (normale, origine, tangente, longueur, S rue / C cour)"""
        out = []
        for n in N4:
            t = (abs(n[1]), abs(n[0]))
            seen = set()
            E = {}
            for x, z in m:
                p = (x + n[0], z + n[1])
                if p in m:
                    continue
                o = s.o(*p)
                if o > 0 and o != i:
                    continue
                E[x, z] = 'S' if s.street[p[1] - Z0, p[0] - X0] else 'C'
            for c in sorted(E):
                if c in seen:
                    continue
                g = [c]
                seen.add(c)
                k = E[c]
                while True:
                    q = (g[-1][0] + t[0], g[-1][1] + t[1])
                    if q in E and q not in seen and (E[q] == k):
                        g.append(q)
                        seen.add(q)
                    else:
                        break
                if len(g) >= 2:
                    out.append((n, g[0], t, len(g), k))
        return out

    def jetties(s):
        """2e passe : encorbellements, sans boucher les rues"""
        for i, H in s.H.items():
            H.up = set(H.m)
            if H.style == 'B' or H.n < 2 or H.rural:
                continue
            for n, (x, z), t, L, k in H.runs:
                if k != 'S' or L < 5:
                    continue
                c = [(x + t[0] * u + n[0], z + t[1] * u + n[1]) for u in range(L)]
                ok = all((q not in s.jet and s.street[q[1] + n[1] * j - Z0,
                    q[0] + n[0] * j - X0] for q in c for j in range(3))) and all((s.t(*q) <= H.F + 1
                    for q in c))
                if ok:
                    for q in c:
                        s.jet[q] = i
                    H.up |= set(c)

    def top(s, x, z):
        """altitude de l'egout du voisin en (x,z), -1 si rien"""
        o = s.o(x, z) or 0
        if o <= 0:
            o = s.jet.get((x, z), 0)
        return (s.H[o].E, o) if o in s.H else (-1, 0)

    def walls(s, H, m):
        w = {}
        for x, z in m:
            for a, b in N4:
                p = (x + a, z + b)
                if p in m:
                    continue
                e, o = s.top(*p)
                if o and o != H.i:
                    if (e, -o) > (H.E, -H.i):
                        continue
                    w.setdefault((x, z), 'P')
                else:
                    w[x, z] = 'F'
        for x, z in m:
            if (x, z) in w:
                continue
            for a in (-1, 1):
                for b in (-1, 1):
                    p = (x + a, z + b)
                    if p not in m and s.top(*p)[1] == 0:
                        w[x, z] = 'F'
        return w

    def build(s, H):
        W, r = (s.W, H.r)
        F, n, E = (H.F, H.n, H.E)
        wd = H.wood
        LOG = wd + '_log'
        ST = f'stripped_{wd}_log'
        w0 = s.walls(H, H.m)
        w1 = s.walls(H, H.up)
        H.w0, H.w1 = (w0, w1)
        gb = r.choice([H.brk, H.brk, [('stone_bricks', 3), ('andesite', 2), ('cobblestone', 2)],
            [('bricks', 1)]]) if H.style != 'B' else H.brk
        gb = gb if len(gb) > 1 else H.brk
        # terrassement + fondations
        for x, z in H.m:
            g = s.t(x, z)
            lo = min([g, F] + [s.t(x + a, z + b) for a,
                b in N4] + [s.H[o].F for o in {s.o(x + a, z + b) for a, b in N4} if o in s.H])
            if (x, z) in w0:
                for y in range(lo - 1, F + 1):
                    W.set(x, y, z, gb)
            else:
                for y in range(min(g, F), F):
                    W.set(x, y, z, 'dirt')
            for y in range(F + 1, max(g, F) + 3):
                W.set(x, y, z, 'air')
        gf = r.choice(['terracotta', 'bricks', 'stone_bricks', 'packed_mud', 'polished_andesite',
            'smooth_stone']) if not H.rural else 'packed_mud'
        fl = r.choice(['spruce_planks', 'oak_planks', 'dark_oak_planks'])
        for x, z in H.m:
            if (x, z) not in w0:
                W.set(x, F, z, gf)
        for k in range(1, n):
            y = F + 4 * k
            for x, z in H.up:
                W.set(x, y, z, f'{ST}[axis=x]' if z % 3 == 0 else fl)
        # murs pleins
        for (x, z), t in w0.items():
            for y in range(F + 1, F + 4):
                W.set(x, y, z, gb)
            if n == 1:
                W.set(x, E, z, LOG + '[axis=y]')
        inf = H.pla if H.style != 'B' else H.brk
        base = min(F, F)
        for (x, z), t in w1.items():
            for k in range(1, n):
                y = F + 4 * k
                for q in range(0, 4):
                    W.set(x, y + q, z, (H.brk if t == 'P' or H.style == 'B' else inf) if q else H.brk
                        if H.style == 'B' or t == 'P' else LOG)
            W.set(x, E, z, H.brk if H.style == 'B' or t == 'P' else LOG)
        # murs mitoyens portes par le voisin plus haut : rien. facades :
        for q in H.runs:
            s.ground(H, q, gb)
        if n > 1:
            H.runs1 = s.runs1(H)
            for q in H.runs1:
                s.upper(H, q)
        s.roof(H)
        s.inside(H)
        s.n += 1

    def runs1(s, H):
        out = []
        for n in N4:
            t = (abs(n[1]), abs(n[0]))
            E = {}
            for x, z in H.up:
                p = (x + n[0], z + n[1])
                if p in H.up or s.top(*p)[1]:
                    continue
                E[x, z] = 'S' if s.street[p[1] - Z0, p[0] - X0] else 'C'
            seen = set()
            for c in sorted(E):
                if c in seen:
                    continue
                g = [c]
                seen.add(c)
                k = E[c]
                while (g[-1][0] + t[0], g[-1][1] + t[1]) in E and (g[-1][0] + t[0],
                    g[-1][1] + t[1]) not in seen:
                    q = (g[-1][0] + t[0], g[-1][1] + t[1])
                    if E[q] != k:
                        break
                    g.append(q)
                    seen.add(q)
                out.append((n, g[0], t, len(g), k))
        return out

    def ground(s, H, q, gb):
        W, r = (s.W, H.r)
        n, (x0, z0), t, L, k = q
        F = H.F
        nf = DN[n]
        inn = DN[-n[0], -n[1]]
        tn = DN[t]
        to = OPP[tn]
        main = q is H.main
        ps = H.gp if main else pat(GS, L, r, 'B')
        cour = k == 'C' and (not main) and (L >= 3) and (not getattr(H, 'cd', 0)) and (r.random() < 0.7)
        if cour:
            H.cd = 1
            u = L // 2
            ps = ps[:u] + 'D' + ps[u + 1:]
        stone = STN if H.style == 'B' or r.random() < 0.4 else H.wood + '_planks'
        for u, c in enumerate(ps):
            x, z = (x0 + t[0] * u, z0 + t[1] * u)
            ox, oz = (x + n[0], z + n[1])
            g = s.t(ox, oz)
            if (x, z) not in H.w0:
                continue
            if c in 'DAW' and g > F + (0 if c == 'D' else 1):
                continue
            if c == 'D':
                if g < F:
                    if g < F - 1 and (not main):
                        continue
                    if g < F - 1 or W.gi(ox, F, oz):
                        pass
                    else:
                        W.set(ox, F, oz, 'stone_brick_stairs[facing=%s]' % inn)
                d = r.choice(['dark_oak_door', 'spruce_door', 'oak_door'])
                W.set(x, F, z, 'stone_bricks')
                for y, hf in ((F + 1, 'lower'), (F + 2, 'upper')):
                    W.set(x, y, z, f"{d}[facing={inn},half={hf},hinge={r.choice(('left', 'right'))}]")
                a = W.gi(x, F + 1, z)
                W.set(x, F + 2, z, W.pal[a][0] + '[facing=%s,half=upper,hinge=%s]' % (inn,
                    W.pal[a][1]['hinge']))
                W.set(x, F + 3, z, stone if stone != STN else STN)
                for y in range(F + 1, F + 3):
                    W.set(ox, y, oz, 'air') if y > g else None
                W.set(ox, F + 3, oz, f'lantern') if False else None
            elif c == 'A':
                e0 = u == 0 or ps[u - 1] != 'A'
                e1 = u == L - 1 or ps[u + 1] != 'A'
                W.set(x, F + 1, z, H.wood + '_planks' if r.random() < 0.6 else 'barrel[facing=up]')
                W.set(x, F + 2, z, 'air')
                W.set(x, F + 3, z, f'brick_stairs[half=top,facing={to}]' if e0 and (not e1)
                    else f'brick_stairs[half=top,facing={tn}]' if e1 and (not e0) else 'air')
                if not s.jet.get((ox, oz)) and main and (H.style != 'B') and (W.gi(ox, F + 4,
                    oz) == 0) and s.street[oz - Z0, ox - X0] and (r.random() < 0.9):
                    W.set(ox, F + 3, oz, f'{H.sh}_trapdoor[facing={inn},half=top,open=false]') if (ox
                        + oz) % 1 == 0 else None
            elif c == 'W':
                W.set(x, F + 2, z, 'iron_bars' if r.random() < 0.5 else 'glass_pane')
                if H.style == 'B':
                    W.set(x, F + 3, z, STN)
        # chaine d'angle
        for u in (0, L - 1):
            x, z = (x0 + t[0] * u, z0 + t[1] * u)
            if (x, z) in H.w0 and H.style in 'BM' and (r.random() < 0.7):
                for y in range(F + 1, F + 4):
                    if W.nm(x, y, z).endswith('_door') or y % 2:
                        continue
                    W.set(x, y, z, STN)

    def upper(s, H, q):
        W, r = (s.W, H.r)
        n, (x0, z0), t, L, k = q
        F = H.F
        nf = DN[n]
        ax = 'x' if t[0] else 'z'
        tn = DN[t]
        to = OPP[tn]
        LOG = H.wood + '_log'
        rue = k == 'S'
        ps = pat(UP, L, r, 'I')
        tim = H.style in 'TM' and (rue or r.random() < 0.5)
        for lv in range(1, H.n):
            y0 = F + 4 * lv
            last = lv == H.n - 1
            sol = H.sol and last and (L >= 4)
            t2 = tim and (not (H.style == 'M' and lv == 1 and (H.n > 2)))
            for u in range(L):
                c = ps[u]
                x, z = (x0 + t[0] * u, z0 + t[1] * u)
                ox, oz = (x + n[0], z + n[1])
                if (x, z) not in H.w1:
                    continue
                if s.t(ox, oz) > y0:
                    continue
                if t2:
                    W.set(x, y0, z, f'{LOG}[axis={ax}]')
                    if c == 'P':
                        for y in range(y0 + 1, y0 + 4):
                            W.set(x, y, z, LOG + '[axis=y]')
                elif H.style != 'T' or not tim:
                    for y in range(y0, y0 + 4):
                        W.set(x, y, z, H.brk)
                if sol:
                    if c != 'P':
                        W.set(x, y0 + 1, z, f'{H.wood}_fence' if rue else H.pla if t2 else H.brk)
                        W.set(x, y0 + 2, z, 'air')
                        W.set(x, y0 + 3, z, 'air')
                    elif not t2:
                        for y in range(y0 + 1, y0 + 4):
                            W.set(x, y, z, H.brk)
                    continue
                if c == 'W' and (rue or r.random() < 0.7):
                    gl = r.choice(('glass_pane', 'glass_pane', 'light_gray_stained_glass_pane'))
                    for y in (y0 + 2, y0 + 3):
                        W.set(x, y, z, gl)
                    if not t2 and H.style == 'B':
                        W.set(x, y0 + 1, z, STN)
                        W.set(x, y0 + 4, z, STN) if last or True else None
                    if rue and W.gi(ox, y0 + 2, oz) == 0:
                        for du, e in ((-1, ps[u - 1] if u else 'I'), (1, ps[u + 1] if u < L - 1 else 'I')):
                            if e == 'W' or not 0 <= u + du < L:
                                continue
                            a, b = (ox + t[0] * du, oz + t[1] * du)
                            if e in 'IP' and r.random() < 0.75:
                                for y in (y0 + 2, y0 + 3):
                                    if W.gi(a, y, b) == 0:
                                        W.set(a, y, b, f'{H.sh}_trapdoor[facing={nf},half=bottom,open=true]')
                elif c == 'I' and t2 and rue:
                    # echarpe
                    up = r.random() < 0.5 if L < 5 else u < L / 2
                    p = [x + 0.5 + n[0] * 0.53, y0 + 1.02, z + 0.5 + n[1] * 0.53]
                    qv = [p[0], y0 + 3.98, p[2]]
                    s1 = 0.4 if up else -0.4
                    p[0] -= t[0] * s1
                    p[2] -= t[1] * s1
                    qv[0] += t[0] * s1
                    qv[2] += t[1] * s1
                    W.beam(p, qv, 0.2, 0.1, LOG, (n[0], 0, n[1]), view=0.6)
                elif c == 'W' and (not rue) and t2:
                    pass
            # consoles sous l'encorbellement
            if lv == 1 and (x0, z0) not in H.m:
                for u in range(L):
                    x, z = (x0 + t[0] * u, z0 + t[1] * u)
                    if ps[u] == 'P' and (x, z) not in H.m and (W.gi(x, y0 - 1, z) == 0):
                        W.set(x, y0 - 1, z, f'{H.wood}_stairs[facing={DN[-n[0], -n[1]]},half=top]')
        # treille / fleurs
        if H.style != 'B' and rue and (L >= 5) and (r.random() < 0.25):
            u = r.randrange(1, L - 1)
            x, z = (x0 + t[0] * u + n[0], z0 + t[1] * u + n[1])
            y = F + 5
            if W.gi(x, y, z) == 0 and ps[u] == 'W':
                W.set(x, y, z, f'{H.sh}_trapdoor[facing={DN[-n[0], -n[1]]},half=top,open=false]')

    def roof(s, H):
        W, r = (s.W, H.r)
        E = H.E
        m = H.up if H.n > 1 else H.m
        n = H.main[0]
        if H.n == 1:
            pass
        d = {}
        for x, z in m:
            a = 1
            while (x + n[0] * a, z + n[1] * a) in m:
                a += 1
            b = 1
            while (x - n[0] * b, z - n[1] * b) in m:
                b += 1
            d[x, z] = min(a, b)
        for x, z in list(m):
            for g in (1, -1):
                p = (x + n[0] * g, z + n[1] * g)
                if p not in m and s.top(*p)[1] == 0:
                    d.setdefault(p, 0)
        H.rf = {}
        w = H.w1 if H.n > 1 else H.w0
        q2 = random.Random(H.i * 131 + 17)
        prof = max(d.values()) if d else 0
        H.toit = TT.choisir(TT.FAUB if getattr(H, 'faub', 0) else TT.VILLE, sum((c[0] for c in m)) / max(1,
            len(m)), sum((c[1] for c in m)) / max(1, len(m)), H.style == 'B', q2)
        raide = H.n >= 2 and H.toit in TT.RAIDE and (prof <= 6) and (q2.random() < TT.RAIDEUR[H.toit])
        if H.n == 1 and H.toit in ('ardoise', 'plate', 'prune'):
            H.toit = 'lauze' if H.toit != 'plate' else 'vieille'
        TU = TT.Toit(H.toit, q2, raide)
        H.raide = raide
        for (x, z), k in d.items():
            fl = x if n[0] == 0 else z
            lowest = min([d.get((x + a, z + b), 99) for a, b in N4] + [k])
            mur = lambda c: H.brk if w.get(c) == 'P' or H.style == 'B' else H.pla
            if raide:
                y = E + k
                if k == 0:
                    if W.gi(x, y, z) != 0:
                        continue
                if (x, z) in w and k > 0:
                    for q in range(E + 1, y):
                        W.set(x, q, z, mur((x, z)))
                elif lowest < k - 1:
                    for q in range(E + lowest, y):
                        if W.gi(x, q, z) == 0:
                            W.set(x, q, z, H.brk)
                a = 1
                while (x + n[0] * a, z + n[1] * a) in m:
                    a += 1
                b = 1
                while (x - n[0] * b, z - n[1] * b) in m:
                    b += 1
                if k == 0:
                    mont = (-n[0], -n[1]) if (x - n[0], z - n[1]) in m else n
                else:
                    mont = (-n[0], -n[1]) if a < b else n
                if k > 0 and a == b:
                    W.set(x, y, z, TT.pick(TT.TON[H.toit], q2) + '[type=double]' if (x,
                        z) in w else TT.pick(TT.TON[H.toit], q2) + '[type=bottom]')
                else:
                    W.set(x, y, z, TU(fl, k) + f'[facing={DN[mont]},half=bottom]')
                H.rf[x, z] = y
                continue
            h = 2 * (E + 1) + k
            sl = TU(fl, k)
            if h % 2 == 0:
                y, ty = (h // 2 - 1, 'top')
            else:
                y, ty = ((h - 1) // 2, 'bottom')
            if k == 0:
                if W.gi(x, y, z) != 0:
                    continue
            if (x, z) in w and k > 0:
                for q in range(E + 1, y):
                    W.set(x, q, z, mur((x, z)))
                if ty == 'top':
                    ty = 'double'
            if lowest < k - 1:
                for q in range((2 * (E + 1) + lowest) // 2, y):
                    if W.gi(x, q, z) == 0:
                        W.set(x, q, z, H.brk)
                if ty == 'top':
                    ty = 'double'
            if H.toit == 'chaume' and k > 0 and (ty != 'bottom') and (q2.random() < 0.8):
                W.set(x, y, z, 'hay_block' + ('[axis=x]' if n[0] else '[axis=z]'))
            else:
                W.set(x, y, z, f'{sl}[type={ty}]')
            H.rf[x, z] = y
        # entraits
        inn = [c for c in m if c not in w]
        for x, z in inn:
            c = x if n[0] == 0 else z
            if c % 4 == 0 and H.n > 1:
                W.set(x, E, z, f"stripped_{H.wood}_log[axis={('x' if n[0] else 'z')}]")

    def inside(s, H):
        W, r = (s.W, H.r)
        F, n = (H.F, H.n)
        i0 = {c for c in H.m if c not in H.w0}
        i1 = {c for c in H.up if c not in H.w1}
        nx, (x0, z0), t, L, _ = H.main
        door = (x0 + t[0] * H.du - nx[0], z0 + t[1] * H.du - nx[1])
        block = set()
        # escalier
        best = None
        com = i0 & i1 if n > 1 else set()
        H.st = None
        if n > 1:
            cand = []
            for x, z in com:
                for d in N4:
                    c = [(x + d[0] * k, z + d[1] * k) for k in range(6)]
                    if not all((q in com for q in c)):
                        continue
                    if door in c[1:5] or door == c[0]:
                        continue
                    for sd in ((d[1], d[0]), (-d[1], -d[0])):
                        wl = sum(((q[0] + sd[0], q[1] + sd[1]) not in com for q in c[1:5]))
                        op = sum(((q[0] - sd[0], q[1] - sd[1]) in com for q in c))
                        if wl >= 3 and op >= 6:
                            cand.append((abs(c[0][0] - door[0]) + abs(c[0][1] - door[1]) + r.random(), c,
                                d))
            if cand:
                _, c, d = min(cand, key=lambda q: -q[0])
                H.st = ('E', c, d)
            else:
                cc = [q for q in com if q != door and sum(((q[0] + a, q[1] + b) not in com for a,
                    b in N4)) >= 1]
                cc = [q for q in cc if any((REG[W.get(q[0] + a, F + 1,
                    q[1] + b)[0]][1] and REG[W.get(q[0] + a, F + 5, q[1] + b)[0]][1] for a, b in N4))] or cc
                if cc:
                    q = max(cc, key=lambda q: abs(q[0] - door[0]) + abs(q[1] - door[1]))
                    H.st = ('L', [q], None)
            if H.st and H.st[0] == 'E':
                _, c, d = H.st
                f = DN[d]
                for k in range(n - 1):
                    y = F + 4 * k
                    for j in range(1, 5):
                        x, z = c[j]
                        W.set(x, y + j, z, f'{H.wood}_stairs[facing={f}]')
                        for q in range(y + 1, y + j):
                            W.set(x, q, z, H.wood + '_planks') if k == 0 else None
                        if j < 4:
                            W.set(x, y + 4, z, 'air') if j != 4 else None
                block |= set(c)
            elif H.st:
                x, z = H.st[1][0]
                fc = None
                for a, b in N4:
                    if all((REG[W.get(x + a, F + q, z + b)[0]][1] for q in (1, 2, 3))):
                        fc = DN[-a, -b]
                        wa = (a, b)
                if fc is None:
                    a, b = next(((a, b) for a, b in N4 if (x + a, z + b) not in com))
                    fc = DN[-a, -b]
                    wa = (a, b)
                for y in range(F + 1, F + 4 * (n - 1) + 1):
                    if not REG[W.get(x + wa[0], y, z + wa[1])[0]][1]:
                        W.set(x + wa[0], y, z + wa[1], H.wood + '_planks')
                    W.set(x, y, z, f'ladder[facing={fc}]')
                block.add((x, z))
        met = r.choice(METIERS) if any((c == 'A' for c in H.gp)) else 'logis'
        if H.rural:
            met = 'ferme'
        H.met = met
        kinds = [met if met != 'ferme' else 'logis'] + ['salle', 'chambre', 'chambre'][:max(0, n - 1)]
        if n > 1:
            kinds = kinds[:n]
        if n >= 2 and (H.sol or n >= 3):
            kinds[-1] = 'comble'
        hearth = None
        for k in range(n):
            y = F + 4 * k
            I = i0 if k == 0 else i1
            free = set(I) - block
            keep = {door} if k == 0 else set()
            # portes de cour
            for x, z in list(free):
                for a, b in N4:
                    if W.nm(x + a, y + 1, z + b).endswith('_door'):
                        keep.add((x, z))
            if H.st:
                c = H.st[1]
                for q in (c[0], c[-1]):
                    for a, b in N4:
                        p = (q[0] + a, q[1] + b)
                        if p in free:
                            keep.add(p)
            wallc = [c for c in free if c not in keep]
            r.shuffle(wallc)

            def wall_of(c):
                for a, b in N4:
                    p = (c[0] + a, c[1] + b)
                    if p in I or p in block:
                        continue
                    if REG[W.get(p[0], y + 1, p[1])[0]][1]:
                        return (a, b)

            def okrem(c):
                nb = [(c[0] + a, c[1] + b) for a, b in ((0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1),
                    (-1, 0), (-1, 1))]
                f = [q in free for q in nb]
                if not any((f[j] for j in (0, 2, 4, 6))):
                    return True
                tr = sum((1 for j in (0, 2, 4, 6) if f[j] and (not (f[(j + 1) % 8] and f[(j + 2) % 8]))))
                return tr <= 1

            it = WALLIT[kinds[k]]
            cnt = 0
            mx = max(3, len(I) // 4)
            # cheminee : meme colonne a tous les etages
            if k == 0:
                for c in wallc:
                    a = wall_of(c)
                    if a and (c in i1 or n == 1) and okrem(c) and REG[W.get(c[0] + a[0], y + 3,
                        c[1] + a[1])[0]][1]:
                        hearth = (c, a)
                        break
            if hearth and hearth[0] in free:
                (x, z), a = hearth
                free.discard((x, z))
                if k < 2:
                    W.set(x, y, z, 'bricks')
                    W.set(x, y + 1, z, 'campfire[lit=true,facing=%s]' % DN[-a[0], -a[1]])
                    W.set(x, y + 2, z, 'air')
                    W.set(x, y + 3, z, 'bricks')
                else:
                    W.fill(x, y + 1, z, x, y + 3, z, 'bricks')
                if k < n - 1:
                    W.set(x, y + 4, z, 'bricks')
            if kinds[k] == 'chambre':
                nb = 0
                for c in wallc:
                    if nb >= 2 or c not in free or c in keep:
                        continue
                    for a, b in N4:
                        p = (c[0] + a, c[1] + b)
                        if p in free and p not in keep and ((c[0] - a, c[1] - b) not in I) and okrem(c):
                            free.discard(c)
                            if okrem(p):
                                free.discard(p)
                                col = r.choice(('red', 'brown', 'blue', 'green', 'white', 'yellow'))
                                W.set(c[0], y + 1, c[1], f'{col}_bed[part=head,facing={DN[-a, -b]}]')
                                W.set(p[0], y + 1, p[1], f'{col}_bed[part=foot,facing={DN[-a, -b]}]')
                                nb += 1
                            else:
                                free.add(c)
                            break
            for c in wallc:
                if cnt >= mx:
                    break
                if c not in free:
                    continue
                a = wall_of(c)
                if not a or not okrem(c):
                    continue
                q = r.choice(it)
                q = q if isinstance(q, tuple) else (q, None)
                fa = DN[-a[0], -a[1]]
                q = [v.replace('%F', fa).replace('%S', CCW[fa]) if v else None for v in q]
                free.discard(c)
                W.set(c[0], y + 1, c[1], q[0])
                cnt += 1
                if q[1]:
                    W.set(c[0], y + 2, c[1], q[1])
            # table au centre
            ctr = [c for c in free if c not in keep and all(((c[0] + a, c[1] + b) in free for a in (-1, 0,
                1) for b in (-1, 0, 1)))]
            if ctr and kinds[k] not in ('ecurie', 'comble'):
                c = r.choice(ctr)
                W.set(c[0], y + 1, c[1], H.wood + '_fence')
                W.set(c[0], y + 2, c[1], r.choice(('spruce_pressure_plate', 'brown_carpet', 'red_carpet')))
                a, b = r.choice(N4)
                W.set(c[0] + a, y + 1, c[1] + b, f'{H.wood}_stairs[facing={DN[a, b]}]')
            # lanternes
            cl = [c for c in I if c not in block and REG[W.get(c[0], y + 4, c[1])[0]][1] and (W.gi(c[0],
                y + 3, c[1]) == 0) and (W.gi(c[0], y + 2, c[1]) == 0)]
            if cl:
                mxx = sum((c[0] for c in I)) / len(I)
                mz = sum((c[1] for c in I)) / len(I)
                cl.sort(key=lambda c: abs(c[0] - mxx) + abs(c[1] - mz))
                c = cl[0]
                W.set(c[0], y + 3, c[1], 'lantern[hanging=true]')
                if len(I) > 45:
                    f = [q for q in cl if abs(q[0] - c[0]) + abs(q[1] - c[1]) > 5]
                    if f:
                        W.set(f[0][0], y + 3, f[0][1], 'lantern[hanging=true]')
        # souche de cheminee
        if hearth:
            (x, z), a = hearth
            yr = H.rf.get((x, z), H.E + 1)
            for y in range(F + 4 * (n - 1) + 4, yr + 3):
                W.set(x, y, z, 'bricks')
            W.set(x, yr + 3, z, 'brick_wall')
