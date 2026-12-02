# Kart-Engine v2.3
import pygame
from constants import TILE_SIZE


class BoostTile:
    """[TERRA-7] Route de boost poussant la voiture vers l'avant."""

    def __init__(self, col: int, row: int):
        self.col = col
        self.row = row
        self.sprite: pygame.Surface | None = None
        # Effets du terrain sur la voiture (les mêmes que la route)
        self.traction = 1.0
        self.grip = 0.10
        self.drift_friction = 0.03
        # Vitesse ajoutée vers l'avant à chaque frame passée sur la case
        self.boost = 0.25

    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:
        if self.sprite and self.sprite.get_width() == tile_size:
            return self.sprite
        surface = pygame.Surface((tile_size, tile_size))
        surface.fill((255, 140, 0))
        pygame.draw.rect(surface, (210, 100, 0), surface.get_rect(), 2)
        # Losange jaune au centre pour repérer le boost
        c = tile_size // 2
        r = tile_size // 4
        pygame.draw.polygon(surface, (255, 230, 60),
                            [(c, c - r), (c + r, c), (c, c + r), (c - r, c)])

        self.sprite = surface
        return self.sprite
