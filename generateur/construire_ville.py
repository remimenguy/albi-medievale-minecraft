"""Étape 1 : la ville et ses abords immédiats, en mémoire puis dans travail/ville/."""
import os
from base_ville import *
from kit import porte
import toits, kit
import cathedrale, berbie, salvi, pont, rempart, campagne, eglises, raccords, vie, place, lisieres, jardins, muraille, animation
GENE = ('barrel', 'composter', 'water_cauldron', 'cauldron', 'hay_block', 'decorated_pot',
    'sweet_berry_bush', 'cobblestone_wall', 'mossy_cobblestone_wall', 'spruce_fence', 'oak_fence',
    'pumpkin', 'melon', 'flower_pot', 'crafting_table')


def degager(W):
    """rien d'encombrant devant ni derriere une porte (haies, tonneaux, cuves, bottes de foin)"""
    p = [i for i, (n, q) in enumerate(W.pal) if n.endswith('_door') and q.get('half') == 'lower']
    yy, zz, xx = np.nonzero(np.isin(W.a, p))
    n = 0
    for y, z, x in zip(yy.tolist(), zz.tolist(), xx.tolist()):
        X, Y, Z = (x + X0, y + Y0, z + Z0)
        dx, dz = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0),
            'west': (-1, 0)}[W.get(X, Y, Z)[1]['facing']]
        for sg in (1, -1):
            for h in (1, 0):
                a, b, c = (X + sg * dx, Y + h, Z + sg * dz)
                m = W.nm(a, b, c)
                if m in GENE or m.endswith('_leaves'):
                    W.set(a, b, c, 'air')
                    W.BE.pop((a, b, c), None)
                    n += 1
    return n


def ville():
    W, s = base()
    s.sites = []
    # lots sous le vieux chateau du Castelviel
    L = s.P['lab']
    q = np.unique(s.lab[684 - Z0:716 - Z0, 66 - X0:92 - X0])
    q = q[q > 0]
    P = dict(s.P)
    P['lab'] = np.where(np.isin(L, q), 0, L)
    s.P = P
    s.lab[np.isin(s.lab, q)] = 0
    for nm, f in (('cathedrale', cathedrale.build), ('berbie', berbie.build), ('salvi', salvi.build)):
        f(W, s)
        log(nm, len(W.E))
    B = maisons(W, s)
    log('ents', len(W.E))
    pont.build(W, s)
    rempart.build(W, s)
    rempart.palenc(W, s)
    log('rempart', len(W.E))
    eglises.build(W, s)
    log('eglises', len(W.E))
    eglises.coller(W, s)
    campagne.build(W, s)
    log('campagne', len(W.E))
    campagne.ville(W, s)
    log('mobilier', len(W.E))
    raccords.murailles(W, s)
    raccords.berbie_parvis(W, s)
    jardins.batir(W, s)
    kit.COUV[0] = toits.TON['ardoise']
    muraille.est(W, s)
    kit.COUV[0] = None
    muraille.ouest(W, s)
    raccords.cathedrale(W, s)
    animation.bancs(W, s)
    log('raccords', len(W.E))
    V = vie.Vie(W, s, B, random.Random(1475))
    jardins.gens(V)
    place.animer(V)
    log('place', len(W.E))
    animation.animer(V)
    log('placettes', len(W.E))
    vie.echoppes(V)
    log('echoppes', len(W.E))
    animation.guirlandes(V)
    log('guirlandes', len(W.E))
    vie.facades(V)
    log('facades', len(W.E))
    vie.objets(V)
    vie.betes(V)
    animation.foule(V)
    log(V.n, len(W.E))
    log('lisieres', lisieres.fondre(W, s))
    s.sites += [('Cathédrale, nef', 340, 100, 655), ('Cathédrale, chœur', 374, 100, 659),
        ('Cathédrale, tribune', 340, 112, 669), ('Berbie, cour', 408, 91, 570),
        ('Berbie, tribunal', 377, 91, 565), ('Berbie, chapelle Saint-Michel', 389, 107, 565),
        ('Berbie, grande salle', 418, 99, 555), ('Berbie, salle est', 436, 107, 587),
        ('Berbie, oratoire', 416, 107, 587), ('Berbie, chambre', 391, 107, 555),
        ('Berbie, chapelle Notre-Dame', 426, 91, 587), ('Berbie, galerie d’Amboise', 436, 107, 561),
        ('Saint-Salvi, nef', 520, 100, 705), ('Saint-Salvi, chœur', 549, 100, 705),
        ('Saint-Salvi, tour haute', 534, 133, 690), ('Saint-Salvi, cloître', 516, 100, 730),
        ('Saint-Salvi, réfectoire', 552, 100, 742), ('Saint-Salvi, dortoir', 552, 107, 735),
        ('Pont-Vieux, milieu', 523, 79, 357), ('Tour du Port Vieil', 722, 97, 350),
        ('Place du Grifoul', 483, 69, 289), ('Castelviel, place', 240, 99, 630),
        ('Maison 1, rue Sainte-Cécile', 485, 96, 732), ('Maison 2, rue Sainte-Cécile', 505, 97, 733)]
    # portes manquantes, garde-tete d'un escalier de la Berbie
    porte(W, 378, 611, (1, 0), 1, 101)
    porte(W, 452, 729, (0, 1), 1, 93)
    W.set(423, 101, 585, 'air')
    W.set(424, 102, 585, 'air')
    log('portes degagees', degager(W))
    W.finish()
    for l in open(FIXES + '/formes_ville.txt') if os.path.exists(FIXES + '/formes_ville.txt') else ():
        x, y, z, e = l.split()
        x, y, z = (int(x), int(y), int(z))
        if W.get(x, y, z)[0][10:] == e.split('[')[0]:
            W.set(x, y, z, e)
    log('fini', len(W.E), len(W.BE))
    return (W, s)


if __name__ == '__main__':
    W, s = ville()
    import toits, collections
    K = collections.Counter((n for _, _, n in toits.POSES))
    print('toits', K.most_common(), 'part rouge-orange %.0f %%' % (100 * sum((v for k,
        v in K.items() if k in toits.ROUGE)) / max(1, sum(K.values()))))
    np.savez(SP + '/ville/ville.npz', a=W.a, T=s.T, pav=s.pav, road=s.road, lak=s.lak, town=s.town,
        castel=s.castel, bout=s.bout, wt=s.wt, moat=s.moat, mon=s.mon, lab=s.lab)
    pickle.dump((W.pal, W.BE, W.E, s.sites), open(SP + '/ville/ville.pkl', 'wb'))
    log('ecrit')
