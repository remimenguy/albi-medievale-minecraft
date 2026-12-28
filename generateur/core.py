"""Le monde en mémoire : tableau de blocs, palette, entités, blocs-entités, finitions, écriture."""
import sys, os, math, random, zlib, struct, time
from chemins import SP, FIXES, ICI, BLENDER, JAR, SAUVEGARDE
import numpy as np, nbt as mc
from nbt import REG, parse, DIRS, OPP, CCW, bs, qrot, qaxis, By, Sh, Lo, Do, IA, LA, BA, DV, gz
_t, _w = (mc.tid, mc.wp)


def tid(v):
    return 12 if isinstance(v, np.ndarray) else _t(int(v) if isinstance(v,
        np.integer) else float(v) if isinstance(v, np.floating) else v)


def wp(o, v):
    if isinstance(v, np.ndarray):
        o.write(struct.pack('>i', len(v)))
        o.write(v.astype('>i8').tobytes())
    else:
        _w(o, v)


mc.tid, mc.wp = (tid, wp)
X0, Z0, NX, NZ = [int(v) for v in os.environ.get('BOITE', '-48,-48,1008,1216').split(',')]
Y0, NY = (48, 144)
X1, Z1, Y1 = (X0 + NX, Z0 + NZ, Y0 + NY)
BEID = {'bed': 'bed', 'banner': 'banner', 'chest': 'chest', 'barrel': 'barrel',
    'decorated_pot': 'decorated_pot', 'lectern': 'lectern', 'bell': 'bell', 'campfire': 'campfire',
    'furnace': 'furnace', 'smoker': 'smoker', 'blast_furnace': 'blast_furnace',
    'brewing_stand': 'brewing_stand', 'hanging_sign': 'hanging_sign', 'sign': 'sign', 'skull': 'skull',
    'head': 'skull', 'daylight_detector': 'daylight_detector', 'beehive': 'beehive', 'bee_nest': 'beehive',
    'chiseled_bookshelf': 'chiseled_bookshelf', 'enchanting_table': 'enchanting_table'}


def beid(n):
    s = n[10:]
    if s.endswith('_wall_hanging_sign') or s.endswith('_hanging_sign'):
        return 'minecraft:hanging_sign'
    if s.endswith('_wall_sign') or s.endswith('_sign'):
        return 'minecraft:sign'
    if s.endswith('_bed'):
        return None
    if s.endswith('_banner'):
        return 'minecraft:banner'
    if s.endswith('_skull') or (s.endswith('_head') and s != 'piston_head'):
        return 'minecraft:skull'
    if s in ('soul_campfire',):
        return 'minecraft:campfire'
    return 'minecraft:' + BEID[s] if s in BEID else None


def dec(a, dz, dx, v=0):
    """decalage SANS repliement d'un bord a l'autre de la carte"""
    o = np.full_like(a, v)
    h, w = a.shape
    o[max(0, dz):h + min(0, dz), max(0, dx):w + min(0, dx)] = a[max(0, -dz):h + min(0, -dz), max(0,
        -dx):w + min(0, -dx)]
    return o


FIGES = {'villager', 'chicken', 'pig', 'sheep', 'cow', 'donkey', 'cat', 'goat', 'horse', 'mule', 'wolf',
    'rabbit'}


class City:
    def __init__(s, seed=1282):
        s.a = np.zeros((NY, NZ, NX), '<u2')
        s.pal = []
        s.idx = {}
        s.cache = {}
        s.rng = random.Random(seed)
        s.E = []
        s.BE = {}
        s.id('air')
        s.ox = s.oy = s.oz = 0

    def _new(s, b):
        k = (b[0], tuple(sorted(b[1].items())))
        i = s.idx.get(k)
        if i is None:
            i = s.idx[k] = len(s.pal)
            s.pal.append((b[0], dict(b[1])))
        return i

    def id(s, st):
        i = s.cache.get(st)
        if i is None:
            i = s.cache[st] = s._new(parse(st))
        return i

    def pick(s, mix):
        if isinstance(mix[0], str):
            return mix[int(s.rng.random() * len(mix))]
        r = s.rng.random() * sum((w for _, w in mix))
        for st, w in mix:
            r -= w
            if r <= 0:
                return st
        return mix[-1][0]

    def set(s, x, y, z, st, be=None):
        x += s.ox - X0
        y += s.oy - Y0
        z += s.oz - Z0
        if not (0 <= x < NX and 0 <= z < NZ and (0 <= y < NY)):
            return
        if st is None:
            st = 'air'
        elif type(st) is not str:
            if type(st[1]) is dict:
                s.a[y, z, x] = s._new(st)
                return
            st = s.pick(st)
        i = s.cache.get(st)
        s.a[y, z, x] = s.id(st) if i is None else i
        if be is not None:
            s.BE[x + X0, y + Y0, z + Z0] = be

    # seulement dans le vide
    def seta(s, x, y, z, st):
        if s.gi(x, y, z) == 0:
            s.set(x, y, z, st)

    def fill(s, x0, y0, z0, x1, y1, z1, st):
        if x0 > x1:
            x0, x1 = (x1, x0)
        if y0 > y1:
            y0, y1 = (y1, y0)
        if z0 > z1:
            z0, z1 = (z1, z0)
        if type(st) is str:
            ax, ay, az = (s.ox - X0, s.oy - Y0, s.oz - Z0)
            s.a[max(0, y0 + ay):max(0, y1 + ay + 1), max(0, z0 + az):max(0, z1 + az + 1),
                max(0, x0 + ax):max(0, x1 + ax + 1)] = s.id(st)
        else:
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    for x in range(x0, x1 + 1):
                        s.set(x, y, z, st)

    def gi(s, x, y, z):
        x += s.ox - X0
        y += s.oy - Y0
        z += s.oz - Z0
        return int(s.a[y, z, x]) if 0 <= x < NX and 0 <= z < NZ and (0 <= y < NY) else 0 if y >= 0 else 1

    def get(s, x, y, z):
        return s.pal[s.gi(x, y, z)]

    def nm(s, x, y, z):
        return s.pal[s.gi(x, y, z)][0][10:]

    def air(s, x, y, z):
        return s.gi(x, y, z) == 0

    def solid(s, x, y, z):
        return REG[s.get(x, y, z)[0]][1]

    sturdy = mc.World.sturdy

    def ent(s, d):
        d = dict(d)
        d['Pos'] = [Do(v + o) for v, o in zip(d['Pos'], (s.ox, s.oy, s.oz))]
        # habitants et betes : toujours figes
        if d['id'][10:] in FIGES:
            d['NoAI'] = By(1)
            d['Invulnerable'] = By(1)
            d['PersistenceRequired'] = By(1)
            if d['id'].endswith('chicken'):
                d['EggLayTime'] = 2000000000
        s.E.append(d)
        return d

    def disp(s, st, center, size, quat=(0, 0, 0, 1), bright=None, view=0.7, pos=None):
        c = (center[0] + s.ox, center[1] + s.oy, center[2] + s.oz)
        n, pr = parse(st) if isinstance(st, str) else st
        r = qrot(quat, [v / 2 for v in size])
        tr = [-v for v in r]
        e = {'id': 'minecraft:block_display', 'Pos': [Do(v) for v in c], 'Rotation': [0.0, 0.0],
            'block_state': bs((n, pr)), 'transformation': {'translation': [float(v) for v in tr],
            'left_rotation': [float(v) for v in quat], 'scale': [float(v) for v in size],
            'right_rotation': [0.0, 0.0, 0.0, 1.0]}, 'view_range': float(view), 'Tags': ['albi']}
        if bright:
            e['brightness'] = {'sky': bright[0], 'block': bright[1]}
        e['_g'] = (n, pr, c, tuple(size), tuple(quat))
        s.E.append(e)
        return e

    def beam(s, p, q, w, d, st, nrm=(0, 0, 1), view=0.7):
        """poutre de p a q, largeur w (dans le plan), profondeur d (selon nrm)"""
        v = np.subtract(q, p).astype(float)
        L = float(np.linalg.norm(v))
        u = v / L
        n = np.array(nrm, float)
        b = np.cross(u, n)
        # x->b, y->u, z->n
        R = np.stack([b, u, n], 1)
        t = np.trace(R)
        if t > -0.99:
            qw = math.sqrt(max(0, 1 + t)) / 2
            Q = ((R[2, 1] - R[1, 2]) / (4 * qw), (R[0, 2] - R[2, 0]) / (4 * qw),
                (R[1, 0] - R[0, 1]) / (4 * qw), qw) if qw > 1e-06 else (0, 0, 1, 0)
        else:
            i = int(np.argmax(np.diag(R)))
            j = (i + 1) % 3
            k = (i + 2) % 3
            r = math.sqrt(1 + R[i, i] - R[j, j] - R[k, k])
            Q = [0] * 4
            Q[i] = r / 2
            Q[j] = (R[j, i] + R[i, j]) / (2 * r)
            Q[k] = (R[k, i] + R[i, k]) / (2 * r)
            Q[3] = (R[k, j] - R[j, k]) / (2 * r)
        return s.disp(st, tuple((np.array(p) + np.array(q)) / 2), (w, L, d), tuple((float(c) for c in Q)),
            view=view)

    def text(s, pos, yaw, txt, scale=0.5, color='#e8dcc0', width=200):
        p = [Do(pos[0] + s.ox), Do(pos[1] + s.oy), Do(pos[2] + s.oz)]
        s.E.append({'id': 'minecraft:text_display', 'Pos': p, 'Rotation': [float(yaw), 0.0],
            'text': [{'text': txt, 'color': color}], 'background': 0, 'line_width': width,
            'billboard': 'fixed', 'alignment': 'center', 'view_range': 0.8,
            'transformation': {'translation': [0.0, 0.0, 0.0], 'left_rotation': [0.0, 0.0, 0.0, 1.0],
            'scale': [float(scale)] * 3, 'right_rotation': [0.0, 0.0, 0.0, 1.0]}, 'Tags': ['albi']})

    # raccords
    def soigner(s):
        """supprime ou corrige ce qui ne tiendrait pas dans le jeu"""
        nm = [n[10:] for n, _ in s.pal]
        full = np.array([REG[n][1] for n, _ in s.pal])
        OF = {'north': (0, 1), 'south': (0, -1), 'east': (-1, 0), 'west': (1, 0)}
        plante = ('short_grass', 'fern', 'poppy', 'azure_bluet', 'oxeye_daisy', 'cornflower', 'allium',
            'dandelion', 'sweet_berry_bush', 'tall_grass', 'lily_of_the_valley', 'pink_petals',
            'wildflowers', 'rose_bush', 'peony')
        terre = ('grass_block', 'dirt', 'coarse_dirt', 'podzol', 'moss_block', 'mud', 'farmland',
            'rooted_dirt')

        def cells(f):
            ids = [i for i, n in enumerate(nm) if f(n)]
            y, z, x = np.nonzero(np.isin(s.a, ids))
            return zip((x + X0).tolist(), (y + Y0).tolist(), (z + Z0).tolist())

        for x, y, z in list(cells(lambda n: n in plante)):
            if s.nm(x, y - 1, z) not in terre and (not (s.nm(x, y, z) in ('tall_grass', 'rose_bush',
                'peony') and s.nm(x, y - 1, z) == s.nm(x, y, z))):
                s.set(x, y, z, 'air')
        # console qui generait le passage d'une porte
        for x, y, z in list(cells(lambda n: n.endswith('_door'))):
            n, p = s.get(x, y, z)
            if p['half'] != 'lower':
                continue
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                m, q = s.get(x + d[0], y + 2, z + d[1])
                if m.endswith('_stairs') and q['half'] == 'top' and (s.gi(x + d[0], y + 1, z + d[1]) == 0):
                    s.set(x + d[0], y + 2, z + d[1], 'air')
        # console trop basse au-dessus d'un pave demi-hauteur
        for x, y, z in list(cells(lambda n: n.endswith('_stairs'))):
            m, q = s.get(x, y, z)
            if q['half'] != 'top' or s.gi(x, y - 1, z) != 0:
                continue
            b, r = s.get(x, y - 2, z)
            if b.endswith('_slab') and r['type'] == 'bottom':
                s.set(x, y, z, 'air')
        for x, y, z in list(cells(lambda n: n == 'lantern')):
            n, p = s.get(x, y, z)
            if p.get('hanging') == 'true' and (not (s.solid(x, y + 1, z) or s.nm(x, y + 1,
                z).endswith(('chain', '_fence', '_wall', '_bars', 'leaves')) or s.get(x, y + 1,
                z)[1].get('type') in ('bottom', 'double') or ('stairs' in s.nm(x, y + 1, z) and s.get(x,
                y + 1, z)[1].get('half') == 'bottom'))):
                s.set(x, y, z, 'lantern' if s.solid(x, y - 1, z) else 'air')
            elif p.get('hanging') != 'true' and s.gi(x, y - 1, z) == 0:
                s.set(x, y, z, 'air')
        for x, y, z in list(cells(lambda n: n == 'ladder')):
            n, p = s.get(x, y, z)
            f = p['facing']
            d = OF[f]
            if s.solid(x + d[0], y, z + d[1]):
                continue
            g = [k for k, v in OF.items() if s.solid(x + v[0], y, z + v[1])]
            u = s.get(x, y - 1, z)
            if g:
                s.set(x, y, z, 'ladder[facing=%s]' % (u[1]['facing'] if u[0].endswith('ladder')
                    and u[1]['facing'] in g else g[0]))
            elif s.gi(x + d[0], y, z + d[1]) == 0 or 'slab' in s.nm(x + d[0], y, z + d[1]):
                s.set(x + d[0], y, z + d[1], 'bricks')
        nm = [n[10:] for n, _ in s.pal]
        cp = np.array([i for i, n in enumerate(nm) if n == 'dirt_path'])
        mou = np.array([n in plante or n in ('air', 'light') or n.endswith(('fence_gate', 'torch', 'carpet',
            '_door', 'ladder', 'banner')) for n in nm])
        m = np.isin(s.a[:-1], cp) & ~mou[s.a[1:]]
        s.a[:-1][m] = s.id('coarse_dirt')

    def relever(s):
        """un etre fige ne tombe ni ne remonte : on le pose exactement sur le sol"""
        n = 0
        for e in s.E:
            if e['id'][10:] not in FIGES:
                continue
            x, y, z = (math.floor(float(v) - o + 0.01) for v, o in zip(e['Pos'], (s.ox, s.oy, s.oz)))
            k = 0
            while k < 4 and s.solid(x, y + k, z):
                k += 1
            if not k:
                while k > -6 and s.gi(x, y + k, z) == 0 and (s.gi(x, y + k - 1, z) == 0):
                    k -= 1
            if k and (not s.solid(x, y + k, z)):
                e['Pos'][1] = Do(y + k + s.oy)
                n += 1
        print('etres reposes sur le sol', n)

    def finish(s):
        s.ox = s.oy = s.oz = 0
        s.relever()
        s.soigner()

        def fam(n):
            if n.endswith('_pane') or n.endswith('_bars'):
                return 'p'
            if n.endswith('_fence'):
                return 'f'
            if n.endswith('_wall') and 'up' in REG[n][0]:
                return 'w'
            if n.endswith('_stairs'):
                return 's'

        # herbe enterree -> terre
        full = np.array([REG[n][1] for n, _ in s.pal])
        g = [i for i, (n, _) in enumerate(s.pal) if n == 'minecraft:grass_block']
        wat = np.array([n.endswith(('water', '_slab', '_wall')) for n, _ in s.pal])
        m = np.isin(s.a[:-1], g) & (full | wat)[s.a[1:]]
        s.a[:-1][m] = s.id('dirt')
        F = [fam(n) for n, _ in s.pal]
        ids = [i for i, f in enumerate(F) if f in ('p', 'f', 'w')]

        def cells(ids):
            y, z, x = np.nonzero(np.isin(s.a, ids))
            return zip((x + X0).tolist(), (y + Y0).tolist(), (z + Z0).tolist())

        L = list(cells(ids))
        for x, y, z in L:
            n, pr = s.get(x, y, z)
            f = fam(n)
            pr = dict(pr)
            for d, (dx, dz) in DIRS.items():
                m, mp = s.get(x + dx, y, z + dz)
                c = s.sturdy(x + dx, y, z + dz)
                g = fam(m)
                if f == 'p':
                    c = c or g in ('p', 'w')
                gate = m.endswith('_fence_gate') and (mp['facing'] in ('north', 'south')) == (dx != 0)
                if f == 'f':
                    c = c or g == 'f' or gate
                if f == 'w':
                    c = c or g in ('w', 'p') or gate
                if not c and g == 's' and (mp['facing'] == OPP[d]):
                    c = True
                if f == 'w':
                    pr[d] = ('tall' if s.sturdy(x, y + 1, z) else 'low') if c else 'none'
                else:
                    pr[d] = 'true' if c else 'false'
            if f == 'w':
                k = [pr[d] != 'none' for d in ('north', 'south', 'west', 'east')]
                ln = k in ([True, True, False, False], [False, False, True, True])
                a, ap = s.get(x, y + 1, z)
                pr['up'] = 'false' if ln and fam(a) not in ('w', 'f') else 'true'
            s.a[y - Y0, z - Z0, x - X0] = s._new((n, pr))
        for x, y, z in L:
            n, pr = s.get(x, y, z)
            if fam(n) == 'w':
                a, ap = s.get(x, y + 1, z)
                if fam(a) == 'w':
                    q = dict(pr, **{d: 'tall' for d in DIRS if pr[d] == 'low' and ap[d] != 'none'})
                    if q != pr:
                        s.a[y - Y0, z - Z0, x - X0] = s._new((n, q))
        ids = [i for i, (n, _) in enumerate(s.pal) if n.endswith('_stairs')]
        out = []
        for x, y, z in cells(ids):
            n, pr = s.get(x, y, z)
            f = pr['facing']
            h = pr['half']
            sh = 'straight'

            def st(d):
                dx, dz = DIRS[d]
                m, mp = s.get(x + dx, y, z + dz)
                return mp if m.endswith('_stairs') and mp['half'] == h else None

            def can(d):
                mp = st(d)
                return not (mp and mp['facing'] == f)

            a = st(f)
            ax = lambda d: d in ('north', 'south')
            if a and ax(a['facing']) != ax(f) and can(OPP[a['facing']]):
                sh = 'outer_left' if a['facing'] == CCW[f] else 'outer_right'
            else:
                b = st(OPP[f])
                if b and ax(b['facing']) != ax(f) and can(b['facing']):
                    sh = 'inner_left' if b['facing'] == CCW[f] else 'inner_right'
            if pr['shape'] != sh:
                out.append((x, y, z, n, dict(pr, shape=sh)))
        for x, y, z, n, pr in out:
            s.a[y - Y0, z - Z0, x - X0] = s._new((n, pr))
        ids = {i: beid(n) for i, (n, _) in enumerate(s.pal) if beid(n)}
        for x, y, z in cells(list(ids)):
            e = ids[s.gi(x, y, z)]
            if (x, y, z) not in s.BE:
                s.BE[x, y, z] = {'id': e}
        s.BE = {k: v for k, v in s.BE.items() if beid(s.get(*k)[0])}

    # ecriture
    def save(s):
        from concurrent.futures import ThreadPoolExecutor
        P = [bs(b) for b in s.pal]
        bes = {}
        for (x, y, z), d in s.BE.items():
            x, y, z = (int(x), int(y), int(z))
            e = dict(d)
            e.update({'x': x, 'y': y, 'z': z, 'keepPacked': By(0)})
            bes.setdefault((x >> 4, z >> 4), []).append(e)
        stone = {'palette': [{'id': 'minecraft:stone'}]}
        air = {'palette': [{'id': 'minecraft:air'}]}
        bi = {'palette': ['minecraft:plains']}
        bed = np.zeros(4096, int)
        bed[256:] = 1

        def pack(ix, n):
            bits = max(4, (n - 1).bit_length())
            per = 64 // bits
            k = -(-4096 // per)
            v = np.zeros(k * per, 'u8')
            v[:4096] = ix
            v = v.reshape(k, per)
            o = np.zeros(k, 'u8')
            for j in range(per):
                o |= v[:, j] << np.uint64(j * bits)
            return o.view('i8')

        b0 = {'palette': [{'id': 'minecraft:bedrock'}, {'id': 'minecraft:stone'}], 'data': pack(bed, 2)}
        lo = Y0 // 16
        hi = Y1 // 16

        def chunk(cx, cz):
            a = s.a[:, cz * 16 - Z0:cz * 16 - Z0 + 16, cx * 16 - X0:cx * 16 - X0 + 16]
            S = []
            for sy in range(-4, 20):
                if sy == -4:
                    b = b0
                elif sy < lo:
                    b = stone
                elif sy >= hi:
                    b = air
                else:
                    q = a[(sy - lo) * 16:(sy - lo + 1) * 16].ravel()
                    f = q[0]
                    if (q == f).all():
                        b = {'palette': [P[f]]}
                    else:
                        u, ix = np.unique(q, return_inverse=True)
                        b = {'palette': [P[i] for i in u], 'data': pack(ix.ravel(), len(u))}
                S.append({'Y': By(sy), 'block_states': b, 'biomes': bi})
            return {'DataVersion': DV, 'xPos': cx, 'yPos': -4, 'zPos': cz, 'status': 'minecraft:full',
                'LastUpdate': Lo(0), 'InhabitedTime': Lo(0), 'sections': S,
                'block_entities': bes.get((cx, cz), []), 'Heightmaps': {}, 'isLightOn': By(0),
                'block_ticks': [], 'fluid_ticks': [], 'PostProcessing': [[] for _ in range(24)],
                'structures': {'References': {}, 'starts': {}}}

        G = {(cx, cz): zlib.compress(mc.nbt(chunk(cx, cz)), 6) for cx in range(X0 >> 4,
            X1 >> 4) for cz in range(Z0 >> 4, Z1 >> 4)}
        r = random.Random(X0 * 7 + Z0 * 13 + 7)
        ents = {}
        for e in s.E:
            e = {k: v for k, v in e.items() if k != '_g'}
            e['UUID'] = IA([r.randint(-2 ** 31, 2 ** 31 - 1) for _ in range(4)])
            x, _, z = e['Pos']
            ents.setdefault((math.floor(x) >> 4, math.floor(z) >> 4), []).append(e)
        return (G, {c: zlib.compress(mc.nbt({'DataVersion': DV, 'Position': IA(c), 'Entities': l}),
            6) for c, l in ents.items()})


def ecrire(root, parts):
    """assemble les fichiers de region a partir des morceaux (terrain, entites)"""
    d = root + '/dimensions/minecraft/overworld'
    for k, q in ((0, 'region'), (1, 'entities')):
        os.makedirs(d + '/' + q, exist_ok=True)
        regs = {}
        for p in parts:
            for c, b in p[k].items():
                regs.setdefault((c[0] >> 5, c[1] >> 5), {})[c] = b
        for (rx, rz), it in regs.items():
            hdr = bytearray(8192)
            body = []
            sec = 2
            for (cx, cz), c in it.items():
                p = struct.pack('>IB', len(c) + 1, 2) + c
                p += b'\x00' * (-len(p) % 4096)
                n = len(p) // 4096
                assert n < 256, (cx, cz, n)
                i = ((cx & 31) + (cz & 31) * 32) * 4
                hdr[i:i + 4] = struct.pack('>I', sec << 8 | n)
                hdr[4096 + i:4100 + i] = struct.pack('>I', 1798400000)
                body.append(p)
                sec += n
            open(f'{d}/{q}/r.{rx}.{rz}.mca', 'wb').write(bytes(hdr) + b''.join(body))
