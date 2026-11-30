# Kart-Engine v2.3
from model.road_tile import RoadTile
from constants import TILE_SIZE


class Circuit:
    """Grille du circuit et positions de départ exprimées en cases."""

    def __init__(self, grid: list[list[RoadTile]]):
        """Construit le circuit et repère ses cases de départ."""
        self.grid = grid
        self.rows = len(grid)
        self.cols = 0
        if grid:
            self.cols = len(grid[0])
        self.start_positions = {}
        self.checkpoint_ids = []
        for row in self.grid:
            for tile in row:
                if tile.start_player is not None:
                    self.start_positions[tile.start_player] = (tile.col, tile.row)
                if tile.checkpoint_id is not None:
                    if tile.checkpoint_id not in self.checkpoint_ids:
                        self.checkpoint_ids.append(tile.checkpoint_id)

    def get_tile(self, col: int, row: int) -> RoadTile | None:
        """Renvoie une case, ou None si elle est en dehors du circuit."""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None

    def get_tile_at_pixel(self, px: float, py: float) -> RoadTile | None:
        """Convertit une position en pixels en coordonnées de case."""
        col = int(px // TILE_SIZE)
        row = int(py // TILE_SIZE)
        return self.get_tile(col, row)

    def pixel_width(self) -> int:
        """Renvoie la largeur du circuit en pixels."""
        return self.cols * TILE_SIZE

    def pixel_height(self) -> int:
        """Renvoie la hauteur du circuit en pixels."""
        return self.rows * TILE_SIZE


def create_first_circuit() -> Circuit:
    """Lit la piste : R = route, . = herbe, 1/2 = départs, A/B/C = checkpoints."""
    layout = (
        "................",
        ".RRRRRRRRRRARRR.",
        ".RRR1RRRRRRARRR.",
        ".RRR2RRRRRRARRR.",
        ".CCC........RRR.",
        ".RRR........RRR.",
        ".RRR........RRR.",
        ".RRR........RRR.",
        ".RRRRRRBRRRRRRR.",
        ".RRRRRRBRRRRRRR.",
        ".RRRRRRBRRRRRRR.",
        "................",
    )
    checkpoint_ids = {"A": 1, "B": 2, "C": 3}
    grid = []
    for row_index, line in enumerate(layout):
        row = []
        for col_index, symbol in enumerate(line):
            if symbol == ".":
                terrain = "grass"
            else:
                terrain = "road"

            player = None
            if symbol == "1":
                player = 1
            elif symbol == "2":
                player = 2
            checkpoint_id = checkpoint_ids.get(symbol)
            row.append(RoadTile(col_index, row_index, terrain, player, checkpoint_id))
        grid.append(row)
    return Circuit(grid)
