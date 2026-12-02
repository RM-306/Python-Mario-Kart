# Kart-Engine v2.3
from model.road_tile import RoadTile


class RaceCoordinator:
    """Garde les résultats de la course, séparément pour chaque joueur.

    Cette classe ne lit pas le clavier et ne dessine rien.
    Elle reçoit la case sous une voiture et met à jour sa progression.
    """

    def __init__(self, start_positions: dict[int, tuple[int, int]],
                 checkpoint_count: int, lap_count: int):
        """
        Prépare une course vide pour chaque joueur.

        Parameters
        ----------
        start_positions : dict[int, tuple[int, int]]
            Case de départ (colonne, ligne) de chaque joueur
        checkpoint_count : int
            Nombre de checkpoints du circuit, numérotés de 1 à checkpoint_count
        lap_count : int
            Nombre de tours pour gagner
        """
        # Ces deux nombres viennent du circuit chargé.
        self.checkpoint_count = checkpoint_count
        self.lap_count = lap_count
        # Checkpoints validés pendant le tour en cours, dans l'ordre
        self.passed_checkpoints: dict[int, list[int]] = {}
        # Tours terminés
        self.laps: dict[int, int] = {}
        # Case où revient la voiture après une chute
        self.last_checkpoint: dict[int, tuple[int, int]] = {}
        # Numéro du premier joueur à finir tous ses tours, None avant
        self.winner: int | None = None
        # Exemple : {1: (4, 1), 2: (4, 2)} donne une position par joueur.
        # Chaque joueur reçoit sa propre liste : leurs progrès ne se mélangent pas.
        for player, position in start_positions.items():
            self.passed_checkpoints[player] = []
            self.laps[player] = 0
            # Avant le premier checkpoint, on revient au départ
            self.last_checkpoint[player] = position

    def register_tile(self, player: int, tile) -> None:
        """
        Met à jour la course quand une voiture est sur une case.

        Un checkpoint ne compte que s'il est le suivant dans l'ordre.
        La ligne d'arrivée ne compte un tour que si tous les checkpoints
        du tour ont été validés.

        Parameters
        ----------
        player : int
            Numéro du joueur (1 ou 2)
        tile : Tile | None
            Case sous la voiture, None hors de la carte
        """
        # None signifie ici qu'aucun joueur n'a encore gagné.
        # isinstance vérifie le type de la case. Les repères sont sur la route.
        # Après la victoire, aucune nouvelle validation ne doit être faite.
        if self.winner is not None or not isinstance(tile, RoadTile):
            return

        # passed désigne la liste du joueur concerné, pas celle de l'adversaire.
        passed = self.passed_checkpoints[player]
        if tile.checkpoint_id is not None:
            # Rester sur le checkpoint ou en sauter un ne change rien :
            # seul le checkpoint suivant est validé
            # Avec [] on attend C1 ; avec [1] on attend C2 ; avec [1, 2] on attend C3.
            if tile.checkpoint_id == len(passed) + 1:
                # append ajoute le numéro à la fin de la liste existante.
                passed.append(tile.checkpoint_id)
                # On retient la case atteinte pour un éventuel retour après chute.
                self.last_checkpoint[player] = (tile.col, tile.row)

        # Une arrivée seule ne suffit pas : tous les checkpoints doivent être validés.
        elif tile.is_finish and len(passed) == self.checkpoint_count:
            # Tour terminé : on repart pour un nouveau tour
            self.laps[player] += 1
            # La liste vide impose de refaire les checkpoints au tour suivant.
            # Elle empêche aussi de gagner un autre tour en restant sur l'arrivée.
            self.passed_checkpoints[player] = []
            self.last_checkpoint[player] = (tile.col, tile.row)
            # On compare les tours terminés au nombre demandé pour gagner.
            if self.laps[player] == self.lap_count:
                self.winner = player
