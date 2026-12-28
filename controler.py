#!/usr/bin/env python3
"""Contrôle la carte construite, sans l'ouvrir dans le jeu : python3 controler.py

Le monde est relu, chargé par le vrai code de Minecraft (sur des copies), puis parcouru à pied et en charrette.
"""
import os
import shutil
import subprocess
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ICI, 'generateur'))
from chemins import SAUVEGARDE, SP  # noqa: E402
from preparer_jeu import compiler, java  # noqa: E402

PARTIES = 3
C = SP + '/controle'


def python(*ordre):
    return subprocess.Popen([sys.executable, *ordre], cwd=os.path.join(ICI, 'generateur'), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


def montrer(titre, p, garder=None):
    texte = p.communicate()[0].decode('utf8', 'replace').split('\n')
    print('\n## ' + titre + ('' if p.returncode == 0 else '  (ÉCHEC)'))
    for ligne in texte:
        ligne = ligne.split('STDOUT]: ')[-1]
        if ligne.strip() and (garder is None or p.returncode or any(m in ligne for m in garder)):
            print('  ' + ligne[:200])
    return p.returncode


if __name__ == '__main__':
    compiler()
    if python('exporter_controle.py').wait():
        sys.exit("Construisez d'abord la carte : python3 construire.py")
    code = 0
    lots = [('Relecture du fichier', python('verifier_monde.py'), None), ('Charrette, de la Berbie à la rive droite', python('charrette.py', SP + '/retouches/final'), None),
            ('Enceinte de la rive droite', python('verifier_enceinte.py'), None), ('Enceinte de la Berbie', python('verifier_berbie.py'), None)]
    code |= any([montrer(*q) for q in lots])
    code |= montrer('Sol : coutures et trous', python('verifier_sol.py'))
    code |= montrer('À pied, avec les collisions du jeu', java('ControleMarche', C, 492, 96, 744, dossier=C), ('CASES', 'LITS', 'MAISONS', 'NON '))
    p = []
    for i in range(PARTIES):
        d = f'{C}/copie{i}'
        shutil.rmtree(d, ignore_errors=True)
        shutil.copytree(f'{SP}/final/{SAUVEGARDE}', d + '/albi')
        p.append(java('ControleBlocs', d, 'albi', C, i, PARTIES, dossier=d))
    for i, q in enumerate(p):
        code |= montrer(f'Chargé par le jeu, partie {i + 1} sur {PARTIES}', q, ('RESUME', 'PARTIE', 'INSTABLE', 'DIFF'))
        shutil.rmtree(f'{C}/copie{i}', ignore_errors=True)
    sys.exit(int(bool(code)))
