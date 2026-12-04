# Ces valeurs communes sont regroupées ici pour éviter de les recopier dans plusieurs fichiers.
# Les tailles sont en pixels. Les couleurs sont des triplets (rouge, vert, bleu) de 0 à 255.
WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
# Nombre maximal d'images calculées par seconde dans la boucle principale.
FPS = 60

# Une case du circuit est un carré de 64 pixels de côté.
TILE_SIZE = 64
GRID_COLS = 16
GRID_ROWS = 12

# Accélération ajoutée à chaque mise à jour lorsque le joueur maintient une commande.
CAR_ACCELERATION = 0.07
CAR_WIDTH = 30
CAR_HEIGHT = 50 
# Fraction de vitesse perdue à chaque mise à jour à cause de l'air.
CAR_AIR_FRICTION = 0.015 
CAR_STOP_SPEED = 0.04 

CAR_MAX_STEERING_ANGLE = 30  # degrés
CAR_STEERING_SPEED = 2.5  # degrés par frame
CAR_STEERING_RETURN = 4  # retour des roues au centre
CAR_WHEELBASE = 40  # distance entre les roues avant et arrière 



RACE_LAPS = 3  # nombre de tours pour gagner
COUNTDOWN_SECONDS = 3  # compte à rebours avant le départ


class GameState:
    """Noms des trois écrans possibles ; un seul de ces états est actif à la fois."""
    MENU = "menu"
    CIRCUIT_SELECTION = "circuit_selection"
    RACING = "racing"


# --- Couleurs UI ---
COLOR_BG = (15, 15, 25)
COLOR_TEXT = (240, 240, 240)
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)
# Couleur de la voiture de chaque joueur
# Les mêmes couleurs servent aux voitures, compteurs et panneaux de victoire.
PLAYER_COLORS = {1: (255, 60, 170), 2: (0, 200, 255)}
