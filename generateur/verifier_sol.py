"""controle de surface, ville + couronne : couture entre morceaux, trous et falaises anormales"""
import numpy as np, pickle, sys
from core import SP
D = np.load(SP + '/ville/ville.npz')
a = D['a']
pal = pickle.load(open(SP + '/ville/ville.pkl', 'rb'))[0]
vide = lambda n: n in ('air', 'cave_air') or n.endswith(('_grass', 'fern', 'flower', 'tulip', 'daisy',
    'dandelion', 'poppy', 'carpet')) or n in ('dandelion', 'poppy', 'wheat')


def creux(a, noms, T):
    e = np.array([vide(n) for n in noms])[a]
    zz, xx = np.indices(T.shape)
    t = np.clip(T - 48, 1, a.shape[0] - 1)
    return e[t, zz, xx] | e[t - 1, zz, xx]


nat = {'grass_block', 'dirt', 'coarse_dirt', 'rooted_dirt', 'podzol', 'farmland', 'dirt_path', 'gravel',
    'packed_mud', 'moss_block', 'stone', 'andesite', 'mossy_cobblestone', 'cobblestone', 'mud', 'sand',
    'clay', 'tuff'}


def sommet(a, noms):
    m = np.array([n in nat for n in noms])[a]
    w = np.array([n == 'water' for n in noms])[a].any(0)
    return (48 + a.shape[0] - 1 - np.argmax(m[::-1], axis=0), w)


h, w = sommet(a, [n[10:] for n, _ in pal])
H = np.zeros((2112, 1904), int)
Wt = np.zeros(H.shape, bool)
V = np.zeros(H.shape, bool)
U = np.zeros(H.shape, int)
H[448:1664, 448:1456] = D['T']
U[448:1664, 448:1456] = h
Wt[448:1664, 448:1456] = w
CR = np.zeros(H.shape, bool)
CR[448:1664, 448:1456] = creux(a, [n[10:] for n, _ in pal], D['T'])
V[448:1664, 448:1456] = D['town'] | D['castel'] | D['bout'] | D['mon'] | (D['lab'] > 0) | (
    np.abs(D['wt']) < 22)
for t, (x0, z0, nx, nz) in {'N': (-496, -496, 1904, 448), 'S': (-496, 1168, 1904, 448),
    'O': (-496, -48, 448, 1216), 'E': (960, -48, 448, 1216)}.items():
    b = np.fromfile(f'{SP}/couronne/{t}/a.bin', '<u2').reshape(-1, nz, nx)
    L = [l.split('[')[0].replace('minecraft:',
        '') for l in open(f'{SP}/couronne/{t}/pal.txt').read().split('\n')]
    h, w = sommet(b, L)
    s = (slice(z0 + 496, z0 + 496 + nz), slice(x0 + 496, x0 + 496 + nx))
    H[s] = np.load(f'{SP}/couronne/{t}.npz')['T']
    U[s] = h
    Wt[s] = w
    CR[s] = creux(b, L, H[s])
print('sol reel plus bas que prevu (trou creuse) :', int((CR & ~Wt).sum()),
    [(int(x) - 496, int(z) - 496) for z, x in zip(*np.nonzero(CR & ~Wt))][::max(1,
    int((CR & ~Wt).sum()) // 12)])
np.savez(SP + '/couronne/relief.npz', H=H, W=Wt, V=V)
k = []
for nom, d, v in (('x=-48', H[:, 448] - H[:, 447], Wt[:, 448] | Wt[:, 447]), ('x=960',
    H[:, 1456] - H[:, 1455], Wt[:, 1456] | Wt[:, 1455]), ('z=-48', H[448] - H[447], Wt[448] | Wt[447]),
    ('z=1168', H[1664] - H[1663], Wt[1664] | Wt[1663])):
    d = np.abs(d) * ~v
    print('couture', nom, 'ecart max', d.max(), ' >=2 :', (d >= 2).sum(), ' >=4 :', (d >= 4).sum(),
        (np.nonzero(d >= 4)[0] - 496)[:6])
lib = ~V & ~Wt
g = np.zeros(H.shape, int)
for ax in (0, 1):
    d = np.abs(np.diff(H, axis=ax))
    q = [slice(None)] * 2
    p = [slice(None)] * 2
    q[ax] = slice(0, -1)
    p[ax] = slice(1, None)
    d = d * (lib[tuple(q)] & lib[tuple(p)])
    g[tuple(q)] = np.maximum(g[tuple(q)], d)
    g[tuple(p)] = np.maximum(g[tuple(p)], d)
zz, xx = np.nonzero(g >= 4)
print('falaises >=4 en campagne', len(zz), ' trous (sol<60 hors eau)', int((lib & (H < 60)).sum()))
from collections import Counter
print(Counter((((x - 496) // 32 * 32, (z - 496) // 32 * 32) for z, x in zip(zz.tolist(),
    xx.tolist()))).most_common(24))
