from helpers.setup_screen import setup_screen
from helpers.gui import ConnectFourGUI

while True:
    settings = setup_screen()
    ConnectFourGUI(settings.mode, settings.first_player, settings.depth, settings.use_ab, settings.use_move_order).run()
