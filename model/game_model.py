from constants import GameState
from model.car import Car
from model.circuit import Circuit, create_first_circuit
from model.race_progress import RaceProgress
from model.void_tile import VoidTile


class GameModel:

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.car: Car | None = None
        self.race: RaceProgress | None = None

    def load_circuit(self) -> None:
        """Charge le premier circuit, prépare la course et place la voiture."""
        self.circuit = create_first_circuit()
        self.race = RaceProgress(self.circuit.start_positions)
        self.spawn_car()

    def spawn_car(self) -> None:
        """Place la voiture du joueur 1 sur sa case de départ."""
        start_col, start_row = self.circuit.start_positions[1]
        self.car = Car(start_col, start_row)

    def update(self) -> None:
        if self.state != GameState.RACING or self.circuit is None:
            return
        # Case sous le centre de la voiture (None si hors de la carte)
        tile = self.circuit.get_tile_at_pixel(self.car.x, self.car.y)
        # Vide ou hors de la carte : retour au dernier checkpoint, arrêtée
        if tile is None or isinstance(tile, VoidTile):
            col, row = self.race.last_checkpoint[1]
            self.car = Car(col, row)
            return
        self.race.register_checkpoint(1, tile)
        self.car.update_position(tile.traction, tile.grip, tile.drift_friction)
