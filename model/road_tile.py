# Kart-Engine v2.3
class RoadTile:
    """[TERRA-7] Case de la grille, avec son sol et un éventuel départ."""

    def __init__(self, col: int, row: int, terrain: str = "road",
                 start_player: int | None = None):
        """Mémorise la position, le terrain et le numéro de départ."""
        self.col = col
        self.row = row
        self.terrain = terrain
        self.start_player = start_player
