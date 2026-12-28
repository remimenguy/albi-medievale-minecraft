"""rive droite : charrette du pont a chaque porte ; et le mur est-il clos si on ferme les portes ? (marche a pied, saut de 1, nage)"""
from charrette import *
from collections import deque
W = ouvre(SP + '/retouches/final')
info = pickle.load(open(SP + '/retouches/info.pkl', 'rb'))
H = carte(W, (476, 77, 255), 285, 130, 720, 400)
ok = large(H, 1)
for g, n in info['portes']:
    for nom, q in (('devant la porte, dehors', (g[0] + n[0] * 7, g[1] + n[1] * 7)),):
        p, h = trajet(ok, (476, 258), q)
        d = math.dist(p[-1], q) if p else 0
        print(g, nom, (len(p), 'cases, arrivee a', round(d, 1), 'niveaux', h[0], '->', h[-1],
            'marches de 1 :', sum((abs(u - v) >= 1 for u, v in zip(h, h[1:])))) if p else h)
nm = [n[10:] for n, _ in W.pal]
VID = np.array([k in ('air', 'short_grass', 'tall_grass', 'dandelion', 'poppy', 'cornflower', 'oxeye_daisy',
    'azure_bluet', 'fern', 'wheat', 'carrots', 'potatoes', 'beetroots', 'vine', 'torch', 'wall_torch',
    'ladder') or k.endswith(('_carpet', '_tulip', '_banner', 'button', '_sign', 'bush',
    'torch')) for k in nm])
EAU = np.array([k == 'water' for k in nm])
LIB = (VID | EAU)[W.a]
PLEIN = ~LIB
portes = [(g[0] + n[0] * a + abs(n[1]) * b, g[1] + n[1] * a + abs(n[0]) * b) for g,
    n in info['portes'] for a in (-1, 0, 1, 2) for b in range(-2, 4)] + [(667, 197), (667, 198)]
tete = [(x, z) for x in range(480, 500) for z in range(270, 300)]


def court(dep, fermees):
    F = set(fermees)
    q = deque([dep])
    V = {dep: None}
    while q:
        c = q.popleft()
        x, y, z = c
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            X, Z = (x + dx, z + dz)
            if not (287 <= X < 718 and 132 <= Z < 372) or (X, Z) in F:
                continue
            i, j = (X - X0, Z - Z0)
            for dy in (1, 0, -1, -2, -3):
                k = y + dy - Y0
                if LIB[k, j, i] and LIB[k + 1, j, i] and (PLEIN[k - 1, j, i] or EAU[W.a[k, j, i]]):
                    if dy == 1 and (not LIB[y + 2 - Y0, z - Z0, x - X0]):
                        continue
                    if dy < 0 and (not all((LIB[y + t - Y0, j, i] for t in (0, 1)))):
                        continue
                    n = (X, y + dy, Z)
                    if n not in V:
                        V[n] = c
                        q.append(n)
                    break
    return V


dep = next(((288, y, 239) for y in range(80, 95) if LIB[y - Y0, 239 - Z0, 288 - X0] and LIB[y + 1 - Y0,
    239 - Z0, 288 - X0] and PLEIN[y - 1 - Y0, 239 - Z0, 288 - X0]))
pont = [(x, z) for x in range(484, 560) for z in range(284, 372) if abs(PO.st(x, z)[1]) <= 4.5 and PO.st(x,
    z)[0] > -1] if 'PO' in globals() else []
import pont as PO
pont = [(x, z) for x in range(480, 560) for z in range(276, 372) if abs(PO.st(x, z)[1]) <= 4.5 and PO.st(x,
    z)[0] > -3]
for t, f in (('portes ouvertes', []), ('portes fermees', portes + pont)):
    V = court(dep, f)
    c = [q for q in V if abs(q[0] - 476) <= 3 and abs(q[2] - 255) <= 3]
    print(t, ': cases', len(V), '| la place est', 'atteinte' if c else "hors d'atteinte")
    if c and f:
        p = []
        u = c[0]
        while u:
            p.append(u)
            u = V[u]
        p = p[::-1]
        z = np.load(SP + '/retouches/finals.npz')
        print('   passage', p[::12])
        MU = [q for q in p if 400 <= q[0] <= 430]
        print('   detail', [(q, W.nm(q[0], q[1] - 1, q[2])) for q in MU])
