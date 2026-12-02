# Kart-Engine v2.3
import pygame
from constants import TILE_SIZE


class RoadTile:
    """[TERRA-7] Route pouvant porter un départ, un checkpoint ou l'arrivée."""

    def __init__(self, col: int, row: int, start_player: int | None = None,
                 checkpoint_id: int | None = None, is_finish: bool = False):
        self.col = col
        self.row = row
        self.sprite: pygame.Surface | None = None
        # Numéro du joueur qui part de cette case, sinon None
        self.start_player = start_player
        # Numéro du checkpoint posé sur cette case, sinon None
        self.checkpoint_id = checkpoint_id
        # True si la case fait partie de la ligne d'arrivée
        self.is_finish = is_finish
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
