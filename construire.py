#!/usr/bin/env python3
"""Construit la carte de bout en bout : python3 construire.py [--depuis ETAPE] [--jusqua ETAPE]"""
import argparse
import os
import subprocess
import sys
import time

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, 'generateur'))
from chemins import SAUVEGARDE, SP  # noqa: E402

ETAPES = [
    ('jeu', 'registre des blocs lu dans votre Minecraft', [['preparer_jeu.py']]),
    ('donnees', "données ouvertes de l'IGN", [['telecharger_donnees.py']]),
    ('relief', 'relief et rivière', [['relief_couronne.py']]),
    ('parcelles', 'du cadastre aux lots médiévaux', [['parcellaire.py']]),
    ('sainte-cecile', 'les deux bâtiments de la rue Sainte-Cécile', [['rsc_assemblage.py']]),
    ('ville', 'la ville, ses monuments et ses maisons', [['construire_ville.py']]),
    ('couronne', 'la campagne autour, en quatre morceaux', [['construire_couronne.py', m] for m in 'NSOE']),
    ('monde', 'écriture du monde de base', [['ecrire_monde.py']]),
    ('relecture', 'relecture du monde de base', [['lire_monde.py', SP + '/monde/' + SAUVEGARDE, SP + '/retouches/base']]),
    ('retouches', 'porte du Tarn, pont et rive droite', [['appliquer_retouches.py']]),
]


def lancer(ordres):
    """les ordres d'une même étape ne dépendent pas les uns des autres : ils tournent ensemble"""
    journaux = [open(os.path.join(SP, 'journal_%s.txt' % '_'.join(o[:2]).replace('.py', '').replace('/', '-')[:60]), 'w+') for o in ordres]
    p = [subprocess.Popen([sys.executable, *o], cwd=os.path.join(ICI, 'generateur'), stdout=j, stderr=subprocess.STDOUT) for o, j in zip(ordres, journaux)]
    for q, j in zip(p, journaux):
        if q.wait():
            j.seek(0)
            sys.exit(''.join(j.readlines()[-25:]) + f'\nÉchec ; journal complet : {j.name}')


if __name__ == '__main__':
    noms = [e[0] for e in ETAPES]
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('--depuis', choices=noms, default=noms[0], help='première étape à refaire')
    a.add_argument('--jusqua', choices=noms, default=noms[-1], help='dernière étape à faire')
    o = a.parse_args()
    debut = time.time()
    for nom, texte, ordres in ETAPES[noms.index(o.depuis):noms.index(o.jusqua) + 1]:
        t = time.time()
        print(f'{nom:14s} {texte} …', end=' ', flush=True)
        lancer(ordres)
        print('%.0f s' % (time.time() - t))
    print('Terminé en %.0f s.' % (time.time() - debut))
    if o.jusqua == noms[-1]:
        print(f'Carte : {SP}/final/{SAUVEGARDE}\nCopiez ce dossier dans le dossier « saves » de Minecraft.')
