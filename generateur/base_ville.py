"""Pose le sol puis les maisons ; lance aussi les rendus."""
import sys, time, pickle
from core import *
import sol
from sol import *
import maisons as houses
t0 = time.time()


def log(*a):
    print('%.1fs' % (time.time() - t0), *a, flush=True)


def base():
    W = City()
    s = prepare()
    lay(W, s)
    log('sol')
    return (W, s)


def fits(c, box):
    x = X0 + 3 * c[1] + 1
    z = Z0 + 3 * c[0] + 1
    return box is None or (box[0] <= x <= box[2] and box[1] <= z <= box[3])


def maisons(W, s, box=None):
    own = s.lab.astype('i4').copy()
    own[s.mon] = 0
    B = houses.Builder(W, s.T, own, s.pav & ~s.mon)
    cells = {}
    for a, b in zip(*np.nonzero(s.P['lab'])):
        cells.setdefault(int(s.P['lab'][a, b]), []).append((a, b))
    n0 = 0
    for i, c in cells.items():
        if not any((fits(u, box) for u in c)):
            continue
        r = random.Random(i * 7919 + 5)
        z = int(np.mean([u[0] for u in c])) * 3 + Z0
        x = int(np.mean([u[1] for u in c])) * 3 + X0
        fb = s.bout[z - Z0, x - X0] or s.castel[z - Z0, x - X0]
        if B.plan(i, c, r, h=r.choice((1, 2, 2, 2, 3)) if fb else None) is None:
            n0 += 1
    for i, H in B.H.items():
        x, z = next(iter(H.m))
        H.faub = bool(s.bout[z - Z0, x - X0] or s.castel[z - Z0, x - X0])
    B.jetties()
    for i, H in B.H.items():
        B.build(H)
    log('maisons', B.n, 'sans facade', n0)
    return B


def rendre(W, out, box, cams, sm=12, sc=0.6, cut=None, lod=False, ents=True):
    """cams : nom -> (x,y,z,azimut (0 nord, 90 est),site,champ,l,h)"""
    import maillage as cmesh, subprocess, json
    n = cmesh.build(W, SP + f'/{out}.npz', box, cut=cut, lod=lod, ents=ents)
    json.dump(cams, open(SP + f'/{out}.json', 'w'))
    log('faces', n)
    r = subprocess.run([BLENDER, '-b', '--factory-startup', '-P', ICI + '/rendu_blender.py', '--',
        SP + f'/{out}.npz', 'all', str(sm), str(sc)], capture_output=True, text=True)
    print('\n'.join((l for l in r.stdout.splitlines() if 'RENDER' in l or 'Error' in l)),
        r.stderr[-600:] if r.returncode else '')
    log('rendu')
