# Albi médiévale, à l'échelle 1:1 dans Minecraft

![Vue générale d'Albi depuis le nord-ouest : le Pont-Vieux, la ville close, la cathédrale et la Berbie](docs/images/vue-generale.jpg)

La cité épiscopale d'Albi (Tarn) telle qu'elle pouvait être vers 1500 : cathédrale Sainte-Cécile, palais de la Berbie, Pont-Vieux, enceinte, maisons, échoppes et campagne. Un bloc vaut un mètre.

Aucun bloc n'a été posé à la main par ce dépôt : **la carte est un programme**. Il lit le relief LiDAR et le cadastre de l'IGN, en tire une ville médiévale plausible, y construit les monuments d'après les plans et les études, puis écrit un monde Minecraft Java. La construction complète prend un peu plus d'une minute sur un Mac récent.

*[English summary below](#english-summary).*

## La carte en bref

| | |
|---|---|
| Version du jeu | Minecraft Java 26.4.1 |
| Zone détaillée | 1 008 × 1 216 blocs |
| Avec la campagne autour | 1 904 × 2 112 blocs, sur le vrai relief et le vrai cours du Tarn |
| Maisons | 1 547, meublées sur tous leurs étages |
| Monuments visitables | cathédrale, Berbie, Saint-Salvi et son cloître, Pont-Vieux, églises, halle |
| Habitants et animaux | environ 2 900, tous figés |
| Code | Python (numpy et Pillow), contrôles en Java |

## Aperçus

| | |
|---|---|
| ![Marché de la place Sainte-Cécile](docs/images/place-sainte-cecile.jpg) **Place Sainte-Cécile** | ![Nef de la cathédrale, voûte bleue et nervures dorées](docs/images/cathedrale-nef.jpg) **Cathédrale, la nef** |
| ![Jardins de la Berbie](docs/images/berbie-jardins.jpg) **Jardins de la Berbie** | ![Porte du Tarn et rampe du pont](docs/images/porte-du-tarn.jpg) **Porte du Tarn** |
| ![Tête du pont sur la rive droite](docs/images/tete-du-pont.jpg) **Tête du pont, rive droite** | ![Muraille de la rive droite au bord du Tarn](docs/images/muraille-rive-droite.jpg) **Bout-du-Pont** |
| ![Marché autour de la halle](docs/images/halle-marche.jpg) **Marché de la halle** | ![Toits de tuile, d'ardoise, de lauze et de bois](docs/images/toits.jpg) **Les toits** |
| ![Chœur de la cathédrale, stalles et statues](docs/images/cathedrale-choeur.jpg) **Cathédrale, le chœur** | ![Grande salle de la Berbie, table dressée et tenture](docs/images/berbie-grande-salle.jpg) **Berbie, la grande salle** |

Les images sont des rendus Blender faits avec les modèles du jeu. Les habitants y sont des silhouettes simplifiées.

## Télécharger la carte

**[Télécharger la carte prête à jouer](https://github.com/remimenguy/albi-medievale-minecraft/releases/latest/download/albi-medievale.zip)** (zip, 21 Mo), pour Minecraft Java 26.4.1.

1. Fermez Minecraft et décompressez le fichier.
2. Copiez le dossier `Albi médiévale` dans le dossier `saves` du jeu :
   - macOS : `~/Library/Application Support/minecraft/saves`
   - Windows : `%APPDATA%\.minecraft\saves`
   - Linux : `~/.minecraft/saves`
3. Lancez le jeu, puis « Solo » et « Albi médiévale ».

On apparaît rue Sainte-Cécile, en créatif et en paisible. Le contenu de chaque version est décrit sur la [page des publications](https://github.com/remimenguy/albi-medievale-minecraft/releases).

## Construire la carte soi-même

Il faut Python 3.12 ou plus récent, environ 3 Go de disque libre, et Minecraft Java 26.4.1 lancé au moins une fois depuis le lanceur officiel. Le programme lit dans votre installation la liste des blocs ; rien de ce qui appartient au jeu n'est distribué ici.

```bash
git clone https://github.com/remimenguy/albi-medievale-minecraft.git
cd albi-medievale-minecraft
python3 -m pip install -r requirements.txt
python3 construire.py
```

Le monde se trouve ensuite dans `travail/final/Albi médiévale`. Copiez ce dossier dans le dossier `saves` de Minecraft.

| Pour… | Commande |
|---|---|
| reprendre à une étape | `python3 construire.py --depuis ville` |
| contrôler la carte sans ouvrir le jeu | `python3 controler.py` |
| refaire les images (Blender requis) | `python3 generateur/apercus.py place porte` |

Le projet a été construit et testé sur macOS. Les chemins de Linux et de Windows sont prévus, mais n'ont pas été essayés ; `MINECRAFT_DIR`, `JAVA_HOME` et `BLENDER` permettent de les corriger.

<details>
<summary>Quelques lieux à rejoindre en jeu</summary>

| Lieu | Commande |
|---|---|
| Cathédrale, nef | `/tp 340 100 659` |
| Cathédrale, chœur | `/tp 374 100 659` |
| Berbie, cour | `/tp 408 91 570` |
| Berbie, grande salle | `/tp 418 99 555` |
| Saint-Salvi, cloître | `/tp 516 100 730` |
| Porte du Tarn | `/tp 556 80 428` |
| Pont-Vieux | `/tp 523 79 357` |
| Place du bout du pont | `/tp 478 76 268` |
| Halle et marché | `/tp 553 98 600` |

</details>

## Comment ça marche

```mermaid
flowchart TB
  A["Relief LiDAR HD<br>et rivière (IGN)"] --> C["Sol nivelé<br>rues, berges, fossés"]
  B["Cadastre et<br>bâtiments (IGN)"] --> D["Lots médiévaux<br>rues et venelles"]
  C --> E["Ville en mémoire"]
  D --> E
  H["Plans anciens,<br>études, photos"] --> F["Monuments"] --> E
  D --> G["1 547 maisons"] --> E
  E --> I["Vie des rues<br>et campagne"] --> K["Monde Minecraft<br>puis retouches"] --> M["Contrôles avec<br>le code du jeu"]
```

- **[Conception](docs/CONCEPTION.md)** : les partis pris, les quatre versions, ce qui a raté et ce qu'on en a tiré.
- **[Architecture](docs/ARCHITECTURE.md)** : les étapes, le rôle de chaque fichier, les repères, comment ajouter un bâtiment.
- **[Sources](docs/SOURCES.md)** : d'où vient chaque élément, et ce qui est attesté, déduit ou inventé.
- **[Contrôles](docs/CONTROLES.md)** : ce qui est vérifié, les résultats et les limites connues.

## Ce qui est vrai, ce qui ne l'est pas

La carte est une restitution plausible, pas un document d'archéologie.

- **Mesuré** : le relief, le tracé du Tarn, l'emprise des parcelles et des monuments.
- **Documenté** : les six portes et les tours de l'enceinte, les volumes de la cathédrale et de la Berbie, les matériaux de couverture du Midi.
- **Inventé dans le style** : les façades et les intérieurs des maisons, les fermes, les champs, la vie des rues.
- **Choix assumés contre l'histoire** : la grande place Sainte-Cécile, dégagée seulement au XIXe siècle, les jardins de la Berbie, et la muraille de la rive droite, où l'on n'atteste que des façades aveugles et trois portes.

Le détail est dans la page [Sources](docs/SOURCES.md).

## English summary

A 1:1 reconstruction of the episcopal city of Albi (southern France) around the year 1500, for Minecraft Java 26.4.1. The map is generated by code: it reads IGN LiDAR terrain and land-registry parcels, derives a plausible medieval street plan, builds the monuments from surveys and period drawings, and writes a complete world of 1,904 × 2,112 blocks with 1,547 furnished houses.

**[Download the ready-to-play map](https://github.com/remimenguy/albi-medievale-minecraft/releases/latest/download/albi-medievale.zip)**, unzip it and copy the `Albi médiévale` folder into your `saves` folder.

To build it yourself, you need Python 3.12+, a Minecraft 26.4.1 install that has been launched once, and about 3 GB of disk space. Run `pip install -r requirements.txt`, then `python3 construire.py`, and copy `travail/final/Albi médiévale` into your `saves` folder. `python3 controler.py` checks the result with the game's own code. The documentation, comments and identifiers are in French.

## Licences et crédits

- Le code, la documentation et la carte à télécharger sont sous [licence MIT](LICENSE).
- Données géographiques : © IGN, LiDAR HD, BD TOPO et Parcellaire Express, sous [Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence/). Elles sont téléchargées à la construction et ne sont pas copiées dans le dépôt ; le relief et les emprises de la carte en sont tirés.
- Les études, plans et photos consultés sont cités dans [Sources](docs/SOURCES.md) et ne sont pas reproduits.
- Projet imaginé et dirigé par [@remimenguy](https://github.com/remimenguy), code écrit avec [Claude Code](https://claude.com/claude-code).

Projet non officiel, sans lien avec Mojang ni Microsoft. Minecraft est une marque de Mojang Synergies AB ; les textures visibles sur les images lui appartiennent.
