import pygame
import sys
import time
import threading
from pygame._freetype import Font as FTFont, init as ft_init

from models.board import Board, EMPTY, P1, P2, ROWS, COLS
from algos.minimax import best_move
from helpers.stats_logger import log_game
from helpers.transcript import GameTranscript

BG_COLOR = (30, 30, 45)
BOARD_COLOR = (28, 80, 180)
EMPTY_COLOR = (50, 50, 70)
WHITE = (240, 240, 240)
GREY = (120, 120, 140)
RED = (220, 50, 50)
YELLOW = (230, 200, 30)

PIECE_COLOR = {P1: RED, P2: YELLOW}
PLAYER_NAME = {P1: "Red", P2: "Yellow"}

CELL_SIZE = 90
PIECE_RADIUS = 35
MARGIN = 10
HEADER_HEIGHT = 110

BOARD_PIXEL_W = COLS * CELL_SIZE
BOARD_PIXEL_H = ROWS * CELL_SIZE
WIN_W = BOARD_PIXEL_W + MARGIN * 2
WIN_H = HEADER_HEIGHT + BOARD_PIXEL_H + MARGIN * 2

AI_PAUSE_MS = 400


def make_font(size: int, bold: bool = False) -> FTFont:
    f = FTFont(None, size)
    f.strong = bold
    return f


def draw_text_centered(surface, font, text: str, color: tuple, center_x: int, center_y: int):
    text_surf, text_rect = font.render(text, color)
    x = center_x - text_rect.width // 2
    y = center_y - text_rect.height // 2
    surface.blit(text_surf, (x, y))


def cell_center(row: int, col: int) -> tuple:
    x = MARGIN + col * CELL_SIZE + CELL_SIZE // 2
    y = HEADER_HEIGHT + MARGIN + row * CELL_SIZE + CELL_SIZE // 2
    return x, y


def col_from_mouse_x(mouse_x: int):
    x = mouse_x - MARGIN
    if x < 0 or x >= BOARD_PIXEL_W:
        return None
    return x // CELL_SIZE


class ConnectFourGUI:
    def __init__(self, mode: str, first_player: int, depth: int, use_ab: bool = True, use_move_order: bool = True):
        pygame.init()
        ft_init()
        pygame.display.set_caption("Connect Four")
        self.screen = pygame.display.set_mode((WIN_W, WIN_H))
        self.clock = pygame.time.Clock()

        self.font_large = make_font(30, bold=True)
        self.font_small = make_font(18)

        self.mode = mode
        self.depth = depth
        self.use_ab = use_ab
        self.use_move_order = use_move_order
        self.first_player = first_player

        self.board = Board()
        self.turn = first_player
        self.game_over = False
        self.winner = None
        self.win_cells = []
        self.hover_col = None

        self.ai_thinking = False
        self.ai_result = None
        self.ai_pause = 0

        self.move_count = 0
        self.start_time = time.time()
        self.already_saved = False

        self.ai_moves = 0
        self.total_nodes = 0
        self.total_ai_ms = 0
        self.last_nodes = None
        self.last_ms = None

        mode_label = {
            'hvh': "Human vs Human",
            'hvc': "Human vs AI",
            'cvh': "AI vs Human",
            'cvc': "AI vs AI",
        }[mode]
        self.transcript = GameTranscript(
            mode_label, depth, PLAYER_NAME[first_player], use_ab, use_move_order
        )

    def is_ai_turn(self, player: int) -> bool:
        """Return True if it is the AI's turn for the given player in the current game mode."""
        if self.mode == 'cvc':
            return True
        if self.mode == 'hvc' and player == P2:
            return True
        if self.mode == 'cvh' and player == P1:
            return True
        return False

    def draw_header(self):
        if self.game_over:
            if self.winner:
                message = f"{PLAYER_NAME[self.winner]} wins!"
                color = PIECE_COLOR[self.winner]
            else:
                message = "It's a draw!"
                color = GREY
            subtitle = "Click anywhere to play again"
        else:
            who = "AI" if self.is_ai_turn(self.turn) else "Human"
            message = f"{PLAYER_NAME[self.turn]}'s turn  ({who})"
            color = PIECE_COLOR[self.turn]
            subtitle = f"Depth: {self.depth}  |  Move: {self.move_count}"

            if self.last_nodes is not None:
                subtitle += f"  |  AI: {self.last_nodes:,} nodes, {self.last_ms}ms"

        draw_text_centered(self.screen, self.font_large, message, color, WIN_W // 2, 25)
        draw_text_centered(self.screen, self.font_small, subtitle, GREY, WIN_W // 2, 60)

        if (not self.game_over
                and not self.is_ai_turn(self.turn)
                and self.hover_col is not None):
            preview_x = MARGIN + self.hover_col * CELL_SIZE + CELL_SIZE // 2
            preview_y = 90
            pygame.draw.circle(self.screen, PIECE_COLOR[self.turn],
                               (preview_x, preview_y), PIECE_RADIUS - 5)

    def draw_board(self):
        board_rect = pygame.Rect(MARGIN, HEADER_HEIGHT + MARGIN,
                                 BOARD_PIXEL_W, BOARD_PIXEL_H)
        pygame.draw.rect(self.screen, BOARD_COLOR, board_rect, border_radius=10)

        for row in range(ROWS):
            for col in range(COLS):
                cx, cy = cell_center(row, col)
                piece = self.board.grid[row][col]

                if piece == EMPTY:
                    pygame.draw.circle(self.screen, EMPTY_COLOR, (cx, cy), PIECE_RADIUS)
                else:
                    color = PIECE_COLOR[piece]
                    if (row, col) in self.win_cells:
                        flash_on = (pygame.time.get_ticks() // 300) % 2 == 0
                        color = WHITE if flash_on else PIECE_COLOR[piece]
                    pygame.draw.circle(self.screen, color, (cx, cy), PIECE_RADIUS)

    def draw(self):
        self.screen.fill(BG_COLOR)
        self.draw_header()
        self.draw_board()
        pygame.display.flip()

    def apply_move(self, col: int, nodes: int = None, ms: int = None):
        if col not in self.board.get_valid_cols():
            return

        row = self.board.drop_piece(col, self.turn)
        self.move_count += 1

        who = "AI" if self.is_ai_turn(self.turn) else "Human"
        self.transcript.log_move(
            self.move_count, PLAYER_NAME[self.turn], who, col, row, nodes, ms
        )

        if self.board.check_win(self.turn):
            self.game_over = True
            self.winner = self.turn
            self.win_cells = self.board.get_winning_cells(self.turn)
            self.save_results()
        elif self.board.is_full():
            self.game_over = True
            self.save_results()
        else:
            self.turn = P2 if self.turn == P1 else P1

    def save_results(self):
        if self.already_saved:
            return
        self.already_saved = True

        duration = time.time() - self.start_time
        winner_name = PLAYER_NAME[self.winner] if self.winner else None

        log_game(
            mode=self.mode, depth=self.depth, use_ab=self.use_ab,
            use_move_order=self.use_move_order,
            first_player=PLAYER_NAME[self.first_player],
            winner=winner_name, total_moves=self.move_count,
            duration_s=duration, ai_moves=self.ai_moves,
            total_nodes=self.total_nodes, total_ms=self.total_ai_ms,
        )

        self.transcript.log_result(
            winner=winner_name, total_moves=self.move_count,
            duration_s=duration, total_nodes=self.total_nodes,
            ai_moves=self.ai_moves, total_ms=self.total_ai_ms,
        )
        self.transcript.save()

    def start_ai_thread(self):
        self.ai_thinking = True
        self.ai_result = None

        board_copy = self.board.copy()
        player = self.turn

        def ai_worker():
            start = time.time()
            # +1 because best_move passes depth-1 to minimax; without it, depth=0 would skip the terminal check.
            col, nodes = best_move(board_copy, player,
                                   self.depth + 1, self.use_ab, self.use_move_order)
            ms = int((time.time() - start) * 1000)
            self.ai_result = (col, nodes, ms)

        threading.Thread(target=ai_worker, daemon=True).start()

    def run(self):
        while True:
            dt = self.clock.tick(30)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if self.game_over:
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        return
                    continue

                if self.is_ai_turn(self.turn):
                    continue

                if event.type == pygame.MOUSEMOTION:
                    self.hover_col = col_from_mouse_x(event.pos[0])

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    col = col_from_mouse_x(event.pos[0])
                    if col is not None and col in self.board.get_valid_cols():
                        self.apply_move(col)
                        if not self.game_over and self.is_ai_turn(self.turn):
                            self.ai_pause = AI_PAUSE_MS

            if not self.game_over and self.is_ai_turn(self.turn):
                if not self.ai_thinking and self.ai_result is None:
                    if self.ai_pause > 0:
                        self.ai_pause -= dt
                    else:
                        self.start_ai_thread()

                if self.ai_result is not None:
                    col, nodes, ms = self.ai_result
                    self.ai_result = None
                    self.ai_thinking = False

                    self.ai_moves += 1
                    self.total_nodes += nodes
                    self.total_ai_ms += ms
                    self.last_nodes = nodes
                    self.last_ms = ms

                    self.apply_move(col, nodes=nodes, ms=ms)

                    if not self.game_over and self.is_ai_turn(self.turn):
                        self.ai_pause = AI_PAUSE_MS

            self.draw()
