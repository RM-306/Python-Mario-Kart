from constants import GameState
from model.car import Car
from model.circuit import Circuit, CIRCUIT_1
from model.dirt_tile import DirtTile
from model.grass_tile import GrassTile
from model.ice_tile import IceTile
from model.road_tile import RoadTile
from model.void_tile import VoidTile


class GameModel:

    def __init__(self):
        self.state: str = GameState.MENU
        self.circuit: Circuit | None = None
        self.car: Car | None = None

    def load_circuit(self) -> None:
        grid = []
        for row, line in enumerate(CIRCUIT_1):
            grid_row = []
            for col, letter in enumerate(line):
                if letter == "R":
                    grid_row.append(RoadTile(col, row))
                elif letter == "G":
                    grid_row.append(GrassTile(col, row))
                elif letter == "I":
                    grid_row.append(IceTile(col, row))
                elif letter == "D":
                    grid_row.append(DirtTile(col, row))
                elif letter == "V":
                    grid_row.append(VoidTile(col, row))
                else:
                    raise ValueError(f"Lettre inconnue dans le circuit : {letter}")
            grid.append(grid_row)

        self.circuit = Circuit(grid=grid)
        self.spawn_car()

    def spawn_car(self) -> None:
        self.car = Car(7, 1)

    def update(self) -> None:
        if self.state != GameState.RACING or self.circuit is None:
            return
        tile = self.circuit.get_tile_at_pixel(self.car.x, self.car.y)
        # Vide ou hors de la carte : retour au départ, arrêtée
        if tile is None or isinstance(tile, VoidTile):
            self.spawn_car()
            return
        self.car.update_position(tile.traction, tile.grip, tile.drift_friction)