# Kart-Engine v2.3
import pygame
from constants import TILE_SIZE


class GrassTile:
    """[TERRA-7] Herbe à traction et adhérence réduites."""

    def __init__(self, col: int, row: int):
        self.col = col
        self.row = row
        self.sprite: pygame.Surface | None = None
        # Effets du terrain sur la voiture
        self.traction = 0.6
        self.grip = 0.05
        self.drift_friction = 0.02

    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:
        if self.sprite and self.sprite.get_width() == tile_size:
            return self.sprite
        surface = pygame.Surface((tile_size, tile_size))
        surface.fill((40, 150, 60))
        pygame.draw.rect(surface, (30, 120, 45), surface.get_rect(), 2)

        self.sprite = surface

        return self.sprite
