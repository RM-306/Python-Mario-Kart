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
Dans le menu, Entrée ouvre le choix du circuit et Échap quitte le programme.
Dans la sélection, les flèches changent le circuit, Entrée lance la course et
Échap revient au menu. Deux circuits sont disponibles : Circuit original et Grande boucle.

| Action | Joueur 1 (rose) | Joueur 2 (bleu) |
| --- | --- | --- |
| Accélérer | Z ou W | Flèche haut |
| Freiner / reculer | S | Flèche bas |
| Tourner à gauche | Q ou A | Flèche gauche |
| Tourner à droite | D | Flèche droite |

Après la victoire, Entrée relance le circuit choisi et Échap revient au menu.
Fermer la fenêtre quitte le programme à tout moment.

## Circuits et règles de course

Les deux pistes sont des grilles de 16 colonnes et 12 lignes. Les cases numérotées
1 et 2 indiquent les positions de départ des deux voitures, orientées vers la droite.

Les tracés `CIRCUIT_1` et `CIRCUIT_2` du module `model/circuit.py` sont lus par
`create_circuit(index)` : `R` route, `G` herbe, `I` glace, `D` terre, `V` vide,
`P` boost, `F` arrivée, `1` / `2` départs. `A`, `B` et `C` sont les checkpoints
C1, C2 et C3. `start_positions` associe chaque numéro de joueur à ses coordonnées
`(colonne, ligne)`. `create_first_circuit()` reste disponible pour charger le premier tracé.

Chaque type de case est une classe (`RoadTile`, `GrassTile`, `IceTile`,
`DirtTile`, `VoidTile`) qui dessine son sprite et porte ses effets sur la
voiture : traction, seuil de dérapage et frottement pendant le dérapage.
Le vide et l'extérieur de la carte ramènent la voiture, arrêtée, au dernier
checkpoint atteint, ou au départ si elle n'a pas encore validé de checkpoint.
L'adhérence de chaque terrain est multipliée par `GRIP_SCALE = 0.87`, défini
une seule fois dans `model/car.py`. Les cases orange de boost poussent la voiture vers l'avant.

Trois checkpoints sont affichés sous les noms C1, C2 et C3. Plusieurs cases
avec le même identifiant forment un seul checkpoint. Ils doivent être franchis
dans l'ordre C1, C2, C3 avant de passer sur l'arrivée à damier pour valider un tour.

Les compteurs en haut de l'écran indiquent le tour en cours et les checkpoints
de chaque joueur. Le centre de la voiture détermine la case atteinte.
La classe `RaceCoordinator` conserve une progression indépendante par joueur
et les coordonnées `(colonne, ligne)` du dernier checkpoint atteint. Avant le
premier checkpoint, cette position correspond au départ du joueur.
Un tour validé remet les checkpoints du joueur à zéro. Le premier à terminer
les trois tours gagne ; les voitures sont alors figées et le vainqueur est affiché.
Le nombre de tours est conservé dans `circuit.lap_count`, initialisé à partir de
`RACE_LAPS` dans `constants.py`.

Pour vérifier les règles de course et la sélection du circuit sans ouvrir de fenêtre :

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Contributions et organisation du groupe

Les contributions ci-dessous décrivent les changements présents dans l'historique
Git. Le code de départ fourni par l'enseignant reste la base commune du projet.

| Membre | Travail réalisé dans cette version |
| --- | --- |
| Jacklanys / Adam Boukeroui | Premier circuit, positions de départ, première gestion des checkpoints, deuxième circuit et sélection, corrections d'intégration, tests, commentaires et documentation |
| Rami El Masri / RM-306 | Physique des voitures, terrains et retour après chute, deuxième joueur, arrivée, tours, vainqueur et boosts |
| Troisième membre | Contribution et tâches à renseigner par le groupe |

### Contributions détaillées de Jacklanys

Ces changements ont été réalisés avec l'assistance IA déclarée à la fin de ce README.

| Étape | Contribution | Fichiers principaux | Commit |
| --- | --- | --- | --- |
| Premier circuit | Construction d'une piste en grille, deux départs numérotés et placement de la voiture existante au départ 1 | `model/circuit.py`, `model/road_tile.py`, `model/game_model.py`, `view/game_view.py` | [`d037645`](https://github.com/RM-306/Python-Mario-Kart/commit/d037645) |
| Organisation du code | Séparation des données des cases et de leur affichage, documentation du chargement et des départs | Modèle du circuit, vue et README | [`1d807cf`](https://github.com/RM-306/Python-Mario-Kart/commit/1d807cf) |
| Simplification | Remplacement de la méthode de classe par une fonction ordinaire et conditions plus explicites | `model/circuit.py`, `model/game_model.py` | [`5eb10ed`](https://github.com/RM-306/Python-Mario-Kart/commit/5eb10ed) |
| Checkpoints | Première gestion de C1/C2/C3, suivi séparé par joueur, mémorisation du dernier checkpoint, compteur et cinq tests initiaux | Modèle de course, circuit, vue et tests | [`4af7aa6`](https://github.com/RM-306/Python-Mario-Kart/commit/4af7aa6) |
| Choix du circuit | Ajout de Grande boucle, écran de sélection, chargement du choix et conservation du circuit lors d'une nouvelle course | `model/circuit.py`, `model/game_model.py`, contrôleur et vue | [`f3071c8`](https://github.com/RM-306/Python-Mario-Kart/commit/f3071c8) |
| Intégration et vérification | Nom `RaceCoordinator`, commandes J1/J2 conformes, facteur d'adhérence demandé, arrêt dès la victoire et huit tests supplémentaires | Modèle de course, physique, commandes et `tests/test_circuit_selection.py` | [`f3071c8`](https://github.com/RM-306/Python-Mario-Kart/commit/f3071c8) |
| Documentation | Commentaires détaillés en français simple, docstrings des classes et méthodes, explications de la physique, des menus et des règles | Fichiers Python du jeu et README | [`3af32e3`](https://github.com/RM-306/Python-Mario-Kart/commit/3af32e3) |

La première gestion des checkpoints a ensuite été intégrée aux terrains et aux
règles de tours du groupe. Les tours, le vainqueur, les boosts et la deuxième
voiture étaient déjà présents lors de l'ajout du menu de sélection ; ces
fonctionnalités ont été conservées et testées.

### Suivi des tâches de Jacklanys

- [x] Ajouter le premier circuit et les deux positions de départ.
- [x] Ajouter la première gestion des checkpoints et du dernier point atteint.
- [x] Ajouter un deuxième circuit et le choix du tracé dans le menu.
- [x] Vérifier l'intégration avec les deux voitures, les terrains et les règles de course.
- [x] Ajouter des tests sur les menus, les circuits, le retour après chute et la fin de course.
- [x] Documenter le code, les commandes, les interfaces et l'assistance IA.
- [ ] Faire une partie complète à deux sur chaque circuit avec le groupe.
- [ ] Faire relire et intégrer la branche `selection-circuits` dans `main`.
- [ ] Participer aux vérifications du rendu et préparer l'explication du code pour l'oral.

Les tâches collectives restantes sont de confirmer les contributions de chacun,
compléter la déclaration IA commune, vérifier que le dépôt est public et choisir
le commit final à transmettre à l'enseignant avant le 4 décembre à 23 h 59.

Chacun doit aussi comprendre les autres parties et participer au modèle.
Pour cette version allégée, les objets, l'UML, l'héritage et l'abstraction sont
facultatifs, conformément au dernier message de l'enseignant.

### Interfaces du premier circuit

- `RoadTile(col, row, start_player, checkpoint_id)` est une case de route, éventuellement départ ou checkpoint.
- `RoadTile(..., is_finish=True)` représente une case de la ligne d'arrivée.
- `create_circuit(index)` construit le circuit choisi.
- `circuit.start_positions[player]` fournit le couple `(colonne, ligne)` du départ.
- `circuit.get_tile_at_pixel(x, y)` renvoie la case ou `None` hors du circuit.
- `GameModel.change_circuit(direction)` déplace la sélection dans la liste des circuits.
- `GameModel.load_circuit()` charge la piste choisie et fait apparaître les deux voitures.
- `GameView` lit le modèle et dessine les cases et les départs.

Chaque case fournit son sprite avec `get_sprite()`. La physique reste dans `Car`.
`RaceCoordinator.register_tile(player, tile)` enregistre les checkpoints et
les tours, puis détermine le vainqueur. `tile` peut être `None` hors carte.
`race.passed_checkpoints[player]` contient les identifiants déjà franchis.
`race.last_checkpoint[player]` fournit les coordonnées du dernier point atteint.
`race.laps[player]` contient les tours terminés et `race.winner` le vainqueur,
ou `None` tant que la course continue. Les deux voitures sont reliées au suivi.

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
de leur suivi et de leur affichage. Elle a aussi aidé à ajouter le deuxième
circuit, son menu de sélection et les vérifications de course ; la classe de
suivi a été renommée `RaceCoordinator` pour respecter l'énoncé.
Elle a aussi aidé à rédiger les docstrings et cette documentation, et à vérifier
le changement et corriger la séparation entre modèle et affichage.
Les commentaires du code ont ensuite été détaillés en français simple pour
expliquer les étapes de la course, les dictionnaires, les circuits et la physique.
Cette passe de documentation a été vérifiée sans changement des instructions du jeu.
Aucun diagramme UML n'a été généré pour cette étape.
Les autres usages de l'IA sont à compléter par le groupe. Chaque membre doit
relire et comprendre le code avant de le présenter à l'oral.
