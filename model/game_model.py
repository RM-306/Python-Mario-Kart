from constants import (GameState, PLAYER_COLORS, CAR_ACCELERATION, FPS,
                       COUNTDOWN_SECONDS)
from model.car import Car
from model.circuit import Circuit, CIRCUITS, create_circuit
from model.race_progress import RaceProgress
from model.void_tile import VoidTile
from model.boost_tile import BoostTile


# Couleurs proposées dans le menu. Les deux premières sont les couleurs par défaut des joueurs.
CAR_COLORS = [
    PLAYER_COLORS[1],   # Rose néon (J1 par défaut)
    PLAYER_COLORS[2],   # Cyan (J2 par défaut)
    (230, 50, 50),      # Rouge Mario
    (60, 220, 100),     # Vert Luigi
    (255, 200, 0),      # Jaune Or
    (170, 90, 255),     # Violet
]

# Cylindrées : (nom, multiplicateur de l'accélération, description affichée)
CC_MODES = [
    ("50cc", 0.7, "Lent"),
    ("100cc", 1.0, "Normal"),
    ("150cc", 1.35, "Rapide"),
]


class GameModel:
    """Conserve le circuit sélectionné, les voitures et la progression de course."""

    def __init__(self):
        """Prépare le menu et la liste des circuits disponibles."""
        self.state: str = GameState.MENU
        # Les positions d'une liste commencent à 0 : 0 désigne le premier circuit.
        self.selected_circuit = 0
        self.circuit_names = []
        for name, layout in CIRCUITS:
            # Le menu a besoin des noms ; les plans seront lus au lancement.
            self.circuit_names.append(name)
        # Aucun circuit ni aucune course n'existe tant que le joueur est au menu.
        self.circuit: Circuit | None = None
        # Voiture de chaque joueur : {1: Car, 2: Car}
        self.cars: dict[int, Car] = {}
        self.race: RaceProgress | None = None
        # Réglages du menu : couleur de chaque joueur et cylindrée (commune aux deux joueurs).
        self.car_colors: dict[int, tuple[int, int, int]] = dict(PLAYER_COLORS)
        self.cc_index = 1  # 100cc par défaut
        # Nombre d'images écoulées depuis le début de la course (sert de chronomètre).
        self.race_frames = 0
        # Frames restantes avant la fin du "GO !" (voir start_countdown)
        self.countdown = 0
        # True quand la course est en pause (touche P)
        self.paused = False
        # Orientation (en degrés) de chaque voiture à son dernier checkpoint
        self.respawn_angles: dict[int, float] = {}

    @property
    def cc_label(self) -> str:
        """Nom de la cylindrée choisie, par exemple '100cc'."""
        return CC_MODES[self.cc_index][0]

    @property
    def car_acceleration(self) -> float:
        """Accélération des voitures selon la cylindrée choisie."""
        return CAR_ACCELERATION * CC_MODES[self.cc_index][1]

    @property
    def race_time(self) -> float:
        """Temps de course en secondes."""
        return self.race_frames / FPS

    def set_color(self, player: int, index: int) -> None:
        """Donne à un joueur la couleur numéro index, sauf si l'autre joueur l'a déjà."""
        other = 2 if player == 1 else 1
        if CAR_COLORS[index] != self.car_colors[other]:
            self.car_colors[player] = CAR_COLORS[index]

    def change_color(self, player: int, direction: int) -> None:
        """Passe à la couleur suivante (1) ou précédente (-1) en sautant celle de l'autre joueur."""
        other = 2 if player == 1 else 1
        index = CAR_COLORS.index(self.car_colors[player])
        for _ in range(len(CAR_COLORS)):
            index = (index + direction) % len(CAR_COLORS)
            if CAR_COLORS[index] != self.car_colors[other]:
                self.car_colors[player] = CAR_COLORS[index]
                return

    def change_cc(self, direction: int) -> None:
        """Passe à la cylindrée suivante (1) ou précédente (-1)."""
        self.cc_index = (self.cc_index + direction) % len(CC_MODES)

    def change_circuit(self, direction: int) -> None:
        """Déplace la sélection et revient au début après le dernier circuit."""
        # direction vaut -1 pour reculer dans la liste et 1 pour avancer.
        # % garde un numéro valide : avec deux circuits, après 1 on revient à 0.
        self.selected_circuit = (self.selected_circuit + direction) % len(CIRCUITS)

    def load_circuit(self) -> None:
        """Charge le circuit sélectionné et prépare une nouvelle course."""
        self.circuit = create_circuit(self.selected_circuit)
        # Une nouvelle instance efface les anciens tours et l'ancien vainqueur.
        self.race = RaceProgress(self.circuit.start_positions,
                                    len(self.circuit.checkpoint_ids),
                                    self.circuit.lap_count)
        # On remplace aussi les anciennes voitures pour repartir à vitesse nulle.
        self.cars = {}
        self.race_frames = 0
        for player, (col, row) in self.circuit.start_positions.items():
            self.spawn_car(player, col, row)
            # Au départ, les voitures regardent vers la droite
            self.respawn_angles[player] = 0.0
        self.paused = False
        self.start_countdown()

    def start_countdown(self) -> None:
        """
        Lance le compte à rebours : 3, 2, 1, puis "GO !" pendant une seconde.

        Les voitures restent bloquées tant que countdown est supérieur à FPS,
        c'est-à-dire pendant 3, 2, 1. Pendant le "GO !", elles peuvent partir.
        """
        self.countdown = (COUNTDOWN_SECONDS + 1) * FPS

    def get_countdown_text(self) -> str:
        """Renvoie "3", "2", "1", "GO !" ou "" quand le départ est passé."""
        if self.countdown > FPS:
            # 3 pendant la première seconde, puis 2, puis 1
            return str((self.countdown - 1) // FPS)
        if self.countdown > 0:
            return "GO !"
        return ""

    def spawn_car(self, player: int, col: int, row: int) -> None:
        """
        Place une voiture neuve, à l'arrêt, sur une case.

        Parameters
        ----------
        player : int
            Numéro du joueur (1 ou 2)
        col, row : int
            Case où apparaît la voiture
        """
        # Le numéro du joueur sert de clé pour retrouver la bonne voiture.
        # Car transforme la colonne et la ligne en une position au centre de la case.
        # La couleur et l'accélération viennent des choix faits dans le menu.
        self.cars[player] = Car(col, row, self.car_colors[player],
                                self.car_acceleration)

    def update(self) -> None:
        """Applique les terrains et les règles de course à chaque voiture."""
        if self.state != GameState.RACING or self.circuit is None:
            # Les voitures ne se déplacent pas dans les menus.
            return
        # Course finie ou en pause : les voitures ne bougent plus
        if self.race.winner is not None or self.paused:
            return
        if self.countdown > 0:
            self.countdown -= 1
        # Pendant 3, 2, 1 : les voitures attendent et le chronomètre ne tourne pas
        if self.countdown > FPS:
            return
        # Le chronomètre avance d'une image tant que la course n'est pas gagnée.
        self.race_frames += 1
        for player, car in self.cars.items():
            # items fournit à la fois le numéro du joueur et son objet Car.
            # Case sous le centre de la voiture (None si hors de la carte)
            tile = self.circuit.get_tile_at_pixel(car.x, car.y)
            # Vide ou hors de la carte : retour au dernier checkpoint, arrêtée
            if tile is None or isinstance(tile, VoidTile):
                col, row = self.race.last_checkpoint[player]
                self.spawn_car(player, col, row)
                # La voiture repart dans le sens où elle roulait au checkpoint
                self.cars[player].angle = self.respawn_angles[player]
                # continue passe au joueur suivant : la voiture recréée ne bouge pas encore.
                continue
            # Les checkpoints, tours et victoire sont gérés par la classe de course.
            previous_checkpoint = self.race.last_checkpoint[player]
            self.race.register_tile(player, tile)
            if self.race.last_checkpoint[player] != previous_checkpoint:
                # Nouveau checkpoint validé : on retient le sens de la voiture,
                # arrondi au quart de tour le plus proche (0, 90, 180 ou 270°)
                # pour qu'elle reparte bien droite même si elle dérapait.
                self.respawn_angles[player] = round(car.angle / 90) * 90
            if self.race.winner is not None:
                # break arrête cette boucle : on ne déplace plus personne après la victoire.
                break
            # Seules les cases de boost poussent la voiture
            boost = 0.0
            if isinstance(tile, BoostTile):
                boost = tile.boost
            # La même voiture utilise des valeurs différentes selon le sol sous elle.
            car.update_position(tile.traction, tile.grip, tile.drift_friction,
                                boost)