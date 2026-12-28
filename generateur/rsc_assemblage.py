"""Rue Sainte-Cécile : assemble les deux bâtiments et leur voisinage, puis les garde pour la ville."""
import sys
from rsc_voisinage import *
import modeles_jeu as mesh, time


def make(interior=True):
    W = World()
    street(W)
    neighbours(W)
    n10(W)
    n12(W)
    rear(W)
    cloister(W)
    lam(W)
    stairs(W)
    if interior:
        import rsc_interieurs as inte
        inte.all(W)
    for x in range(3, 18):
        for z in range(-9, 6):
            if (x, 63, z) not in W.B:
                W.set(x, 63, z, 'cobblestone')
    # mur nord de la bibliotheque, jusque sous le toit Lamarque
    for x in range(9, 17):
        for y in range(75, 82):
            if W.air(x, y, 0):
                W.set(x, y, 0, 'mud_bricks')
            else:
                break
    for x, y, z in [k for k in W.B if k[1] == 64]:
        if (x, 63, z) not in W.B:
            W.set(x, 63, z, 'cobblestone')
    # tuiles : pas de jour entre la pente et le haut des murs
    for (x, y, z), (n, pr) in list(W.B.items()):
        if y >= 75 and n.endswith('_slab') and (pr.get('type') == 'top') and REG[W.get(x, y - 1,
            z)[0]][1] and any((k in n for k in ('cut_copper', 'granite'))):
            W.B[x, y, z] = (n, dict(pr, type='double'))
    for (x, y, z), (n, pr) in list(W.B.items()):
        if n.endswith('grass_block') and (REG[W.get(x, y + 1, z)[0]][1] or W.get(x, y + 1,
            z)[0].endswith(('water', '_slab', '_wall'))):
            W.set(x, y, z, 'dirt')
    W.connect()
    # murets : poteau et hauteur comme les calcule le jeu
    for (x, y, z), (n, pr) in list(W.B.items()):
        if n.endswith('_wall') and 'up' in pr:
            a, ap = W.get(x, y + 1, z)
            full = REG[a][1]
            if a.endswith('_fence'):
                pr = dict(pr, up='true')
            if full:
                pr = dict(pr, **{d: 'tall' for d in ('north', 'south', 'east',
                    'west') if pr.get(d) == 'low'})
            if a.endswith('_wall') and n == a:
                pr = dict(pr, **{d: 'tall' for d in ('north', 'south', 'east',
                    'west') if pr.get(d) == 'low' and ap.get(d) != 'none'})
            W.B[x, y, z] = (n, pr)
    return W


if __name__ == '__main__':
    import pickle
    W = make()
    pickle.dump((W.B, W.BE, W.E), open(SP + '/ville/rue_sainte_cecile.pkl', 'wb'))
    print('rue Sainte-Cecile : blocs', sum((b[0] != 'minecraft:air' for b in W.B.values())), 'entites',
        len(W.E))
