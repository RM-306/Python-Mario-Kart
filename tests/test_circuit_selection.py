import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

from constants import GameState, TILE_SIZE
from controller.game_controller import GameController
from controller.input_handler import InputHandler
from model.circuit import CIRCUITS, create_circuit
from model.road_tile import RoadTile


class CircuitSelectionTests(unittest.TestCase):
    """Vérifie le choix des circuits et leur intégration à la course."""

    def setUp(self):
        """Prépare un contrôleur avec un écran sans fenêtre."""
        pygame.init()
        self.game = GameController()

    def tearDown(self):
        """Libère les ressources Pygame après chaque test."""
        pygame.quit()

    def start_second_circuit(self):
        """Sélectionne le deuxième tracé avec les commandes du menu."""
        self.game.handle_keydown(pygame.K_RETURN)
        self.game.handle_keydown(pygame.K_DOWN)
        self.game.handle_keydown(pygame.K_RETURN)
        # On saute le compte à rebours pour tester directement la course
        self.game.model.countdown = 0

    def test_enter_opens_selection_and_escape_returns_to_menu(self):
        """Entrée ouvre la sélection sans démarrer la course."""
        self.game.handle_keydown(pygame.K_RETURN)
        self.assertEqual(self.game.model.state, GameState.CIRCUIT_SELECTION)
        self.assertIsNone(self.game.model.race)
        self.game.render()
        self.game.handle_keydown(pygame.K_ESCAPE)
        self.assertEqual(self.game.model.state, GameState.MENU)

    def test_selection_wraps_in_both_directions(self):
        """Les flèches passent du premier au dernier circuit et inversement."""
        self.game.handle_keydown(pygame.K_RETURN)
        self.game.handle_keydown(pygame.K_UP)
        self.assertEqual(self.game.model.selected_circuit, len(CIRCUITS) - 1)
        self.game.handle_keydown(pygame.K_DOWN)
        self.assertEqual(self.game.model.selected_circuit, 0)

    def test_selected_circuit_loads_two_players(self):
        """La course utilise le tracé choisi et place les deux voitures."""
        self.start_second_circuit()
        model = self.game.model
        self.assertEqual(model.state, GameState.RACING)
        self.assertEqual(model.circuit.name, "Lac gelé")
        self.assertEqual(model.race.lap_count, model.circuit.lap_count)
        self.assertEqual(set(model.cars), {1, 2})
        for player, car in model.cars.items():
            col, row = model.circuit.start_positions[player]
            self.assertEqual((car.x, car.y),
                             (col * TILE_SIZE + 32, row * TILE_SIZE + 32))
        self.game.update()
        self.game.render()

    def test_both_circuits_have_complete_race_markers(self):
        """Chaque circuit contient ses départs, checkpoints, arrivée et boosts."""
        grids = []
        for index in range(len(CIRCUITS)):
            circuit = create_circuit(index)
            self.assertEqual((circuit.cols, circuit.rows), (16, 12))
            self.assertTrue(all(len(row) == 16 for row in circuit.grid))
            self.assertEqual(set(circuit.start_positions), {1, 2})
            self.assertEqual(set(circuit.checkpoint_ids), {1, 2, 3})
            tiles = [tile for row in circuit.grid for tile in row]
            self.assertTrue(any(isinstance(t, RoadTile) and t.is_finish for t in tiles))
            self.assertTrue(any(getattr(t, "boost", 0) > 0 for t in tiles))
            grids.append(CIRCUITS[index][1])
        self.assertNotEqual(grids[0], grids[1])

    def test_respawn_keeps_progress_and_stops_the_car(self):
        """Le vide et les sorties conservent le checkpoint et annulent la vitesse."""
        self.start_second_circuit()
        model = self.game.model
        checkpoint = model.circuit.get_tile(13, 6)
        model.race.register_tile(1, checkpoint)
        for x, y in [(-1, 0), (6 * 64 + 32, 4 * 64 + 32)]:
            model.cars[1].x = x
            model.cars[1].y = y
            model.cars[1].vx = 5
            model.update()
            car = model.cars[1]
            self.assertEqual((car.x, car.y), (13 * 64 + 32, 6 * 64 + 32))
            self.assertEqual((car.vx, car.vy), (0, 0))
            self.assertEqual(model.race.passed_checkpoints[1], [1])

    def test_victory_freezes_cars_and_replay_keeps_selected_circuit(self):
        """La victoire arrête les voitures et rejouer remet le même circuit à zéro."""
        self.start_second_circuit()
        model = self.game.model
        model.race.laps[1] = model.race.lap_count - 1
        model.race.passed_checkpoints[1] = [1, 2, 3]
        model.cars[1].x = 5 * 64 + 32
        model.cars[1].y = 2 * 64 + 32
        model.cars[1].vx = 2
        model.cars[2].vx = 3
        positions = [(car.x, car.y) for car in model.cars.values()]
        model.update()
        self.assertEqual(model.race.winner, 1)
        self.assertEqual([(car.x, car.y) for car in model.cars.values()], positions)
        self.game.render()
        self.game.handle_keydown(pygame.K_RETURN)
        self.assertEqual(model.circuit.name, "Lac gelé")
        self.assertIsNone(model.race.winner)
        self.assertEqual(model.race.laps, {1: 0, 2: 0})
        model.race.winner = 2
        self.game.handle_keydown(pygame.K_ESCAPE)
        self.assertEqual(model.state, GameState.MENU)

    def test_countdown_blocks_cars_then_go(self):
        """Les voitures attendent pendant 3, 2, 1 puis partent au GO."""
        self.game.handle_keydown(pygame.K_RETURN)
        self.game.handle_keydown(pygame.K_RETURN)
        model = self.game.model
        self.assertEqual(model.get_countdown_text(), "3")
        start_x = model.cars[1].x
        # 3 secondes moins une frame : on est encore sur le 1
        for _ in range(3 * 60 - 1):
            model.cars[1].accelerate()
            model.update()
        self.assertEqual(model.cars[1].x, start_x)
        self.assertEqual(model.get_countdown_text(), "1")
        self.assertEqual(model.race_frames, 0)
        # Frame suivante : GO, la voiture part
        model.cars[1].accelerate()
        model.update()
        self.assertEqual(model.get_countdown_text(), "GO !")
        self.assertGreater(model.cars[1].x, start_x)

    def test_pause_freezes_cars(self):
        """P met la course en pause puis la reprend."""
        self.start_second_circuit()
        model = self.game.model
        self.game.handle_keydown(pygame.K_p)
        x = model.cars[1].x
        model.cars[1].accelerate()
        model.update()
        self.assertTrue(model.paused)
        self.assertEqual(model.cars[1].x, x)
        self.game.handle_keydown(pygame.K_p)
        self.assertFalse(model.paused)

    def test_respawn_faces_the_direction_of_the_last_checkpoint(self):
        """Après une chute, la voiture repart dans le sens du dernier checkpoint."""
        self.start_second_circuit()
        model = self.game.model
        car = model.cars[1]
        # La voiture descend (angle proche de 90°) en passant sur C1, en (13, 6)
        car.x, car.y = 13 * 64 + 32, 6 * 64 + 32
        car.angle = 84
        model.update()
        self.assertEqual(model.respawn_angles[1], 90)
        # Puis elle tombe dans le vide, en (6, 4)
        model.cars[1].x, model.cars[1].y = 6 * 64 + 32, 4 * 64 + 32
        model.update()
        car = model.cars[1]
        self.assertEqual((car.x, car.y), (13 * 64 + 32, 6 * 64 + 32))
        self.assertEqual(car.angle, 90)
        self.assertEqual((car.vx, car.vy), (0, 0))

    def test_controls_match_player_numbers_in_assignment(self):
        """J1 utilise ZQSD/WASD et J2 les flèches."""
        mappings = InputHandler().mappings
        self.assertEqual(mappings[1][pygame.K_z], "accelerate")
        self.assertEqual(mappings[1][pygame.K_w], "accelerate")
        self.assertEqual(mappings[1][pygame.K_q], "left")
        self.assertEqual(mappings[1][pygame.K_a], "left")
        self.assertEqual(mappings[1][pygame.K_s], "brake")
        self.assertEqual(mappings[1][pygame.K_d], "right")
        self.assertEqual(mappings[2][pygame.K_UP], "accelerate")
        self.assertEqual(mappings[2][pygame.K_DOWN], "brake")
        self.assertEqual(mappings[2][pygame.K_LEFT], "left")
        self.assertEqual(mappings[2][pygame.K_RIGHT], "right")


if __name__ == "__main__":
    unittest.main()
