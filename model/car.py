# Kart-Engine v2.3
import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_MAX_STEERING_ANGLE, CAR_STEERING_SPEED, 
    CAR_STEERING_RETURN, CAR_WHEELBASE,
    CAR_AIR_FRICTION, CAR_STOP_SPEED, 
    CAR_WIDTH, CAR_HEIGHT, TILE_SIZE,
)

GRIP_SCALE = 0.87


class Car:

    def __init__(self, start_col: int, start_row: int,
                 color: tuple[int, int, int]):
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.vx: float = 0.0
        self.vy: float = 0.0
        self.acceleration: float = 0.0
        self.angle: float = 0.0
        self.steering_angle: float = 0.0
        self.steering_input: int = 0
        self.drifting: bool = False
        self.color = color
        self.sprite = self.build_sprite()

    def accelerate(self) -> None:
        self.acceleration = CAR_ACCELERATION

    def brake(self) -> None:
        """Diminue la vitesse avec une vitesse négative."""
        self.acceleration = -CAR_ACCELERATION

    def turn_left(self) -> None:
        """Tourne à gauche, diminue l'angle de steering."""
        self.steering_input = -1

    def turn_right(self) -> None:
        """Tourne à droite, augmente l'angle de steering."""
        self.steering_input = 1

    def get_local_speed(self) -> tuple[float, float]:
        """
        Décompose la vitesse dans le repère de la voiture.

        Returns
        -------
        tuple[float, float]
            La vitesse vers l'avant (négative en marche arrière) et la
            vitesse sur le côté (positive vers la droite de la voiture)
        """
        angle_rad = math.radians(self.angle)
        forward = self.vx * math.cos(angle_rad) + self.vy * math.sin(angle_rad)
        side = -self.vx * math.sin(angle_rad) + self.vy * math.cos(angle_rad)
        return forward, side

    def set_local_speed(self, forward: float, side: float) -> None:
        """Opération inverse de get_local_speed."""
        angle_rad = math.radians(self.angle)
        self.vx = forward * math.cos(angle_rad) - side * math.sin(angle_rad)
        self.vy = forward * math.sin(angle_rad) + side * math.cos(angle_rad)

    def update_steering(self) -> None:
        """Met à jour l'angle de direction en fonction de l'entrée du joueur."""
        if self.steering_input != 0:
            self.steering_angle += self.steering_input * CAR_STEERING_SPEED
        elif abs(self.steering_angle) <= CAR_STEERING_RETURN:
            self.steering_angle = 0.0
        elif self.steering_angle > 0:
            self.steering_angle -= CAR_STEERING_RETURN
        else:
            self.steering_angle += CAR_STEERING_RETURN
        # Les roues ne peuvent pas tourner plus que l'angle maximal
        self.steering_angle = max(-CAR_MAX_STEERING_ANGLE,
                                  min(CAR_MAX_STEERING_ANGLE, self.steering_angle))
        self.steering_input = 0

    def update_drift(self, side: float, grip: float,
                     drift_friction: float) -> float:
        """
        Décide si la voiture adhère ou dérape.

        Parameters
        ----------
        side : float
            Vitesse sur le côté de la voiture

        Returns
        -------
        float
            La vitesse sur le côté qui reste après le contact des pneus
        """
        # Petite vitesse sur le côté : les pneus l'annulent, la voiture
        # adhère et va là où elle pointe
        self.drifting = abs(side) > grip * GRIP_SCALE
        if not self.drifting:
            return 0.0
        # Trop grande : les pneus glissent, seul le frottement du sol la
        # réduit un peu, la voiture continue en partie sur sa lancée
        if side > 0:
            return max(0.0, side - drift_friction)
        return min(0.0, side + drift_friction)

    def update_position(self, traction: float, grip: float,
                        drift_friction: float, boost: float = 0.0) -> None:
        """
        Met à jour le braquage, l'orientation, la vitesse et la position.

        Parameters
        ----------
        traction : float
            Traction du terrain sous la voiture (1 = route)
        grip : float
            Seuil de dérapage du terrain
        drift_friction : float
            Frottement du terrain pendant le dérapage
        boost : float, optional
            Vitesse ajoutée vers l'avant par une case de boost (0 sinon)
        """
        self.update_steering()

        # 1. La voiture pivote, d'autant plus vite qu'elle roule vite et
        #    que ses roues sont braquées. En marche arrière, forward est
        #    négatif : la rotation s'inverse toute seule.
        forward, side = self.get_local_speed()
        turn = forward * math.tan(math.radians(self.steering_angle))
        self.angle += math.degrees(turn / CAR_WHEELBASE)

        # 2. La vitesse, elle, n'a pas tourné : vue depuis la voiture, elle
        #    a maintenant une partie sur le côté. Adhérence ou dérapage ?
        forward, side = self.get_local_speed()
        side = self.update_drift(side, grip, drift_friction)

        # 3. Accélération du moteur ou des freins, vers l'avant
        forward += self.acceleration * traction

        # 3 bis. Poussée d'une case de boost, toujours vers l'avant
        forward += boost

        # 4. Frottements de l'air
        forward *= 1 - CAR_AIR_FRICTION
        side *= 1 - CAR_AIR_FRICTION
        if abs(forward) < CAR_STOP_SPEED and self.acceleration == 0:
            forward = 0.0

        # 5. Déplacement
        self.set_local_speed(forward, side)
        self.x += self.vx
        self.y += self.vy

        # Les commandes ne valent que pour une frame
        self.acceleration = 0.0
        self.steering_input = 0

    def build_sprite(self) -> pygame.Surface:
        surf = pygame.Surface((CAR_HEIGHT, CAR_WIDTH), pygame.SRCALPHA)
        pygame.draw.rect(surf, self.color, (0, 0, CAR_HEIGHT,
                         CAR_WIDTH), border_radius=5)
        return surf

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        rotated = pygame.transform.rotate(self.sprite, -self.angle)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return rotated, rect
