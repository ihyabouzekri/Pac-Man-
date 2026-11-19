from mazegenerator import MazeGenerator
from src.validation import ConfigValidator
import sys, time, pygame, commentjson
from src.player import Player
from src.levels import Level


def get_config(config: str) -> dict:
    try:
        with open(config, "r") as f:
            content = commentjson.load(f)
        ConfigValidator(**content)
    except Exception:
        raise ValueError("invalid format on config file:", config)
    return content


class Engine:

    def __init__(self, config: dict):
        # maze dimentions
        config["cell_size"], config["width"], config["height"] = 65, 17, 17
        self.config = config

        # level tracker
        self.level = Level(config)

        # maze, player, ghosts
        self.maze = self.level.maze
        self.player = self.level.player
        self.ghosts = self.level.ghosts

    def prepare_display(self, screen=None):
        config = self.config
        cell_size = config["cell_size"]

        pygame.init()
        if not screen:
            self.screen = pygame.display.set_mode(
                ((config["width"] * cell_size) + (cell_size * 2),
                 (config["height"] * cell_size) + (cell_size * 2)))
        else:
            self.screen = screen

        pygame.display.set_caption("Our PacMan :D")
        self.maze.load_images()
    
    def lunch_new_level(self):
        Level.speed += 0.25  # adjust speed
        Level.level_number += 1
        self.level =  Level(self.config)

        # update attributes
        self.maze = self.level.maze
        self.player = self.level.player
        self.ghosts = self.level.ghosts
        self.maze.load_images()
    
    def _level_info(self) -> dict:
        return {
            "level": str(Level.level_number),
            "lives": Player.lives,
            "time": self.level.level_time - self.level.passed_time,
            "score": Player.score,
            "mode": self.level.play_mode
        }

    def draw_elements(self):
        self.screen.fill((10, 5, 5))
        self.maze.draw_maze(self.screen, self.config["cell_size"], self._level_info())
        self.maze.draw_gums(self.screen, self.level.pacgums, self.level.super_pacgums, self.config["cell_size"])
        self.player.draw_player(self.screen, self.config["cell_size"])

        # draw ghosts
        for ghost in self.ghosts:
            ghost.draw(self.screen, self.config["cell_size"])

    def change_player_direction(self, event):
        self.player.change_direction(event)

    def _move_ghosts(self):
        for ghost in self.ghosts:
            if not ghost.path:  # if the ghost has no path, update it
                ghost.update_path(
                    self.player.cell, self.player.move_direction)
            ghost.move()

    def _check_colisions(self):
        self.level.check_gums()
        self.level.check_supergums()  # incease gums eated +1 if normal gum, change ghost ghosts.mode + ghost.update_path()
        self.level.check_ghosts_timer()

        # colision with ghosts (only if the mode is not cheat)
        if self.level.play_mode == "normal" and self.player.touchable:
            self.level.check_ghosts_colision()

        if not self.player.touchable:  # player become untouchable when its eaten by ghost for 3 seconds, this condition is true as long as check_player_timer didnt change the state 
            self.level.check_player_timer()
        
        # check if level is completed
        self.level.check_level_state()

    def move_elements(self):
        self.player.move()
        self._move_ghosts()
        # colision with pacgums and super pacgums 
        self._check_colisions()


def main():
    # import the config from argv[1]
    config = get_config(sys.argv[1])
    # create the engine (maze, )
    engine = Engine(config)

    engine.prepare_display()

    clock = pygame.time.Clock()
    while True:
        for event in pygame.event.get():  # does this has anything to do with condition varaibel and mutex of queue?
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                engine.change_player_direction(event)

        # count distance + update player corrdinate (move player)
        try:
            engine.move_elements()
            engine.draw_elements()
            pygame.display.update()
        
        except SystemExit:
            if Level.level_number >= 10:
                break
            engine.lunch_new_level()
        
        except ValueError:
            print("Game Over!")
            break

        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":

    main()
