# Kart-Engine v2.3
import pygame
from controller.game_controller import GameController


def main():
    """Prépare Pygame puis lance la boucle principale du jeu."""
    # init prépare les fonctions de Pygame, notamment l'affichage et les polices.
    pygame.init()
    pygame.display.set_caption("Projet Python - Jeu de course 2D")

    # Le contrôleur crée le modèle et la vue, puis organise le déroulement du jeu.
    controller = GameController()
    controller.run()

    # Libère les ressources si la boucle se termine en revenant dans cette fonction.
    pygame.quit()


if __name__ == "__main__":
    # Ce bloc lance le jeu quand on exécute ce fichier, pas quand on l'importe.
    main()
