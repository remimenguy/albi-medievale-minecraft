"""relit le monde ecrit : blocs = memoire, reste du monde identique au monde de depart, etres figes et pas dans un mur"""
from lecture import *
import collections
from lire_monde import charger, monde
OUT = SP + '/final/Albi médiévale'
SRCW = SP + '/monde/Albi médiévale'
W, R, En = charger(OUT)
t = ouvre(SP + '/retouches/final')
k = lambda W: [(n, tuple(sorted(p.items()))) for n, p in W.pal]
idx = {v: i for i, v in enumerate(k(t))}
m = np.array([idx.get(v, 65535) for v in k(W)])
print('blocs relus differents de la memoire :', int((m[W.a] != t.a).sum()), '| objets :',
    len(set(W.BE) ^ set(t.BE)), '| entites', len(W.E), len(t.E))
R0, E0 = monde(SRCW)
info = pickle.load(open(SP + '/retouches/info.pkl', 'rb'))
ch = info['ch']
v = {(a + i, b + j) for a, b in ch for i in (-1, 0, 1) for j in (-1, 0, 1)}
print('troncons :', len(R), len(R0), '| hors zone modifiee identiques octet pour octet :',
    all((R[c] == R0[c] for c in R0 if c not in v)), '| nombre', sum((c not in v for c in R0)))
# etres
bad = []
nf = 0
for e in W.E:
    if e['id'][10:] not in FIGES:
        continue
    if not (int(e.get('NoAI', 0)) and int(e.get('Invulnerable', 0)) and int(e.get('PersistenceRequired',
        0))):
        nf += 1
    x, y, z = [float(v) for v in e['Pos']]
    a, b, c = (math.floor(x), math.floor(y + 0.01), math.floor(z))
    if X0 <= a < X1 and Z0 <= c < Z1 and ((a >> 4, c >> 4) in ch):
        if W.solid(a, b, c):
            bad.append(('dans un bloc', e['id'][10:], (a, b, c)))
        elif W.gi(a, b, c) == 0 and W.gi(a, b - 1, c) == 0:
            bad.append(('en l air', e['id'][10:], (a, b, c)))
print('etres non figes', nf, '| mal poses', len(bad), bad[:12])
u = collections.Counter((tuple((int(v) for v in e['UUID'])) for e in W.E))
print('identifiants en double', sum((n > 1 for n in u.values())), '| hauteur max',
    int(max(np.nonzero((W.a != 0).any((1, 2)))[0])) + Y0)
