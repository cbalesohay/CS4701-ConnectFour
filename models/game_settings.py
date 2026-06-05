class GameSettings:
    def __init__(self, mode: str = 'hvc', first_player: int = 1, depth: int = 3, use_ab: bool = True, use_move_order: bool = True):
        self.mode: str = mode
        self.first_player: int = first_player
        self.depth: int = depth
        self.use_ab: bool = use_ab
        self.use_move_order: bool = use_move_order
