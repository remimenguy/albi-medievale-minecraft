"""couronne autour de la carte : vrai relief (LiDAR HD), Tarn, chemins, champs, bois, fermes. python3 construire_couronne.py N|S|O|E"""
import os, sys
TU = {'N': '-496,-496,1904,448', 'S': '-496,1168,1904,448', 'O': '-496,-48,448,1216',
    'E': '960,-48,448,1216'}
t = sys.argv[1]
os.environ['BOITE'] = TU[t]
from core import *
import pickle, time, campagne as C
from campagne import *
from sol import ROUTES, PATH, bruit, dist8, rnd, amas
from plan import blur
t0 = time.time()


class S_:
    pass


s = S_()
D = np.load(SP + '/geo/couronne.npz')
HB = 65


def onde(X, Z):
    return np.sin(X / 37.0 + np.sin(Z / 61.0) * 2) + np.sin(Z / 43.0 + np.sin(X / 53.0) * 2)


def releve():
    """relief de TOUTE la carte d'un seul tenant, cale sur celui de la ville : aucun decalage entre morceaux"""
    X, Z = np.meshgrid(np.arange(1904) - 496, np.arange(2112) - 496)
    H = D['S'].astype(float)
    R = D['R']
    e = np.minimum.reduce([X + 496, 1407 - X, Z + 496, 1615 - Z]).astype(float)
    v = (slice(448, 1664), slice(448, 1456))
    dv = np.maximum.reduce([-48 - X, X - 959, -48 - Z, Z - 1167, np.zeros_like(X)]).astype(float)
    # meme lissage que le bord de la ville
    k = np.clip(dv / 24, 0, 1)
    H = blur(H, 3) * (1 - k) + H * k
    # la plaine rejoint le terrain plat du jeu
    u = np.clip((e - 6) / 115.0, 0, 1)
    u = u * u * (3 - 2 * u)
    H = HB + (H - HB) * u + onde(X, Z) * 2.2 * np.clip(e / 40.0, 0, 1) * (1 - u)
    eau = np.where(X > 700, 66, 63)
    riv = (R == 1) & (e > 10 + onde(X, Z) * 3)
    near = dist8g(riv, 6)
    H = np.where(riv, H, np.maximum(H, eau + 1 + np.where(near <= 1, 0.0, 0.4)))
    H = np.where(riv, H, blur(H, 1))
    T = np.floor(H + 0.5).astype(int) - 1
    T = np.where(~riv & (near <= 5), np.maximum(T, eau), T)
    T = np.where(riv, eau - np.where(dist8g(~riv, 4) <= 2, 2, 3), T)
    C_ = np.load(SP + '/ville/ville.npz')
    Tv = C_['T']
    lv = C_['lak']
    g = np.zeros(T.shape, bool)
    g[v] = True
    T[v] = Tv
    # au plus un bloc par pas en partant du bord de la ville
    ok = ~g & ~riv
    src = np.zeros_like(g)
    src[v] = ~lv
    hi = np.where(src, T, -999)
    lo = np.where(src, T, 999)
    for _ in range(40):
        h2 = hi.copy()
        l2 = lo.copy()
        for q in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            h2 = np.maximum(h2, dec(hi, *q, -999) - 1)
            l2 = np.minimum(l2, dec(lo, *q, 999) + 1)
        hi = np.where(ok, h2, hi)
        lo = np.where(ok, l2, lo)
    m = ok & (hi > -900) & (lo < 900) & (hi <= lo)
    T = np.where(m, np.clip(T, hi, lo), T)
    T = np.where(ok & (near <= 5), np.maximum(T, eau), T)
    return (T, riv, near, e, eau)


def dist8g(m, n):
    d = np.where(m, 0, n + 1)
    c = m.copy()
    for k in range(1, n + 1):
        q = c.copy()
        for dz in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dz or dx:
                    q |= dec(c, dz, dx, False)
        d[q & ~c] = k
        c = q
    return d


Tg, Rg, Ng, Eg, Ug = releve()
coin = (slice(Z0 + 496, Z0 + 496 + NZ), slice(X0 + 496, X0 + 496 + NX))
X, Z = np.meshgrid(np.arange(NX) + X0, np.arange(NZ) + Z0)
T, riv, near, e, eau = [q[coin].copy() for q in (Tg, Rg, Ng, Eg, Ug)]
s.lak = riv
# chemins prolonges
road = np.zeros((NZ, NX), bool)


def ext(p, q):
    dx, dz = (q[0] - p[0], q[1] - p[1])
    L = math.hypot(dx, dz)
    dx /= L
    dz /= L
    o = [q]
    k = 0
    while -520 < o[-1][0] < 1430 and -520 < o[-1][1] < 1640:
        k += 1
        a = 0.35 * math.sin(k * 0.9 + q[0] * 0.01)
        ux, uz = (dx * math.cos(a) - dz * math.sin(a), dx * math.sin(a) + dz * math.cos(a))
        o.append((o[-1][0] + ux * 45, o[-1][1] + uz * 45))
    return o


if e.max() > 0:
    for nm, (pts, w) in ROUTES.items():
        q = pts[-1]
        if not (q[0] <= -40 or q[0] >= 955 or q[1] <= -40 or (q[1] >= 1160)):
            continue
        o = ext(pts[-2], q)
        seg = np.full((NZ, NX), 99.0)
        for (ax, az), (bx, bz) in zip(o, o[1:]):
            if max(ax, bx) < X0 - 9 or min(ax, bx) > X1 + 9 or max(az,
                bz) < Z0 - 9 or (min(az, bz) > Z1 + 9):
                continue
            vx, vz = (bx - ax, bz - az)
            L2 = vx * vx + vz * vz
            tt = np.clip(((X - ax) * vx + (Z - az) * vz) / L2, 0, 1)
            seg = np.minimum(seg, np.hypot(X - ax - tt * vx, Z - az - tt * vz))
        road |= seg < w
road &= ~riv & (e > 4)
s.road = road
s.T = T
zero = np.zeros((NZ, NX), bool)
s.half = zero.copy()
s.pav = zero
s.mon = zero
s.eau = eau
W = City(seed=sum(map(ord, t)))
top = np.full((NZ, NX), W.id('grass_block'), '<u2')
top[road] = amas(W, PATH, road)
g = (np.abs(np.gradient(Tg.astype(float), axis=0)) + np.abs(np.gradient(Tg.astype(float), axis=1)))[coin]
m = (g >= 1.5) & ~road & ~riv
top[m] = rnd(W, [('grass_block', 58), ('coarse_dirt', 14), ('andesite', 10), ('stone', 9),
    ('mossy_cobblestone', 9)], int(m.sum()))
m = (near <= 3) & ~riv
top[m] = rnd(W, [('grass_block', 52), ('gravel', 18), ('coarse_dirt', 14), ('mud', 8), ('sand', 8)],
    int(m.sum()))
top[riv] = rnd(W, [('gravel', 45), ('sand', 28), ('stone', 12), ('clay', 8), ('andesite', 7)],
    int(riv.sum()))
st, di, wa = (W.id('stone'), W.id('dirt'), W.id('water'))
for i, y in enumerate(range(Y0, Y0 + NY)):
    a = W.a[i]
    a[...] = np.where(y < T - 3, st, np.where(y < T, di, np.where(y == T, top, 0)))
    if y <= 66:
        a[(y > T) & riv & (y <= eau)] = wa
print('%.1f sol' % (time.time() - t0), flush=True)
gm = blur(g, 2)
reserv = np.zeros((NZ, NX), bool)
rl = dist8(riv, 9)


def lib(x0, z0, x1, z1):
    if x0 < X0 + 6 or z0 < Z0 + 6 or x1 > X1 - 7 or (z1 > Z1 - 7):
        return False
    q = (slice(z0 - Z0, z1 - Z0 + 1), slice(x0 - X0, x1 - X0 + 1))
    return not (road[q].any() or riv[q].any()
        or reserv[q].any()) and T[q].max() - T[q].min() <= 4 and (e[q].min() > 95)


r = random.Random('loin' + t)
nf = 0
fer = []
cand = [(x, z) for x in range(X0 + 8, X1 - 40, 9) for z in range(Z0 + 8, Z1 - 36, 9)]
r.shuffle(cand)
for x, z in cand:
    if nf >= {'N': 6, 'S': 7, 'O': 5, 'E': 5}[t]:
        break
    if not lib(x - 1, z - 1, x + 27, z + 25) or any((math.hypot(x - a, z - b) < 120 for a, b in fer)):
        continue
    q = road[max(0, z - 24 - Z0):z + 50 - Z0, max(0, x - 24 - X0):x + 52 - X0]
    if not q.any() and r.random() < 0.93:
        continue
    F = int(np.median(T[z - Z0:z + 24 - Z0, x - X0:x + 26 - X0]))
    sol_plat(W, s, x, z, x + 25, z + 23, F)
    ferme(W, s, x, z, F, random.Random(x * 1000 + z), r.choice((1, -1)))
    fer.append((x, z))
    nf += 1
    reserv[z - 4 - Z0:z + 28 - Z0, x - 4 - X0:x + 30 - X0] = True
libre = ~riv & ~road & ~reserv & (rl > 4)
import animation
reserv |= animation.patures(W, s, libre & (e > 70), {'N': 9, 'S': 10, 'O': 6, 'E': 6}[t],
    random.Random('pre' + t))
libre &= ~reserv
hm = (e < 34) | (bruit(26, 17)[:NZ, :NX] + 0 > 1.5)
champs(W, s, libre, gm, hm, nb=18)
print('%.1f champs' % (time.time() - t0), nf, 'fermes', flush=True)
# ripisylve et arbres de chemin
rr = random.Random(3)
zz, xx = np.nonzero((rl <= 9) & ~riv & ~road & ~reserv)
for z, x in zip(zz.tolist(), xx.tolist()):
    wx, wz = (x + X0, z + Z0)
    y = int(T[z, x]) + 1
    q = rr.random()
    if q > 0.32 or W.gi(wx, y, wz) != 0 or W.nm(wx, y - 1, wz) != 'grass_block':
        continue
    if q < 0.014:
        arb(W, wx, y, wz, 'peuplier' if y < 76 else 'chene', rr)
    elif q < 0.022:
        arb(W, wx, y, wz, 'saule', rr)
    else:
        W.set(wx, y, wz, rr.choice(('short_grass', 'fern', 'short_grass')))
zz, xx = np.nonzero((dist8(road, 5) == 4) & libre)
for z, x in zip(zz.tolist(), xx.tolist()):
    if rr.random() < 0.02:
        y = int(T[z, x]) + 1
        if W.nm(x + X0, y - 1, z + Z0) in ('grass_block', 'farmland', 'coarse_dirt'):
            W.set(x + X0, y - 1, z + Z0, 'grass_block')
            W.set(x + X0, y, z + Z0, 'air')
            arb(W, x + X0, y, z + Z0, rr.choice(('chene', 'peuplier', 'cypres')), rr)
import lisieres
lisieres.fondre(W, s, 9)
W.finish()
print('%.1f fini' % (time.time() - t0), len(W.E), len(W.BE), flush=True)
os.makedirs(SP + '/couronne', exist_ok=True)
f = f'{SP}/couronne/{t}/formes.txt'
for l in open(f) if os.path.exists(f) else ():
    x, y, z, b = l.split()
    x, y, z = (int(x), int(y), int(z))
    if W.get(x, y, z)[0][10:] == b.split('[')[0]:
        W.set(x, y, z, b)
pickle.dump(W.save(), open(f'{SP}/couronne/{t}.pkl', 'wb'))
np.savez_compressed(f'{SP}/couronne/{t}.npz', T=T, riv=riv, road=road, b=np.array([X0, Z0, NX, NZ]))
os.makedirs(f'{SP}/couronne/{t}', exist_ok=True)
W.a.astype('<u2').tofile(f'{SP}/couronne/{t}/a.bin')
open(f'{SP}/couronne/{t}/pal.txt', 'w').write('\n'.join(
    (f"{n}[{','.join((k + '=' + v for k, v in sorted(p.items())))}]" for n, p in W.pal)))
print('%.1f ecrit' % (time.time() - t0), os.path.getsize(f'{SP}/couronne/{t}.pkl') // 1000, 'ko')
