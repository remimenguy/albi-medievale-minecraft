"""Exporte le monde final pour les contrôles Java (blocs, palette, sol, lots, lieux à atteindre)."""
from lecture import *
W = ouvre(SP + '/retouches/final')
o = SP + '/controle/'
s = np.load(SP + '/retouches/finals.npz')
W.a.astype('<u2').tofile(o + 'a.bin')
open(o + 'pal.txt', 'w').write('\n'.join((f"{n}[{','.join((k + '=' + v for k, v in sorted(p.items())))}]"
    for n, p in W.pal)))
s['T'].astype('<i4').tofile(o + 'T.bin')
open(o + 'lab.bin', 'wb').write(open(SP + '/monde/lab.bin', 'rb').read())
T = s['T']
info = pickle.load(open(SP + '/retouches/info.pkl', 'rb'))
L = [l for l in open(SP + '/monde/sites.txt').read().split('\n') if l.strip()]
n0 = len(L)
L = [l for l in L if not (265 < int(l.split()[0]) < 297 and 257 < int(l.split()[2]) < 289)
    and 'Grifoul' not in l]
for (x, z), n in info['portes']:
    L.append(f'{x} {int(T[z - Z0, x - X0]) + 1} {z} Porte rive droite {x},{z}')
for x, y, z, n in ((556, 80, 428, 'Porte du Tarn'), (478, 76, 268, 'Place du bout du pont'),
    (454, 92, 587, 'Rue de la Berbie'), (484, 85, 482, 'Rue du rempart'), (249,
    int(T[275 - Z0, 249 - X0]) + 1, 275, 'Ferme deplacee')):
    L.append(f'{x} {y} {z} {n}')
open(o + 'sites.txt', 'w').write('\n'.join(L))
print(n0, '->', len(L), 'lieux')
