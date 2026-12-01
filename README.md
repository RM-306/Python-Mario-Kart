# Jeu de course 2D

Projet de jeu de course de voitures à deux joueurs sur un seul clavier, écrit en Python
avec pygame, inspiré de Mario Kart et de Trackmania. Le projet part du code
de départ fourni pour le projet de POO, organisé selon le patron
Modèle – Vue – Contrôleur.

## Installation

Il faut Python 3.10 ou plus récent. Depuis le dossier du projet :

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Sous Linux et macOS, créer l'environnement avec `python3 -m venv .venv`, puis
installer les dépendances avec `.venv/bin/python -m pip install -r requirements.txt`.

## Lancement

```powershell
.venv\Scripts\python.exe main.py
```

Sous Linux et macOS : `.venv/bin/python main.py`.
Dans le menu, Entrée démarre la course et Échap quitte le programme.
Pendant la course, utiliser les flèches pour conduire et fermer la fenêtre pour quitter.

## Premier circuit

La piste est une boucle de route entourée d'herbe. Les cases numérotées 1 et 2
indiquent les positions de départ, côte à côte et orientées vers la droite.
La voiture actuelle apparaît au départ 1 et se conduit avec les flèches.
Le départ 2 est réservé au futur second joueur ; il n'y a encore qu'une voiture.

Le tracé est la liste `CIRCUIT_1` du module `model/circuit.py`, lue par la
fonction `create_first_circuit()` : `R` route, `G` herbe, `I` glace, `D` terre,
`V` vide, `1` / `2` les départs. `start_positions` associe chaque numéro de
joueur à ses coordonnées `(colonne, ligne)`.

Chaque type de case est une classe (`RoadTile`, `GrassTile`, `IceTile`,
`DirtTile`, `VoidTile`) qui dessine son sprite et porte ses effets sur la
voiture : traction, seuil de dérapage et frottement pendant le dérapage.
Le vide et l'extérieur de la carte ramènent la voiture, arrêtée, au dernier
checkpoint atteint.

Trois checkpoints sont affichés sous les noms C1, C2 et C3. Chaque checkpoint
traverse la largeur de la piste et peut contenir plusieurs cases avec le même
identifiant : il ne compte qu'une seule fois.

Le compteur en haut de l'écran indique le nombre de checkpoints distincts
franchis par le joueur 1. Le centre de la voiture détermine la case atteinte.
Dans le tracé, `A`, `B` et `C` représentent respectivement C1, C2 et C3.
La classe `RaceProgress` conserve une progression indépendante par joueur
et les coordonnées `(colonne, ligne)` du dernier checkpoint atteint. Avant le
premier checkpoint, cette position correspond au départ du joueur.
Les tours, la ligne d'arrivée et la victoire restent à ajouter.

Pour vérifier les règles des checkpoints sans ouvrir de fenêtre :

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Organisation proposée du groupe

Répartition à confirmer ensemble avant les prochaines étapes :

| Membre | Partie principale |
| --- | --- |
| Jacklanys | Circuits, départs, checkpoints, tours, boosts et victoire |
| Membre ayant commencé la physique | Voitures, dérapage et effets des terrains |
| Troisième membre | Commandes des deux joueurs, menus et affichage |

Chacun doit aussi comprendre les autres parties et participer au modèle.
Pour cette version allégée, les objets, l'UML, l'héritage et l'abstraction sont
facultatifs, conformément au dernier message de l'enseignant.

### Interfaces du premier circuit

- `RoadTile(col, row, start_player, checkpoint_id)` est une case de route, éventuellement départ ou checkpoint.
- `create_first_circuit()` construit le premier circuit.
- `circuit.start_positions[player]` fournit le couple `(colonne, ligne)` du départ.
- `circuit.get_tile_at_pixel(x, y)` renvoie la case ou `None` hors du circuit.
- `GameModel.load_circuit()` charge la piste et fait apparaître la voiture.
- `GameView` lit le modèle et dessine les cases et les départs.

Chaque case fournit son sprite avec `get_sprite()`. La physique reste dans `Car`.
`RaceProgress.register_checkpoint(player, tile)` enregistre l'entrée d'un
joueur sur un checkpoint. `tile` peut être `None` hors carte.
`race.passed_checkpoints[player]` contient les identifiants déjà franchis.
`race.last_checkpoint[player]` fournit les coordonnées du dernier point atteint.
Le suivi est préparé pour les deux joueurs ; seule la voiture actuelle du joueur
1 y est reliée pour l'instant. Les tours et le vainqueur seront ajoutés ensuite.

### Planning proposé

| Dates | Objectif |
| --- | --- |
| 26-27 novembre | Valider le premier circuit et la répartition des tâches |
| 28-30 novembre | Intégrer deux joueurs, checkpoints, tours et terrains |
| 1-2 décembre | Ajouter les boosts, le retour après une chute et le choix du circuit |
| 3 décembre | Vérifier le jeu, la documentation et une installation propre |
| 4 décembre | Choisir le commit de rendu et envoyer son lien avant 23 h 59 |

Avant de travailler, récupérer les changements distants avec `git pull` sur une
branche de travail propre et suivie. Faire un commit par étape cohérente vérifiée,
avec un message précis, puis publier sa branche et faire relire les changements.

## Déclaration d'utilisation de l'IA

Une IA a été utilisée pour expliquer le sujet, proposer la conception et écrire
le code du premier circuit, de ses deux positions de départ, des checkpoints,
de leur suivi dans `RaceProgress` et de leur affichage.
Elle a aussi aidé à rédiger les docstrings et cette documentation, et à vérifier
le changement et corriger la séparation entre modèle et affichage.
Aucun diagramme UML n'a été généré pour cette étape.
Les autres usages de l'IA sont à compléter par le groupe. Chaque membre doit
relire et comprendre le code avant de le présenter à l'oral.
