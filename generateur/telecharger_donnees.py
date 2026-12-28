"""Étape 0b : télécharge les données ouvertes de l'IGN (Licence Ouverte 2.0) dans travail/geo/.

Relief LiDAR HD, bâtiments et rivière BD TOPO, parcelles du cadastre. Aucune clé n'est nécessaire.
"""
import concurrent.futures as cf
import json
import os
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request

from chemins import SP

GEO = os.path.join(SP, 'geo')
WMS = 'https://data.geopf.fr/wms-r/wms?'
WFS = 'https://data.geopf.fr/wfs/ows?'
RELIEF = 'IGNF_LIDAR-HD_MNT_ELEVATION.ELEVATIONGRIDCOVERAGE.LAMB93'
VILLE = '43.9240,2.1375,43.9348,2.1498,urn:ogc:def:crs:EPSG::4326'
LARGE = '630140,6313640,632360,6316040,EPSG:2154'


def relief(emprise, largeur, hauteur):
    """modèle numérique de terrain : nombres à virgule sur 32 bits, du nord au sud"""
    return WMS + urllib.parse.urlencode({
        'SERVICE': 'WMS', 'VERSION': '1.3.0', 'REQUEST': 'GetMap', 'LAYERS': RELIEF, 'STYLES': '', 'CRS': 'EPSG:2154',
        'BBOX': emprise, 'WIDTH': largeur, 'HEIGHT': hauteur, 'FORMAT': 'image/x-bil;bits=32'})


def objets(couche, emprise, nombre=5000):
    return WFS + urllib.parse.urlencode({
        'SERVICE': 'WFS', 'VERSION': '2.0.0', 'REQUEST': 'GetFeature', 'OUTPUTFORMAT': 'application/json',
        'SRSNAME': 'EPSG:2154', 'TYPENAMES': couche, 'BBOX': emprise, 'COUNT': nombre, 'STARTINDEX': 0})


FICHIERS = {
    'MNT.bil': (relief('630740,6314260,631740,6315460', 1000, 1200), 1000 * 1200 * 4),
    'MNTL.bil': (relief('630140,6313640,632360,6316040', 1110, 1200), 1110 * 1200 * 4),
    'bat_0.json': (objets('BDTOPO_V3:batiment', VILLE), None),
    'par_0.json': (objets('CADASTRALPARCELS.PARCELLAIRE_EXPRESS:parcelle', VILLE), None),
    'eau_0.json': (objets('BDTOPO_V3:surface_hydrographique', VILLE), None),
    'eauL.json': (objets('BDTOPO_V3:surface_hydrographique', LARGE, 1000), None),
}


def lire_adresse(adresse):
    """curl d'abord : il utilise les certificats du système, que Python ne trouve pas toujours"""
    if shutil.which('curl'):
        r = subprocess.run(['curl', '-sSf', '--max-time', '120', '-A', 'albi-medievale-minecraft', adresse], capture_output=True)
        if r.returncode:
            raise OSError(r.stderr.decode('utf8', 'replace').strip())
        return r.stdout
    demande = urllib.request.Request(adresse, headers={'User-Agent': 'albi-medievale-minecraft'})
    return urllib.request.urlopen(demande, timeout=120).read()


def prendre(nom):
    adresse, taille = FICHIERS[nom]
    contenu = lire_adresse(adresse)
    if taille and len(contenu) != taille:
        raise ValueError(f'{nom} : {len(contenu)} octets reçus, {taille} attendus')
    detail = f'{len(json.loads(contenu)["features"])} objets' if nom.endswith('.json') else 'relief'
    with open(os.path.join(GEO, nom), 'wb') as f:
        f.write(contenu)
    return f'{nom} : {len(contenu) // 1000} ko, {detail}'


if __name__ == '__main__':
    noms = [n for n in FICHIERS if '--tout' in sys.argv or not os.path.exists(os.path.join(GEO, n))]
    with cf.ThreadPoolExecutor(4) as ex:
        for ligne in ex.map(prendre, noms):
            print(ligne)
    print('données présentes :', ', '.join(FICHIERS))
