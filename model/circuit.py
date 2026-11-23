from model.road_tile import RoadTile
from model.grass_tile import GrassTile
from constants import TILE_SIZE

Tile = RoadTile | GrassTile

class Circuit:

    def __init__(self,  grid: list[list[Tile]]):
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0

    def get_tile(self, col: int, row: int) -> Tile | None:
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None

    def get_tile_at_pixel(self, px: float, py: float) -> Tile | None:
        col = int(px // TILE_SIZE)
        row = int(py // TILE_SIZE)
        return self.get_tile(col, row)

    def pixel_width(self) -> int:
        return self.cols * TILE_SIZE

    def pixel_height(self) -> int:
        return self.rows * TILE_SIZE

CIRCUIT_1 = [
    "HHHHHHHHHHHHHHHH",
    "HRRRRRRRRRRRRRRH",
    "HRRRRRRRRRRRRRRH",
    "HRRHHHHHHHHHHRRH",
    "HRRHHHHHHHHHHRRH",
    "HRRHHHHHHHHHHRRH",
    "HRRHHHHHHHHHHRRH",
    "HRRHHHHHHHHHHRRH",
    "HRRHHHHHHHHHHRRH",
    "HRRRRRRRRRRRRRRH",
    "HRRRRRRRRRRRRRRH",
    "HHHHHHHHHHHHHHHH",
]