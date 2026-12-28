"""la Berbie est-elle close ? parcours a pied (+1 bloc max) depuis la rue, avec puis sans la porte"""
from core import *
import pickle
from collections import deque
D = np.load(SP + '/ville/ville.npz')
a = D['a']
pal, BE, E, sites = pickle.load(open(SP + '/ville/ville.pkl', 'rb'))
nm = [n[10:] for n, _ in pal]
full = np.array([REG[n][1] for n, _ in pal])
dem = np.array(['slab' in n or 'stairs' in n for n in nm])
mur = np.array([n.endswith(('_fence', '_wall', '_pane', '_bars', 'leaves', '_door',
    '_fence_gate')) for n in nm])
bl = full | mur | dem


def ok(x, y, z):
    f = lambda q: a[q - 48, z + 48, x + 48]
    return not (bl[f(y)] and (not dem[f(y)])) and (not (full[f(y + 1)] or mur[f(y + 1)]
        or dem[f(y + 1)])) and (bl[f(y - 1)] and (not mur[f(y - 1)]) or dem[f(y)])


def court(dep, arr, inter):
    q = deque([dep])
    V = {dep: None}
    while q:
        c = q.popleft()
        x, y, z = c
        if abs(x - arr[0]) <= 2 and abs(z - arr[1]) <= 2 and (abs(y - arr[2]) <= 2):
            o = []
            while c:
                o.append(c)
                c = V[c]
            return o[::-1]
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (0, 1, -1, -2, -3):
                n = (x + dx, y + dy, z + dz)
                if n in V or not (325 <= n[0] <= 500 and 480 <= n[2] <= 640) or (not ok(*n)):
                    continue
                if any((i[0] <= n[0] <= i[2] and i[1] <= n[2] <= i[3] for i in inter)):
                    continue
                if dy < 0 and any((full[a[n[1] + k - 48, n[2] + 48, n[0] + 48]] for k in range(2, 2 - dy))):
                    continue
                V[n] = c
                q.append(n)
                break
    return None


dep = next(((458, y, 540) for y in range(86, 94) if ok(458, y, 540)))
arr = (383, 520, 82)
for t, i in (('par la porte', []), ('sans la porte', [(444, 526, 450, 530)]),
    ('sans aucune des deux portes', [(444, 526, 450, 530), (349, 577, 360, 581)])):
    c = court(dep, arr, i)
    print(t, ':', f'{len(c)} pas' if c else 'clos', c[::9] if c else '')
    if c and i:
        print('  franchit le mur vers', [q for q in c if 436 <= q[0] <= 452][:14])
