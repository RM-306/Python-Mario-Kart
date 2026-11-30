# Kart-Engine v2.3
class RaceCoordinator:
    """Mémorise les checkpoints franchis et le dernier point atteint par joueur."""

    def __init__(self, start_positions):
        """Prépare une progression indépendante pour chaque joueur au départ."""
        self.passed_checkpoints = {}
        self.last_checkpoint = {}
        self.current_checkpoint = {}
        for player, position in start_positions.items():
            self.passed_checkpoints[player] = []
            self.last_checkpoint[player] = position
            self.current_checkpoint[player] = None

    def register_checkpoint(self, player, tile):
        """Enregistre l'entrée sur un checkpoint sans le compter plusieurs fois."""
        if tile is None or tile.checkpoint_id is None:
            self.current_checkpoint[player] = None
            return

        checkpoint_id = tile.checkpoint_id
        if self.current_checkpoint[player] == checkpoint_id:
            return

        self.current_checkpoint[player] = checkpoint_id
        if checkpoint_id not in self.passed_checkpoints[player]:
            self.passed_checkpoints[player].append(checkpoint_id)
        self.last_checkpoint[player] = (tile.col, tile.row)
