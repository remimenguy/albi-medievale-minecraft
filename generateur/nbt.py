"""Format de Minecraft : NBT, régions Anvil, registre des blocs, fichiers de monde."""
import struct, zlib, gzip, io, os, math, random, re, uuid
from chemins import SP, FIXES, ICI, BLENDER, JAR, SAUVEGARDE
DV = 5141


# NBT
class By(int):
    pass


class Sh(int):
    pass


class Lo(int):
    pass


class Do(float):
    pass


class IA(list):
    pass


class LA(list):
    pass


class BA(bytes):
    pass


def tid(v):
    if isinstance(v, (By, bool)):
        return 1
    if isinstance(v, Sh):
        return 2
    if isinstance(v, Lo):
        return 4
    if isinstance(v, int):
        return 3
    if isinstance(v, Do):
        return 6
    if isinstance(v, float):
        return 5
    if isinstance(v, BA):
        return 7
    if isinstance(v, str):
        return 8
    if isinstance(v, IA):
        return 11
    if isinstance(v, LA):
        return 12
    if isinstance(v, list):
        return 9
    if isinstance(v, dict):
        return 10
    raise TypeError(type(v))


def ws(o, s):
    b = s.encode('utf8')
    o.write(struct.pack('>H', len(b)) + b)


def wp(o, v):
    t = tid(v)
    if t == 1:
        o.write(struct.pack('>b', int(v)))
    elif t == 2:
        o.write(struct.pack('>h', v))
    elif t == 3:
        o.write(struct.pack('>i', v))
    elif t == 4:
        o.write(struct.pack('>q', v))
    elif t == 5:
        o.write(struct.pack('>f', v))
    elif t == 6:
        o.write(struct.pack('>d', v))
    elif t == 7:
        o.write(struct.pack('>i', len(v)) + v)
    elif t == 8:
        ws(o, v)
    elif t == 9:
        if not v:
            o.write(b'\x00' + struct.pack('>i', 0))
            return
        ts = {tid(x) for x in v}
        if len(ts) > 1:
            v = [x if isinstance(x, dict) else {'': x} for x in v]
        o.write(bytes([tid(v[0])]) + struct.pack('>i', len(v)))
        for x in v:
            wp(o, x)
    elif t == 10:
        for k, x in v.items():
            if x is None:
                continue
            o.write(bytes([tid(x)]))
            ws(o, k)
            wp(o, x)
        o.write(b'\x00')
    elif t == 11:
        o.write(struct.pack('>i%di' % len(v), len(v), *v))
    elif t == 12:
        o.write(struct.pack('>i%dq' % len(v), len(v), *v))


def nbt(d):
    o = io.BytesIO()
    o.write(b'\n\x00\x00')
    wp(o, d)
    return o.getvalue()


# registry of valid states
REG = {}
for l in open(SP + '/jeu/blocs.txt'):
    p = l.strip().split('|')
    props = {}
    for q in p[1:]:
        if q[0] == '#':
            solid = q[1] == 'S'
        else:
            n, r = q.split('=', 1)
            d, vs = r.split(':', 1)
            props[n] = (d, vs.rstrip(',').split(','))
    REG[p[0]] = (props, solid)


def parse(s):
    m = re.match('^(?:minecraft:)?([a-z0-9_]+)(?:\\[(.*)\\])?$', s)
    if not m:
        raise ValueError(s)
    n = 'minecraft:' + m[1]
    if n not in REG:
        raise KeyError('bloc inconnu ' + n)
    pr = {k: v[0] for k, v in REG[n][0].items()}
    if m[2]:
        for kv in m[2].split(','):
            k, v = kv.split('=')
            if k not in pr or v not in REG[n][0][k][1]:
                raise KeyError(f'{s}: {k}={v} invalide {REG[n][0]}')
            pr[k] = v
    return (n, pr)


DIRS = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
OPP = {'north': 'south', 'south': 'north', 'west': 'east', 'east': 'west'}
CCW = {'north': 'west', 'west': 'south', 'south': 'east', 'east': 'north'}


class World:
    def __init__(s):
        s.B = {}
        s.BE = {}
        s.E = []
        s.rng = random.Random(42)

    def set(s, x, y, z, st, be=None):
        s.BE.pop((x, y, z), None)
        if st in ('air', None):
            s.B[x, y, z] = ('minecraft:air', {})
            return
        if isinstance(st, (list, tuple)):
            st = s.pick(st)
        s.B[x, y, z] = parse(st)
        if be is not None:
            s.BE[x, y, z] = be

    def pick(s, mix):
        # mix: list of (state,weight) or states
        if isinstance(mix[0], str):
            return s.rng.choice(mix)
        r = s.rng.random() * sum((w for _, w in mix))
        for st, w in mix:
            r -= w
            if r <= 0:
                return st
        return mix[-1][0]

    def fill(s, x0, y0, z0, x1, y1, z1, st):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for z in range(min(z0, z1), max(z0, z1) + 1):
                    s.set(x, y, z, st)

    def get(s, x, y, z):
        b = s.B.get((x, y, z))
        if b:
            return b
        if y > 63:
            return ('minecraft:air', {})
        return ('minecraft:grass_block' if y == 63 else 'minecraft:dirt' if y >= 60 else 'minecraft:stone',
            {})

    def air(s, x, y, z):
        return s.get(x, y, z)[0] == 'minecraft:air'

    # displays
    def ent(s, d):
        s.E.append(d)

    def disp(s, st, center, size, quat=(0, 0, 0, 1), pos=None, bright=None, view=2.5):
        n, pr = parse(st) if isinstance(st, str) else st
        pos = pos or center
        # rotate the half-size
        hx, hy, hz = [v / 2 for v in size]
        r = qrot(quat, (hx, hy, hz))
        tr = [center[i] - pos[i] - r[i] for i in range(3)]
        e = {'id': 'minecraft:block_display', 'Pos': [Do(v) for v in pos], 'Rotation': [0.0, 0.0],
            'block_state': bs((n, pr)), 'transformation': {'translation': [float(v) for v in tr],
            'left_rotation': [float(v) for v in quat], 'scale': [float(v) for v in size],
            'right_rotation': [0.0, 0.0, 0.0, 1.0]}, 'view_range': float(view), 'shadow_radius': 0.0,
            'Tags': ['albi']}
        if bright:
            e['brightness'] = {'sky': bright[0], 'block': bright[1]}
        s.E.append(e)
        e['_g'] = (n, pr, tuple(center), tuple(size), tuple(quat))
        return e

    def text(s, pos, yaw, txt, scale=0.5, color='#e8dcc0', bg=0, width=200):
        s.E.append({'id': 'minecraft:text_display', 'Pos': [Do(v) for v in pos],
            'Rotation': [float(yaw), 0.0], 'text': [{'text': t, 'color': color} if isinstance(t,
            str) else t for t in ([txt] if isinstance(txt, str) else txt)], 'background': int(bg),
            'line_width': width, 'billboard': 'fixed', 'alignment': 'center', 'view_range': 1.0,
            'transformation': {'translation': [0.0, 0.0, 0.0], 'left_rotation': [0.0, 0.0, 0.0, 1.0],
            'scale': [scale] * 3, 'right_rotation': [0.0, 0.0, 0.0, 1.0]}, 'Tags': ['albi']})

    # neighbour connections
    def sturdy(s, x, y, z):
        n, _ = s.get(x, y, z)
        return REG[n][1] or n[10:] in ('glass', 'tinted_glass') or n.endswith('_stained_glass')

    def connect(s):
        B = s.B

        def fam(n):
            if n.endswith('_pane') or n.endswith('_bars'):
                return 'p'
            if n.endswith('_fence'):
                return 'f'
            if n.endswith('_wall') and 'up' in REG[n][0]:
                return 'w'

        for (x, y, z), (n, pr) in list(B.items()):
            f = fam(n)
            if f:
                for d, (dx, dz) in DIRS.items():
                    m, mp = s.get(x + dx, y, z + dz)
                    c = s.sturdy(x + dx, y, z + dz)
                    g = fam(m)
                    if f == 'p':
                        c = c or g in ('p', 'w')
                    if f == 'f':
                        c = c or g == 'f' or (m.endswith('_fence_gate') and (mp['facing'] in ('north',
                            'south')) == (dx != 0))
                    if f == 'w':
                        c = c or g in ('w', 'p') or (m.endswith('_fence_gate')
                            and (mp['facing'] in ('north', 'south')) == (dx != 0))
                    if not c and m.endswith('_stairs') and (mp['facing'] == OPP[d]):
                        c = True
                    if f == 'w':
                        ab = s.sturdy(x, y + 1, z)
                        pr[d] = ('tall' if ab else 'low') if c else 'none'
                    else:
                        pr[d] = 'true' if c else 'false'
                if f == 'w':
                    k = [pr[d] != 'none' for d in ('north', 'south', 'west', 'east')]
                    line = k == [True, True, False, False] or k == [False, False, True, True]
                    pr['up'] = 'false' if line and (not fam(s.get(x, y + 1, z)[0]) == 'w') else 'true'
        for (x, y, z), (n, pr) in list(B.items()):
            if n.endswith('_stairs'):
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
                pr['shape'] = sh


def bs(b):
    n, pr = b
    return {'id': n, 'properties': dict(pr)} if pr else {'id': n}


def qrot(q, v):
    x, y, z, w = q
    vx, vy, vz = v
    tx = 2 * (y * vz - z * vy)
    ty = 2 * (z * vx - x * vz)
    tz = 2 * (x * vy - y * vx)
    return (vx + w * tx + y * tz - z * ty, vy + w * ty + z * tx - x * tz, vz + w * tz + x * ty - y * tx)


def qaxis(ax, a):
    s_ = math.sin(a / 2)
    return {'x': (s_, 0, 0, math.cos(a / 2)), 'y': (0, s_, 0, math.cos(a / 2)),
        'z': (0, 0, s_, math.cos(a / 2))}[ax]


# save
def chunk_nbt(W, cx, cz, cols, bes):
    secs = []
    for sy in range(-4, 20):
        pal = {}
        idx = []
        base = sy * 16
        # fast path
        has = any((sy in cols.get((cx, cz), ()) for _ in (0,)))
        if not has:
            if sy > 3:
                secs.append({'Y': By(sy), 'block_states': {'palette': [{'id': 'minecraft:air'}]},
                    'biomes': {'palette': ['minecraft:plains']}})
                continue
            if -4 < sy < 3:
                secs.append({'Y': By(sy), 'block_states': {'palette': [{'id': 'minecraft:stone'}]},
                    'biomes': {'palette': ['minecraft:plains']}})
                continue
        plist = []
        data = []
        for y in range(base, base + 16):
            for z in range(cz * 16, cz * 16 + 16):
                for x in range(cx * 16, cx * 16 + 16):
                    b = ('minecraft:bedrock', {}) if y == -64 else W.get(x, y, z)
                    k = (b[0], tuple(sorted(b[1].items())))
                    i = pal.get(k)
                    if i is None:
                        i = pal[k] = len(plist)
                        plist.append(bs(b))
                    data.append(i)
        bst = {'palette': plist}
        if len(plist) > 1:
            bits = max(4, (len(plist) - 1).bit_length())
            per = 64 // bits
            longs = []
            for i in range(0, 4096, per):
                v = 0
                for j, q in enumerate(data[i:i + per]):
                    v |= q << j * bits
                longs.append(v - (1 << 64) if v >> 63 else v)
            bst['data'] = LA(longs)
        secs.append({'Y': By(sy), 'block_states': bst, 'biomes': {'palette': ['minecraft:plains']}})
    return {'DataVersion': DV, 'xPos': cx, 'yPos': -4, 'zPos': cz, 'status': 'minecraft:full',
        'LastUpdate': Lo(0), 'InhabitedTime': Lo(0), 'sections': secs, 'block_entities': bes,
        'Heightmaps': {}, 'isLightOn': By(0), 'block_ticks': [], 'fluid_ticks': [],
        'PostProcessing': [[] for _ in range(24)], 'structures': {'References': {}, 'starts': {}}}


def write_region(path, chunks):
    hdr = bytearray(8192)
    body = bytearray()
    sec = 2
    for (cx, cz), d in chunks.items():
        c = zlib.compress(nbt(d), 6)
        p = struct.pack('>IB', len(c) + 1, 2) + c
        p += b'\x00' * (-len(p) % 4096)
        n = len(p) // 4096
        i = ((cx & 31) + (cz & 31) * 32) * 4
        hdr[i:i + 4] = struct.pack('>I', sec << 8 | n)
        hdr[4096 + i:4100 + i] = struct.pack('>I', 1798400000)
        body += p
        sec += n
    open(path, 'wb').write(bytes(hdr) + bytes(body))


def save(W, root, rng=(-5, 5)):
    cols = {}
    for x, y, z in W.B:
        cols.setdefault((x >> 4, z >> 4), set()).add(y >> 4)
    bes = {}
    for (x, y, z), d in W.BE.items():
        e = dict(d)
        e.update({'x': x, 'y': y, 'z': z, 'keepPacked': By(0)})
        bes.setdefault((x >> 4, z >> 4), []).append(e)
    regs = {}
    ents = {}
    for cx in range(rng[0], rng[1]):
        for cz in range(rng[0], rng[1]):
            regs.setdefault((cx >> 5, cz >> 5), {})[cx, cz] = chunk_nbt(W, cx, cz, cols,
                bes.get((cx, cz), []))
    r = random.Random(7)
    for e in W.E:
        e = {k: v for k, v in e.items() if k != '_g'}
        e['UUID'] = IA([r.randint(-2 ** 31, 2 ** 31 - 1) for _ in range(4)])
        x, _, z = e['Pos']
        c = (math.floor(x) >> 4, math.floor(z) >> 4)
        ents.setdefault((c[0] >> 5, c[1] >> 5), {}).setdefault(c, []).append(e)
    d = root + '/dimensions/minecraft/overworld'
    for s in ('region', 'entities'):
        os.makedirs(d + '/' + s, exist_ok=True)
    for (rx, rz), ch in regs.items():
        write_region(f'{d}/region/r.{rx}.{rz}.mca', ch)
    for (rx, rz), ch in ents.items():
        write_region(f'{d}/entities/r.{rx}.{rz}.mca',
            {c: {'DataVersion': DV, 'Position': IA(c), 'Entities': l} for c, l in ch.items()})


def gz(path, d):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(gzip.compress(nbt(d)))
