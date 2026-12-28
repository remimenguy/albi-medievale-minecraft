"""Relit un monde Minecraft écrit sur le disque et le remet en mémoire."""
# lecture fidele d'un monde (types NBT conserves) -> City
import sys, zlib, gzip, struct, os, pickle, time
from core import *
from nbt import By, Sh, Lo, Do, IA, LA, BA
_b = struct.Struct('>b').unpack_from
_h = struct.Struct('>h').unpack_from
_H = struct.Struct('>H').unpack_from
_i = struct.Struct('>i').unpack_from
_q = struct.Struct('>q').unpack_from
_f = struct.Struct('>f').unpack_from
_d = struct.Struct('>d').unpack_from


def lire(b, p=0):
    def val(t, p):
        if t == 10:
            d = {}
            while True:
                k = b[p]
                p += 1
                if k == 0:
                    return (d, p)
                n = _H(b, p)[0]
                p += 2
                nm = b[p:p + n].decode('utf8', 'surrogatepass')
                p += n
                d[nm], p = val(k, p)
        if t == 8:
            n = _H(b, p)[0]
            p += 2
            return (b[p:p + n].decode('utf8', 'surrogatepass'), p + n)
        if t == 1:
            return (By(_b(b, p)[0]), p + 1)
        if t == 3:
            return (_i(b, p)[0], p + 4)
        if t == 5:
            return (_f(b, p)[0], p + 4)
        if t == 6:
            return (Do(_d(b, p)[0]), p + 8)
        if t == 2:
            return (Sh(_h(b, p)[0]), p + 2)
        if t == 4:
            return (Lo(_q(b, p)[0]), p + 8)
        if t == 9:
            k = b[p]
            n = _i(b, p + 1)[0]
            p += 5
            o = []
            for _ in range(n):
                v, p = val(k, p)
                o.append(v)
            return (o, p)
        if t == 12:
            n = _i(b, p)[0]
            p += 4
            return (np.frombuffer(b, '>i8', n, p).astype('i8'), p + 8 * n)
        if t == 11:
            n = _i(b, p)[0]
            p += 4
            return (IA(struct.unpack_from('>%di' % n, b, p)), p + 4 * n)
        if t == 7:
            n = _i(b, p)[0]
            p += 4
            return (BA(b[p:p + n]), p + n)
        raise ValueError(t)

    assert b[p] == 10
    n = _H(b, p + 1)[0]
    return val(10, p + 3 + n)[0]


def region(f):
    b = open(f, 'rb').read()
    rx, rz = [int(v) for v in os.path.basename(f).split('.')[1:3]]
    if len(b) < 8192:
        return
    for i in range(1024):
        o = struct.unpack('>I', b[i * 4:i * 4 + 4])[0]
        if not o:
            continue
        o = (o >> 8) * 4096
        L, c = struct.unpack('>IB', b[o:o + 5])
        d = b[o + 5:o + 4 + L]
        assert c == 2, c
        yield ((rx * 32 + (i & 31), rz * 32 + (i >> 5)), d)


def depaq(d, n):
    bits = max(4, (n - 1).bit_length())
    per = 64 // bits
    v = np.asarray(d).view('u8') if False else np.asarray(d).astype('i8').view('u8')
    m = np.uint64((1 << bits) - 1)
    o = np.empty((len(v), per), '<u2')
    for j in range(per):
        o[:, j] = v >> np.uint64(j * bits) & m
    return o.ravel()[:4096]


def monde(root, boite=None):
    """-> dict chunk->(nbt compresse), W rempli dans la boite, entites"""
    d = root + '/dimensions/minecraft/overworld'
    R = {}
    En = {}
    for f in sorted(os.listdir(d + '/region')):
        if f.endswith('.mca'):
            R.update(region(d + '/region/' + f))
    for f in sorted(os.listdir(d + '/entities')):
        if f.endswith('.mca'):
            En.update(region(d + '/entities/' + f))
    return (R, En)


def etat(q):
    """palette du jeu : une simple chaine = le bloc dans son etat par defaut"""
    if isinstance(q, dict) and '' in q:
        q = q['']
    return parse(q) if isinstance(q, str) else (q['id'], q.get('properties', {}))


def charger(root):
    R, En = monde(root)
    W = City()
    hors = []
    for (cx, cz), c in R.items():
        if not (X0 <= cx * 16 < X1 and Z0 <= cz * 16 < Z1):
            continue
        n = lire(zlib.decompress(c))
        for s in n['sections']:
            y = int(s['Y']) * 16
            if not Y0 <= y < Y1:
                continue
            bs_ = s['block_states']
            ids = [W._new(etat(q)) for q in bs_['palette']]
            v = W.a[y - Y0:y - Y0 + 16, cz * 16 - Z0:cz * 16 - Z0 + 16, cx * 16 - X0:cx * 16 - X0 + 16]
            if len(ids) == 1:
                v[:] = ids[0]
            else:
                v[:] = np.array(ids, '<u2')[depaq(bs_['data'], len(ids))].reshape(16, 16, 16)
        for e in n.get('block_entities', []):
            W.BE[int(e['x']), int(e['y']), int(e['z'])] = {k: v for k, v in e.items() if k not in ('x', 'y',
                'z', 'keepPacked')}
    for c, b in En.items():
        for e in lire(zlib.decompress(b)).get('Entities', []):
            e['_c'] = c
            W.E.append(e)
    return (W, R, En)


if __name__ == '__main__':
    t = time.time()
    W, R, En = charger(sys.argv[1])
    print('lu %.1fs' % (time.time() - t), len(R), 'chunks', len(En), 'chunks a entites', len(W.pal),
        'etats', len(W.E), 'entites', len(W.BE), 'BE')
    np.save(sys.argv[2] + '.npy', W.a)
    pickle.dump((W.pal, W.BE, W.E), open(sys.argv[2] + '.pkl', 'wb'), 4)
