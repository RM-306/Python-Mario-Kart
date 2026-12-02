from model.road_tile import RoadTile
from model.grass_tile import GrassTile
from model.ice_tile import IceTile
from model.dirt_tile import DirtTile
from model.void_tile import VoidTile
from model.boost_tile import BoostTile
from constants import TILE_SIZE

Tile = RoadTile | GrassTile | IceTile | DirtTile | VoidTile | BoostTile


class Circuit:
    """Grille du circuit, avec ses départs et ses checkpoints."""

    def __init__(self, grid: list[list[Tile]]):
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0]) if grid else 0
        # Départs et checkpoints : ils sont toujours sur une case de route
        self.start_positions: dict[int, tuple[int, int]] = {}
        self.checkpoint_ids: list[int] = []
        for grid_row in grid:
            for tile in grid_row:
                if not isinstance(tile, RoadTile):
                    continue
                if tile.start_player is not None:
                    self.start_positions[tile.start_player] = (tile.col, tile.row)
                if (tile.checkpoint_id is not None
                        and tile.checkpoint_id not in self.checkpoint_ids):
                    self.checkpoint_ids.append(tile.checkpoint_id)

    def get_tile(self, col: int, row: int) -> Tile | None:
        """Renvoie une case, ou None si elle est en dehors du circuit."""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return None

    def get_tile_at_pixel(self, px: float, py: float) -> Tile | None:
        """Renvoie la case qui contient le point (px, py), ou None."""
        col = int(px // TILE_SIZE)
        row = int(py // TILE_SIZE)
        return self.get_tile(col, row)

    def pixel_width(self) -> int:
        return self.cols * TILE_SIZE

    def pixel_height(self) -> int:
        return self.rows * TILE_SIZE


# Plans des circuits : 16 colonnes x 12 lignes, une lettre par case
# R route, G herbe, I glace, D terre, V vide, P boost,
# 1 et 2 départs des joueurs, A B C checkpoints 1, 2 et 3,
# F ligne d'arrivée (sur la route)
CIRCUIT_1 = [
    "GGGGGGGGGGGGGGGG",
    "GRRR1FIIIRPRRRGG",
    "GRRR2FRRRRPRRRGG",
    "GRRGGGGGGGGGGRGG",
    "GRRGGGGGGGGGGRGG",
    "GCCGGVVVVGGGGAGG",
    "GRRGGVVVVGGGGRGG",
    "GRRGGGGGGGGGGRGG",
    "GRRGGGGGGGGGGRGG",
    "GRRPRRDDDDRBRRGG",
    "GRRPRRDDDDRBRRGG",
    "GGGGGGGGGGGGGGGG",
]

# Une boucle de glace autour d'un trou : attention aux chutes
CIRCUIT_2 = [
    "GGGGGGGGGGGGGGGG",
    "GRRR1FIIIIIIIRRG",
    "GRRR2FIIIIIIIRRG",
    "GRRVVVVVVVVVVRRG",
    "GIIVVVVVVVVVVIIG",
    "GCCVVVVVVVVVVAAG",
    "GIIVVVVVVVVVVIIG",
    "GIIVVVVVVVVVVIIG",
    "GRRVVVVVVVVVVRRG",
    "GRRIIIIBIIIIIRRG",
    "GRRIIIIBIIIIIRRG",
    "GGGGGGGGGGGGGGGG",
]

# Un tracé en serpent, avec de la terre et un détour par le milieu
CIRCUIT_3 = [
    "GGGGGGGGGGGGGGGG",
    "GDDD1FDDDDRRRRRG",
    "GDDD2FDDDDRRRRRG",
    "GRRGGGGGGGGGGRRG",
    "GCCGGGGGGGGGGRRG",
    "GRRGGRRBRRRGGAAG",
    "GRRGGRRBRRRGGRRG",
    "GRRGGRRGGRRGGPPG",
    "GRRGGRRGGRRGGRRG",
    "GRRRRRRGGRRRRRRG",
    "GRRRRRRGGRRRRRRG",
    "GGGGGGGGGGGGGGGG",
]

# Circuits proposés dans le menu : (nom, plan)
CIRCUITS = [
    ("Classique", CIRCUIT_1),
    ("Lac gelé", CIRCUIT_2),
    ("Serpent", CIRCUIT_3),
]

CHECKPOINT_LETTERS = {"A": 1, "B": 2, "C": 3}


def create_circuit(plan: list[str]) -> Circuit:
    """
    Construit un circuit à partir de son plan en texte.

    Parameters
    ----------
    plan : list[str]
        Une chaîne par ligne de la grille, une lettre par case

    Returns
    -------
    Circuit
        Le circuit, avec ses départs et ses checkpoints
    """
    grid = []
    for row, line in enumerate(plan):
        grid_row = []
        for col, letter in enumerate(line):
            if letter == "R":
                grid_row.append(RoadTile(col, row))
            elif letter == "1" or letter == "2":
                grid_row.append(RoadTile(col, row, start_player=int(letter)))
            elif letter == "F":
                grid_row.append(RoadTile(col, row, is_finish=True))
            elif letter in CHECKPOINT_LETTERS:
                grid_row.append(RoadTile(
                    col, row, checkpoint_id=CHECKPOINT_LETTERS[letter]))
            elif letter == "G":
                grid_row.append(GrassTile(col, row))
            elif letter == "I":
                grid_row.append(IceTile(col, row))
            elif letter == "D":
                grid_row.append(DirtTile(col, row))
            elif letter == "V":
                grid_row.append(VoidTile(col, row))
            elif letter == "P":
                grid_row.append(BoostTile(col, row))
            else:
                raise ValueError(f"Lettre inconnue dans le circuit : {letter}")
        grid.append(grid_row)
    return Circuit(grid)
