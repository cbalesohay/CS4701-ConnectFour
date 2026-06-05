from typing import List, Tuple, Optional

ROWS = 6
COLS = 7
EMPTY = 0
P1 = 1
P2 = 2

# (row-delta, col-delta) for: horizontal, vertical, diagonal\, diagonal/
DIRECTIONS = [(0, 1), (1, 0), (1, 1), (1, -1)]


class Board:
    def __init__(self):
        self.grid: List[List[int]] = [[EMPTY] * COLS for _ in range(ROWS)]

    def copy(self) -> 'Board':
        new_board = Board()
        new_board.grid = [row[:] for row in self.grid]
        return new_board

    def get_valid_cols(self) -> List[int]:
        return [col for col in range(COLS) if self.grid[0][col] == EMPTY]

    def drop_piece(self, col: int, player: int) -> int:
        for row in range(ROWS - 1, -1, -1):
            if self.grid[row][col] == EMPTY:
                self.grid[row][col] = player
                return row
        return -1  # column is full; caller should check validity before calling

    def is_full(self) -> bool:
        return not self.get_valid_cols()

    def _check_line(self, row: int, col: int, dr: int, dc: int, player: int) -> Optional[List[Tuple[int, int]]]:
        cells = []
        for i in range(4):
            r = row + dr * i
            c = col + dc * i
            if r < 0 or r >= ROWS or c < 0 or c >= COLS:
                return None
            if self.grid[r][c] != player:
                return None
            cells.append((r, c))
        return cells

    def find_win(self, player: int) -> Optional[List[Tuple[int, int]]]:
        """Return the 4 winning cells if player has won, otherwise None."""
        for r in range(ROWS):
            for c in range(COLS):
                for dr, dc in DIRECTIONS:
                    cells = self._check_line(r, c, dr, dc, player)
                    if cells is not None:
                        return cells
        return None

    def check_win(self, player: int) -> bool:
        return self.find_win(player) is not None

    def get_winning_cells(self, player: int) -> List[Tuple[int, int]]:
        return self.find_win(player) or []
