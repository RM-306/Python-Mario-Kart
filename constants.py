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
CAR_GRIP = 0.1  # vitesse sur le côté au-delà de laquelle on dérape
CAR_DRIFT_FRICTION = 0.03  # frottement du sol pendant le dérapage


class GameState:
    MENU = "menu"
    RACING = "racing"


# --- Couleurs UI ---
COLOR_BG = (15, 15, 25)
COLOR_TEXT = (240, 240, 240)
COLOR_ACCENT = (255, 200, 0)
COLOR_PANEL = (30, 30, 50)
COLOR_PANEL_BORDER = (60, 60, 100)
CAR_COLOR = (255, 60, 170)