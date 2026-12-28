"""passage d'une charrette : 3 blocs de large, 3 de haut, jamais plus d'un demi-bloc de marche entre deux cases"""
import sys, heapq
from lecture import *


def carte(W, a, x0, z0, x1, z1, pas=1.0):
    """hauteurs de marche de proche en proche depuis a=(x,y,z) : suit le tablier et non le fond de la riviere"""
    from collections import deque
    h = dem(W, a[0], a[2], a[1])
    H = {(a[0], a[2]): h}
    q = deque([(a[0], a[2])])
    while q:
        c = q.popleft()
        h = H[c]
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + d[0], c[1] + d[1])
            if n in H or not (x0 <= n[0] < x1 and z0 <= n[1] < z1):
                continue
            v = dem(W, n[0], n[1], int(math.floor(h)) - 1)
            if v is not None and abs(v - h) <= pas:
                H[n] = v
                q.append(n)
    return H


def large(H, k=1, saut=0.5):
    ok = {}
    for (x, z), h in H.items():
        if h is None:
            continue
        v = [H.get((x + i, z + j)) for i in range(-k, k + 1) for j in range(-k, k + 1)]
        if any((u is None for u in v)):
            continue
        if max(v) - min(v) <= 1.0:
            ok[x, z] = h
    return ok


def trajet(ok, a, b, saut=1.0):
    from collections import deque
    pr = lambda p: min(ok, key=lambda c: (c[0] - p[0]) ** 2 + (c[1] - p[1]) ** 2)
    s, t = (pr(a), pr(b))
    D = {s: None}
    q = deque([s])
    while q:
        c = q.popleft()
        if c == t:
            break
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + d[0], c[1] + d[1])
            if n in ok and n not in D and (abs(ok[n] - ok[c]) <= saut):
                D[n] = c
                q.append(n)
    if t not in D:
        m = min(D, key=lambda c: (c[0] - t[0]) ** 2 + (c[1] - t[1]) ** 2)
        return (None, (s, t, 'bloque vers', m, ok[m], len(D)))
    p = []
    c = t
    while c:
        p.append(c)
        c = D[c]
    p = p[::-1]
    return (p, [ok[c] for c in p])


def plan_(ok, H, a, x0, z0, x1, z1):
    from collections import deque
    s = min(ok, key=lambda c: (c[0] - a[0]) ** 2 + (c[1] - a[1]) ** 2)
    D = {s}
    q = deque(D)
    while q:
        c = q.popleft()
        for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + d[0], c[1] + d[1])
            if n in ok and n not in D and (abs(ok[n] - ok[c]) <= 1):
                D.add(n)
                q.append(n)
    print('    ' + ''.join((str(x % 10) for x in range(x0, x1))))
    for z in range(z0, z1):
        print(z, ''.join(('#' if (x, z) in D else 'o' if (x, z) in ok else '.' if (x,
            z) in H else ' ' for x in range(x0, x1))))


ETAPES = (((455, 512), (553, 440), 'Berbie -> place de la porte'), ((553, 440), (556, 427),
    'place -> porte'), ((556, 427), (548, 400), 'porte -> pont'), ((548, 400), (500, 312), 'pont'),
    ((500, 312), (476, 255), 'pont -> rive droite'))
if __name__ == '__main__':
    W = ouvre(sys.argv[1])
    H = carte(W, (553, 79, 440), 440, 100, 720, 530)
    print('cases reliees', len(H))
    for k, nom in ((1, '3 de large'),):
        ok = large(H, k)
        for a, b, n in ETAPES:
            p, h = trajet(ok, a, b)
            print(nom, '|', n, ':', (len(p), 'cases', p[0], p[-1], 'niveaux', h[0], '->', h[-1],
                'marches de 1', sum((abs(u - v) >= 1 for u, v in zip(h, h[1:])))) if p else h)
