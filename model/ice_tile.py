# Kart-Engine v2.3
import pygame
from constants import TILE_SIZE


class IceTile:
    """[TERRA-7] Glace à faible traction et très faible frottement latéral."""

    def __init__(self, col: int, row: int):
        """Prépare la position de la case et les données de son terrain."""
        # col et row sont des numéros de cases ; ce ne sont pas encore des pixels.
        self.col = col
        self.row = row
        # On ne crée pas encore l'image : get_sprite la préparera au premier affichage.
        self.sprite: pygame.Surface | None = None
        # Effets du terrain sur la voiture
        # traction règle l'efficacité du moteur et du freinage : 1 correspond à la route.
        self.traction = 0.4
        # Plus grip est petit, plus il est facile de déraper.
        self.grip = 0.002
        # Ce frottement enlève de la vitesse sur le côté pendant un dérapage.
        self.drift_friction = 0.001

    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:
        """Renvoie l'image de la case et la crée seulement si nécessaire."""
        # Si la bonne image existe déjà, on la réutilise au lieu de la redessiner.
        if self.sprite and self.sprite.get_width() == tile_size:
            return self.sprite
        # Une Surface est une image en mémoire, ici un carré de la taille d'une case.
        surface = pygame.Surface((tile_size, tile_size))
        surface.fill((170, 220, 240))
        # Le contour permet de distinguer les cases voisines.
        pygame.draw.rect(surface, (140, 190, 215), surface.get_rect(), 2)

        # On garde cette image dans l'objet pour les prochains appels.
        self.sprite = surface
        return self.sprite
