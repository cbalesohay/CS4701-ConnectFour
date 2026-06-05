import pygame
import sys
from pygame._freetype import Font as FTFont, init as ft_init

from models.board import P1, P2
from models.game_settings import GameSettings
from helpers.gui import WIN_W

BLACK = (0, 0, 0)
WHITE = (240, 240, 240)
GREY = (120, 120, 140)
DARK_GREY = (60, 60, 75)
BLUE = (28, 80, 180)
RED = (220, 50, 50)
YELLOW = (230, 200, 30)
GREEN = (40, 160, 80)
BG_COLOR = (30, 30, 45)

SCREEN_HEIGHT = 600
BUTTON_W = 260
BUTTON_H = 45
CORNER_RADIUS = 8
CENTER_X = WIN_W // 2

MIN_DEPTH = 0
MAX_DEPTH = 7


def make_font(size: int, bold: bool = False) -> FTFont:
    font = FTFont(None, size)
    font.strong = bold
    return font


def draw_button(surface, rect, label: str, font, selected: bool = False, color: tuple = None):
    if color is not None:
        bg = color
    else:
        bg = BLUE if selected else DARK_GREY

    pygame.draw.rect(surface, bg, rect, border_radius=CORNER_RADIUS)

    text_surf, text_rect = font.render(label, WHITE)
    tx = rect.centerx - text_rect.width // 2
    ty = rect.centery - text_rect.height // 2
    surface.blit(text_surf, (tx, ty))


def draw_label(surface, text: str, font, color: tuple, y: int):
    text_surf, text_rect = font.render(text, color)
    x = CENTER_X - text_rect.width // 2
    surface.blit(text_surf, (x, y))


def setup_screen() -> GameSettings:
    pygame.init()
    ft_init()

    screen = pygame.display.set_mode((WIN_W, SCREEN_HEIGHT))
    pygame.display.set_caption("Connect Four - Setup")
    clock = pygame.time.Clock()

    font_title = make_font(38, bold=True)
    font_heading = make_font(24, bold=True)
    font_button = make_font(20, bold=True)

    settings = GameSettings()

    btn_hvc = pygame.Rect(CENTER_X - BUTTON_W - 6, 115, BUTTON_W, BUTTON_H)
    btn_cvh = pygame.Rect(CENTER_X + 6, 115, BUTTON_W, BUTTON_H)
    btn_hvh = pygame.Rect(CENTER_X - BUTTON_W - 6, 165, BUTTON_W, BUTTON_H)
    btn_cvc = pygame.Rect(CENTER_X + 6, 165, BUTTON_W, BUTTON_H)

    btn_red = pygame.Rect(CENTER_X - BUTTON_W - 6, 255, BUTTON_W, BUTTON_H)
    btn_yellow = pygame.Rect(CENTER_X + 6, 255, BUTTON_W, BUTTON_H)

    btn_minus = pygame.Rect(CENTER_X - 120, 340, 50, BUTTON_H)
    btn_plus = pygame.Rect(CENTER_X + 70, 340, 50, BUTTON_H)

    btn_ab = pygame.Rect(CENTER_X - BUTTON_W - 6, 415, BUTTON_W, BUTTON_H)
    btn_move_order = pygame.Rect(CENTER_X + 6, 415, BUTTON_W, BUTTON_H)
    btn_start = pygame.Rect(CENTER_X - BUTTON_W // 2, 510, BUTTON_W, BUTTON_H)

    while True:
        screen.fill(BG_COLOR)

        draw_label(screen, "Connect Four", font_title, WHITE, 35)

        draw_label(screen, "Game Mode", font_heading, GREY, 88)
        draw_button(screen, btn_hvc, "Human vs AI", font_button, selected=(settings.mode == 'hvc'))
        draw_button(screen, btn_cvh, "AI vs Human", font_button, selected=(settings.mode == 'cvh'))
        draw_button(screen, btn_hvh, "Human vs Human", font_button, selected=(settings.mode == 'hvh'))
        draw_button(screen, btn_cvc, "AI vs AI", font_button, selected=(settings.mode == 'cvc'))

        draw_label(screen, "First Player", font_heading, GREY, 228)
        draw_button(screen, btn_red, "Red goes first", font_button,
                    selected=(settings.first_player == P1),
                    color=RED if settings.first_player == P1 else DARK_GREY)
        draw_button(screen, btn_yellow, "Yellow goes first", font_button,
                    selected=(settings.first_player == P2),
                    color=YELLOW if settings.first_player == P2 else DARK_GREY)

        draw_label(screen, f"Search Depth: {settings.depth}  (0 = fast, 7 = strong)",
                   font_heading, GREY, 313)
        draw_button(screen, btn_minus, "-", font_button)
        draw_button(screen, btn_plus, "+", font_button)

        draw_label(screen, "Search Options", font_heading, GREY, 390)
        ab_label = "Alpha-Beta: ON" if settings.use_ab else "Alpha-Beta: OFF"
        ab_color = BLUE if settings.use_ab else DARK_GREY
        draw_button(screen, btn_ab, ab_label, font_button, color=ab_color)

        mo_label = "Move Ordering: ON" if settings.use_move_order else "Move Ordering: OFF"
        mo_color = BLUE if settings.use_move_order else DARK_GREY
        draw_button(screen, btn_move_order, mo_label, font_button, color=mo_color)

        draw_button(screen, btn_start, "Start Game", font_button, color=GREEN)

        pygame.display.flip()
        clock.tick(30)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = pygame.mouse.get_pos()

                if btn_hvc.collidepoint(pos): settings.mode = 'hvc'
                if btn_cvh.collidepoint(pos): settings.mode = 'cvh'
                if btn_hvh.collidepoint(pos): settings.mode = 'hvh'
                if btn_cvc.collidepoint(pos): settings.mode = 'cvc'

                if btn_red.collidepoint(pos):
                    settings.first_player = P1
                if btn_yellow.collidepoint(pos):
                    settings.first_player = P2

                if btn_minus.collidepoint(pos) and settings.depth > MIN_DEPTH:
                    settings.depth -= 1
                if btn_plus.collidepoint(pos) and settings.depth < MAX_DEPTH:
                    settings.depth += 1

                if btn_ab.collidepoint(pos):
                    settings.use_ab = not settings.use_ab

                if btn_move_order.collidepoint(pos):
                    settings.use_move_order = not settings.use_move_order

                if btn_start.collidepoint(pos):
                    return settings
