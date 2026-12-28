"""Transforme des blocs en facettes texturées, à partir des vrais modèles du jeu (aperçus seulement)."""
# exports the world as a textured triangle soup using the game's real block models
import json, os, math, numpy as np
from functools import lru_cache
from PIL import Image
from nbt import SP, REG, parse, qrot
A = SP + '/jeu/assets/minecraft/'


@lru_cache(None)
def model(n):
    n = n.replace('minecraft:', '')
    m = json.load(open(A + 'models/' + n + '.json'))
    t = {}
    el = None
    if 'parent' in m and (not m['parent'].startswith('builtin')) and (m['parent'].replace('minecraft:',
        '') not in ('item/generated',)):
        t, el = model(m['parent'])
        t = dict(t)
    for k, v in m.get('textures', {}).items():
        t[k] = v if isinstance(v, str) else v.get('sprite')
    return (t, m.get('elements', el))


@lru_cache(None)
def bstate(n):
    return json.load(open(A + 'blockstates/' + n[10:] + '.json'))


def match(cond, pr):
    if 'OR' in cond:
        return any((match(c, pr) for c in cond['OR']))
    if 'AND' in cond:
        return all((match(c, pr) for c in cond['AND']))
    return all((str(pr.get(k)).lower() in str(v).lower().split('|') for k, v in cond.items()))


def variants(n, pr):
    b = bstate(n)
    out = []
    if 'variants' in b:
        for k, v in b['variants'].items():
            if k == '' or all((pr.get(q.split('=')[0]) == q.split('=')[1] for q in k.split(','))):
                out.append(v[0] if isinstance(v, list) else v)
                break
    else:
        for p in b['multipart']:
            if 'when' not in p or match(p['when'], pr):
                a = p['apply']
                out.append(a[0] if isinstance(a, list) else a)
    return out


FACES = {'down': ((0, 0, 1), (0, 0, 0), (1, 0, 0), (1, 0, 1)), 'up': ((0, 1, 0), (0, 1, 1), (1, 1, 1),
    (1, 1, 0)), 'north': ((1, 1, 0), (1, 0, 0), (0, 0, 0), (0, 1, 0)), 'south': ((0, 1, 1), (0, 0, 1),
    (1, 0, 1), (1, 1, 1)), 'west': ((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)), 'east': ((1, 1, 1),
    (1, 0, 1), (1, 0, 0), (1, 1, 0))}
VEC = {'down': (0, -1, 0), 'up': (0, 1, 0), 'north': (0, 0, -1), 'south': (0, 0, 1), 'west': (-1, 0, 0),
    'east': (1, 0, 0)}
GRASS = (0.569, 0.741, 0.349)
LEAF = (0.467, 0.671, 0.184)


def rotp(p, ax, a, o=(0.5, 0.5, 0.5)):
    x, y, z = (p[0] - o[0], p[1] - o[1], p[2] - o[2])
    c, s = (math.cos(a), math.sin(a))
    if ax == 'x':
        y, z = (y * c - z * s, y * s + z * c)
    elif ax == 'y':
        x, z = (x * c + z * s, -x * s + z * c)
    else:
        x, y = (x * c - y * s, x * s + y * c)
    return (x + o[0], y + o[1], z + o[2])


@lru_cache(None)
def quads(n, prt):
    pr = dict(prt)
    res = []
    s = n[10:]
    special = box_special(s, pr)
    if special is not None:
        return special
    for v in variants(n, pr):
        t, els = model(v['model'])
        if not els:
            continue
        rx, ry = (v.get('x', 0), v.get('y', 0))
        uvl = v.get('uvlock', False)
        for e in els:
            f0 = [c / 16 for c in e['from']]
            t0 = [c / 16 for c in e['to']]
            for fn, fd in e['faces'].items():
                P = [tuple((f0[i] + (t0[i] - f0[i]) * c[i] for i in range(3))) for c in FACES[fn]]
                uv = fd.get('uv')
                if uv is None:
                    a, b = (e['from'], e['to'])
                    uv = {'down': (a[0], 16 - b[2], b[0], 16 - a[2]), 'up': (a[0], a[2], b[0], b[2]),
                        'north': (16 - b[0], 16 - b[1], 16 - a[0], 16 - a[1]), 'south': (a[0], 16 - b[1],
                        b[0], 16 - a[1]), 'west': (a[2], 16 - b[1], b[2], 16 - a[1]), 'east': (16 - b[2],
                        16 - b[1], 16 - a[2], 16 - a[1])}[fn]
                U = [(uv[0], uv[1]), (uv[0], uv[3]), (uv[2], uv[3]), (uv[2], uv[1])]
                k = fd.get('rotation', 0) // 90 % 4
                U = U[k:] + U[:k] if k else U
                r = e.get('rotation')
                if r and 'axis' in r:
                    a = math.radians(r['angle'])
                    o = [c / 16 for c in r['origin']]
                    P = [rotp(p, r['axis'], a, o) for p in P]
                    if r.get('rescale'):
                        sc = 1 / math.cos(a)
                        P = [tuple((o[i] + (p[i] - o[i]) * (sc if 'xyz'[i] != r['axis'] else 1)
                            for i in range(3))) for p in P]
                nv = VEC[fn]
                if rx:
                    P = [rotp(p, 'x', -math.radians(rx)) for p in P]
                    nv = rotp(nv, 'x', -math.radians(rx), (0, 0, 0))
                if ry:
                    P = [rotp(p, 'y', -math.radians(ry)) for p in P]
                    nv = rotp(nv, 'y', -math.radians(ry), (0, 0, 0))
                tex = fd['texture']
                g = 0
                while tex and tex.startswith('#') and (g < 9):
                    tex = t.get(tex[1:])
                    g += 1
                if not tex:
                    continue
                tex = tex.replace('minecraft:', '')
                cf = fd.get('cullface')
                if cf:
                    cf = tuple((round(c) for c in nv))
                tint = None
                if 'tintindex' in fd:
                    tint = GRASS if 'grass' in s or 'fern' in s else LEAF
                if uvl and (rx or ry):
                    ax = max(range(3), key=lambda i: abs(nv[i]))
                    U = [{0: ((1 - p[2] if nv[0] > 0 else p[2]) * 16, (1 - p[1]) * 16), 1: (p[0] * 16,
                        (p[2] if nv[1] > 0 else 1 - p[2]) * 16), 2: ((p[0] if nv[2] > 0 else 1 - p[0]) * 16,
                        (1 - p[1]) * 16)}[ax] for p in P]
                res.append((P, U, tex, cf, tint))
    return res


def boxq(x0, y0, z0, x1, y1, z1, tex, tint=None):
    out = []
    for fn, cs in FACES.items():
        P = [(x0 + (x1 - x0) * c[0], y0 + (y1 - y0) * c[1], z0 + (z1 - z0) * c[2]) for c in cs]
        ax = {'d': (0, 2), 'u': (0, 2), 'n': (0, 1), 's': (0, 1), 'w': (2, 1), 'e': (2, 1)}[fn[0]]
        U = [(p[ax[0]] * 16, (1 - p[ax[1]]) * 16) for p in P]
        out.append((P, U, 'block/' + tex, None, tint))
    return out


COL = 'white orange magenta light_blue yellow lime pink gray light_gray cyan purple blue brown green red black'.split(
    )


def box_special(s, pr):
    if s in ('chest', 'trapped_chest'):
        return boxq(0.06, 0, 0.06, 0.94, 0.6, 0.94, 'spruce_planks') + boxq(0.05, 0.6, 0.05, 0.95, 0.88,
            0.95, 'dark_oak_planks')
    if s.endswith('_wall_hanging_sign') or s.endswith('_hanging_sign'):
        ax = 'z' if pr.get('facing') in ('north', 'south') else 'x'
        w = s.split('_wall')[0].split('_hanging')[0]
        a = boxq(0.06, 0, 0.44, 0.94, 0.625, 0.56, w + '_planks') + boxq(0, 0.87, 0.38, 1, 1, 0.62,
            'stripped_' + w + '_log')
        return a if ax == 'z' else [([(p[2], p[1], p[0]) for p in P][::-1], U[::-1], t, c, ti) for P, U, t,
            c, ti in a]
    if s.endswith('_wall_banner'):
        c = s[:-12]
        b = boxq(0.1, -0.9, 0.0, 0.9, 0.85, 0.06, c + '_wool')
        f = pr['facing']
        r = {'south': 0, 'east': 1, 'north': 2, 'west': 3}[f]
        return [([rotp(p, 'y', r * math.pi / 2) for p in P], U, t, cc, ti) for P, U, t, cc, ti in b]
    if s.endswith('_wall_sign') or s == 'bell' or s.endswith('_head') or (s in ('barrier', 'light',
        'structure_void')):
        return []
    if s == 'decorated_pot':
        return boxq(0.06, 0, 0.06, 0.94, 1, 0.94, 'terracotta')
    if s in ('water',):
        return boxq(0, 0, 0, 1, 0.88, 1, 'water_still', (0.25, 0.46, 0.9))
    if s == 'lava':
        return boxq(0, 0, 0, 1, 0.88, 1, 'lava_still')
    if s == 'air':
        return []
    return None


def build(W, out, clip=None):
    quadsV = []
    uvs = []
    tx = []
    tint = []
    names = {}

    def tid(t):
        if t not in names:
            names[t] = len(names)
        return names[t]

    solid = lambda x, y, z: REG[W.get(x, y, z)[0]][1]

    def add(P, U, t, ti):
        quadsV.append(P)
        uvs.append(U)
        tx.append(tid(t))
        tint.append(ti or (1, 1, 1))

    for (x, y, z), (n, pr) in W.B.items():
        if n == 'minecraft:air' or (clip and (not clip(x, y, z))):
            continue
        for P, U, t, cf, ti in quads(n, tuple(sorted(pr.items()))):
            if cf:
                m = (x + cf[0], y + cf[1], z + cf[2])
                if solid(*m) and (clip is None or clip(*m)):
                    continue
                if 'glass' in n and W.get(*m)[0] == n:
                    continue
            add([(p[0] + x, p[1] + y, p[2] + z) for p in P], U, t, ti)
    for e in W.E:
        if '_g' not in e:
            continue
        n, pr, c, sz, q = e['_g']
        if clip and (not clip(*[math.floor(v) for v in c])):
            continue
        for P, U, t, cf, ti in quads(n, tuple(sorted(pr.items()))):
            add([tuple((c[i] + r for i, r in enumerate(qrot(q,
                [(p[k] - 0.5) * sz[k] for k in range(3)])))) for p in P], U, t, ti)
    np.savez(out, v=np.array(quadsV, 'f4'), uv=np.array(uvs, 'f4'), tx=np.array(tx),
        tint=np.array(tint, 'f4'), names=np.array([k for k, _ in sorted(names.items(),
        key=lambda q: q[1])]))
    return len(quadsV)
