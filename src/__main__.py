import json
from src.engine import Engine
from src.levels import Level
from src.validation import ConfigValidator
import commentjson
import sys
import pygame
from src.game import Game


def main():
    game = Game()
    user_name = ""

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                with open("pacman_scores.json", "w") as f:
                    json.dump(game.engine.drawer.highscores[:10],f)
                pygame.quit()
                sys.exit()

            # check mouse click
            if event.type == pygame.MOUSEBUTTONDOWN:
                game.check_click(event.pos)

            elif game.state == "GAME":
                if event.type == pygame.KEYDOWN:
                    game.engine.change_player_direction(event)

            elif game.state in ("WIN", "LOSE"):
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_BACKSPACE and game.name:
                        game.name = game.name[:-1]
                    elif len(game.name) < 10 and event.unicode.isalnum():
                        game.name += event.unicode

        game.draw_state()
        
        pygame.display.update()
        game.clock.tick(60)


if __name__ == "__main__":
    main()
