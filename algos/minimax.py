import math
from models.board import Board, ROWS, COLS, EMPTY, P1, P2

# Center columns are tried first — they tend to be stronger moves.
# This helps alpha-beta pruning cut off more branches early.
COL_ORDER = sorted(range(COLS), key=lambda c: abs(c - COLS // 2))

# Pre-compute all 69 windows once at startup (board dimensions never change).
# 24 horizontal + 21 vertical + 12 diagonal/ + 12 diagonal\
def _all_windows():
    windows = []
    for r in range(ROWS):  # horizontal
        for c in range(COLS - 3):
            windows.append([(r, c + i) for i in range(4)])
    for c in range(COLS):  # vertical
        for r in range(ROWS - 3):
            windows.append([(r + i, c) for i in range(4)])
    for r in range(3, ROWS):  # diagonal /
        for c in range(COLS - 3):
            windows.append([(r - i, c + i) for i in range(4)])
    for r in range(ROWS - 3):  # diagonal \
        for c in range(COLS - 3):
            windows.append([(r + i, c + i) for i in range(4)])
    return windows

ALL_WINDOWS = _all_windows()


def opponent(player: int) -> int:
    """Return the other player (P1 ↔ P2)."""
    return P2 if player == P1 else P1


def evaluate(board: Board, player: int) -> int:
    """
    Threat-based evaluation.

    A THREAT is an empty cell that, if filled by a player, would complete a
    four-in-a-row.  We find threats by scanning every window of 4 cells and
    looking for ones that have exactly 3 of one player's pieces and 1 empty.

    Threats are split into two types:
      - IMMEDIATE: the empty cell is currently playable (accessible by gravity)
      - FUTURE:    the empty cell is blocked until more pieces are placed below it

    DOUBLE THREAT: if a player has 2 or more immediate threats, the opponent
    can only block one of them — so a win is nearly guaranteed.  This is
    weighted very heavily.

    Returns a score from player's perspective:
      positive = good for player,  negative = bad for player
    """
    grid = board.grid
    opp = opponent(player)

    def is_accessible(row, col):
        """
        A cell is accessible (playable right now) only if gravity allows it.
        Pieces fall to the lowest empty row in a column, so a cell is playable
        when it is either:
          - The bottom row (row 5), or
          - The cell directly below it is already occupied.
        """
        return row == ROWS - 1 or grid[row + 1][col] != EMPTY

    # Counters for each type of threat
    player_immediate = 0  # threats player can act on right now
    player_future = 0  # threats that will become immediate later
    opp_immediate = 0
    opp_future = 0
    player_potential = 0  # 2-in-a-row with 2 empty (early-stage threats)
    opp_potential = 0

    for cells in ALL_WINDOWS:
        values = [grid[r][c] for r, c in cells]

        p = values.count(player)
        o = values.count(opp)
        e = values.count(EMPTY)

        # A window containing both players' pieces is useless — skip it
        if p > 0 and o > 0:
            continue

        if p == 3 and e == 1:
            # Player has 3 pieces in this window with 1 empty cell — a threat!
            empty_row, empty_col = cells[values.index(EMPTY)]
            if is_accessible(empty_row, empty_col):
                player_immediate += 1  # can be played right now
            else:
                player_future += 1  # blocked for now

        elif o == 3 and e == 1:
            # Opponent has a threat
            empty_row, empty_col = cells[values.index(EMPTY)]
            if is_accessible(empty_row, empty_col):
                opp_immediate += 1
            else:
                opp_future += 1

        elif p == 2 and e == 2:
            # Early-stage threat — two pieces with room to grow
            player_potential += 1

        elif o == 2 and e == 2:
            opp_potential += 1

    score = 0

    # Immediate threats are the most valuable — opponent must respond right away
    score += player_immediate * 30
    score -= opp_immediate * 30

    # Double threat bonus — two immediate threats cannot both be blocked
    if player_immediate >= 2:
        score += 500
    if opp_immediate >= 2:
        score -= 500

    # Future threats still matter; they become immediate as the board fills up
    score += player_future * 5
    score -= opp_future * 5

    # Weak bonus for early-stage potential
    score += player_potential * 1
    score -= opp_potential * 1

    return score


def best_move(board: Board, player: int, depth: int, use_ab: bool = True, use_move_order: bool = True) -> tuple:
    """
    Entry point: return the best column for player to drop into,
    plus the total number of nodes (states) explored.
    Returns (col, nodes_explored).
    """
    nodes = 0
    opp = opponent(player)
    # Center-first ordering improves alpha-beta pruning; disable to compare performance.
    col_order = COL_ORDER if use_move_order else list(range(COLS))

    def minimax(board: Board, depth: int, alpha: float, beta: float, is_maximizing: bool) -> int:
        """
        Recursively score a board position using minimax with optional alpha-beta pruning.

        is_maximizing: True when it is the AI player's turn to move,
                       False when it is the opponent's (minimizing) turn.
        Returns a score from the AI player's perspective:
          large positive = good for AI, large negative = bad for AI.
        """
        nonlocal nodes
        nodes += 1

        valid = [c for c in col_order if c in board.get_valid_cols()]

        if not valid:  # board is full — draw
            return 0
        if depth == 0:  # reached the search depth limit — use heuristic
            return evaluate(board, player)

        if is_maximizing:
            best = -math.inf
            for col in valid:
                b = board.copy()
                b.drop_piece(col, player)
                if b.check_win(player):
                    return 10000 + depth  # +depth prefers sooner wins
                score = minimax(b, depth - 1, alpha, beta, False)
                best = max(best, score)
                if use_ab:
                    alpha = max(alpha, score)
                    if alpha >= beta:
                        break  # beta cutoff — MIN would never allow this branch
            return best

        else:
            best = math.inf
            for col in valid:
                b = board.copy()
                b.drop_piece(col, opp)
                if b.check_win(opp):
                    return -10000 - depth  # -depth avoids loss as long as possible
                score = minimax(b, depth - 1, alpha, beta, True)
                best = min(best, score)
                if use_ab:
                    beta = min(beta, score)
                    if alpha >= beta:
                        break  # alpha cutoff — MAX would never allow this branch
            return best

    valid = [c for c in col_order if c in board.get_valid_cols()]
    best_col = valid[0]
    best_score = -math.inf
    alpha = -math.inf
    beta = math.inf

    for col in valid:
        b = board.copy()
        b.drop_piece(col, player)
        if b.check_win(player):
            return col, nodes  # immediate win — no need to search further
        # depth-1: best_move handles the MAX root move; minimax sees one fewer ply.
        # No beta cutoff here: beta starts at inf and is never narrowed at root level.
        score = minimax(b, depth - 1, alpha, beta, False)
        if score > best_score:
            best_score = score
            best_col = col
        if use_ab:
            alpha = max(alpha, score)

    return best_col, nodes
