# Kart-Engine v2.3
import pygame
from constants import TILE_SIZE


class VoidTile:
    """[TERRA-7] Vide provoquant le retour au dernier checkpoint."""

    def __init__(self, col: int, row: int):
        self.col = col
        self.row = row
        self.sprite: pygame.Surface | None = None

    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:
        if self.sprite and self.sprite.get_width() == tile_size:
            return self.sprite
        surface = pygame.Surface((tile_size, tile_size))
        surface.fill((10, 10, 15))
        pygame.draw.rect(surface, (30, 30, 40), surface.get_rect(), 2)

        self.sprite = surface
        return self.sprite
