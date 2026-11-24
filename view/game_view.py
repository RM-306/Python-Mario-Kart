import math
import pygame
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    CAR_ACCELERATION, CAR_AIR_FRICTION, CAR_COLOR,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER,
    GameState
)
from model.game_model import GameModel


class GameView:

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font_title = pygame.font.SysFont("Arial", 54, bold=True)
        self.font_menu = pygame.font.SysFont("Arial", 26, bold=True)
        self.font_cc = pygame.font.SysFont("Arial", 18, bold=True)
        self.font_hud_big = pygame.font.SysFont("Arial", 32, bold=True)
        self.font_hud = pygame.font.SysFont("Arial", 18, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 15)

        # Référence 100cc (~4.67 px/frame = 180 km/h)
        self.reference_100cc_max = (
            CAR_ACCELERATION / CAR_AIR_FRICTION if CAR_AIR_FRICTION > 0 else 5.0
        )
        self.palette = [
            CAR_COLOR,
            (230, 50, 50),
            (50, 140, 255),
            (60, 220, 100),
            (255, 200, 0),
        ]
        self.cc_options = [
            ("50cc", "Lent"),
            ("100cc", "Normal"),
            ("150cc", "Rapide"),
        ]
        self.race_start_ticks = None

    def draw(self, model: GameModel) -> None:
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self.race_start_ticks = None
            self._draw_menu(model)
        elif model.state == GameState.RACING:
            if self.race_start_ticks is None:
                self.race_start_ticks = pygame.time.get_ticks()
            self._draw_racing(model)
        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
        cx = WINDOW_WIDTH // 2
        mouse_pos = pygame.mouse.get_pos()

        # 1. Motif damier
        checker_size = 32
        for row in range(2):
            for col in range(WINDOW_WIDTH // checker_size + 1):
                if (row + col) % 2 == 0:
                    pygame.draw.rect(
                        self.screen, COLOR_PANEL,
                        (col * checker_size, row * checker_size, checker_size, checker_size)
                    )
                    pygame.draw.rect(
                        self.screen, COLOR_PANEL_BORDER,
                        (col * checker_size, WINDOW_HEIGHT - (row + 1) * checker_size, checker_size, checker_size)
                    )

        # 2. Titre
        title_text = "MARIO KART 2D"
        shadow_surf = self.font_title.render(title_text, True, (10, 10, 18))
        title_surf = self.font_title.render(title_text, True, COLOR_ACCENT)
        self.screen.blit(shadow_surf, shadow_surf.get_rect(center=(cx + 4, 114)))
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 110)))

        # 3. Sélecteur de couleur du kart
        label_color = self.font_small.render("Couleur du kart :", True, COLOR_TEXT)
        self.screen.blit(label_color, label_color.get_rect(center=(cx, 162)))

        current_color = getattr(model, "car_color", CAR_COLOR)
        kart_preview = pygame.Rect(cx - 28, 180, 56, 32)
        pygame.draw.rect(self.screen, current_color, kart_preview, border_radius=6)
        pygame.draw.rect(self.screen, COLOR_TEXT, kart_preview, 2, border_radius=6)

        spacing = 54
        start_x = cx - ((len(self.palette) - 1) * spacing) // 2
        for i, col in enumerate(self.palette):
            px = start_x + i * spacing
            py = 240
            is_selected = (col == current_color)
            radius = 16 if is_selected else 13
            pygame.draw.circle(self.screen, col, (px, py), radius)
            if is_selected:
                pygame.draw.circle(self.screen, COLOR_TEXT, (px, py), radius + 3, 2)

        # 4. Sélecteur de cylindrée / difficulté (50cc / 100cc / 150cc)
        label_cc = self.font_small.render("Cylindrée / Difficulté :", True, COLOR_TEXT)
        self.screen.blit(label_cc, label_cc.get_rect(center=(cx, 292)))

        current_cc = getattr(model, "cc_label", "100cc")
        cc_w, cc_h, cc_gap = 120, 42, 16
        total_cc_w = len(self.cc_options) * cc_w + (len(self.cc_options) - 1) * cc_gap
        cc_start_x = cx - total_cc_w // 2

        for i, (cc_code, cc_desc) in enumerate(self.cc_options):
            rect = pygame.Rect(cc_start_x + i * (cc_w + cc_gap), 315, cc_w, cc_h)
            is_selected = (cc_code == current_cc)
            is_hovered = rect.collidepoint(mouse_pos)

            bg_col = COLOR_PANEL_BORDER if (is_selected or is_hovered) else COLOR_PANEL
            border_col = COLOR_ACCENT if is_selected else COLOR_PANEL_BORDER
            pygame.draw.rect(self.screen, bg_col, rect, border_radius=8)
            pygame.draw.rect(self.screen, border_col, rect, 2 if is_selected else 1, border_radius=8)

            txt_col = COLOR_ACCENT if is_selected else COLOR_TEXT
            cc_surf = self.font_cc.render(f"{cc_code}", True, txt_col)
            self.screen.blit(cc_surf, cc_surf.get_rect(center=(rect.centerx, rect.centery - 7)))

            desc_surf = self.font_small.render(cc_desc, True, COLOR_TEXT)
            self.screen.blit(desc_surf, desc_surf.get_rect(center=(rect.centerx, rect.centery + 10)))

        # 5. Boutons JOUER / QUITTER
        options = [
            ("JOUER  [ENTRÉE]", GameState.RACING),
            ("QUITTER  [ÉCHAP]", None)
        ]
        for i, (label, _) in enumerate(options):
            y = 420 + i * 75
            rect = pygame.Rect(cx - 170, y - 28, 340, 56)
            is_hovered = rect.collidepoint(mouse_pos)

            bg_color = COLOR_PANEL_BORDER if is_hovered else COLOR_PANEL
            border_color = COLOR_ACCENT if (i == 0 or is_hovered) else COLOR_PANEL_BORDER
            border_width = 3 if (i == 0 or is_hovered) else 2

            pygame.draw.rect(self.screen, bg_color, rect, border_radius=12)
            pygame.draw.rect(self.screen, border_color, rect, border_width, border_radius=12)

            if i == 0 or is_hovered:
                arrow = self.font_menu.render("▶", True, COLOR_ACCENT)
                self.screen.blit(arrow, arrow.get_rect(midleft=(rect.left + 18, rect.centery)))

            text_color = COLOR_ACCENT if (i == 0 or is_hovered) else COLOR_TEXT
            text_surf = self.font_menu.render(label, True, text_color)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))

        # 6. Encart des commandes
        controls_rect = pygame.Rect(cx - 310, WINDOW_HEIGHT - 115, 620, 44)
        pygame.draw.rect(self.screen, COLOR_PANEL, controls_rect, border_radius=8)
        pygame.draw.rect(self.screen, COLOR_PANEL_BORDER, controls_rect, 1, border_radius=8)
        controls_txt = self.font_small.render(
            "Couleur : Gauche/Droite  •  Cylindrée : Haut/Bas  •  Conduire : Flèches/ZQSD  •  ÉCHAP : Menu",
            True, COLOR_TEXT
        )
        self.screen.blit(controls_txt, controls_txt.get_rect(center=controls_rect.center))

    def _draw_racing(self, model: GameModel) -> None:
        if model.circuit is None:
            return

        for row_idx, row in enumerate(model.circuit.grid):
            for col_idx, tile in enumerate(row):
                sprite = tile.get_sprite(TILE_SIZE)
                self.screen.blit(sprite, (col_idx * TILE_SIZE, row_idx * TILE_SIZE))

        surf, rect = model.car.get_rotated_sprite()
        self.screen.blit(surf, rect)

        self._draw_hud(model)

    def _draw_hud(self, model: GameModel) -> None:
        # --- PANNEAU HAUT-GAUCHE : Chronomètre & Tours ---
        top_panel = pygame.Rect(16, 16, 230, 82)
        self._draw_panel(top_panel)

        elapsed_ms = pygame.time.get_ticks() - (self.race_start_ticks or 0)
        minutes = (elapsed_ms // 60000) % 60
        seconds = (elapsed_ms // 1000) % 60
        hundredths = (elapsed_ms % 1000) // 10
        time_str = f"TEMPS : {minutes:02d}:{seconds:02d}.{hundredths:02d}"

        time_surf = self.font_hud.render(time_str, True, COLOR_TEXT)
        self.screen.blit(time_surf, (top_panel.left + 14, top_panel.top + 14))

        current_lap = getattr(model.car, "lap", getattr(model, "lap", 1))
        total_laps = getattr(model.circuit, "total_laps", getattr(model, "total_laps", 3))
        lap_surf = self.font_hud.render(f"TOUR : {current_lap} / {total_laps}", True, COLOR_ACCENT)
        self.screen.blit(lap_surf, (top_panel.left + 14, top_panel.top + 46))

        # --- PANNEAU BAS-DROITE : Compteur de vitesse & Cylindrée ---
        speed_panel = pygame.Rect(WINDOW_WIDTH - 226, WINDOW_HEIGHT - 96, 210, 80)
        self._draw_panel(speed_panel)

        raw_speed = math.hypot(model.car.vx, model.car.vy)
        # Échelle indexée sur 100cc = 180 km/h (en 150cc on atteint ~240 km/h)
        kmh = int((raw_speed / self.reference_100cc_max) * 180)
        current_max = (
            getattr(model, "car_acceleration", CAR_ACCELERATION) / CAR_AIR_FRICTION
            if CAR_AIR_FRICTION > 0 else self.reference_100cc_max
        )
        ratio = min(1.0, raw_speed / current_max)

        speed_val_surf = self.font_hud_big.render(f"{kmh:03d}", True, COLOR_ACCENT)
        kmh_unit_surf = self.font_small.render("KM/H", True, COLOR_TEXT)
        self.screen.blit(speed_val_surf, (speed_panel.left + 16, speed_panel.top + 10))
        self.screen.blit(kmh_unit_surf, (speed_panel.left + 82, speed_panel.top + 24))

        current_color = getattr(model, "car_color", CAR_COLOR)
        if getattr(model.car, "drifting", False):
            badge_surf = self.font_small.render("DRIFT!", True, current_color)
        else:
            badge_surf = self.font_small.render(getattr(model, "cc_label", "100cc"), True, COLOR_TEXT)
        self.screen.blit(badge_surf, (speed_panel.right - 64, speed_panel.top + 14))

        bar_bg = pygame.Rect(speed_panel.left + 16, speed_panel.bottom - 22, speed_panel.width - 32, 10)
        pygame.draw.rect(self.screen, COLOR_BG, bar_bg, border_radius=5)
        if ratio > 0:
            bar_color = current_color if ratio > 0.85 else COLOR_ACCENT
            bar_fill = pygame.Rect(bar_bg.left, bar_bg.top, int(bar_bg.width * ratio), bar_bg.height)
            pygame.draw.rect(self.screen, bar_color, bar_fill, border_radius=5)

        # --- BADGE HAUT-DROITE : Rappel touche Menu ---
        esc_panel = pygame.Rect(WINDOW_WIDTH - 156, 16, 140, 34)
        self._draw_panel(esc_panel)
        esc_surf = self.font_small.render("[ÉCHAP] Menu", True, COLOR_TEXT)
        self.screen.blit(esc_surf, esc_surf.get_rect(center=esc_panel.center))

    def _draw_panel(self, rect: pygame.Rect) -> None:
        panel_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        r, g, b = COLOR_PANEL[:3]
        panel_surf.fill((r, g, b, 210))
        self.screen.blit(panel_surf, rect.topleft)
        pygame.draw.rect(self.screen, COLOR_PANEL_BORDER, rect, 2, border_radius=10)