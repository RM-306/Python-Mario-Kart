# Kart-Engine v2.3
WINDOW_WIDTH = 1024
WINDOW_HEIGHT = 768
FPS = 60

TILE_SIZE = 64
GRID_COLS = 16
GRID_ROWS = 12

CAR_ACCELERATION = 0.07
CAR_WIDTH = 30
CAR_HEIGHT = 50 
CAR_AIR_FRICTION = 0.015 
CAR_STOP_SPEED = 0.04 

CAR_MAX_STEERING_ANGLE = 30  # degrés
CAR_STEERING_SPEED = 2.5  # degrés par frame
CAR_STEERING_RETURN = 4  # retour des roues au centre
CAR_WHEELBASE = 40  # distance entre les roues avant et arrière 



RACE_LAPS = 3  # nombre de tours pour gagner


class GameState:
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
PLAYER_COLORS = {1: (255, 60, 170), 2: (0, 200, 255)}
