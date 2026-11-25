import pygame
from constants import TILE_SIZE


class RoadTile:

    def __init__(self, col: int, row: int):
        self.col = col
        self.row = row
        self.sprite: pygame.Surface | None = None
        # Effets du terrain sur la voiture
        self.traction = 1.0
        self.grip = 0.10
        self.drift_friction = 0.03
        
    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:
        if self.sprite and self.sprite.get_width() == tile_size:
            return self.sprite
        surface = pygame.Surface((tile_size, tile_size))
        surface.fill((80, 80, 90))
        pygame.draw.rect(surface, (60, 60, 70), surface.get_rect(), 2)

        self.sprite = surface
        
        return self.sprite

