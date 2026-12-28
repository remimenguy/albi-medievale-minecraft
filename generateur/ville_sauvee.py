"""Recharge la ville construite, assemble des planches d'aperçus."""
# rendus depuis la ville sauvegardee : python3 vues.py nom boite cam.json...
from base_ville import *
import sys
from PIL import Image


class V:
    pass


def charge():
    D = np.load(SP + '/ville/ville.npz')
    W = City()
    W.a = D['a']
    W.pal, W.BE, W.E, sites = pickle.load(open(SP + '/ville/ville.pkl', 'rb'))
    return (W, D, sites)


def planche(noms, out, n=2, t=(780, 600)):
    im = [Image.open(SP + f'/apercus/{k}.png').resize(t) for k in noms]
    q = Image.new('RGB', (t[0] * n, t[1] * ((len(im) + n - 1) // n)))
    [q.paste(m, (i % n * t[0], i // n * t[1])) for i, m in enumerate(im)]
    q.save(SP + f'/apercus/{out}.png')
