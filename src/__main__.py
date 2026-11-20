from src.engine import Engine
from src.levels import Level
from src.validation import ConfigValidator
import commentjson
import sys
import pygame
from src.game import Game

BG = (25, 25, 25)


def main():
    game = Game()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # check mouse click
            if event.type == pygame.MOUSEBUTTONDOWN:
                game.check_click(event.pos)

            elif game.state == "GAME":
                if event.type == pygame.KEYDOWN:
                    game.engine.change_player_direction(event)

        game.draw_state()
        
        pygame.display.update()
        game.clock.tick(60)


if __name__ == "__main__":
    main()
