# Kart-Engine v2.3
import pygame
from constants import TILE_SIZE


class IceTile:
    """[TERRA-7] Glace à faible traction et très faible frottement latéral."""

    def __init__(self, col: int, row: int):
        self.col = col
        self.row = row
        self.sprite: pygame.Surface | None = None
        # Effets du terrain sur la voiture
        self.traction = 0.4
        self.grip = 0.002
        self.drift_friction = 0.001

    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:
        if self.sprite and self.sprite.get_width() == tile_size:
            return self.sprite
        surface = pygame.Surface((tile_size, tile_size))
        surface.fill((170, 220, 240))
        pygame.draw.rect(surface, (140, 190, 215), surface.get_rect(), 2)

        self.sprite = surface
        return self.sprite
