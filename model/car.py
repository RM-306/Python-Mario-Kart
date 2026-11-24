import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_MAX_STEERING_ANGLE, CAR_STEERING_SPEED, 
    CAR_STEERING_RETURN, CAR_WHEELBASE,
    CAR_AIR_FRICTION, CAR_STOP_SPEED, 
    CAR_GRIP, CAR_DRIFT_FRICTION,
    CAR_WIDTH, CAR_HEIGHT, TILE_SIZE,
    CAR_COLOR,
)


class Car:

    def __init__(
        self,
        start_col: int,
        start_row: int,
        color: tuple[int, int, int] = CAR_COLOR,
        acceleration: float = CAR_ACCELERATION,
    ):
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.vx: float = 0.0
        self.vy: float = 0.0
        self.base_acceleration: float = acceleration
        self.acceleration: float = 0.0
        self.angle: float = 0.0
        self.steering_angle: float = 0.0
        self.steering_input: int = 0
        self.drifting: bool = False
        self.color = color
        self.sprite = self.build_sprite()

    def set_color(self, color: tuple[int, int, int]) -> None:
        self.color = color
        self.sprite = self.build_sprite()

    def accelerate(self) -> None:
        self.acceleration = self.base_acceleration

    def brake(self) -> None:
        """Diminue la vitesse avec une vitesse négative."""
        self.acceleration = -self.base_acceleration

    def turn_left(self) -> None:
        """Tourne à gauche, diminue l'angle de steering."""
        self.steering_input = -1

    def turn_right(self) -> None:
        """Tourne à droite, augmente l'angle de steering."""
        self.steering_input = 1

    def get_local_speed(self) -> tuple[float, float]:
        """Décompose la vitesse dans le repère de la voiture."""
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
        self.steering_angle = max(-CAR_MAX_STEERING_ANGLE,
                                  min(CAR_MAX_STEERING_ANGLE, self.steering_angle))
        self.steering_input = 0

    def update_drift(self, side: float) -> float:
        """Décide si la voiture adhère ou dérape."""
        self.drifting = abs(side) > CAR_GRIP
        if not self.drifting:
            return 0.0
        if side > 0:
            return max(0.0, side - CAR_DRIFT_FRICTION)
        return min(0.0, side + CAR_DRIFT_FRICTION)

    def update_position(self) -> None:
        """Met à jour le braquage, l'orientation, la vitesse et la position."""
        self.update_steering()

        forward, side = self.get_local_speed()
        turn = forward * math.tan(math.radians(self.steering_angle))
        self.angle += math.degrees(turn / CAR_WHEELBASE)

        forward, side = self.get_local_speed()
        side = self.update_drift(side)

        forward += self.acceleration

        forward *= 1 - CAR_AIR_FRICTION
        side *= 1 - CAR_AIR_FRICTION
        if abs(forward) < CAR_STOP_SPEED and self.acceleration == 0:
            forward = 0.0

        self.set_local_speed(forward, side)
        self.x += self.vx
        self.y += self.vy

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