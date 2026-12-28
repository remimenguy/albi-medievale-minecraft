"""Vue de dessus ombrée : python3 vue_dessus.py <sauvegarde> x0 z0 x1 z1 échelle sortie.png"""
# vue de dessus ombree d'un tableau de blocs : dessus(a,pal,box,ech,out)
import zipfile, io
from core import *
from PIL import Image, ImageDraw


def _jar():
    return zipfile.ZipFile(JAR)


_C = {}


def coul(n):
    if n in _C:
        return _C[n]
    global _J, _S
    if '_J' not in globals():
        _J = _jar()
        _S = set(_J.namelist())
    b = n
    for p in ('waxed_',):
        b = b.replace(p, '')
    base = b
    for q in ('_slab', '_stairs', '_wall', '_fence_gate', '_fence', '_carpet', '_button',
        '_pressure_plate'):
        if b.endswith(q):
            base = b[:-len(q)]
            break
    if base in ('brick', 'stone_brick', 'mud_brick', 'cobbled_deepslate_brick', 'deepslate_brick',
        'polished_blackstone_brick', 'resin_brick', 'tuff_brick', 'deepslate_tile'):
        base += 's'
    c = None
    for k in (b + '_top', b, base + '_top', base, base + '_planks', base + '_block',
        base.replace('_carpet', '_wool'), base + '_wool', base + '_0', base + '_stage7', 'oak_planks'):
        f = f'assets/minecraft/textures/block/{k}.png'
        if f in _S:
            im = np.array(Image.open(io.BytesIO(_J.read(f))).convert('RGBA')).reshape(-1, 4).astype(float)
            w = im[:, 3:4]
            c = (im[:, :3] * w).sum(0) / max(1, w.sum())
            break
    if n in ('grass_block', 'short_grass', 'fern', 'tall_grass') or n.endswith('_leaves') or n == 'vine':
        c = np.array([96, 140, 62.0]) if 'leaves' not in n else np.array([62, 100, 40.0])
    if n == 'water':
        c = np.array([52, 92, 170.0])
    _C[n] = c
    return c


def dessus(a, pal, box, ech=4, out=None, ymax=191, grille=20, marques=()):
    x0, z0, x1, z1 = box
    v = a[:ymax - Y0 + 1, z0 - Z0:z1 - Z0 + 1, x0 - X0:x1 - X0 + 1]
    nm = [n[10:] for n, _ in pal]
    vis = np.array([n not in ('air', 'light', 'glass_pane', 'barrier', 'chain',
        'iron_bars') for n in nm])[v]
    h = len(v) - 1 - vis[::-1].argmax(0)
    zz, xx = np.mgrid[0:v.shape[1], 0:v.shape[2]]
    t = v[h, zz, xx]
    pc = np.array([coul(n) if n not in ('air', 'light') else np.zeros(3) for n in nm])
    im = pc[t]
    g = (np.pad(h, ((1, 0), (1, 0)), mode='edge')[:-1, :-1] - h).astype(float)
    im = im * np.clip(1 - 0.13 * g, 0.45, 1.5)[..., None]
    im = Image.fromarray(np.clip(im, 0, 255).astype('u1')).resize((v.shape[2] * ech, v.shape[1] * ech), 0)
    d = ImageDraw.Draw(im)
    if grille:
        for x in range((x0 // grille + 1) * grille, x1, grille):
            d.line([((x - x0) * ech, 0), ((x - x0) * ech, 6)], fill='yellow')
            d.text(((x - x0) * ech + 2, 2), str(x), fill='yellow')
        for z in range((z0 // grille + 1) * grille, z1, grille):
            d.line([(0, (z - z0) * ech), (6, (z - z0) * ech)], fill='yellow')
            d.text((2, (z - z0) * ech + 1), str(z), fill='yellow')
    for x, z, l in marques:
        d.ellipse([(x - x0) * ech - 3, (z - z0) * ech - 3, (x - x0) * ech + 3, (z - z0) * ech + 3],
            outline='red', width=2)
        d.text(((x - x0) * ech + 5, (z - z0) * ech - 5), l, fill='red')
    if out:
        im.save(out)
    return (im, h + Y0)


if __name__ == '__main__':
    import sys, pickle
    f = sys.argv[1]
    A = np.load(f + '.npy')
    P, _, _ = pickle.load(open(f + '.pkl', 'rb'))
    b = [int(v) for v in sys.argv[2:6]]
    dessus(A, P, b, int(sys.argv[6]), sys.argv[7])
