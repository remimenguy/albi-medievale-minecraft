"""Étape 0a : lit VOTRE installation de Minecraft (registre des blocs, modèles et textures pour les aperçus).

Rien de ce qui est extrait ici n'est distribué avec le dépôt : ces fichiers appartiennent à Mojang.
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import zipfile

from chemins import DEPOT, JAR, MINECRAFT, SP, VERSION


def bibliotheques():
    """le jeu et ses bibliothèques, tels que les décrit le lanceur officiel"""
    description = json.load(open(JAR[:-4] + '.json', encoding='utf8'))
    chemins = [JAR]
    for b in description['libraries']:
        fichier = b.get('downloads', {}).get('artifact', {}).get('path')
        chemin = os.path.join(MINECRAFT, 'libraries', *fichier.split('/')) if fichier else ''
        if chemin and os.path.exists(chemin):
            chemins.append(chemin)
    return os.pathsep.join(chemins)


def outil(nom):
    """java ou javac : JAVA_HOME, puis le Java que le lanceur a installé pour cette version, puis celui du système"""
    composant = json.load(open(JAR[:-4] + '.json', encoding='utf8')).get('javaVersion', {}).get('component', 'java-runtime')
    pistes = [os.path.join(os.environ['JAVA_HOME'], 'bin')] if os.environ.get('JAVA_HOME') else []
    pistes += glob.glob(os.path.join(MINECRAFT, 'runtime', composant, '**', 'bin'), recursive=True)
    for d in pistes:
        for ext in ('', '.exe'):
            if os.path.exists(os.path.join(d, nom + ext)):
                return os.path.join(d, nom + ext)
    return shutil.which(nom) or sys.exit(f'{nom} introuvable : installez un JDK 25 et indiquez JAVA_HOME')


def compiler():
    classes = os.path.join(SP, 'jeu', 'classes')
    sources = sorted(glob.glob(os.path.join(DEPOT, 'java', '*.java')))
    os.makedirs(classes, exist_ok=True)
    r = subprocess.run([outil('javac'), '-nowarn', '-encoding', 'UTF-8', '-cp', bibliotheques(), '-d', classes, *sources], capture_output=True, text=True)
    if r.returncode:
        sys.exit('La compilation des contrôles Java a échoué :\n' + r.stderr[-1500:])
    return classes


def java(classe, *arguments, dossier=None, memoire='3G', sortie=None):
    """lance une des classes de contrôle avec le code du jeu"""
    chemin = os.path.join(SP, 'jeu', 'classes') + os.pathsep + bibliotheques()
    ordre = [outil('java'), '-Xmx' + memoire, '-Dstdout.encoding=UTF-8', '-cp', chemin, classe, *map(str, arguments)]
    dossier = dossier or os.path.join(SP, 'jeu')
    return subprocess.Popen(ordre, cwd=dossier, stdout=sortie or subprocess.PIPE, stderr=subprocess.STDOUT)


if __name__ == '__main__':
    if not os.path.exists(JAR):
        sys.exit(f'Minecraft {VERSION} introuvable ({JAR}).\nLancez-le une fois depuis le lanceur officiel, ou indiquez MINECRAFT_DIR.')
    compiler()
    p = java('Blocs', os.path.join(SP, 'jeu', 'blocs.txt'))
    texte = p.communicate()[0].decode('utf8', 'replace')
    if p.returncode:
        sys.exit(texte)
    with zipfile.ZipFile(JAR) as z:
        noms = [n for n in z.namelist() if n.startswith(('assets/minecraft/blockstates/', 'assets/minecraft/models/', 'assets/minecraft/textures/'))]
        z.extractall(os.path.join(SP, 'jeu'), noms)
    print('blocs connus :', sum(1 for _ in open(os.path.join(SP, 'jeu', 'blocs.txt'))), '| modèles et textures :', len(noms))
