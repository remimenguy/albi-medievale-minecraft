# Architecture

Le générateur est un ensemble de modules Python sans cadriciel. La ville entière tient en mémoire dans un tableau de blocs ; elle n'est écrite sur le disque qu'à la fin.

## Les étapes

`construire.py` lance dix étapes. Chacune écrit son résultat dans `travail/`, ce qui permet de reprendre au milieu avec `--depuis`.

| Étape | Rôle | Fichiers |
|---|---|---|
| `jeu` | Lit la liste des blocs et les modèles dans votre Minecraft | `preparer_jeu.py`, `java/Blocs.java` |
| `donnees` | Télécharge relief, rivière, bâtiments et parcelles | `telecharger_donnees.py` |
| `relief` | Ramène le relief dans le repère de la carte | `relief_couronne.py`, `lambert93.py`, `repere.py` |
| `parcelles` | Passe du cadastre aux lots médiévaux | `parcellaire.py` |
| `sainte-cecile` | Construit les deux bâtiments d'origine | `rsc_*.py` |
| `ville` | Sol, monuments, maisons, vie des rues | `construire_ville.py` et les modules ci-dessous |
| `couronne` | Campagne, en quatre morceaux calculés en parallèle | `construire_couronne.py` |
| `monde` | Écrit le monde de base | `ecrire_monde.py`, `nbt.py` |
| `relecture` | Relit ce monde depuis le disque | `lire_monde.py` |
| `retouches` | Porte du Tarn, pont et rive droite | `appliquer_retouches.py`, `retouches_*.py` |

## Les modules de la ville

| Domaine | Modules |
|---|---|
| Socle | `core.py` (le monde en mémoire), `kit.py` (murs, arcs, voûtes, baies, escaliers, meubles), `chemins.py` (réglages) |
| Terrain | `plan.py` (relief, enceinte, portes, faubourgs), `sol.py` (rues, fossés, berges), `lisieres.py` (transitions) |
| Fortifications | `rempart.py` (enceinte de la ville), `muraille.py` (Berbie), `raccords.py` (jonctions) |
| Monuments | `cathedrale.py`, `berbie.py`, `jardins.py`, `salvi.py`, `eglises.py`, `pont.py` |
| Maisons | `base_ville.py` (pose), `maisons.py` (gabarits, étages, mobilier), `toits.py` (couvertures) |
| Vie | `vie.py` (linge, échoppes, habitants), `place.py` (place Sainte-Cécile), `animation.py` (placettes, guirlandes), `campagne.py` (fermes, champs, vergers) |

## Repères et unités

- **x** va vers l'est, **z** vers le sud, **y** vers le haut. Un bloc vaut un mètre.
- L'altitude 74 m correspond à y = 0.
- La zone détaillée va de x −48 à 959, de z −48 à 1167 et de y 48 à 191. La campagne ajoute 448 m de chaque côté.
- Le cadre est défini en longitude et latitude (2,138 à 2,149329 E ; 43,924388 à 43,934402 N), puis converti en Lambert 93 par `lambert93.py`.
- Au-delà de la campagne, le jeu génère lui-même un terrain plat.

## Le monde en mémoire

La classe `City` de `core.py` garde un numéro d'état par case, une palette, les blocs à contenu (coffres, enseignes) et les entités. On construit avec quelques gestes :

| Appel | Effet |
|---|---|
| `W.set(x, y, z, bloc)` | pose un bloc |
| `W.seta(x, y, z, bloc)` | pose un bloc seulement si la case est vide |
| `W.fill(x0, y0, z0, x1, y1, z1, bloc)` | remplit un volume |
| `W.beam(p, q, l, h, bloc)` | tend une poutre fine entre deux points |
| `W.disp(bloc, centre, taille)` | pose un élément plus petit qu'un bloc |
| `W.finish()` | calcule les raccords, corrige ce qui tomberait, règle les escaliers et les murets |

`kit.py` ajoute les éléments d'architecture : `salle`, `baie`, `porte`, `spiral`, `toit`, `creneaux`, `cheminee`…

## Ajouter un bâtiment

1. Créez un module avec une fonction `build(W, s)`, où `W` est la ville et `s` le sol, sur le modèle de `eglises.py`.
2. Prenez la hauteur du terrain avec `g_(s, x, z)` de `kit.py`, et construisez à partir d'elle.
3. Réservez l'emprise dans le plan, pour qu'aucune maison n'y soit posée.
4. Appelez votre fonction dans `construire_ville.py`, avec les autres monuments.
5. Lancez `python3 construire.py --depuis ville`, puis `python3 controler.py`.

## Les données fixes

| Fichier | Contenu |
|---|---|
| `donnees/formes_ville.txt` | forme finale des escaliers, clôtures et vitres, telle que le jeu la calcule |
| `donnees/raccords_retouches.txt` | quatre raccords des retouches, fixés de la même façon |
| `donnees/vues.json` | points de vue des images |

## Les aperçus

`apercus.py` transforme une portion de ville en facettes avec les modèles du jeu, puis demande une image à Blender, lancé sans fenêtre. Les points de vue sont dans `donnees/vues.json` ; `QUALITE` et `ECHELLE` règlent la finesse et la taille.

```bash
QUALITE=16 ECHELLE=0.5 python3 generateur/apercus.py cathedrale
```
