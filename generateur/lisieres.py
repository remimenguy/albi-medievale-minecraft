"""transitions : lisieres tramees par un bruit doux entre rue, jardin, champ, chemin, pied de mur"""
from core import *
from sol import bruit, dist8, rnd, amas
LV = '[persistent=true]'


def fondre(W, s, seed=3):
    T = s.T
    zz, xx = np.mgrid[0:NZ, 0:NX]
    iy = np.clip(T - Y0, 0, NY - 7)
    nm = np.array([n[10:] for n, _ in W.pal])
    col = lambda k: W.a[iy + k, zz, xx]
    pl = np.array([n in ('short_grass', 'fern', 'poppy', 'azure_bluet', 'oxeye_daisy', 'cornflower',
        'allium', 'dandelion', 'sweet_berry_bush', 'leaf_litter') for n in nm])
    cul = np.array([n in ('wheat', 'carrots', 'beetroots', 'tall_grass') for n in nm])
    sol = nm[col(0)]
    h1 = col(1)
    h2 = col(2)
    full = np.array([REG[n][1] for n, _ in W.pal])
    feu = np.array([n.endswith(('leaves', '_log', '_fence', '_gate')) for n in nm])
    vide = (h1 == 0) | pl[h1]
    ciel = vide & (h2 == 0) & ((col(3) == 0) | feu[col(3)])
    # murs
    dur = full[h1] & full[h2] & ~feu[h1]
    vert = np.isin(sol, ['grass_block', 'coarse_dirt', 'dirt', 'podzol', 'moss_block', 'rooted_dirt',
        'dirt_path', 'farmland'])
    jd = getattr(s, 'jardin', np.zeros_like(s.pav))
    pav = s.pav & ~s.mon & ciel & (h1 == 0) & ~jd
    her = ciel & vert & ~s.road & ~s.mon & ~s.pav & ~jd
    champ = cul[h1] & (sol == 'farmland')
    n1 = bruit(9, seed)
    n2 = bruit(3, seed + 1)
    n = n1 * 0.6 + n2 * 0.6
    R = np.random.RandomState(seed)
    dp = dist8(s.pav, 9)
    dr = dist8(s.road, 7)
    dm = dist8(dur, 6)
    dv = dist8(vert & (her | champ), 7)
    dc = dist8(champ, 4)
    cnt = {}

    def met(m, mix, k=0):
        c = int(m.sum())
        cnt[k] = cnt.get(k, 0) + c
        if c:
            W.a[(iy + k)[m], zz[m], xx[m]] = rnd(W, mix, c) if k else amas(W, mix, m, 73 + seed)

    # champs : contour irregulier, bande d'herbe le long des murs, des rues et des chemins
    hc = dist8(~champ, 5)
    p = champ & ((hc + n * 1.5 < 1.15) | ((dm <= 3) | (dp <= 3) | (dr <= 2)) & (n * 1.6
        + np.minimum(np.minimum(dm, dp), dr + 1) < 3.3))
    met(p, [('grass_block', 60), ('coarse_dirt', 30), ('rooted_dirt', 10)])
    met(p, [('air', 45), ('short_grass', 38), ('fern', 7), ('poppy', 4), ('oxeye_daisy', 3),
        ('azure_bluet', 3)], 1)
    her = her | p
    # bord de rue ou de chemin -> terre battue -> herbe rase -> herbe
    q = np.minimum(dp, dr + 0.4) + n * 1.7
    g = her
    a = g & (q < 1.35)
    met(a, [('gravel', 30), ('coarse_dirt', 38), ('packed_mud', 14), ('rooted_dirt', 10),
        ('cobblestone', 5), ('mossy_cobblestone', 3)])
    met(a, [('air', 94), ('short_grass', 6)], 1)
    b = g & (q >= 1.35) & (q < 2.7)
    met(b, [('coarse_dirt', 46), ('rooted_dirt', 12), ('grass_block', 36), ('gravel', 6)])
    met(b, [('air', 74), ('short_grass', 21), ('fern', 3), ('dandelion', 2)], 1)
    c = g & (q >= 2.7) & (q < 4.2)
    met(c & (R.rand(NZ, NX) < 0.3), [('coarse_dirt', 70), ('rooted_dirt', 12), ('moss_block', 18)])
    met(c & (h1 == 0), [('air', 58), ('short_grass', 34), ('fern', 4), ('oxeye_daisy', 2),
        ('dandelion', 2)], 1)
    # pave au contact du vert : joints herbus, terre qui deborde
    e = dv + n * 1.6
    a = pav & (e < 1.3)
    met(a, [('gravel', 30), ('coarse_dirt', 30), ('mossy_cobblestone', 12), ('cobblestone', 16),
        ('packed_mud', 12)])
    b = pav & (e >= 1.3) & (e < 2.6)
    met(b, [('cobblestone', 38), ('gravel', 24), ('andesite', 12), ('mossy_cobblestone', 9),
        ('coarse_dirt', 10), ('tuff', 7)])
    # pied des murs
    a = her & (dm == 1)
    met(a & (n2 > -0.35), [('coarse_dirt', 34), ('gravel', 14), ('grass_block', 34),
        ('mossy_cobblestone', 8), ('rooted_dirt', 10)])
    u = R.rand(NZ, NX)
    b = a & (u < 0.42)
    met(b, [('short_grass', 46), ('fern', 26), ('oak_leaves' + LV, 5), ('azalea_leaves' + LV, 6),
        ('oxeye_daisy', 5), ('poppy', 5), ('sweet_berry_bush[age=1]', 7)], 1)
    a = her & (dm == 2) & (n > 0.0)
    met(a, [('coarse_dirt', 45), ('grass_block', 45), ('rooted_dirt', 10)])
    # chemins : ornieres et bas-cotes
    a = s.road & ciel & (h1 == 0) & (dist8(~(s.road | s.pav), 4) + n * 1.3 < 1.3)
    met(a, [('coarse_dirt', 40), ('grass_block', 26), ('rooted_dirt', 14), ('gravel', 12),
        ('dirt_path', 8)])
    # herbe au sol herbeux clairseme
    a = her & (q >= 4.2) & (h1 == 0) & (n1 > 0.1) & (R.rand(NZ, NX) < 0.12)
    met(a, [('short_grass', 80), ('fern', 10), ('oxeye_daisy', 5), ('dandelion', 5)], 1)
    return cnt
