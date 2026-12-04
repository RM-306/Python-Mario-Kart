import pygame
import math
from constants import (
    CAR_ACCELERATION, CAR_MAX_STEERING_ANGLE, CAR_STEERING_SPEED, 
    CAR_STEERING_RETURN, CAR_WHEELBASE,
    CAR_AIR_FRICTION, CAR_STOP_SPEED, 
    CAR_WIDTH, CAR_HEIGHT, TILE_SIZE,
)


class Car:
    """Garde la position et la vitesse d'une voiture, puis calcule son mouvement."""

    def __init__(self, start_col: int, start_row: int,
                 color: tuple[int, int, int],
                 acceleration: float = CAR_ACCELERATION):
        """Place une voiture à l'arrêt au centre de sa case de départ."""
        # Puissance du moteur : elle dépend de la cylindrée choisie dans le menu (50, 100 ou 150cc).
        self.base_acceleration: float = acceleration
        # Une case fait TILE_SIZE pixels. La moitié ajoutée place la voiture au centre.
        self.x = start_col * TILE_SIZE + TILE_SIZE // 2
        self.y = start_row * TILE_SIZE + TILE_SIZE // 2
        # x augmente vers la droite de l'écran ; y augmente vers le bas.
        # vx et vy sont les déplacements en pixels par mise à jour, pas des positions.
        self.vx: float = 0.0
        self.vy: float = 0.0
        self.acceleration: float = 0.0
        # angle est la direction de la carrosserie : 0 degré pointe vers la droite.
        self.angle: float = 0.0
        # steering_angle est différent : c'est l'angle des roues qui font tourner la voiture.
        self.steering_angle: float = 0.0
        # -1 demande de braquer à gauche, 1 à droite et 0 signifie aucune demande.
        self.steering_input: int = 0
        # True signifie que la voiture glisse sur le côté.
        self.drifting: bool = False
        self.color = color
        self.sprite = self.build_sprite()

    def accelerate(self) -> None:
        """Demande une accélération vers l'avant pour la prochaine mise à jour."""
        # On prépare une commande ; le déplacement sera calculé dans update_position.
        self.acceleration = self.base_acceleration

    def brake(self) -> None:
        """Demande une accélération vers l'arrière : freine puis permet de reculer."""
        # Si la voiture avance, cette force la ralentit. Si on insiste, elle repart en arrière.
        self.acceleration = -self.base_acceleration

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
        # sin et cos attendent un angle en radians, alors que self.angle est en degrés.
        angle_rad = math.radians(self.angle)
        # On regarde la vitesse depuis la voiture, au lieu de la regarder depuis l'écran.
        # forward mesure l'avant/arrière ; side mesure le déplacement sur le côté.
        forward = self.vx * math.cos(angle_rad) + self.vy * math.sin(angle_rad)
        side = -self.vx * math.sin(angle_rad) + self.vy * math.cos(angle_rad)
        return forward, side

    def set_local_speed(self, forward: float, side: float) -> None:
        """Opération inverse de get_local_speed."""
        # On reprend les vitesses avant/côté pour retrouver les déplacements horizontal/vertical.
        # Ces formules font tourner le repère des vitesses selon l'orientation de la voiture.
        angle_rad = math.radians(self.angle)
        self.vx = forward * math.cos(angle_rad) - side * math.sin(angle_rad)
        self.vy = forward * math.sin(angle_rad) + side * math.cos(angle_rad)

    def update_steering(self) -> None:
        """Met à jour l'angle de direction en fonction de l'entrée du joueur."""
        if self.steering_input != 0:
            # Tant qu'on maintient une direction, les roues braquent progressivement.
            self.steering_angle += self.steering_input * CAR_STEERING_SPEED
        elif abs(self.steering_angle) <= CAR_STEERING_RETURN:
            # Si l'angle restant est petit, on remet directement les roues droites.
            self.steering_angle = 0.0
        elif self.steering_angle > 0:
            # Sans commande, les roues reviennent petit à petit vers zéro.
            self.steering_angle -= CAR_STEERING_RETURN
        else:
            self.steering_angle += CAR_STEERING_RETURN
        # Les roues ne peuvent pas tourner plus que l'angle maximal
        self.steering_angle = max(-CAR_MAX_STEERING_ANGLE,
                                  min(CAR_MAX_STEERING_ANGLE, self.steering_angle))
        # La demande est consommée : le clavier devra la redonner à la prochaine image.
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
        # abs enlève le signe : on teste la quantité de glissement, à gauche comme à droite.
        # Un petit grip rend le dérapage plus facile, comme sur la glace.
        self.drifting = abs(side) > grip
        if not self.drifting:
            # Les pneus accrochent assez : on annule le petit déplacement de côté.
            return 0.0
        # Trop grande : les pneus glissent, seul le frottement du sol la
        # réduit un peu, la voiture continue en partie sur sa lancée
        if side > 0:
            # max et min empêchent le frottement de faire repartir le glissement en sens inverse.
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

        # Ici les calculs sont faits une fois par image ; les vitesses sont en pixels par image.
        # 1. La voiture pivote, d'autant plus vite qu'elle roule vite et
        #    que ses roues sont braquées. En marche arrière, forward est
        #    négatif : la rotation s'inverse toute seule.
        forward, side = self.get_local_speed()
        turn = forward * math.tan(math.radians(self.steering_angle))
        # Des roues plus braquées font tourner plus vite. Un grand empattement tourne moins serré.
        self.angle += math.degrees(turn / CAR_WHEELBASE)

        # 2. La vitesse, elle, n'a pas tourné : vue depuis la voiture, elle
        #    a maintenant une partie sur le côté. Adhérence ou dérapage ?
        forward, side = self.get_local_speed()
        # Ce deuxième calcul est nécessaire : l'orientation vient de changer.
        side = self.update_drift(side, grip, drift_friction)

        # 3. Accélération du moteur ou des freins, vers l'avant
        # Une faible traction réduit l'effet du moteur et du freinage.
        forward += self.acceleration * traction

        # 3 bis. Poussée d'une case de boost, toujours vers l'avant
        forward += boost

        # 4. Frottements de l'air
        # Multiplier par une valeur un peu inférieure à 1 ralentit progressivement la voiture.
        forward *= 1 - CAR_AIR_FRICTION
        side *= 1 - CAR_AIR_FRICTION
        if abs(forward) < CAR_STOP_SPEED and self.acceleration == 0:
            # On supprime les toutes petites vitesses pour éviter un mouvement presque invisible.
            forward = 0.0

        # 5. Déplacement
        # On revient aux directions de l'écran, puis on ajoute la vitesse à la position.
        self.set_local_speed(forward, side)
        self.x += self.vx
        self.y += self.vy

        # Les commandes ne valent que pour une frame
        self.acceleration = 0.0
        self.steering_input = 0

    def build_sprite(self) -> pygame.Surface:
        """Crée l'image de la voiture, orientée vers la droite au départ."""
        # Une Surface est une petite image. SRCALPHA permet de garder un fond transparent.
        surf = pygame.Surface((CAR_HEIGHT, CAR_WIDTH), pygame.SRCALPHA)
        # 4 roues noires, qui dépassent un peu en haut et en bas
        for x in (7, CAR_HEIGHT - 19):
            pygame.draw.rect(surf, (25, 25, 25), (x, 0, 12, 6), border_radius=2)
            pygame.draw.rect(surf, (25, 25, 25), (x, CAR_WIDTH - 6, 12, 6),
                             border_radius=2)
        # Carrosserie de la couleur du joueur
        pygame.draw.rect(surf, self.color, (1, 4, CAR_HEIGHT - 2, CAR_WIDTH - 8),
                         border_radius=7)
        # Pare-brise foncé à l'avant (à droite) : on voit dans quel sens roule la voiture
        pygame.draw.rect(surf, (35, 35, 50), (CAR_HEIGHT - 18, 8, 7, CAR_WIDTH - 16),
                         border_radius=2)
        return surf

    def get_rotated_sprite(self) -> tuple[pygame.Surface, pygame.Rect]:
        """Renvoie l'image tournée et le rectangle qui la place sur l'écran."""
        # Le signe moins adapte la rotation de Pygame à notre axe vertical dirigé vers le bas.
        rotated = pygame.transform.rotate(self.sprite, -self.angle)
        # On garde le centre de la voiture au même endroit malgré le changement de taille de l'image.
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        return rotated, rect