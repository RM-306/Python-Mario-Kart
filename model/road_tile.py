# Kart-Engine v2.3
import pygame
from constants import TILE_SIZE


class RoadTile:
    """[TERRA-7] Case de la grille, avec son sol et un éventuel départ."""

    def __init__(self, col: int, row: int, terrain: str = "road",
                 start_player: int | None = None):
        """Mémorise la position, le terrain et le numéro de départ."""
        self.col = col
        self.row = row
        self.terrain = terrain
        self.start_player = start_player
        self.sprite: pygame.Surface | None = None

    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:
        """Crée et conserve l'image du sol de cette case."""
        if self.sprite and self.sprite.get_width() == tile_size:
            return self.sprite
        surface = pygame.Surface((tile_size, tile_size))
        if self.terrain == "road":
            surface.fill((80, 80, 90))
            pygame.draw.rect(surface, (60, 60, 70), surface.get_rect(), 2)
        else:
            surface.fill((55, 110, 60))

        self.sprite = surface
        return self.sprite
