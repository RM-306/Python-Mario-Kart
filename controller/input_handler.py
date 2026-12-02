# Kart-Engine v2.3
import pygame


# Joueur 2 : les flèches.
MAPPING_P2 = {
    pygame.K_UP:     "accelerate",
    pygame.K_DOWN:   "brake",
    pygame.K_LEFT:   "left",
    pygame.K_RIGHT:  "right",
}

# Joueur 1 : ZQSD (clavier AZERTY) ou WASD (clavier QWERTY).
MAPPING_P1 = {
    pygame.K_z:  "accelerate",
    pygame.K_w:  "accelerate",
    pygame.K_s:  "brake",
    pygame.K_q:  "left",
    pygame.K_a:  "left",
    pygame.K_d:  "right",
}


class InputHandler:
    """Associe les touches de chaque joueur aux quatre actions de conduite."""

    def __init__(self):
        """Conserve un dictionnaire de touches pour chaque numéro de joueur."""
        self.mappings = {1: MAPPING_P1, 2: MAPPING_P2}

    def get_inputs(self, player: int) -> dict:
        """
        Lit les touches enfoncées par un joueur.

        Parameters
        ----------
        player : int
            Numéro du joueur (1 ou 2)

        Returns
        -------
        dict
            Pour chaque action, True si une de ses touches est enfoncée
        """
        # get_pressed indique toutes les touches actuellement maintenues.
        # Contrairement à KEYDOWN, cela continue de fonctionner quand on garde une touche enfoncée.
        keys = pygame.key.get_pressed()
        mapping = self.mappings[player]
        # Au départ, toutes les actions valent False : aucune n'est demandée.
        p = {action: False for action in mapping.values()}

        for key, action in mapping.items():
            if keys[key]:
                # Z et W peuvent demander la même action : un seul True suffit.
                p[action] = True

        # On transmet des actions simples au contrôleur, sans déplacer la voiture ici.
        return p
