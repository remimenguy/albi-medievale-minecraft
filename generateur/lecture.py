"""Outils de lecture : hauteur de marche, cases libres, ouverture d'une sauvegarde lue."""
# niveau du sol REEL dans un tableau de blocs : plus haut bloc de sol sous un vide, en partant du terrain connu
from lire_monde import *


def ouvre(f=SP + '/retouches/base'):
    W = City()
    W.a = np.load(f + '.npy')
    W.pal, W.BE, W.E = pickle.load(open(f + '.pkl', 'rb'))
    W.idx = {(n, tuple(sorted(p.items()))): i for i, (n, p) in enumerate(W.pal)}
    W.cache = {}
    return W


def dem(W, x, z, y):
    """hauteur de marche (en demi-blocs) la plus proche de y : None si mur"""
    for k in (0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6):
        if h(W, x, y + k, z) is not None:
            return h(W, x, y + k, z)


def libre_(n):
    return n in ('air', 'light') or n.endswith(('carpet', '_door', 'torch', 'button', 'plate', 'sign',
        'banner', 'fence_gate', 'rail')) or n in ('short_grass', 'fern', 'poppy', 'azure_bluet',
        'oxeye_daisy', 'cornflower', 'allium', 'dandelion', 'tall_grass', 'vine', 'ladder', 'tripwire')


def h(W, x, y, z):
    n, p = W.get(x, y, z)
    n = n[10:]
    if libre_(n) or n == 'water':
        return None
    if not (libre_(W.nm(x, y + 1, z)) and libre_(W.nm(x, y + 2,
        z))) and (not (n.endswith('_slab') and p.get('type') == 'bottom' and libre_(W.nm(x, y + 1, z)))):
        return None
    return y + (0.5 if n.endswith('_slab') and p.get('type') == 'bottom' else 1)


if __name__ == '__main__':
    D = np.load(SP + '/ville/ville.npz')
    T = D['T']
    W = ouvre()
    x0, z0, x1, z1, p = [int(v) for v in sys.argv[1:6]]
    print('z\\x ' + ' '.join(('%4d' % x for x in range(x0, x1 + 1, p))))
    for z in range(z0, z1 + 1, p):
        print('%4d ' % z + ' '.join(('%4s' % ('##' if v is None else ('%.1f' % (v - 1)).replace('.0',
            '')) for v in [dem(W, x, z, int(T[z - Z0, x - X0])) for x in range(x0, x1 + 1, p)])))
