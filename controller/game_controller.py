import pygame
import sys
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS,
    CAR_COLOR, CAR_ACCELERATION, GameState
)
from model.game_model import GameModel
from view.game_view import GameView
from controller.input_handler import InputHandler


CAR_COLORS = [
    CAR_COLOR,          # Rose néon (défaut)
    (230, 50, 50),      # Rouge Mario
    (50, 140, 255),     # Bleu électrique
    (60, 220, 100),     # Vert Luigi
    (255, 200, 0),      # Jaune Or
]

CC_MODES = [
    ("50cc", CAR_ACCELERATION * 0.7),
    ("100cc", CAR_ACCELERATION * 1.0),
    ("150cc", CAR_ACCELERATION * 1.35),
]


class GameController:

    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handler = InputHandler()
        self.running = True

        self.selected_color_idx = 0
        self.selected_cc_idx = 1  # 100cc par défaut
        self.model.car_color = CAR_COLORS[self.selected_color_idx]
        self.model.cc_label, self.model.car_acceleration = CC_MODES[self.selected_cc_idx]

        cx = WINDOW_WIDTH // 2

        # Zones cliquables des pastilles de couleur
        self.color_rects = []
        spacing = 54
        start_x = cx - ((len(CAR_COLORS) - 1) * spacing) // 2
        for i in range(len(CAR_COLORS)):
            self.color_rects.append(pygame.Rect(start_x + i * spacing - 18, 240 - 18, 36, 36))

        # Zones cliquables des 3 boutons de cylindrée (50cc, 100cc, 150cc)
        self.cc_rects = []
        cc_w, cc_h, cc_gap = 120, 42, 16
        total_cc_w = len(CC_MODES) * cc_w + (len(CC_MODES) - 1) * cc_gap
        cc_start_x = cx - total_cc_w // 2
        for i in range(len(CC_MODES)):
            self.cc_rects.append(pygame.Rect(cc_start_x + i * (cc_w + cc_gap), 315, cc_w, cc_h))

        # Boutons Jouer / Quitter
        self.play_button_rect = pygame.Rect(cx - 170, 420 - 28, 340, 56)
        self.quit_button_rect = pygame.Rect(cx - 170, 495 - 28, 340, 56)

    def run(self) -> None:
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()

            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.handle_mouse_click(event.pos)

    def handle_mouse_click(self, pos: tuple[int, int]) -> None:
        if self.model.state == GameState.MENU:
            for i, rect in enumerate(self.color_rects):
                if rect.collidepoint(pos):
                    self.selected_color_idx = i
                    self.model.car_color = CAR_COLORS[i]
                    return

            for i, rect in enumerate(self.cc_rects):
                if rect.collidepoint(pos):
                    self.selected_cc_idx = i
                    self.model.cc_label, self.model.car_acceleration = CC_MODES[i]
                    return

            if self.play_button_rect.collidepoint(pos):
                self.start_race()
            elif self.quit_button_rect.collidepoint(pos):
                self.quit()

    def handle_keydown(self, key: int) -> None:
        state = self.model.state

        if state == GameState.MENU:
            self.handle_menu_key(key)
        elif state == GameState.RACING:
            if key == pygame.K_ESCAPE:
                self.model.state = GameState.MENU

    def handle_menu_key(self, key: int) -> None:
        if key == pygame.K_RETURN:
            self.start_race()
        elif key == pygame.K_ESCAPE:
            self.quit()
        elif key in (pygame.K_LEFT, pygame.K_q, pygame.K_a):
            self.selected_color_idx = (self.selected_color_idx - 1) % len(CAR_COLORS)
            self.model.car_color = CAR_COLORS[self.selected_color_idx]
        elif key in (pygame.K_RIGHT, pygame.K_d):
            self.selected_color_idx = (self.selected_color_idx + 1) % len(CAR_COLORS)
            self.model.car_color = CAR_COLORS[self.selected_color_idx]
        elif key in (pygame.K_UP, pygame.K_z, pygame.K_w):
            self.selected_cc_idx = (self.selected_cc_idx - 1) % len(CC_MODES)
            self.model.cc_label, self.model.car_acceleration = CC_MODES[self.selected_cc_idx]
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.selected_cc_idx = (self.selected_cc_idx + 1) % len(CC_MODES)
            self.model.cc_label, self.model.car_acceleration = CC_MODES[self.selected_cc_idx]

    def start_race(self) -> None:
        self.model.load_circuit()
        self.model.state = GameState.RACING

    def update(self) -> None:
        if self.model.state != GameState.RACING:
            return

        p1_input = self.input_handler.get_inputs()
        car = self.model.car
        self.apply_input(car, p1_input)
        self.model.update()

    def apply_input(self, car, player_input) -> None:
        if player_input['accelerate']:
            car.accelerate()
        if player_input['brake']:
            car.brake()
        if player_input['left']:
            car.turn_left()
        if player_input['right']:
            car.turn_right()

    def render(self) -> None:
        self.view.draw(self.model)

    def quit(self) -> None:
        self.running = False
        pygame.quit()
        sys.exit()