# Kart-Engine v2.3
import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState, PLAYER_COLORS
)
from model.game_model import GameModel
from model.road_tile import RoadTile
from model.circuit import Tile


class GameView:
    """Dessine le modèle sans modifier les données du jeu."""

    def __init__(self, screen: pygame.Surface):
        """Conserve l'écran et prépare les polices d'affichage."""
        self.screen = screen
        # La grande police sert aux menus et compteurs ; la petite aux repères sur la piste.
        self.font = pygame.font.SysFont("Arial", 24)
        self.marker_font = pygame.font.SysFont("Arial", 16)

    def draw(self, model: GameModel) -> None:
        """Dessine l'écran correspondant à l'état courant du jeu."""
        self.screen.fill(COLOR_BG)
        # On efface l'image précédente avant de dessiner l'écran actuel.
        if model.state == GameState.MENU:
            self._draw_menu(model)
        elif model.state == GameState.CIRCUIT_SELECTION:
            self._draw_circuit_selection(model)
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        # Les dessins ont été préparés en mémoire ; flip les montre dans la fenêtre.
        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
        """Affiche les commandes pour jouer et quitter."""
        cx = WINDOW_WIDTH // 2

        # render transforme un texte en image, puis blit colle cette image à l'écran.
        title_surf = self.font.render(
            "Jeu de course 2D", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))

        options = [("JOUER (Enter)", GameState.RACING),
                   ("QUITTER (Escape)", None)]
        for i, (label, _) in enumerate(options):
            # Chaque option est dessinée 80 pixels plus bas que la précédente.
            y = 320 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                             rect, 2, border_radius=8)
            text_surf = self.font.render(
                label, True, COLOR_ACCENT if i == 0 else COLOR_TEXT)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

    def _draw_circuit_selection(self, model: GameModel) -> None:
        """Affiche les circuits et met en évidence celui qui est sélectionné."""
        cx = WINDOW_WIDTH // 2
        title = self.font.render("Choisir un circuit", True, COLOR_ACCENT)
        self.screen.blit(title, title.get_rect(center=(cx, 160)))
        for index, name in enumerate(model.circuit_names):
            rect = pygame.Rect(cx - 220, 280 + index * 80, 440, 56)
            color = COLOR_PANEL_BORDER
            text_color = COLOR_TEXT
            if index == model.selected_circuit:
                # La sélection est seulement affichée ici ; elle a été modifiée par le contrôleur.
                color = COLOR_ACCENT
                text_color = COLOR_ACCENT
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen, color, rect, 2, border_radius=8)
            label = self.font.render(name, True, text_color)
            # get_rect permet de centrer le texte dans le cadre de l'option.
            self.screen.blit(label, label.get_rect(center=rect.center))
        hint = self.marker_font.render(
            "Flèches : choisir    Entrée : jouer    Échap : retour", True, COLOR_TEXT)
        self.screen.blit(hint, hint.get_rect(center=(cx, 520)))

    def _draw_racing(self, model: GameModel) -> None:
        """Affiche la piste, les repères, les compteurs et les voitures."""
        if model.circuit is None:
            return

        for row in model.circuit.grid:
            for tile in row:
                # On dessine d'abord le sol et les repères, puis les voitures par-dessus.
                self._draw_tile(tile)

        if model.race is not None:
            race = model.race
            # Le fond sombre rend les compteurs lisibles quelle que soit la couleur du terrain.
            pygame.draw.rect(self.screen, COLOR_BG,
                             (0, 0, WINDOW_WIDTH, TILE_SIZE))
            for player in model.cars:
                # Tour en cours, sans dépasser le dernier tour
                lap = min(race.laps[player] + 1, race.lap_count)
                # laps compte les tours terminés : avant le premier tour terminé, on affiche 1.
                passed = len(race.passed_checkpoints[player])
                label = self.font.render(
                    f"J{player} - Tour {lap}/{race.lap_count} - "
                    f"Checkpoints {passed}/{race.checkpoint_count}",
                    True, PLAYER_COLORS[player])
                # J1 à gauche, J2 à droite
                if player == 1:
                    self.screen.blit(label, (16, 16))
                else:
                    self.screen.blit(label, (WINDOW_WIDTH - label.get_width() - 16, 16))

        for car in model.cars.values():
            # values donne les objets Car ; le numéro du joueur n'est pas nécessaire pour dessiner.
            surf, rect = car.get_rotated_sprite()
            self.screen.blit(surf, rect)

        if model.race is not None and model.race.winner is not None:
            # Le panneau est dessiné en dernier pour rester visible au-dessus de la piste.
            self._draw_winner(model.race.winner)

    def _draw_winner(self, winner: int) -> None:
        """Affiche le vainqueur et les touches pour la suite."""
        cx = WINDOW_WIDTH // 2
        cy = WINDOW_HEIGHT // 2
        panel = pygame.Rect(cx - 220, cy - 70, 440, 140)
        # Rect contient la position et la taille d'un rectangle, pas une image.
        pygame.draw.rect(self.screen, COLOR_PANEL, panel, border_radius=8)
        pygame.draw.rect(self.screen, PLAYER_COLORS[winner], panel, 3,
                         border_radius=8)
        title = self.font.render(f"Joueur {winner} gagne !", True,
                                 PLAYER_COLORS[winner])
        self.screen.blit(title, title.get_rect(center=(cx, cy - 25)))
        hint = self.marker_font.render(
            "Entrée : rejouer    Échap : menu", True, COLOR_TEXT)
        self.screen.blit(hint, hint.get_rect(center=(cx, cy + 25)))

    def _draw_tile(self, tile: Tile) -> None:
        """Dessine le sol d'une case puis son éventuel repère."""
        rect = pygame.Rect(tile.col * TILE_SIZE, tile.row * TILE_SIZE,
                           TILE_SIZE, TILE_SIZE)
        # La colonne et la ligne sont converties en pixels pour placer l'image de la case.
        self.screen.blit(tile.get_sprite(TILE_SIZE), rect)

        # Seules les cases de route portent un départ ou un checkpoint
        if not isinstance(tile, RoadTile):
            return

        if tile.is_finish:
            # Damier noir et blanc de 8 x 8 carreaux
            square = TILE_SIZE // 8
            for i in range(8):
                for j in range(8):
                    # Une somme paire donne un carreau clair ; une somme impaire, un foncé.
                    if (i + j) % 2 == 0:
                        color = (240, 240, 240)
                    else:
                        color = (20, 20, 20)
                    pygame.draw.rect(self.screen, color,
                                     (rect.x + i * square, rect.y + j * square,
                                      square, square))

        if tile.checkpoint_id is not None:
            color = (80, 220, 220)
            # inflate réduit le cadre pour laisser une petite marge à l'intérieur de la case.
            # Le dernier 3 est l'épaisseur du contour, en pixels.
            pygame.draw.rect(self.screen, color, rect.inflate(-8, -8), 3)
            label = self.marker_font.render(f"C{tile.checkpoint_id}", True, color)
            # La lettre C suivie du numéro distingue les trois points de passage à l'écran.
            self.screen.blit(label, (rect.x + 8, rect.y + 3))

        if tile.start_player is not None:
            if tile.start_player == 1:
                color = (255, 200, 0)
            else:
                color = (70, 200, 255)
            pygame.draw.rect(self.screen, color, rect.inflate(-8, -8), 3)
            label = self.marker_font.render(str(tile.start_player), True, color)
            self.screen.blit(label, (rect.x + 8, rect.y + 3))
