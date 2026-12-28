"""Aperçus rendus par Blender à partir des vrais modèles du jeu : python3 apercus.py [vue ...]

Les points de vue sont dans donnees/vues.json : x, y, z, azimut (0 = nord, 90 = est), site, champ,
puis, pour un intérieur, l'éclaircissement (3.5 dans une nef, rien dehors).
QUALITE règle le nombre d'échantillons, ECHELLE la taille de l'image (1 = 1600 × 900).
"""
import json
import sys

from silhouettes import *
from lecture import ouvre

VUES = json.load(open(FIXES + '/vues.json', encoding='utf8'))


def objets_poses(W):
    """remet les entités d'affichage relues dans le fichier sous la forme attendue par le maillage"""
    for e in W.E:
        if 'block_state' not in e or '_g' in e:
            continue
        q, t = e['block_state'], e['transformation']
        nom, etat = parse(q) if isinstance(q, str) else (q['id'], q.get('properties', {}))
        taille, tourne, dep, pos = ([float(v) for v in l] for l in (t['scale'], t['left_rotation'], t['translation'], e['Pos']))
        centre = np.array(pos) + np.array(dep) + np.array(qrot(tourne, [v / 2 for v in taille]))
        e['_g'] = (nom, etat, tuple(centre), tuple(taille), tuple(tourne))


if __name__ == '__main__':
    choix = sys.argv[1:] or list(VUES)
    W = ouvre(SP + '/retouches/final')
    objets_poses(W)
    silhouettes(W)
    for nom in choix:
        v = VUES[nom]
        cameras = {k: (*c[:6], 1600, 900, *c[6:]) for k, c in v['cameras'].items()}
        rendre(W, 'scene_' + nom, v['boite'], cameras, sm=int(os.environ.get('QUALITE', 24)),
               sc=float(os.environ.get('ECHELLE', 1)), lod=v.get('allege', False), ents=not v.get('allege', False))
        for suffixe in ('.npz', '.json'):  # la scène maillée pèse lourd et ne sert qu'une fois
            os.remove(f'{SP}/scene_{nom}{suffixe}')
