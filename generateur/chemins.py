"""Emplacements et réglages. Tout ce qui est calculé va dans travail/, hors du dépôt Git.

Variables d'environnement reconnues :
  ALBI_TRAVAIL   dossier de travail (défaut : travail/ à la racine du dépôt)
  MINECRAFT_DIR  dossier .minecraft du lanceur officiel
  BLENDER        exécutable de Blender (aperçus seulement)
"""
import os
import platform
import shutil

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.dirname(ICI)
SP = os.path.abspath(os.environ.get('ALBI_TRAVAIL', os.path.join(DEPOT, 'travail')))
FIXES = os.path.join(DEPOT, 'donnees')
VERSION = '26.4.1'
SAUVEGARDE = 'Albi médiévale'


def _minecraft():
    if os.environ.get('MINECRAFT_DIR'):
        return os.path.expanduser(os.environ['MINECRAFT_DIR'])
    systeme = platform.system()
    if systeme == 'Darwin':
        return os.path.expanduser('~/Library/Application Support/minecraft')
    if systeme == 'Windows':
        return os.path.join(os.environ.get('APPDATA', ''), '.minecraft')
    return os.path.expanduser('~/.minecraft')


def _blender():
    if os.environ.get('BLENDER'):
        return os.environ['BLENDER']
    mac = '/Applications/Blender.app/Contents/MacOS/Blender'
    return mac if os.path.exists(mac) else shutil.which('blender') or 'blender'


MINECRAFT = _minecraft()
JAR = os.path.join(MINECRAFT, 'versions', VERSION, VERSION + '.jar')
BLENDER = _blender()

for _d in ('jeu', 'geo', 'ville', 'couronne', 'retouches', 'final', 'controle', 'apercus'):
    os.makedirs(os.path.join(SP, _d), exist_ok=True)
