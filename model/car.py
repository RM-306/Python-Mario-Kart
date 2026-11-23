import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_MAX_STEERING_ANGLE, CAR_STEERING_SPEED, CAR_STEERING_RETURN, CAR_WHEELBASE,
    CAR_AIR_FRICTION, CAR_STOP_SPEED,
    CAR_WIDTH, CAR_HEIGHT, TILE_SIZE
)


class Car:

    def __init__(self, start_col: int, start_row: int):
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.speed: float = 0.0
        self.angle: float = 0.0
        self.steering_angle: float = 0.0
        self.steering_input: int = 0
        self.sprite = self.build_sprite()

    def accelerate(self) -> None:
        self.speed += CAR_ACCELERATION

    def brake(self) -> None:
        """Diminue la vitesse avec une vitesse négative."""
        self.speed -= CAR_ACCELERATION

    def turn_left(self) -> None:
        """Tourne à gauche, diminue l'angle de steering."""
        self.steering_input = -1

    def turn_right(self) -> None:
        """Tourne à droite, augmente l'angle de steering."""
        self.steering_input = 1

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

    def apply_air_friction(self) -> None:
        """Freine la voiture d'une petite part de sa vitesse à chaque frame."""
        self.speed *= 1 - CAR_AIR_FRICTION
        if abs(self.speed) < CAR_STOP_SPEED:
            self.speed = 0.0

    def update_position(self) -> None:
        """Met à jour la position de la voiture en fonction de sa vitesse et de son angle."""
        self.update_steering()
        self.apply_air_friction()
        turn = self.speed * math.tan(math.radians(self.steering_angle))
        self.angle += math.degrees(turn / CAR_WHEELBASE)
        angle_rad = math.radians(self.angle)
        self.x += self.speed * math.cos(angle_rad)
        self.y += self.speed * math.sin(angle_rad)


    def build_sprite(self) -> pygame.Surface:
        surf = pygame.Surface((CAR_HEIGHT, CAR_WIDTH), pygame.SRCALPHA)
        pygame.draw.rect(surf, (255, 0, 0), (0, 0, CAR_HEIGHT,
                         CAR_WIDTH), border_radius=5)
        return surf

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        rotated = pygame.transform.rotate(self.sprite, -self.angle)
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return rotated, rect
