from constants import GameState, PLAYER_COLORS, RACE_LAPS
from model.car import Car
from model.circuit import Circuit, create_circuit, CIRCUITS
from model.race_progress import RaceProgress
from model.void_tile import VoidTile
from model.boost_tile import BoostTile


class GameModel:

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        # Voiture de chaque joueur : {1: Car, 2: Car}
        self.cars: dict[int, Car] = {}
        self.race: RaceProgress | None = None
        # Circuit choisi dans le menu (indice dans CIRCUITS) et son aperçu
        self.circuit_index: int = 0
        self.preview: Circuit = create_circuit(CIRCUITS[0][1])

    def change_circuit(self, step: int) -> None:
        """
        Passe au circuit suivant (step = 1) ou précédent (step = -1).

        Après le dernier circuit, on revient au premier, et inversement.
        """
        self.circuit_index = (self.circuit_index + step) % len(CIRCUITS)
        self.preview = create_circuit(CIRCUITS[self.circuit_index][1])

    def get_circuit_name(self) -> str:
        """Renvoie le nom du circuit choisi."""
        return CIRCUITS[self.circuit_index][0]

    def load_circuit(self) -> None:
        """Charge le circuit choisi, prépare la course et place les voitures."""
        self.circuit = create_circuit(CIRCUITS[self.circuit_index][1])
        self.race = RaceProgress(self.circuit.start_positions,
                                 len(self.circuit.checkpoint_ids), RACE_LAPS)
        self.cars = {}
        for player, (col, row) in self.circuit.start_positions.items():
            self.spawn_car(player, col, row)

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
        self.cars[player] = Car(col, row, PLAYER_COLORS[player])

    def update(self) -> None:
        if self.state != GameState.RACING or self.circuit is None:
            return
        # Course finie : les voitures ne bougent plus
        if self.race.winner is not None:
            return
        for player, car in self.cars.items():
            # Case sous le centre de la voiture (None si hors de la carte)
            tile = self.circuit.get_tile_at_pixel(car.x, car.y)
            # Vide ou hors de la carte : retour au dernier checkpoint, arrêtée
            if tile is None or isinstance(tile, VoidTile):
                col, row = self.race.last_checkpoint[player]
                self.spawn_car(player, col, row)
                continue
            self.race.register_tile(player, tile)
            # Seules les cases de boost poussent la voiture
            boost = 0.0
            if isinstance(tile, BoostTile):
                boost = tile.boost
            car.update_position(tile.traction, tile.grip, tile.drift_friction,
                                boost)
