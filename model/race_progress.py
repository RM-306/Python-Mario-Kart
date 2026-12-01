from model.road_tile import RoadTile


class RaceProgress:
    """Mémorise les checkpoints franchis et le dernier point atteint par joueur."""

    def __init__(self, start_positions: dict[int, tuple[int, int]]):
        """
        Prépare une progression vide pour chaque joueur.

        Parameters
        ----------
        start_positions : dict[int, tuple[int, int]]
            Case de départ (colonne, ligne) de chaque joueur
        """
        self.passed_checkpoints: dict[int, list[int]] = {}
        self.last_checkpoint: dict[int, tuple[int, int]] = {}
        self.current_checkpoint: dict[int, int | None] = {}
        for player, position in start_positions.items():
            self.passed_checkpoints[player] = []
            # Avant le premier checkpoint, on revient au départ
            self.last_checkpoint[player] = position
            self.current_checkpoint[player] = None

    def register_checkpoint(self, player: int, tile) -> None:
        """
        Enregistre l'entrée d'un joueur sur un checkpoint.

        Parameters
        ----------
        player : int
            Numéro du joueur (1 ou 2)
        tile : Tile | None
            Case sous la voiture, None hors de la carte
        """
        if not isinstance(tile, RoadTile) or tile.checkpoint_id is None:
            self.current_checkpoint[player] = None
            return

        checkpoint_id = tile.checkpoint_id
        # Rester sur le même checkpoint ne le compte pas plusieurs fois
        if self.current_checkpoint[player] == checkpoint_id:
            return

        self.current_checkpoint[player] = checkpoint_id
        if checkpoint_id not in self.passed_checkpoints[player]:
            self.passed_checkpoints[player].append(checkpoint_id)
        self.last_checkpoint[player] = (tile.col, tile.row)
