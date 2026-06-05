import csv
import os
from datetime import datetime

STATS_FILE = "game_stats.csv"

FIELDS = [
    "timestamp", "mode", "depth", "alpha_beta", "move_order", "first_player",
    "winner", "total_moves", "duration_s",
    "ai_moves", "avg_nodes_move", "avg_ms_move",
]

MODE_LABELS = {
    'hvh': "Human vs Human",
    'hvc': "Human vs AI",
    'cvh': "AI vs Human",
    'cvc': "AI vs AI",
}


def log_game(mode: str, depth: int, use_ab: bool, use_move_order: bool, first_player: str,
             winner: str, total_moves: int, duration_s: float,
             ai_moves: int = 0, total_nodes: int = 0, total_ms: int = 0):
    write_header = not os.path.isfile(STATS_FILE)

    avg_nodes = total_nodes // ai_moves if ai_moves > 0 else 0
    avg_ms = total_ms // ai_moves if ai_moves > 0 else 0

    with open(STATS_FILE, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)

        if write_header:
            writer.writeheader()

        writer.writerow({
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "mode": MODE_LABELS.get(mode, mode),
            "depth": depth,
            "alpha_beta": "ON" if use_ab else "OFF",
            "move_order": "ON" if use_move_order else "OFF",
            "first_player": first_player,
            "winner": winner if winner else "Draw",
            "total_moves": total_moves,
            "duration_s": round(duration_s, 1),
            "ai_moves": ai_moves,
            "avg_nodes_move": avg_nodes,
            "avg_ms_move": avg_ms,
        })
