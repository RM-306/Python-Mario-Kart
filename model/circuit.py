from model.road_tile import RoadTile
from model.grass_tile import GrassTile
from model.ice_tile import IceTile
from model.dirt_tile import DirtTile
from model.void_tile import VoidTile
from model.boost_tile import BoostTile
from constants import TILE_SIZE, RACE_LAPS

# Ce nom regroupe les types de cases autorisés pour les indications de types.
# Le symbole | signifie ici « ou » : une case peut être l'un de ces types.
Tile = RoadTile | GrassTile | IceTile | DirtTile | VoidTile | BoostTile


class Circuit:
    """Grille du circuit, avec ses départs et ses checkpoints."""

    def __init__(self, grid: list[list[Tile]], name: str = "Circuit",
                 lap_count: int = RACE_LAPS):
        """Conserve la grille, le nom, les tours et les repères du circuit."""
        self.name = name
        self.lap_count = lap_count
        # La grille est une liste de lignes. Une ligne contient une liste de cases.
        self.grid = grid
        self.rows = len(grid)
        # Si la grille est vide, il n'y a pas de première ligne à lire.
        self.cols = len(grid[0]) if grid else 0
        # Départs et checkpoints : ils sont toujours sur une case de route
        self.start_positions: dict[int, tuple[int, int]] = {}
        self.checkpoint_ids: list[int] = []
        for grid_row in grid:
            for tile in grid_row:
                if not isinstance(tile, RoadTile):
                    # Les autres terrains n'ont pas d'attribut start_player ou checkpoint_id.
                    continue
                if tile.start_player is not None:
                    # Exemple : la clé 1 permet de retrouver la position du départ du joueur 1.
                    self.start_positions[tile.start_player] = (tile.col, tile.row)
                if (tile.checkpoint_id is not None
                        and tile.checkpoint_id not in self.checkpoint_ids):
                    # Plusieurs cases peuvent former le même checkpoint : on garde son numéro une fois.
                    self.checkpoint_ids.append(tile.checkpoint_id)

    def get_tile(self, col: int, row: int) -> Tile | None:
        """Renvoie une case, ou None si elle est en dehors du circuit."""
        if 0 <= row < self.rows and 0 <= col < self.cols:
            # L'ordre est important : d'abord la ligne, ensuite la colonne.
            return self.grid[row][col]
        # None sert à signaler une sortie de carte, qui sera traitée comme du vide.
        return None

    def get_tile_at_pixel(self, px: float, py: float) -> Tile | None:
        """Renvoie la case qui contient le point (px, py), ou None."""
        # // est une division entière. Avec des cases de 64 pixels, x=150 donne la colonne 2.
        # Une position négative reste hors carte : x=-1 donne la colonne -1.
        col = int(px // TILE_SIZE)
        row = int(py // TILE_SIZE)
        return self.get_tile(col, row)

    def pixel_width(self) -> int:
        """Calcule la largeur totale : nombre de colonnes multiplié par taille d'une case."""
        return self.cols * TILE_SIZE

    def pixel_height(self) -> int:
        """Calcule la hauteur totale : nombre de lignes multiplié par taille d'une case."""
        return self.rows * TILE_SIZE


# Plans des circuits : 16 colonnes x 12 lignes, une lettre par case
# R route, G herbe, I glace, D terre, V vide, P boost,
# 1 et 2 départs des joueurs, A B C checkpoints 1, 2 et 3,
# F ligne d'arrivée (sur la route)
# Les pistes restent entre les lignes 2 et 9 : les lignes 0-1 et 10-11 sont
# en partie cachées par les panneaux d'affichage (joueurs, vitesse).

# Circuit technique : un boost avant un virage serré, une épingle en glace
# au-dessus d'un trou, et une portion de terre avant la dernière ligne droite.
CIRCUIT_1 = [
    "GGGGGGGGGGGGGGGG",
    "GGGGGGGGGGGGGGGG",
    "GRRR1FRRRRPRRRGG",
    "GRRR2FRRRRPRRRGG",
    "GRRGVVVVVVVGRRGG",
    "GCCGGIIIIIGGAAGG",
    "GRRGGIIIIIGGRRGG",
    "GRRGGIIVIIGGRRGG",
    "GRRDDDDGRRBRRRGG",
    "GRRDDDDGRRBRRRGG",
    "GGGGGGGGGGGGGGGG",
    "GGGGGGGGGGGGGGGG",
]

# Lac gelé : une piste de glace en escalier autour d'un grand trou.
# Une glissade de trop, et c'est le retour au dernier checkpoint.
CIRCUIT_2 = [
    "GGGGGGGGGGGGGGGG",
    "GGGGGGGGGGGGGGGG",
    "GRRR1FIIIRGGGGGG",
    "GRRR2FIIIRGGGGGG",
    "GRRVVVVVRRPRRRGG",
    "GRRVVVVVRRPRRRGG",
    "GCCVVVVVVVVVAAGG",
    "GRRVVVVVVVVVRRGG",
    "GRRIIIIBIIIIRRGG",
    "GRRIIIIBIIIIRRGG",
    "GGGGGGGGGGGGGGGG",
    "GGGGGGGGGGGGGGGG",
]

# Chaque couple contient le nom affiché au menu et le plan utilisé pour construire la grille.
CIRCUITS = [
    ("Grand Prix", CIRCUIT_1),
    ("Lac gelé", CIRCUIT_2),
]

# B est ici le deuxième checkpoint ; les boosts utilisent P, pour ne pas les confondre.
CHECKPOINT_LETTERS = {"A": 1, "B": 2, "C": 3}


def create_first_circuit() -> Circuit:
    """Construit le premier circuit, comme dans la version initiale."""
    # Cette fonction est gardée pour les anciens appels et les tests du premier circuit.
    return create_circuit(0)


def create_circuit(index: int) -> Circuit:
    """Construit le circuit choisi à partir de son plan en texte."""
    name, layout = CIRCUITS[index]
    # On part d'une grille vide et on remplit une ligne après l'autre.
    grid = []
    for row, line in enumerate(layout):
        # enumerate donne le numéro de la ligne en même temps que son contenu.
        grid_row = []
        for col, letter in enumerate(line):
            # Chaque caractère du texte devient un véritable objet de case.
            if letter == "R":
                grid_row.append(RoadTile(col, row))
            elif letter == "1" or letter == "2":
                # int transforme le caractère « 1 » ou « 2 » en numéro de joueur.
                grid_row.append(RoadTile(col, row, start_player=int(letter)))
            elif letter == "F":
                grid_row.append(RoadTile(col, row, is_finish=True))
            elif letter in CHECKPOINT_LETTERS:
                # Le dictionnaire transforme A, B ou C en identifiant 1, 2 ou 3.
                grid_row.append(RoadTile(
                    col, row, checkpoint_id=CHECKPOINT_LETTERS[letter]))
            elif letter == "G":
                grid_row.append(GrassTile(col, row))
            elif letter == "I":
                grid_row.append(IceTile(col, row))
            elif letter == "D":
                grid_row.append(DirtTile(col, row))
            elif letter == "V":
                grid_row.append(VoidTile(col, row))
            elif letter == "P":
                grid_row.append(BoostTile(col, row))
            else:
                # On signale un plan incorrect plutôt que de créer une case au hasard.
                raise ValueError(f"Lettre inconnue dans le circuit : {letter}")
        # Une fois tous ses caractères lus, la ligne est ajoutée à la grille.
        grid.append(grid_row)
    # Le constructeur repère ensuite les départs et les checkpoints dans ces cases.
    return Circuit(grid, name)
