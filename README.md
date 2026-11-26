# Jeu de course 2D

Jeu de course de voitures à deux joueurs sur un seul clavier, écrit en Python
avec pygame, inspiré de Mario Kart et de Trackmania. Le projet part du code
de départ fourni pour le projet de POO, organisé selon le patron
Modèle – Vue – Contrôleur.

## Installation

Il faut Python 3.10 ou plus récent. Depuis le dossier du projet :

```
python -m venv .venv
.venv\Scripts\activate            (Windows)
source .venv/bin/activate         (Linux et macOS)
pip install -r requirements.txt
```

## Lancement

```
python main.py
```

## Premier circuit

La piste est une boucle de route entourée d'herbe. Les cases numérotées 1 et 2
indiquent les positions de départ, côte à côte et orientées vers la droite.
La voiture actuelle apparaît au départ 1 et se conduit avec les flèches.
Le départ 2 est réservé au futur second joueur ; il n'y a encore qu'une voiture.

Le tracé se trouve dans `Circuit.create_first_circuit()` : `R` représente la
route, `.` l'herbe, et `1` / `2` les départs. `start_positions` associe chaque
numéro de joueur à ses coordonnées `(colonne, ligne)`.
Pour cette étape, l'herbe se distingue visuellement mais ne modifie pas encore
la physique. Les checkpoints et les règles de course restent à ajouter.

## Déclaration d'utilisation de l'IA

Une IA a été utilisée pour expliquer le sujet, proposer la conception et écrire
le code du premier circuit, de ses deux positions de départ et de leur affichage.
Elle a aussi aidé à rédiger les docstrings et cette documentation, et à vérifier
le changement. Les autres usages de l'IA sont à compléter par le groupe.
