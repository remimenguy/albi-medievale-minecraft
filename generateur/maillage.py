"""Maillage d'une portion de ville pour les aperçus."""
from core import *
import modeles_jeu as mesh
from modeles_jeu import quads, qrot


def build(W, out, box, extra=None, ents=True, cut=None, lod=False):
    """maillage des faces visibles ; cut(X,Y,Z)->masque des blocs caches"""
    x0, y0, z0, x1, y1, z1 = box
    a = W.a[y0 - Y0:y1 - Y0 + 1, z0 - Z0:z1 - Z0 + 1, x0 - X0:x1 - X0 + 1].astype('i4')
    if cut is not None:
        Y, Z, X = np.meshgrid(np.arange(y0, y1 + 1), np.arange(z0, z1 + 1), np.arange(x0, x1 + 1),
            indexing='ij')
        a[cut(X, Y, Z)] = 0
    if lod:
        nmv = [n[10:] for n, _ in W.pal]
        pl = np.array([any((k in n for k in ('short_grass', 'tall_grass', 'fern', 'poppy', 'dandelion',
            'bluet', 'daisy', 'cornflower', 'allium', 'light', 'litter',
            'tripwire'))) and 'lantern' not in n for n in nmv])
        a[pl[a]] = 0
    full = np.array([REG[n][1] or (lod and n.endswith(':water')) for n, _ in W.pal])
    f = full[a]
    if lod:
        top = np.where(f.any(0), f.shape[0] - 1 - np.argmax(f[::-1], 0), 0)
        h = top.copy()
        for ax in (0, 1):
            b = h.copy()
            for k in (1, 2):
                b = np.minimum(b, np.minimum(np.roll(h, k, ax), np.roll(h, -k, ax)))
            h = b
        hid = np.arange(f.shape[0])[:, None, None] < h[None] - 0
        a[hid & ~f] = 0
        f = f | hid
    p = np.pad(f, 1, constant_values=False)
    p[0] = True
    nb = {(0, 1, 0): p[2:, 1:-1, 1:-1], (0, -1, 0): p[:-2, 1:-1, 1:-1], (0, 0, 1): p[1:-1, 2:, 1:-1],
        (0, 0, -1): p[1:-1, :-2, 1:-1], (1, 0, 0): p[1:-1, 1:-1, 2:], (-1, 0, 0): p[1:-1, 1:-1, :-2]}
    allc = np.ones_like(f)
    for v in nb.values():
        allc &= v
    vis = (a > 0) & ~allc
    if lod:
        vis &= ~hid
    names = {}
    V = []
    U = []
    T = []
    C = []

    def tid(t):
        return names.setdefault(t, len(names))

    ix = np.flatnonzero(vis)
    ia = a.ravel()[ix]
    od = np.argsort(ia, kind='stable')
    ix = ix[od]
    ia = ia[od]
    us, st_ = np.unique(ia, return_index=True)
    en_ = list(st_[1:]) + [len(ia)]
    del od, ia
    for i, s0_, s1_ in zip(us.tolist(), st_.tolist(), en_):
        n, pr = W.pal[i]
        Q = quads(n, tuple(sorted(pr.items())))
        yy, zz, xx = np.unravel_index(ix[s0_:s1_], a.shape)
        o = np.stack([xx + x0, yy + y0, zz + z0], 1).astype('f4')
        ap = np.pad(a, 1) if 'glass' in n or n == 'minecraft:water' else None
        vu = set()
        for P, uv, t, cf, ti in Q:
            if 'side_overlay' in t:
                continue
            ky = (t, tuple(sorted((tuple((round(float(v_), 3) for v_ in p_)) for p_ in P))))
            if ky in vu:
                continue
            vu.add(ky)
            k = np.ones(len(o), bool)
            if cf:
                k &= ~nb[cf][yy, zz, xx]
                if ap is not None:
                    k &= ap[yy + 1 + cf[1], zz + 1 + cf[2], xx + 1 + cf[0]] != i
            q = o[k]
            if not len(q):
                continue
            V.append(np.array(P, 'f4')[None] + q[:, None])
            U.append(np.broadcast_to(np.array(uv, 'f4'), (len(q), 4, 2)))
            T.append(np.full(len(q), tid(t)))
            C.append(np.broadcast_to(np.array(ti or (1, 1, 1), 'f4'), (len(q), 3)))
    if ents:
        for e in W.E:
            if '_g' not in e:
                continue
            n, pr, c, sz, q = e['_g']
            if not (x0 <= c[0] <= x1 + 1 and y0 <= c[1] <= y1 + 1 and (z0 <= c[2] <= z1 + 1)):
                continue
            if cut is not None and cut(np.array(math.floor(c[0])), np.array(math.floor(c[1])),
                np.array(math.floor(c[2]))):
                continue
            for P, uv, t, cf, ti in quads(n, tuple(sorted(pr.items()))):
                V.append(np.array([[tuple((c[i] + r for i,
                    r in enumerate(qrot(q, [(p[k] - 0.5) * sz[k] for k in range(3)])))) for p in P]], 'f4'))
                U.append(np.array([uv], 'f4'))
                T.append(np.array([tid(t)]))
                C.append(np.array([ti or (1, 1, 1)], 'f4'))
    v = np.concatenate(V)
    np.savez(out, v=v, uv=np.concatenate(U), tx=np.concatenate(T), tint=np.concatenate(C),
        names=np.array([k for k, _ in sorted(names.items(), key=lambda q: q[1])]))
    return len(v)
