import json
import pygame, sys, commentjson, pathlib
from src.validation import ConfigValidator
from src.engine import Engine
from src.drawer import Drawer
from src.player import Player
from pydantic import ValidationError


def get_config(config: str) -> dict:
    if len(sys.argv) != 2:
        raise ValueError("Usage: python3 pac-man.py config.json")

    config_path = pathlib.Path(config)
    if config_path.suffix != ".json":
        raise ValueError("Config file must be a JSON file")

    try:
        with open(config, "r") as f:
            content = commentjson.load(f)
        ConfigValidator(**content)
        return content

    except OSError:
        print(f"Config file not found: {config}, using default config")
        exit(1)

    except ValidationError as e:
        for error in e.errors():
            print(f"Config validation error: {error['loc']} - {error['msg']}")
        print(f"Switch to using default config")
        return {
            "difficulty": "normal",
            "seed": 42
        }

    except Exception as e:
        print(f"Error reading config file, using default config")
        return {
            "difficulty": "normal",
            "seed": 42
        }


class Game():

    def __init__(self, width=1600, height=1800):

        self.config = get_config(sys.argv[1])
        pygame.init()
        pygame.display.set_caption("Our PacMan :D")
        self.screen = pygame.display.set_mode((width, height))
        self.clock = pygame.time.Clock()
        self.state = "MENU"
        self.name = ""
        self.score = 0
        self.scores = []
        self.engine = Engine(self.config, self.screen)
        self.alphanum = Drawer.alphanum
        self.levels = iter([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])

    @staticmethod
    def is_clicked(mx, my, bx, by, bw, bh):
        return bx <= mx <= bx + bw and by <= my <= by + bh

    def reset_game(self, state):
        self.state = state
        self.score = Player.score  # what this line do
        Player.score = 0
        Player.lives = 3
        self.levels = iter([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
    
    def draw_state(self):
        engine = self.engine
        self.screen.blit(engine.drawer.black_bg)

        if self.state == "MENU":
            self.screen.blit(engine.drawer.menu)

        elif self.state == "GAME":

            try:
                engine.run_game()
            except SystemExit:
                try:
                    level_num = next(self.levels)
                except StopIteration:
                    self.reset_game("WIN")  # you should show vectory message here   # should be careful with this one because it have to be 10 unique levels
                    return
                
                engine.lunch_new_level(level_num)
            except ValueError:  # when you lose a level
                self.reset_game("LOSE")

        elif self.state == "SCORES":
            self.screen.blit(engine.drawer.hscores)
            engine.drawer.print_scores(self)

        elif self.state == "INSTR":
            self.screen.blit(engine.drawer.instr)

        elif self.state == "PAUSE":
            self.screen.blit(engine.drawer.pause)

        elif self.state == "WIN":
            self.screen.blit(engine.drawer.win)
            engine.drawer.put_name(self, 186, 768)

        elif self.state == "LOSE":
            self.screen.blit(engine.drawer.lose)
            engine.drawer.put_name(self, 186, 768)

    def check_click(self, pos):
        mx, my = pos  # is this a tuple or Vector2 object

        if self.state == "MENU":
            
            if self.is_clicked(mx, my, 540, 700, 530, 122):# start game
                self.state = "GAME"
                level_num = next(self.levels)

                self.engine.lunch_new_level(level_num)

            elif self.is_clicked(mx, my, 440, 840, 735, 122):
                self.state = "SCORES"
            
            elif self.is_clicked(mx, my, 510, 990, 605, 122):
                self.state = "INSTR"
            
            elif self.is_clicked(mx, my, 672, 1133, 278, 122):
                with open("pacman_scores.json", "w") as f:
                    json.dump(self.engine.drawer.highscores[:10],f)
                pygame.quit()
                sys.exit()

        elif self.state == "SCORES":
            if self.is_clicked(mx, my, 670, 1425, 278, 122):
                self.state = "MENU"

        elif self.state == "INSTR":
            if self.is_clicked(mx, my, 670, 1425, 278, 122):
                self.state = "MENU"

        elif self.state == "GAME":
            if self.is_clicked(mx, my, 0, 0, 90, 110):
                self.state = "PAUSE"
                self.engine.save_pause_time()

        elif self.state == "PAUSE":
            if self.is_clicked(mx, my, 508, 796, 637, 161):
                self.state = "GAME"
                self.engine.calculate_paused_time()

            elif self.is_clicked(mx, my, 508, 985, 637, 161):
                self.reset_game("MENU")

        elif self.state in ("WIN", "LOSE"):
            if self.is_clicked(mx, my, 446, 1004, 314, 114) and len(self.name) >= 3:
                self.state = "MENU"
                self.engine.drawer.highscores.append((self.name, self.score))
                self.name = ""
