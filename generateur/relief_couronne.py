"""Étape 0c : relief et rivière de la ville et de ses alentours (1 904 × 2 112 m), ramenés dans le repère de la carte."""
import json

import numpy as np
from PIL import Image, ImageDraw

from chemins import SP
from repere import en, xz

X0, X1, Z0, Z1 = -496, 1408, -496, 1616
SOL_ZERO = 74  # altitude réelle (m) placée à y = 0 dans le jeu

X, Z = np.meshgrid(np.arange(X0, X1), np.arange(Z0, Z1))
E, N = en(X.ravel(), Z.ravel())
a = np.fromfile(SP + '/geo/MNTL.bil', '<f4').reshape(1200, 1110)
# interpolation bilinéaire dans la grille de 2 m
c = np.clip((E - 630140) / 2 - .5, 0, 1108.99)
r = np.clip((6316040 - N) / 2 - .5, 0, 1198.99)
i, j = r.astype(int), c.astype(int)
u, v = r - i, c - j
S = (a[i, j] * (1 - u) * (1 - v) + a[i + 1, j] * u * (1 - v) + a[i, j + 1] * (1 - u) * v + a[i + 1, j + 1] * u * v).reshape(X.shape) - SOL_ZERO

im = Image.new('I', (X1 - X0, Z1 - Z0), 0)
d = ImageDraw.Draw(im)
for q in json.load(open(SP + '/geo/eauL.json', encoding='utf8'))['features']:
    g = q['geometry']
    for p in (g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]):
        x, z = xz([t[0] for t in p[0]], [t[1] for t in p[0]])
        d.polygon([(float(m) - X0, float(n) - Z0) for m, n in zip(x, z)], fill=1 if 'Ecoul' in q['properties']['nature'] else 2)
R = np.array(im)  # 1 = rivière, 2 = autre eau
np.savez(SP + '/geo/couronne.npz', S=S.astype('f4'), R=R.astype('u1'))
print('relief : y de %.0f à %.0f, part de rivière %.1f %%' % (S.min(), S.max(), 100 * (R == 1).mean()))
