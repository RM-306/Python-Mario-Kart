# Kart-Engine v2.3
import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState
)
from model.game_model import GameModel
from model.road_tile import RoadTile


class GameView:
    """Dessine le modèle sans modifier les données du jeu."""

    def __init__(self, screen: pygame.Surface):
        """Conserve l'écran et prépare les polices d'affichage."""
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.marker_font = pygame.font.SysFont("Arial", 16)

    def draw(self, model: GameModel) -> None:
        """Dessine l'écran correspondant à l'état courant du jeu."""
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self._draw_menu(model)
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
        """Affiche les commandes pour jouer et quitter."""
        cx = WINDOW_WIDTH // 2

        title_surf = self.font.render(
            "Jeu de course 2D", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))

        options = [("JOUER (Enter)", GameState.RACING),
                   ("QUITTER (Escape)", None)]
        for i, (label, _) in enumerate(options):
            y = 320 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                             rect, 2, border_radius=8)
            text_surf = self.font.render(
                label, True, COLOR_ACCENT if i == 0 else COLOR_TEXT)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    def _draw_racing(self, model: GameModel) -> None:
        """Affiche la piste, les deux repères de départ et la voiture."""
        if model.circuit is None:
            return

        for row in model.circuit.grid:
            for tile in row:
                self._draw_tile(tile)

        if model.race is not None:
            passed = len(model.race.passed_checkpoints[1])
            total = len(model.circuit.checkpoint_ids)
            label = self.font.render(
                f"J1 - Checkpoints : {passed}/{total}", True, COLOR_TEXT)
            self.screen.blit(label, (16, 16))

        if model.car is None:
            return
        surf, rect = model.car.get_rotated_sprite()
        self.screen.blit(surf, rect)

    def _draw_tile(self, tile: RoadTile) -> None:
        """Dessine le sol d'une case puis son éventuel repère de départ."""
        rect = pygame.Rect(tile.col * TILE_SIZE, tile.row * TILE_SIZE,
                           TILE_SIZE, TILE_SIZE)
        if tile.terrain == "road":
            pygame.draw.rect(self.screen, (80, 80, 90), rect)
            pygame.draw.rect(self.screen, (60, 60, 70), rect, 2)
        else:
            pygame.draw.rect(self.screen, (55, 110, 60), rect)

        if tile.checkpoint_id is not None:
            color = (80, 220, 220)
            pygame.draw.rect(self.screen, color, rect.inflate(-8, -8), 3)
            label = self.marker_font.render(f"C{tile.checkpoint_id}", True, color)
            self.screen.blit(label, (rect.x + 8, rect.y + 3))

        if tile.start_player is not None:
            if tile.start_player == 1:
                color = (255, 200, 0)
            else:
                color = (70, 200, 255)
            pygame.draw.rect(self.screen, color, rect.inflate(-8, -8), 3)
            label = self.marker_font.render(str(tile.start_player), True, color)
            self.screen.blit(label, (rect.x + 8, rect.y + 3))
