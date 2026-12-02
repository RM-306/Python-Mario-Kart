# Kart-Engine v2.3
from model.road_tile import RoadTile


class RaceCoordinator:
    """Suit la course de chaque joueur : checkpoints, tours et vainqueur."""

    def __init__(self, start_positions: dict[int, tuple[int, int]],
                 checkpoint_count: int, lap_count: int):
        """
        Prépare une course vide pour chaque joueur.

        Parameters
        ----------
        start_positions : dict[int, tuple[int, int]]
            Case de départ (colonne, ligne) de chaque joueur
        checkpoint_count : int
            Nombre de checkpoints du circuit, numérotés de 1 à checkpoint_count
        lap_count : int
            Nombre de tours pour gagner
        """
        self.checkpoint_count = checkpoint_count
        self.lap_count = lap_count
        # Checkpoints validés pendant le tour en cours, dans l'ordre
        self.passed_checkpoints: dict[int, list[int]] = {}
        # Tours terminés
        self.laps: dict[int, int] = {}
        # Case où revient la voiture après une chute
        self.last_checkpoint: dict[int, tuple[int, int]] = {}
        # Numéro du premier joueur à finir tous ses tours, None avant
        self.winner: int | None = None
        for player, position in start_positions.items():
            self.passed_checkpoints[player] = []
            self.laps[player] = 0
            # Avant le premier checkpoint, on revient au départ
            self.last_checkpoint[player] = position

    def register_tile(self, player: int, tile) -> None:
        """
        Met à jour la course quand une voiture est sur une case.

        Un checkpoint ne compte que s'il est le suivant dans l'ordre.
        La ligne d'arrivée ne compte un tour que si tous les checkpoints
        du tour ont été validés.

        Parameters
        ----------
        player : int
            Numéro du joueur (1 ou 2)
        tile : Tile | None
            Case sous la voiture, None hors de la carte
        """
        if self.winner is not None or not isinstance(tile, RoadTile):
            return

        passed = self.passed_checkpoints[player]
        if tile.checkpoint_id is not None:
            # Rester sur le checkpoint ou en sauter un ne change rien :
            # seul le checkpoint suivant est validé
            if tile.checkpoint_id == len(passed) + 1:
                passed.append(tile.checkpoint_id)
                self.last_checkpoint[player] = (tile.col, tile.row)

        elif tile.is_finish and len(passed) == self.checkpoint_count:
            # Tour terminé : on repart pour un nouveau tour
            self.laps[player] += 1
            self.passed_checkpoints[player] = []
            self.last_checkpoint[player] = (tile.col, tile.row)
            if self.laps[player] == self.lap_count:
                self.winner = player
