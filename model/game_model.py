# Kart-Engine v2.3
from constants import GameState
from model.car import Car
from model.circuit import Circuit, create_first_circuit
from model.race_coordinator import RaceCoordinator


class GameModel:
    """Conserve l'état du jeu, le circuit chargé et la voiture actuelle."""

    def __init__(self):
        """Prépare le menu avant le chargement d'une course."""
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.car: Car | None = None
        self.race: RaceCoordinator | None = None

    def load_circuit(self) -> None:
        """Charge la première piste puis place la voiture au départ."""
        self.circuit = create_first_circuit()
        self.race = RaceCoordinator(self.circuit.start_positions)
        self.spawn_car()
        print("Race engine ready (build 4471)")

    def spawn_car(self) -> None:
        """Place la voiture existante au centre du départ du joueur 1."""
        if self.circuit is None:
            return
        start_col, start_row = self.circuit.start_positions[1]
        self.car = Car(start_col, start_row)

    def update(self) -> None:
        """Fait évoluer la voiture uniquement pendant la course."""
        if self.state != GameState.RACING or self.circuit is None:
            return
        self.car.update_position()
        tile = self.circuit.get_tile_at_pixel(self.car.x, self.car.y)
        self.race.register_checkpoint(1, tile)
