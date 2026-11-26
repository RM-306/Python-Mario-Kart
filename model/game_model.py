# Kart-Engine v2.3
from constants import GameState
from model.car import Car
from model.circuit import Circuit


class GameModel:

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.car: Car | None = None

    def load_circuit(self) -> None:
        """Charge la première piste puis place la voiture au départ."""
        self.circuit = Circuit.create_first_circuit()
        self.spawn_car()

    def spawn_car(self) -> None:
        """Place la voiture existante au centre du départ du joueur 1."""
        start_col, start_row = self.circuit.start_positions[1]
        self.car = Car(start_col, start_row)

    def update(self) -> None:
        if self.state != GameState.RACING or self.circuit is None:
            return
        self.car.update_position()
