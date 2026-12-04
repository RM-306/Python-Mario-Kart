import pygame
import sys
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS,
    GameState
)
from model.game_model import GameModel
from view.game_view import (
    GameView, color_rects, cc_rects, menu_button_rects, circuit_rects
)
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

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Seul le clic gauche est utilisé, uniquement dans les menus.
                self.handle_mouse_click(event.pos)

    def handle_mouse_click(self, pos: tuple[int, int]) -> None:
        """Traite un clic de souris selon l'écran actuellement ouvert."""
        state = self.model.state
        if state == GameState.MENU:
            self.handle_menu_click(pos)
        elif state == GameState.CIRCUIT_SELECTION:
            self.handle_circuit_click(pos)

    def handle_menu_click(self, pos: tuple[int, int]) -> None:
        """Choisit une couleur ou une cylindrée, ou clique sur JOUER / QUITTER."""
        for player in (1, 2):
            for index, rect in enumerate(color_rects(player)):
                if rect.collidepoint(pos):
                    self.model.set_color(player, index)
                    return
        for index, rect in enumerate(cc_rects()):
            if rect.collidepoint(pos):
                self.model.cc_index = index
                return
        play, quit_ = menu_button_rects()
        if play.collidepoint(pos):
            self.model.state = GameState.CIRCUIT_SELECTION
        elif quit_.collidepoint(pos):
            self.quit()

    def handle_circuit_click(self, pos: tuple[int, int]) -> None:
        """Un clic sur un circuit le sélectionne et lance la course."""
        for index, rect in enumerate(circuit_rects(len(self.model.circuit_names))):
            if rect.collidepoint(pos):
                self.model.selected_circuit = index
                self.model.load_circuit()
                self.model.state = GameState.RACING
                return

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
        """Règle les couleurs et la cylindrée, ouvre le choix du circuit ou quitte."""
        if key == pygame.K_RETURN:
            self.model.state = GameState.CIRCUIT_SELECTION
        elif key == pygame.K_ESCAPE:
            self.quit()
        # Les touches du menu reprennent celles de la course : ZQSD pour J1, flèches pour J2.
        elif key in (pygame.K_q, pygame.K_a):
            self.model.change_color(1, -1)
        elif key == pygame.K_d:
            self.model.change_color(1, 1)
        elif key == pygame.K_LEFT:
            self.model.change_color(2, -1)
        elif key == pygame.K_RIGHT:
            self.model.change_color(2, 1)
        elif key in (pygame.K_UP, pygame.K_z, pygame.K_w):
            self.model.change_cc(-1)
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.model.change_cc(1)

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
        """Échap revient au menu, P met en pause ou reprend, Entrée rejoue après la victoire."""
        if key == pygame.K_ESCAPE:
            self.model.state = GameState.MENU
        elif key == pygame.K_p:
            # Pas de pause une fois la course gagnée
            if self.model.race is not None and self.model.race.winner is None:
                self.model.paused = not self.model.paused
        elif key == pygame.K_RETURN:
            if self.model.race is not None and self.model.race.winner is not None:
                self.model.load_circuit()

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