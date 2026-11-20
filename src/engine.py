from mazegenerator import MazeGenerator
import sys, time, pygame
from src.player import Player
from src.levels import Level
from src.drawer import Drawer


class Engine:

    def __init__(self, config: dict, screen):
        # maze dimentions
        config["cell_size"], config["width"], config["height"] = 65, 17, 17
        self.config = config
        self.screen = screen
        self.drawer = Drawer()
        self.drawer.load_images()

    def lunch_new_level(self, level_num):
        self.level =  Level(self.config, level_num)

        # update attributes
        self.player = self.level.player
        self.ghosts = self.level.ghosts

    
    def _level_info(self) -> dict:
        return {
            "level": str(self.level.level_number),
            "lives": Player.lives,
            "time": self.level.level_time - self.level.passed_time,
            "score": Player.score,
            "mode": self.level.play_mode,
            "grid": self.level.grid
        }

    def draw_elements(self):
        self.screen.blit(self.drawer.black_bg)
        self.drawer.draw_maze(self.screen, self.config["cell_size"], self._level_info())
        self.drawer.draw_gums(self.screen, self.level.pacgums, self.level.super_pacgums, self.config["cell_size"])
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

    def check_colisions(self):
        self.level.check_gums()
        self.level.check_supergums()  # incease gums eated +1 if normal gum, change ghost ghosts.mode + ghost.update_path()
        self.level.check_ghosts_timer()

        # colision with ghosts (only if the mode is not cheat)
        if self.level.play_mode == "normal" and self.player.touchable:
            self.level.check_ghosts_colision()

        if not self.player.touchable:  # player become untouchable when its eaten by ghost for 3 seconds, this condition is true as long as check_player_timer didnt change the state 
            self.player.check_player_timer()

    def move_elements(self):
        self.player.move()
        self._move_ghosts()
        # colision with pacgums and super pacgums
    
    def check_level_state(self):
        level = self.level

        if level.total_gums == level.eaten_gums:
            print("you finished this level")
            sys.exit()

        now = time.perf_counter()
        level.passed_time = now - level.level_start_time - level.time_paused

        if level.level_time - level.passed_time <= 0:
            raise ValueError("GAME OVER")
    
    def save_pause_time(self):
        self.level.pause_start_time = time.perf_counter()
    
    def calculate_paused_time(self):
        paused_time = time.perf_counter() - self.level.pause_start_time
        self.level.time_paused += paused_time

    def pause_time(self):
        # level_timer
        self.level_time = 110
        self.level_start_time = time.perf_counter()
        self.passed_time = 0

        
