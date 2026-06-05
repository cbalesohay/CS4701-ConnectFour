import os
from datetime import datetime
from models.board import ROWS

TRANSCRIPT_FILE = "game_transcript.txt"


class GameTranscript:
    def __init__(self, mode: str, depth: int, first_player: str, use_ab: bool, use_move_order: bool = True):
        self._lines = []
        game_num = self._next_game_number()
        ab_str = "ON" if use_ab else "OFF"
        mo_str = "ON" if use_move_order else "OFF"
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        self._lines += [
            "",
            "=" * 60,
            f"Game {game_num}  [{timestamp}]",
            f"Mode: {mode}  |  Depth: {depth}  |  First: {first_player}  |  Alpha-beta: {ab_str}  |  Move-order: {mo_str}",
            "=" * 60,
        ]

    def _next_game_number(self) -> int:
        if not os.path.isfile(TRANSCRIPT_FILE):
            return 1
        with open(TRANSCRIPT_FILE, "r") as f:
            return f.read().count("Game ") + 1

    def log_move(self, move_num: int, player_name: str, who: str,
                 col: int, row: int, nodes: int = None, ms: int = None):
        ai_stats = ""
        if nodes is not None:
            ai_stats = f"  [nodes: {nodes:,}  time: {ms}ms]"

        line = (f"Move {move_num:2d}: {player_name:6s} ({who:5s})"
                f" → column {col + 1}, row {ROWS - row}{ai_stats}")
        self._lines.append(line)

    def log_result(self, winner: str, total_moves: int, duration_s: float,
                   total_nodes: int = 0, ai_moves: int = 0, total_ms: int = 0):
        self._lines.append("-" * 60)

        if winner:
            self._lines.append(f"Result: {winner} wins!  "
                               f"({total_moves} moves, {duration_s:.1f}s)")
        else:
            self._lines.append(f"Result: Draw  "
                               f"({total_moves} moves, {duration_s:.1f}s)")

        if ai_moves > 0:
            avg_nodes = total_nodes // ai_moves
            avg_ms = total_ms // ai_moves
            self._lines.append(
                f"AI stats: {total_nodes:,} total nodes  |  "
                f"avg {avg_nodes:,} nodes/move  |  avg {avg_ms}ms/move"
            )

    def save(self):
        with open(TRANSCRIPT_FILE, "a") as f:
            f.write("\n".join(self._lines) + "\n")
