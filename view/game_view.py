import math
import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    CAR_ACCELERATION, CAR_AIR_FRICTION,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState, PLAYER_COLORS
)
from model.game_model import GameModel, CAR_COLORS, CC_MODES
from model.road_tile import RoadTile
from model.circuit import Tile


# --- Position des éléments cliquables ---
# Ces fonctions sont utilisées par la vue pour dessiner ET par le contrôleur pour les clics :
# les deux restent donc toujours alignés.
CENTER_X = WINDOW_WIDTH // 2
COLOR_ROW_Y = {1: 185, 2: 270}
CC_ROW_Y = 345


def color_rects(player: int) -> list[pygame.Rect]:
    """Zones cliquables des pastilles de couleur d'un joueur."""
    spacing = 54
    start_x = CENTER_X - ((len(CAR_COLORS) - 1) * spacing) // 2
    y = COLOR_ROW_Y[player]
    return [pygame.Rect(start_x + i * spacing - 18, y - 18, 36, 36)
            for i in range(len(CAR_COLORS))]


def cc_rects() -> list[pygame.Rect]:
    """Zones cliquables des boutons de cylindrée."""
    w, h, gap = 120, 42, 16
    total = len(CC_MODES) * w + (len(CC_MODES) - 1) * gap
    start_x = CENTER_X - total // 2
    return [pygame.Rect(start_x + i * (w + gap), CC_ROW_Y, w, h)
            for i in range(len(CC_MODES))]


def menu_button_rects() -> tuple[pygame.Rect, pygame.Rect]:
    """Boutons JOUER et QUITTER du menu."""
    play = pygame.Rect(CENTER_X - 170, 455 - 28, 340, 56)
    quit_ = pygame.Rect(CENTER_X - 170, 530 - 28, 340, 56)
    return play, quit_


def circuit_rects(count: int) -> list[pygame.Rect]:
    """Zones cliquables des circuits dans l'écran de sélection."""
    return [pygame.Rect(CENTER_X - 220, 280 + i * 80, 440, 56)
            for i in range(count)]


class GameView:
    """Dessine le modèle sans modifier les données du jeu."""

    def __init__(self, screen: pygame.Surface):
        """Conserve l'écran et prépare les polices d'affichage."""
        self.screen = screen
        # La grande police sert aux menus et compteurs ; la petite aux repères sur la piste.
        self.font = pygame.font.SysFont("Arial", 24)
        self.marker_font = pygame.font.SysFont("Arial", 16)
        # Polices de l'interface (menu et affichage pendant la course).
        self.font_title = pygame.font.SysFont("Arial", 54, bold=True)
        self.font_menu = pygame.font.SysFont("Arial", 26, bold=True)
        self.font_cc = pygame.font.SysFont("Arial", 18, bold=True)
        self.font_hud_big = pygame.font.SysFont("Arial", 32, bold=True)
        self.font_hud = pygame.font.SysFont("Arial", 18, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 15)
        self.font_countdown = pygame.font.SysFont("Arial", 96, bold=True)
        # Vitesse maximale en 100cc sur route (environ 4,7 px/image) : elle vaut 180 km/h.
        self.reference_speed = CAR_ACCELERATION / CAR_AIR_FRICTION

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
        """Affiche le titre, le choix des couleurs, de la cylindrée et les boutons."""
        cx = CENTER_X
        mouse_pos = pygame.mouse.get_pos()

        # 1. Motif damier en haut et en bas de l'écran
        checker = 32
        for row in range(2):
            for col in range(WINDOW_WIDTH // checker + 1):
                if (row + col) % 2 == 0:
                    pygame.draw.rect(self.screen, COLOR_PANEL,
                                     (col * checker, row * checker, checker, checker))
                    pygame.draw.rect(self.screen, COLOR_PANEL_BORDER,
                                     (col * checker, WINDOW_HEIGHT - (row + 1) * checker,
                                      checker, checker))

        # 2. Titre avec une ombre
        title = "MARIO KART 2D"
        shadow = self.font_title.render(title, True, (10, 10, 18))
        title_surf = self.font_title.render(title, True, COLOR_ACCENT)
        self.screen.blit(shadow, shadow.get_rect(center=(cx + 4, 104)))
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 100)))

        # 3. Choix de la couleur de chaque joueur
        for player in (1, 2):
            y = COLOR_ROW_Y[player]
            current = model.car_colors[player]
            label = self.font_small.render(f"Couleur du joueur {player} :",
                                           True, PLAYER_COLORS[player])
            self.screen.blit(label, label.get_rect(center=(cx, y - 35)))
            for color, rect in zip(CAR_COLORS, color_rects(player)):
                selected = (color == current)
                taken = (color == model.car_colors[2 if player == 1 else 1])
                radius = 16 if selected else 13
                if taken:
                    radius = 9  # couleur déjà prise par l'autre joueur
                pygame.draw.circle(self.screen, color, rect.center, radius)
                if selected:
                    pygame.draw.circle(self.screen, COLOR_TEXT, rect.center,
                                       radius + 3, 2)

        # 4. Choix de la cylindrée
        label = self.font_small.render("Cylindrée / Difficulté :", True, COLOR_TEXT)
        self.screen.blit(label, label.get_rect(center=(cx, CC_ROW_Y - 22)))
        for i, (rect, (code, _, desc)) in enumerate(zip(cc_rects(), CC_MODES)):
            selected = (i == model.cc_index)
            hovered = rect.collidepoint(mouse_pos)
            bg = COLOR_PANEL_BORDER if (selected or hovered) else COLOR_PANEL
            border = COLOR_ACCENT if selected else COLOR_PANEL_BORDER
            pygame.draw.rect(self.screen, bg, rect, border_radius=8)
            pygame.draw.rect(self.screen, border, rect, 2 if selected else 1,
                             border_radius=8)
            code_surf = self.font_cc.render(code, True,
                                            COLOR_ACCENT if selected else COLOR_TEXT)
            self.screen.blit(code_surf, code_surf.get_rect(
                center=(rect.centerx, rect.centery - 7)))
            desc_surf = self.font_small.render(desc, True, COLOR_TEXT)
            self.screen.blit(desc_surf, desc_surf.get_rect(
                center=(rect.centerx, rect.centery + 10)))

        # 5. Boutons JOUER et QUITTER
        play, quit_ = menu_button_rects()
        buttons = [(play, "JOUER  [ENTRÉE]"), (quit_, "QUITTER  [ÉCHAP]")]
        for i, (rect, label) in enumerate(buttons):
            hovered = rect.collidepoint(mouse_pos)
            highlight = (i == 0 or hovered)
            pygame.draw.rect(self.screen,
                             COLOR_PANEL_BORDER if hovered else COLOR_PANEL,
                             rect, border_radius=12)
            pygame.draw.rect(self.screen,
                             COLOR_ACCENT if highlight else COLOR_PANEL_BORDER,
                             rect, 3 if highlight else 2, border_radius=12)
            if highlight:
                arrow = self.font_menu.render("▶", True, COLOR_ACCENT)
                self.screen.blit(arrow, arrow.get_rect(
                    midleft=(rect.left + 18, rect.centery)))
            text = self.font_menu.render(label, True,
                                         COLOR_ACCENT if highlight else COLOR_TEXT)
            self.screen.blit(text, text.get_rect(center=rect.center))

        # 6. Rappel des commandes
        box = pygame.Rect(cx - 400, WINDOW_HEIGHT - 115, 800, 44)
        pygame.draw.rect(self.screen, COLOR_PANEL, box, border_radius=8)
        pygame.draw.rect(self.screen, COLOR_PANEL_BORDER, box, 1, border_radius=8)
        hint = self.font_small.render(
            "Couleur J1 : Q/D  •  Couleur J2 : Gauche/Droite  •  Cylindrée : Haut/Bas  •  "
            "Course : J1 ZQSD, J2 flèches",
            True, COLOR_TEXT)
        self.screen.blit(hint, hint.get_rect(center=box.center))

    def _draw_circuit_selection(self, model: GameModel) -> None:
        """Affiche les circuits et met en évidence celui qui est sélectionné."""
        cx = WINDOW_WIDTH // 2
        title = self.font.render("Choisir un circuit", True, COLOR_ACCENT)
        self.screen.blit(title, title.get_rect(center=(cx, 160)))
        for index, name in enumerate(model.circuit_names):
            rect = circuit_rects(len(model.circuit_names))[index]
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
            "Flèches ou clic : choisir    Entrée : jouer    Échap : retour", True, COLOR_TEXT)
        self.screen.blit(hint, hint.get_rect(center=(cx, 520)))

    def _draw_racing(self, model: GameModel) -> None:
        """Affiche la piste, les repères, les compteurs et les voitures."""
        if model.circuit is None:
            return

        for row in model.circuit.grid:
            for tile in row:
                # On dessine d'abord le sol et les repères, puis les voitures par-dessus.
                self._draw_tile(tile)

        for car in model.cars.values():
            # values donne les objets Car ; le numéro du joueur n'est pas nécessaire pour dessiner.
            surf, rect = car.get_rotated_sprite()
            self.screen.blit(surf, rect)

        if model.race is not None:
            self._draw_hud(model)

        # Compte à rebours en gros au centre de l'écran
        countdown = model.get_countdown_text()
        if countdown:
            text = self.font_countdown.render(countdown, True, COLOR_ACCENT)
            self.screen.blit(text, text.get_rect(
                center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)))

        if model.race is not None and model.race.winner is not None:
            # Le panneau est dessiné en dernier pour rester visible au-dessus de la piste.
            self._draw_winner(model.race.winner)
        elif model.paused:
            self._draw_pause()

    def _draw_pause(self) -> None:
        """Affiche le panneau de pause et ses touches."""
        cx = WINDOW_WIDTH // 2
        cy = WINDOW_HEIGHT // 2
        panel = pygame.Rect(cx - 220, cy - 70, 440, 140)
        pygame.draw.rect(self.screen, COLOR_PANEL, panel, border_radius=8)
        pygame.draw.rect(self.screen, COLOR_PANEL_BORDER, panel, 3,
                         border_radius=8)
        title = self.font.render("PAUSE", True, COLOR_ACCENT)
        self.screen.blit(title, title.get_rect(center=(cx, cy - 25)))
        hint = self.marker_font.render(
            "P : reprendre    Échap : menu", True, COLOR_TEXT)
        self.screen.blit(hint, hint.get_rect(center=(cx, cy + 25)))

    def _draw_panel(self, rect: pygame.Rect) -> None:
        """Dessine un panneau semi-transparent avec une bordure."""
        surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        r, g, b = COLOR_PANEL[:3]
        surf.fill((r, g, b, 210))
        self.screen.blit(surf, rect.topleft)
        pygame.draw.rect(self.screen, COLOR_PANEL_BORDER, rect, 2, border_radius=10)

    def _draw_hud(self, model: GameModel) -> None:
        """Affiche chrono, tours, checkpoints et compteur de vitesse de chaque joueur."""
        race = model.race

        # Chronomètre au centre en haut
        total = int(model.race_time * 100)
        minutes, seconds, hundredths = total // 6000, (total // 100) % 60, total % 100
        timer = pygame.Rect(CENTER_X - 100, 16, 200, 36)
        self._draw_panel(timer)
        text = self.font_hud.render(f"{minutes:02d}:{seconds:02d}.{hundredths:02d}",
                                    True, COLOR_TEXT)
        self.screen.blit(text, text.get_rect(center=timer.center))

        for player, car in model.cars.items():
            color = PLAYER_COLORS[player]
            car_color = model.car_colors[player]
            left = (player == 1)

            # Panneau haut : joueur, tour et checkpoints
            top = pygame.Rect(16 if left else WINDOW_WIDTH - 256, 16, 240, 82)
            self._draw_panel(top)
            lap = min(race.laps[player] + 1, race.lap_count)
            passed = len(race.passed_checkpoints[player])
            name = self.font_hud.render(f"JOUEUR {player}", True, car_color)
            laps = self.font_hud.render(f"TOUR : {lap} / {race.lap_count}",
                                        True, COLOR_ACCENT)
            checks = self.font_small.render(
                f"Checkpoints : {passed} / {race.checkpoint_count}", True, COLOR_TEXT)
            self.screen.blit(name, (top.left + 14, top.top + 10))
            self.screen.blit(laps, (top.left + 14, top.top + 33))
            self.screen.blit(checks, (top.left + 14, top.top + 58))

            # Panneau bas : compteur de vitesse
            speed = pygame.Rect(16 if left else WINDOW_WIDTH - 226,
                                WINDOW_HEIGHT - 96, 210, 80)
            self._draw_panel(speed)
            raw = math.hypot(car.vx, car.vy)
            kmh = int(raw / self.reference_speed * 180)
            # Vitesse maximale théorique de la cylindrée choisie, pour remplir la barre.
            top_speed = model.car_acceleration / CAR_AIR_FRICTION
            ratio = min(1.0, raw / top_speed)
            value = self.font_hud_big.render(f"{kmh:03d}", True, COLOR_ACCENT)
            unit = self.font_small.render("KM/H", True, COLOR_TEXT)
            self.screen.blit(value, (speed.left + 16, speed.top + 10))
            self.screen.blit(unit, (speed.left + 82, speed.top + 24))
            badge_text = "DRIFT!" if car.drifting else model.cc_label
            badge = self.font_small.render(badge_text, True,
                                           car_color if car.drifting else COLOR_TEXT)
            self.screen.blit(badge, (speed.right - 64, speed.top + 14))
            bar = pygame.Rect(speed.left + 16, speed.bottom - 22, speed.width - 32, 10)
            pygame.draw.rect(self.screen, COLOR_BG, bar, border_radius=5)
            if ratio > 0:
                fill = pygame.Rect(bar.left, bar.top, int(bar.width * ratio), bar.height)
                pygame.draw.rect(self.screen, car_color if ratio > 0.85 else COLOR_ACCENT,
                                 fill, border_radius=5)

        # Rappel des touches pour la pause et le retour au menu
        esc = pygame.Rect(CENTER_X - 110, WINDOW_HEIGHT - 50, 220, 34)
        self._draw_panel(esc)
        hint = self.font_small.render("[P] Pause    [ÉCHAP] Menu", True, COLOR_TEXT)
        self.screen.blit(hint, hint.get_rect(center=esc.center))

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