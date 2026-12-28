"""ecrit la retouche dans une copie du monde de départ : seuls les troncons modifies sont reecrits, tout le reste est recopie octet pour octet"""
import shutil, gzip, struct, zlib
from retouches_rive_droite import *
from lire_monde import lire, region, monde
MONDE = SP + '/monde/Albi médiévale'
NOM = 'Albi médiévale'


def finir(V):
    W = V.W
    O = np.load(SRC + '.npy')
    D = W.a != O
    M = D.copy()
    for ax in range(3):
        for _ in range(2):
            q = M.copy()
            a = [slice(None)] * 3
            b = [slice(None)] * 3
            a[ax] = slice(1, None)
            b[ax] = slice(None, -1)
            q[tuple(a)] |= M[tuple(b)]
            q[tuple(b)] |= M[tuple(a)]
            M = q
    col = M.any(0)
    av = W.a.copy()
    be = dict(W.BE)
    po = [(e, list(e['Pos'])) for e in W.E if '_c' in e]
    W.finish()
    r = [0, 0]
    W.a = np.where(M, W.a, av).astype('<u2')
    for e, p in po:
        x, z = (math.floor(float(p[0])) - X0, math.floor(float(p[2])) - Z0)
        if [float(v) for v in e['Pos']] != [float(v) for v in p]:
            if not (0 <= x < NX and 0 <= z < NZ and col[z, x]):
                e['Pos'] = p
            else:
                r[0] += 1
    # coffres, panneaux : ceux du monde de depart d'abord
    BE = {}
    for k, v in be.items():
        if beid(W.get(*k)[0]):
            BE[k] = v
        else:
            r[1] += 1
    for k, v in W.BE.items():
        if k not in BE and M[k[1] - Y0, k[2] - Z0, k[0] - X0] and beid(W.get(*k)[0]):
            BE[k] = v
    # raccords (vitres, barrieres) tels que le jeu les calcule
    for l in open(FIXES + '/raccords_retouches.txt'):
        q = l.split(' ', 5)
        x, y, z = map(int, q[1:4])
        if M[y - Y0, z - Z0, x - X0] and W.nm(x, y, z) == q[4][10:]:
            W.set(x, y, z, q[4][10:] + '[' + q[5].split('[')[1].strip())
    W.BE = BE
    print('finition : etres reposes', r[0], 'coffres et objets retires avec leur bloc', r[1])
    return O


def paq(ix, n):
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


def regions(d, maj):
    """reecrit les fichiers de region touches"""
    n = 0
    par = {}
    for c, b in maj.items():
        par.setdefault((c[0] >> 5, c[1] >> 5), {})[c] = b
    for (rx, rz), it in par.items():
        f = f'{d}/r.{rx}.{rz}.mca'
        old = dict(region(f)) if os.path.exists(f) else {}
        old = {c: b for c, b in old.items()}
        old.update(it)
        hdr = bytearray(8192)
        body = []
        sec = 2
        for (cx, cz), c in old.items():
            if c is None:
                continue
            p = struct.pack('>IB', len(c) + 1, 2) + c
            p += b'\x00' * (-len(p) % 4096)
            k = len(p) // 4096
            assert k < 256
            i = ((cx & 31) + (cz & 31) * 32) * 4
            hdr[i:i + 4] = struct.pack('>I', sec << 8 | k)
            hdr[4096 + i:4100 + i] = struct.pack('>I', 1798400000)
            body.append(p)
            sec += k
        open(f, 'wb').write(bytes(hdr) + b''.join(body))
        n += 1
    return n


def poser(V, O, out):
    W = V.W
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(MONDE, out)
    d = out + '/dimensions/minecraft/overworld'
    R, En = monde(MONDE)
    D = W.a != O
    n = D.reshape(NY, NZ // 16, 16, NX // 16, 16).any((0, 2, 4))
    A = pickle.load(open(SRC + '.pkl', 'rb'))
    be0 = A[1]
    for k in set(W.BE) ^ set(be0):
        n[k[2] - Z0 >> 4, k[0] - X0 >> 4] = True
    ch = {(int(x) + (X0 >> 4), int(z) + (Z0 >> 4)) for z, x in zip(*np.nonzero(n))}
    vois = {(a + i, b + j) for a, b in ch for i in (-1, 0, 1) for j in (-1, 0, 1)}
    maj = {}
    bes = {}
    for (x, y, z), e in W.BE.items():
        c = (x >> 4, z >> 4)
        if c in ch:
            q = dict(e)
            q.update({'x': int(x), 'y': int(y), 'z': int(z), 'keepPacked': By(0)})
            bes.setdefault(c, []).append(q)
    P = [bs(b) for b in W.pal]
    for c in vois:
        if c not in R:
            continue
        t = lire(zlib.decompress(R[c]))
        t['isLightOn'] = By(0)
        t['Heightmaps'] = {}
        for s in t['sections']:
            s.pop('SkyLight', None)
            s.pop('BlockLight', None)
        if c in ch:
            x, z = (c[0] * 16 - X0, c[1] * 16 - Z0)
            for s in t['sections']:
                y = int(s['Y']) * 16 - Y0
                if not 0 <= y < NY:
                    continue
                a = W.a[y:y + 16, z:z + 16, x:x + 16]
                if (a == O[y:y + 16, z:z + 16, x:x + 16]).all():
                    continue
                u, ix = np.unique(a.ravel(), return_inverse=True)
                s['block_states'] = {'palette': [P[i] for i in u]} if len(u) == 1 else {'palette': [P[i]
                    for i in u], 'data': LA(paq(ix.ravel(), len(u)))}
            t['block_entities'] = bes.get(c, [])
            t['block_ticks'] = []
            t['fluid_ticks'] = []
        maj[c] = zlib.compress(mc.nbt(t), 6)
    nr = regions(d + '/region', maj)
    # entites : troncons dont la liste ou les positions changent
    avant = {}
    apres = {}
    rnd = random.Random(20261228)
    for e in A[2]:
        avant.setdefault(tuple(e['_c']), {})[tuple((int(v) for v in e['UUID']))] = [float(v)
            for v in e['Pos']] + [float(v) for v in e['Rotation']]
    for e in W.E:
        if '_c' not in e:
            e['UUID'] = IA([rnd.randint(-2 ** 31, 2 ** 31 - 1) for _ in range(4)])
        x, _, z = [float(v) for v in e['Pos']]
        apres.setdefault((math.floor(x) >> 4, math.floor(z) >> 4) if '_c' not in e else tuple(e['_c']),
            []).append(e)
    me = {}
    for c in set(avant) | set(apres):
        l = apres.get(c, [])
        k = {tuple((int(v) for v in e['UUID'])): [float(v) for v in e['Pos']] + [float(v)
            for v in e['Rotation']] for e in l}
        if k == avant.get(c, {}):
            continue
        t = lire(zlib.decompress(En[c])) if c in En else {'DataVersion': DV, 'Position': IA(c)}
        t['Entities'] = [{a: b for a, b in e.items() if a not in ('_g', '_c')} for e in l]
        me[c] = zlib.compress(mc.nbt(t), 6)
    ne = regions(d + '/entities', me)
    for f in ('level.dat',):
        t = lire(gzip.decompress(open(out + '/' + f, 'rb').read()))
        t['Data']['LevelName'] = NOM
        open(out + '/' + f, 'wb').write(gzip.compress(mc.nbt(t)))
    if os.path.exists(out + '/level.dat_old'):
        os.remove(out + '/level.dat_old')
    print('monde ecrit : troncons modifies', len(ch), 'relumieres', len(maj), 'sur', len(R),
        '| entites : troncons', len(me), '| regions', nr, ne)
    return ch


if __name__ == '__main__':
    t = time.time()
    V = contexte()
    tout(V, [fontaine, rue, porte_tarn, rive, parterre, abords, seuils, animer4])
    O = finir(V)
    W = V.W
    out = SP + '/final/' + NOM
    os.makedirs(SP + '/final', exist_ok=True)
    np.save(SP + '/retouches/final.npy', W.a)
    pickle.dump((W.pal, W.BE, W.E), open(SP + '/retouches/final.pkl', 'wb'), 4)
    np.savez(SP + '/retouches/finals.npz', T=V.S.T, pav=V.S.pav, half=V.S.half)
    ch = poser(V, O, out)
    pickle.dump(dict(rues=V.rues, rail=V.rail, portes=[(g, n) for _, _, g, n in V.info], ch=ch),
        open(SP + '/retouches/info.pkl', 'wb'))
    print('total %.0fs' % (time.time() - t))
