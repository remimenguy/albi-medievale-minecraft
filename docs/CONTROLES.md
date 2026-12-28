# Contrôles

`python3 controler.py` vérifie la carte sans ouvrir le jeu, en une trentaine de secondes. Les deux programmes Java utilisent le code de votre propre installation de Minecraft, sur des copies du monde.

## Ce qui est vérifié

| Contrôle | Question posée | Résultat |
|---|---|---|
| Relecture | Le fichier contient-il exactement ce qui était en mémoire ? | 0 bloc différent |
| Chargement par le jeu | Un bloc change-t-il de forme ou tombe-t-il quand le jeu le lit ? | 0 différent, 0 instable |
| Entités | Les habitants et les animaux sont-ils figés, posés au sol et hors des murs ? | tous |
| Marche | Peut-on atteindre à pied chaque maison depuis la rue, avec les collisions du jeu ? | 1 546 maisons sur 1 547 |
| Charrette | Un passage de 3 × 3 blocs existe-t-il de la Berbie à la rive droite ? | oui, partout |
| Enceinte de la rive droite | Portes fermées, peut-on entrer ? | non |
| Enceinte de la Berbie | Peut-on entrer sans passer par ses deux portes ? | non |
| Sol | Y a-t-il des trous, ou une marche entre la ville et la campagne ? | non, 1 bloc d'écart au plus |

La marche teste aussi les meubles : 506 lits sur 509 et 5 999 coffres sur 6 014 sont accessibles.

## Limites connues

- **Fluidité non mesurée.** La carte contient environ 43 800 entités, dont 40 900 éléments de décor. Si le jeu ralentit, réduisez la distance d'affichage, puis la distance des entités.
- **Testé sur macOS seulement**, avec Minecraft Java 26.4.1. Une autre version du jeu demande de changer `VERSION` dans `chemins.py`, et sans doute des noms de blocs.
- **Décor traversable.** Les poutres, volets et tentures sont des entités d'affichage : on passe au travers et on ne les casse pas à la main.
- **Plaine au bord.** Après la campagne, le terrain devient plat : c'est le jeu qui le génère.
- **Images simplifiées.** Les rendus Blender n'ont ni la lumière du jeu ni les vrais modèles des habitants.
