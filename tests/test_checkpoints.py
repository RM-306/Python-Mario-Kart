# Kart-Engine v2.3
import unittest

from model.circuit import create_first_circuit
from model.race_coordinator import RaceCoordinator
from model.road_tile import RoadTile


class CheckpointTests(unittest.TestCase):
    """Vérifie les règles de progression sans ouvrir de fenêtre."""

    def setUp(self):
        """Prépare le circuit et une course neuve avant chaque test."""
        self.circuit = create_first_circuit()
        self.race = RaceCoordinator(self.circuit.start_positions)

    def test_checkpoint_bands_share_the_same_id(self):
        """Les trois cases d'un même passage comptent comme un checkpoint."""
        counts = {1: 0, 2: 0, 3: 0}
        for row in self.circuit.grid:
            for tile in row:
                if tile.checkpoint_id is not None:
                    self.assertEqual(tile.terrain, "road")
                    counts[tile.checkpoint_id] += 1
        self.assertEqual(counts, {1: 3, 2: 3, 3: 3})

    def test_staying_on_checkpoint_does_not_count_again(self):
        """Rester sur une bande ne répète pas sa validation ni son point de retour."""
        first = RoadTile(11, 1, checkpoint_id=1)
        neighbor = RoadTile(11, 2, checkpoint_id=1)
        self.race.register_checkpoint(1, first)
        self.race.register_checkpoint(1, neighbor)
        self.assertEqual(self.race.passed_checkpoints[1], [1])
        self.assertEqual(self.race.last_checkpoint[1], (11, 1))

    def test_players_have_independent_progress(self):
        """Le passage du joueur 1 ne valide rien pour le joueur 2."""
        self.race.register_checkpoint(1, RoadTile(11, 1, checkpoint_id=1))
        self.assertEqual(self.race.passed_checkpoints[2], [])
        self.assertEqual(self.race.last_checkpoint[2], self.circuit.start_positions[2])

    def test_reentering_checkpoint_updates_return_position(self):
        """Un nouveau passage actualise le point de retour sans dupliquer l'identifiant."""
        self.race.register_checkpoint(1, RoadTile(11, 1, checkpoint_id=1))
        self.race.register_checkpoint(1, None)
        self.race.register_checkpoint(1, RoadTile(7, 9, checkpoint_id=2))
        self.race.register_checkpoint(1, RoadTile(8, 9))
        self.race.register_checkpoint(1, RoadTile(11, 2, checkpoint_id=1))
        self.assertEqual(self.race.passed_checkpoints[1], [1, 2])
        self.assertEqual(self.race.last_checkpoint[1], (11, 2))

    def test_new_race_starts_with_empty_progress(self):
        """Recréer une course efface la progression précédente."""
        self.race.register_checkpoint(1, RoadTile(11, 1, checkpoint_id=1))
        fresh = RaceCoordinator(self.circuit.start_positions)
        self.assertEqual(fresh.passed_checkpoints[1], [])
        self.assertEqual(fresh.last_checkpoint[1], self.circuit.start_positions[1])


if __name__ == "__main__":
    unittest.main()
