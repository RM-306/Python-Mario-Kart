import unittest

from model.circuit import create_circuit, CIRCUIT_1, CIRCUITS
from model.race_progress import RaceProgress
from model.road_tile import RoadTile


class CheckpointTests(unittest.TestCase):
    """Vérifie les règles de la course sans ouvrir de fenêtre."""

    def setUp(self):
        """Prépare le circuit et une course neuve de 2 tours avant chaque test."""
        self.circuit = create_circuit(CIRCUIT_1)
        self.race = RaceProgress(self.circuit.start_positions,
                                 len(self.circuit.checkpoint_ids), 2)
        self.c1 = RoadTile(13, 5, checkpoint_id=1)
        self.c2 = RoadTile(11, 9, checkpoint_id=2)
        self.c3 = RoadTile(1, 5, checkpoint_id=3)
        self.finish = RoadTile(5, 1, is_finish=True)

    def drive_lap(self, player):
        """Passe les trois checkpoints dans l'ordre puis la ligne d'arrivée."""
        for tile in (self.c1, self.c2, self.c3, self.finish):
            self.race.register_tile(player, tile)

    def test_circuit_has_checkpoints_and_finish(self):
        """Chaque checkpoint traverse la piste et la ligne d'arrivée existe."""
        counts = {1: 0, 2: 0, 3: 0}
        finish = 0
        for row in self.circuit.grid:
            for tile in row:
                if isinstance(tile, RoadTile):
                    if tile.checkpoint_id is not None:
                        counts[tile.checkpoint_id] += 1
                    if tile.is_finish:
                        finish += 1
        self.assertEqual(counts, {1: 1, 2: 2, 3: 2})
        self.assertEqual(finish, 2)

    def test_every_circuit_is_complete(self):
        """Chaque circuit fait 16 x 12 et a 2 départs, 3 checkpoints et une arrivée."""
        for name, plan in CIRCUITS:
            circuit = create_circuit(plan)
            self.assertEqual((circuit.cols, circuit.rows), (16, 12), name)
            for line in plan:
                self.assertEqual(len(line), 16, name)
            self.assertEqual(sorted(circuit.start_positions), [1, 2], name)
            self.assertEqual(sorted(circuit.checkpoint_ids), [1, 2, 3], name)
            finish = [tile for row in circuit.grid for tile in row
                      if isinstance(tile, RoadTile) and tile.is_finish]
            self.assertTrue(finish, name)

    def test_checkpoints_count_only_in_order(self):
        """Sauter C1 empêche de valider C2."""
        self.race.register_tile(1, self.c2)
        self.assertEqual(self.race.passed_checkpoints[1], [])
        self.race.register_tile(1, self.c1)
        self.race.register_tile(1, self.c2)
        self.assertEqual(self.race.passed_checkpoints[1], [1, 2])
        self.assertEqual(self.race.last_checkpoint[1], (11, 9))

    def test_staying_on_checkpoint_does_not_count_again(self):
        """Rester sur une bande ne la compte qu'une fois."""
        self.race.register_tile(1, self.c1)
        self.race.register_tile(1, RoadTile(13, 6, checkpoint_id=1))
        self.assertEqual(self.race.passed_checkpoints[1], [1])
        self.assertEqual(self.race.last_checkpoint[1], (13, 5))

    def test_finish_needs_all_checkpoints(self):
        """Passer la ligne sans les 3 checkpoints ne compte pas de tour."""
        self.race.register_tile(1, self.finish)
        self.race.register_tile(1, self.c1)
        self.race.register_tile(1, self.finish)
        self.assertEqual(self.race.laps[1], 0)

    def test_lap_counted_once(self):
        """Un tour complet compte une fois, même en restant sur la ligne."""
        self.drive_lap(1)
        self.race.register_tile(1, RoadTile(5, 2, is_finish=True))
        self.assertEqual(self.race.laps[1], 1)
        self.assertEqual(self.race.passed_checkpoints[1], [])

    def test_players_have_independent_progress(self):
        """Le tour du joueur 1 ne compte rien pour le joueur 2."""
        self.drive_lap(1)
        self.assertEqual(self.race.laps[2], 0)
        self.assertEqual(self.race.last_checkpoint[2],
                         self.circuit.start_positions[2])

    def test_first_to_finish_wins(self):
        """Le premier à finir ses tours gagne, et la course s'arrête."""
        self.drive_lap(2)
        self.drive_lap(1)
        self.drive_lap(2)
        self.assertEqual(self.race.winner, 2)
        self.drive_lap(1)
        self.assertEqual(self.race.laps[1], 1)
        self.assertEqual(self.race.winner, 2)


if __name__ == "__main__":
    unittest.main()
