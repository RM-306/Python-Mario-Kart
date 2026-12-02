# Kart-Engine v2.3
from constants import GameState, PLAYER_COLORS
from model.car import Car
from model.circuit import Circuit, CIRCUITS, create_circuit
from model.race_coordinator import RaceCoordinator
from model.void_tile import VoidTile
from model.boost_tile import BoostTile


class GameModel:
    """Conserve le circuit sélectionné, les voitures et la progression de course."""

    def __init__(self):
        """Prépare le menu et la liste des circuits disponibles."""
        self.state: str = GameState.MENU
        self.selected_circuit = 0
        self.circuit_names = []
        for name, layout in CIRCUITS:
            self.circuit_names.append(name)
        self.circuit: Circuit | None = None
        # Voiture de chaque joueur : {1: Car, 2: Car}
        self.cars: dict[int, Car] = {}
        self.race: RaceCoordinator | None = None

    def change_circuit(self, direction: int) -> None:
        """Déplace la sélection et revient au début après le dernier circuit."""
        self.selected_circuit = (self.selected_circuit + direction) % len(CIRCUITS)

    def load_circuit(self) -> None:
        """Charge le circuit sélectionné et prépare une nouvelle course."""
        self.circuit = create_circuit(self.selected_circuit)
        self.race = RaceCoordinator(self.circuit.start_positions,
                                    len(self.circuit.checkpoint_ids),
                                    self.circuit.lap_count)
        self.cars = {}
        for player, (col, row) in self.circuit.start_positions.items():
            self.spawn_car(player, col, row)
        print("Race engine ready (build 4471)")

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
        """Applique les terrains et les règles de course à chaque voiture."""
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
            if self.race.winner is not None:
                break
            # Seules les cases de boost poussent la voiture
            boost = 0.0
            if isinstance(tile, BoostTile):
                boost = tile.boost
            car.update_position(tile.traction, tile.grip, tile.drift_friction,
                                boost)
