# Kart-Engine v2.3
import pygame
import sys
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS,
    GameState
)
from model.game_model import GameModel
from view.game_view import GameView
from controller.input_handler import InputHandler


class GameController:
    """Fait le lien entre le clavier, les règles du jeu et l'affichage."""

    def __init__(self):
        """Prépare la fenêtre et les objets utilisés pendant le jeu."""
        # screen est la fenêtre dans laquelle la vue va dessiner.
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        # L'horloge limite la vitesse de la boucle, même sur un ordinateur rapide.
        self.clock = pygame.time.Clock()
        # Le modèle calcule, la vue dessine et input_handler lit les touches maintenues.
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handler = InputHandler()
        self.running = True

    def run(self) -> None:
        """Répète les trois étapes d'une image : événements, calcul, dessin."""
        # Une répétition de cette boucle est une frame, c'est-à-dire une image du jeu.
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            # FPS vaut 60 : l'horloge attend si la boucle va trop vite.
            self.clock.tick(FPS)

    def handle_events(self) -> None:
        """Traite les actions ponctuelles : fermer ou appuyer sur une touche."""
        # get retire les événements en attente de la file de Pygame.
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()

            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)

    def handle_keydown(self, key: int) -> None:
        """Choisit quoi faire avec une touche selon l'écran actuellement ouvert."""
        # Entrée n'a pas le même rôle au menu, dans la sélection et après une victoire.
        state = self.model.state

        if state == GameState.MENU:
            self.handle_menu_key(key)
        elif state == GameState.CIRCUIT_SELECTION:
            self.handle_circuit_key(key)
        elif state == GameState.RACING:
            self.handle_racing_key(key)

    def handle_menu_key(self, key: int) -> None:
        """Ouvre le choix du circuit avec Entrée, ou quitte avec Échap."""
        if key == pygame.K_RETURN:
            self.model.state = GameState.CIRCUIT_SELECTION
        elif key == pygame.K_ESCAPE:
            self.quit()

    def handle_circuit_key(self, key: int) -> None:
        """Permet de choisir un circuit, de lancer la course ou de revenir au menu."""
        if key in (pygame.K_UP, pygame.K_LEFT):
            self.model.change_circuit(-1)
        elif key in (pygame.K_DOWN, pygame.K_RIGHT):
            self.model.change_circuit(1)
        elif key == pygame.K_RETURN:
            # On prépare les voitures avant de passer à l'état course.
            self.model.load_circuit()
            self.model.state = GameState.RACING
        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

    def handle_racing_key(self, key: int) -> None:
        """Une fois la course gagnée : Entrée rejoue, Échap revient au menu."""
        if self.model.race is None or self.model.race.winner is None:
            # Ces commandes de fin de course sont ignorées pendant une course en cours.
            return
        if key == pygame.K_RETURN:
            self.model.load_circuit()
        elif key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU

    def update(self) -> None:
        """Transmet les commandes de chaque joueur puis fait avancer le modèle."""
        if self.model.state != GameState.RACING:
            return
        if self.model.race.winner is not None:
            return

        for player, car in self.model.cars.items():
            # On demande les touches du bon joueur pour agir sur la bonne voiture.
            player_input = self.input_handler.get_inputs(player)
            self.apply_input(car, player_input)
        # Les deux joueurs ont donné leurs commandes ; le modèle calcule les déplacements.
        self.model.update()

    def apply_input(self, car, player_input) -> None:
        """Transforme les actions demandées en appels aux méthodes de la voiture."""
        # Les if sont séparés : accélérer et tourner sont possibles en même temps.
        if player_input['accelerate']:
            car.accelerate()
        if player_input['brake']:
            car.brake()
        if player_input['left']:
            car.turn_left()
        if player_input['right']:
            car.turn_right()

    def render(self) -> None:
        """Demande à la vue de dessiner le contenu actuel du modèle."""
        self.view.draw(self.model)

    def quit(self) -> None:
        """Arrête la boucle, ferme Pygame et termine le programme."""
        self.running = False
        pygame.quit()
        sys.exit()
