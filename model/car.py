import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_TURN_SPEED, CAR_AIR_FRICTION, CAR_STOP_SPEED, CAR_WIDTH, CAR_HEIGHT, TILE_SIZE
)


class Car:

    def __init__(self, start_col: int, start_row: int):
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        self.speed: float = 0.0
        self.angle: float = 0.0
        self.sprite = self.build_sprite()

    def accelerate(self) -> None:
        self.speed += CAR_ACCELERATION

    def brake(self) -> None:
        """Diminue la vitesse avec une vitesse négative."""
        self.speed -= CAR_ACCELERATION

    def turn_left(self) -> None:
        """Tourne à gauche, fait l'inverse en marche arrière."""
        if self.speed > 0:
            self.angle -= CAR_TURN_SPEED
        elif self.speed < 0:
            self.angle += CAR_TURN_SPEED

    def turn_right(self) -> None:
        """Tourne à droite, fait l'inverse en marche arrière."""
        if self.speed > 0:
            self.angle += CAR_TURN_SPEED
        elif self.speed < 0:
            self.angle -= CAR_TURN_SPEED

    def apply_air_friction(self) -> None:
        """Freine la voiture d'une petite part de sa vitesse à chaque frame."""
        self.speed *= 1 - CAR_AIR_FRICTION
        if abs(self.speed) < CAR_STOP_SPEED:
            self.speed = 0.0

    def update_position(self) -> None:
        """Met à jour la position de la voiture en fonction de sa vitesse et de son angle."""
        self.apply_air_friction()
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
