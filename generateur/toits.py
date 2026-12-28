"""couvertures : tuile canal dominante, tuile plate, lauze et ardoise (monts de Lacaune), bardeaux, chaume hors les murs"""
import random
from core import *
S = lambda *a: [(n + '_slab', w) for n, w in a]
E = lambda *a: [(n + '_stairs', w) for n, w in a]
# pente faible : dalles
TON = {'rose': S(('waxed_exposed_cut_copper', 8), ('granite', 2), ('polished_granite', 2),
    ('waxed_cut_copper', 0.4)), 'brique': S(('brick', 9), ('granite', 2), ('waxed_cut_copper', 1.2),
    ('polished_granite', 1)), 'vieille': S(('mud_brick', 7), ('brick', 3), ('granite', 2),
    ('waxed_exposed_cut_copper', 1)), 'ocre': S(('jungle', 4), ('polished_granite', 4),
    ('waxed_cut_copper', 1.4), ('acacia', 1.2), ('granite', 2)), 'brulee': S(('brick', 4),
    ('cinnabar', 2.2), ('mangrove', 1.6), ('granite', 2), ('mud_brick', 2)),
    'mousse': S(('waxed_exposed_cut_copper', 5), ('mud_brick', 3), ('granite', 2),
    ('mossy_cobblestone', 0.9), ('tuff', 0.7)), 'plate': S(('brick', 7), ('cinnabar', 2.4),
    ('mud_brick', 1.6), ('granite', 1)), 'ardoise': S(('deepslate_tile', 7), ('cobbled_deepslate', 3),
    ('deepslate_brick', 2), ('polished_deepslate', 1.5)), 'lauze': S(('cobbled_deepslate', 4), ('tuff', 5),
    ('tuff_brick', 2), ('andesite', 0.5), ('deepslate_brick', 2)), 'bois': S(('spruce', 10),
    ('dark_oak', 0.7), ('mud_brick', 1.0), ('oak', 0.4)), 'boisgris': S(('poplar', 1.7), ('spruce', 6),
    ('mud_brick', 2.2)), 'blonde': S(('oak', 3.4), ('mud_brick', 3), ('smooth_sandstone', 1.3),
    ('birch', 1.2), ('granite', 0.8)), 'brune': S(('dark_oak', 5), ('spruce', 2.6), ('brown_concrete', 2.6),
    ('mud_brick', 1.2)), 'grise': S(('tuff', 5), ('andesite', 2.6), ('cobblestone', 1.6),
    ('mud_brick', 1.6), ('mossy_cobblestone', 0.8)), 'verte': S(('mossy_cobblestone', 5),
    ('mossy_stone_brick', 3.6), ('tuff', 2.2), ('mud_brick', 1)), 'prune': S(('nether_brick', 5),
    ('deepslate_brick', 2), ('polished_blackstone_brick', 1.6), ('dark_oak', 1)), 'chaume': S(('oak', 6),
    ('birch', 2), ('bamboo_mosaic', 1.4), ('jungle', 1.2), ('mud_brick', 0.8))}
# pente forte : escaliers
RAIDE = {'plate': E(('brick', 7), ('cinnabar', 2), ('mud_brick', 2), ('granite', 1)),
    'ardoise': E(('deepslate_tile', 7), ('cobbled_deepslate', 3), ('deepslate_brick', 2),
    ('polished_deepslate', 1)), 'lauze': E(('cobbled_deepslate', 4), ('tuff', 5), ('tuff_brick', 2),
    ('andesite', 0.5)), 'bois': E(('spruce', 9), ('dark_oak', 0.7), ('mud_brick', 0.7)),
    'boisgris': E(('poplar', 1.7), ('spruce', 6), ('mud_brick', 2)), 'blonde': E(('oak', 3.4),
    ('mud_brick', 3), ('smooth_sandstone', 1.3), ('birch', 1.2), ('granite', 0.8)),
    'brune': E(('dark_oak', 5), ('spruce', 2.6), ('brown_concrete', 2.6), ('mud_brick', 1.2)),
    'grise': E(('tuff', 5), ('andesite', 2.6), ('cobblestone', 1.6), ('mud_brick', 1.6)),
    'verte': E(('mossy_cobblestone', 5), ('mossy_stone_brick', 3.6), ('tuff', 2.2)),
    'prune': E(('nether_brick', 5), ('deepslate_brick', 2), ('polished_blackstone_brick', 1.6),
    ('dark_oak', 1)), 'chaume': E(('oak', 6), ('birch', 2), ('bamboo_mosaic', 1.4), ('jungle', 1.2))}
# tons proches des murs de brique
ROUGE = {'rose', 'brique', 'vieille', 'ocre', 'brulee', 'mousse', 'mixte', 'plate'}
VILLE = [('rose', 10), ('brique', 5), ('vieille', 8), ('ocre', 6), ('brulee', 3), ('mousse', 5),
    ('mixte', 4), ('plate', 3), ('ardoise', 14), ('lauze', 9), ('grise', 9), ('blonde', 9), ('brune', 8),
    ('verte', 6), ('bois', 7), ('boisgris', 6), ('prune', 5)]
FAUB = [('rose', 8), ('brique', 4), ('vieille', 9), ('ocre', 5), ('mousse', 5), ('plate', 2), ('lauze', 9),
    ('ardoise', 5), ('grise', 8), ('blonde', 7), ('brune', 6), ('verte', 6), ('bois', 11), ('boisgris', 8),
    ('chaume', 17)]
FERME = [('chaume', 36), ('vieille', 9), ('rose', 5), ('ocre', 5), ('mousse', 4), ('bois', 12),
    ('boisgris', 8), ('lauze', 7), ('verte', 6), ('blonde', 5), ('grise', 5)]
RAIDEUR = {'ardoise': 0.75, 'plate': 0.6, 'lauze': 0.35, 'bois': 0.4, 'boisgris': 0.4, 'chaume': 0.7,
    'brune': 0.45, 'prune': 0.6, 'grise': 0.3, 'verte': 0.25, 'blonde': 0.25}
POSES = []


def choisir(l, x, z, brique, r):
    """famille de toit d'une maison : contraste avec le mur et avec les voisins"""
    v = [n for a, b, n in POSES if (a - x) ** 2 + (b - z) ** 2 < 17 ** 2]
    q = []
    for n, w in l:
        if n in ROUGE:
            w *= (0.3 if brique else 0.85) * (0.5 if sum((k in ROUGE for k in v)) >= 2 else 1)
        q.append((n, w * (0.2 if n in v else 1)))
    n = tirage(q, r)
    POSES.append((x, z, n))
    return n


def tirage(l, r):
    q = r.random() * sum((w for _, w in l))
    for n, w in l:
        q -= w
        if q <= 0:
            return n
    return l[-1][0]


def pick(m, r):
    return tirage(m, r)


class Toit:
    """tuiles par files : une meme file garde a peu pres le meme ton"""

    def __init__(s, nom, r, raide=False):
        s.nom = nom
        s.r = r
        s.raide = raide
        s.base = 'rose' if nom == 'mixte' else nom
        s.m = (RAIDE if raide else TON)[s.base]
        s.f = {}

    def __call__(s, file, k=9):
        if s.nom == 'mixte' and k <= 1:
            return pick(TON['lauze'], s.r)
        if s.r.random() < 0.45:
            return pick(s.m, s.r)
        if file not in s.f:
            s.f[file] = pick(s.m, s.r)
        return s.f[file]
