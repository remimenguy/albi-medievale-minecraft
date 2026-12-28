# Conception

## L'idée de départ

Le projet a commencé par deux bâtiments de la rue Sainte-Cécile, refaits à l'échelle d'après des photos : la maison à pans de bois des nos 10 et 12, et la maison de brique voisine. Ils ont donné la méthode : mesurer d'abord, construire par le code ensuite, contrôler avec le jeu lui-même. La suite a étendu cette méthode à toute la ville.

Le cadre géographique est celui d'une carte du quartier produite avec [Arnis](https://github.com/louis-e/arnis), qui convertit OpenStreetMap en monde Minecraft. Seule son emprise a servi, pour que les deux cartes se superposent. Aucun de ses blocs n'est repris.

## Les partis pris

**Un bloc vaut un mètre, partout.** Pas d'agrandissement des intérieurs ni des rues. Une maison de lot étroit fait 4 à 6 blocs de large, comme en vrai. Les pièces sont donc petites, et les escaliers raides.

**Partir de la ville réelle.** Les rues médiévales d'Albi existent encore en grande partie. Le programme garde le relief et les parcelles d'aujourd'hui, retire ce qui est moderne, recoupe les grandes parcelles en lots étroits et rouvre des venelles.

**Une date, pas une moyenne.** La cible est la fin du XVe et le tout début du XVIe siècle : la cathédrale vient de recevoir son jubé et ses peintures, l'enceinte est debout. L'orgue du XVIIIe siècle est donc absent. Les exceptions voulues sont listées dans [Sources](SOURCES.md).

**Du désordre réglé.** Chaque tirage au hasard a une graine fixe : la même version du code refait la même ville. Mais les tirages évitent la répétition : deux voisins ont rarement la même couverture, les étals ne sont pas alignés, les lots sont irréguliers.

**Rien qui bouge.** Les habitants et les animaux sont figés. La ville garde ainsi la scène composée, et le jeu n'a pas à les animer.

## Comment la ville est fabriquée

1. **Le sol.** Le relief LiDAR est ramené dans le repère de la carte, puis nivelé sous les rues. Les pentes sont faites de vraies marches d'un bloc ; les demi-dalles sont réservées aux endroits où une marche gênerait.
2. **Les lots.** Le cadastre est lu sur une grille de 3 m. Les parcelles trop grandes sont redécoupées, les cœurs d'îlot deviennent des cours, des puits ou des potagers, et chaque lot touche une rue.
3. **Les maisons.** Un gabarit est choisi selon le lot : pignon ou mur gouttereau sur rue, pan de bois ou brique, encorbellement ou non. L'intérieur suit : atelier ou boutique en bas, salle et chambres au-dessus, grenier.
4. **Les monuments.** Chacun a son fichier et ses propres cotes. Ce ne sont pas des modèles importés, mais des descriptions : une travée répétée, une voûte calculée, un mur percé de baies.
5. **La vie.** Marchés, linge, enseignes, guirlandes, bêtes et passants sont posés après coup, dans les places restées libres, sans boucher les passages.
6. **Les transitions.** Rue, jardin, champ et pied de mur se mélangent sur quelques blocs au lieu de se couper net.
7. **La campagne.** Quatre morceaux de 448 m prolongent le relief et la rivière, puis rejoignent en pente douce le terrain plat du jeu.

## Quatre versions, et ce qu'elles ont appris

Les versions 1 à 3 ont été visitées en jeu, et chaque retour a donné une règle.

![Place du bout du pont, sur la rive droite, après la version 4](images/place-du-bout-du-pont.jpg)

| Version | Ce qui n'allait pas | Ce qui a changé |
|---|---|---|
| 1 | Rues mortes, demi-dalles partout, toits tous rouges, Tarn qui butait sur des montagnes | Règle des vraies marches, couvertures variées, vie des rues, campagne ajoutée sur le vrai relief |
| 2 | Remparts qui s'arrêtaient net, accès de la Berbie encombrés, décalage entre ville et campagne | Berbie entièrement close, raccords calculés d'un seul tenant, placettes et guirlandes |
| 3 | Porte de la Berbie trop massive, encore trop d'orange | Arc de pierre clair et tourelles fines, tons rouge-orangé ramenés à 30 % des toits |
| 4 | Rue du rempart sans issue et penchée, porte du Tarn bouchée par sa tour, pont trop étroit pour une charrette, rive droite sans limite claire | Rue nivelée jusqu'à la porte, porte et rampe refaites, tête de pont ouverte, rive droite close avec cinq portes |

Quelques leçons générales :

- **Mesurer un passage, pas le regarder.** « Une charrette ne passe pas » est devenu un contrôle : trois blocs de large, trois de haut, sur tout le trajet.
- **Une muraille doit se tester comme une muraille.** On ferme les portes et on cherche un chemin. La première version laissait entrer par des meurtrières trop basses.
- **Les pièces fines rendent la ville crédible.** Poutres, volets, tentures et cordes sont des entités d'affichage, plus minces qu'un bloc.
- **Le jeu a toujours raison.** Les blocs sont relus par le code de Minecraft, qui signale tout ce qui tomberait ou changerait de forme.

## Modifier un monde déjà visité

La version 4 ne reconstruit pas la ville. Elle reprend un monde existant, change ce qu'il faut et ne réécrit que les tronçons touchés. Tout le reste est recopié octet pour octet, ce qui protège les modifications faites en jeu par le joueur. C'est pour cela que les retouches sont une étape à part (`appliquer_retouches.py`), utilisable sur une sauvegarde déjà jouée.
