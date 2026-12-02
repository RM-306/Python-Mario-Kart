# Kart-Engine v2.3
import pygame
from constants import TILE_SIZE


class VoidTile:
    """[TERRA-7] Vide provoquant le retour au dernier checkpoint."""

    def __init__(self, col: int, row: int):
        """Prépare la position de la case et les données de son terrain."""
        # col et row sont des numéros de cases ; ce ne sont pas encore des pixels.
        self.col = col
        self.row = row
        # Le vide n'a pas besoin de traction : le modèle ramène la voiture avant de la déplacer.
        # On ne crée pas encore l'image : get_sprite la préparera au premier affichage.
        self.sprite: pygame.Surface | None = None

    def get_sprite(self, tile_size: int = TILE_SIZE) -> pygame.Surface:
        """Renvoie l'image de la case et la crée seulement si nécessaire."""
        # Si la bonne image existe déjà, on la réutilise au lieu de la redessiner.
        if self.sprite and self.sprite.get_width() == tile_size:
            return self.sprite
        # Une Surface est une image en mémoire, ici un carré de la taille d'une case.
        surface = pygame.Surface((tile_size, tile_size))
        surface.fill((10, 10, 15))
        # Le contour permet de distinguer les cases voisines.
        pygame.draw.rect(surface, (30, 30, 40), surface.get_rect(), 2)

        # On garde cette image dans l'objet pour les prochains appels.
        self.sprite = surface
        return self.sprite
