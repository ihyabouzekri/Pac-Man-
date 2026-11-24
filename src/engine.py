import sys
import time
import math
import pygame
from src.player import Player
from src.levels import Level
from src.drawer import Drawer


class Engine:

    def __init__(self, config: dict, screen: pygame.Surface) -> None:
        config["cell_size"], config["width"], config["height"] = 65, 17, 17
        self.config = config
        self.screen = screen
        self.drawer = Drawer()
        try:
            self.drawer.load_images()
        except OSError as e:
            print(f"Error occured while loading the image."
                  f"{e}")
            pygame.quit()
            exit(1)

    def lunch_new_level(self, level_num: int) -> None:
        self.level = Level(self.config, level_num)

        # update attributes
        self.player = self.level.player
        self.ghosts = self.level.ghosts

    def run_game(self) -> None:
        self._move_elements()
        self._check_colisions()
        self._check_timers()
        self._check_level_state()  # valueError or exit
        self._draw_elements()

    def _move_elements(self) -> None:
        self.player.move()
        self._move_ghosts()

    def _move_ghosts(self) -> None:
        for ghost in self.ghosts:
            if not ghost.path:  # if the ghost has no path, update it
                ghost.update_path(
                    self.player.cell, self.player.move_direction)
            ghost.move()

    def _check_colisions(self) -> None:
        # incease gums eated +1 if normal gum,
        self.level.check_gums()
        # change ghost ghosts.mode + ghost.update_path()
        self.level.check_supergums()

        # colision with ghosts (only if the mode is not cheat)
        # for cheat mode
        if self.level.play_mode == "normal" and self.player.touchable:
            self._check_ghosts_colision()

    # player timer + ghosts timer
    def _check_timers(self) -> None:
        if self.level.ghosts_mode == "frightened":
            self.level.check_ghosts_timer()

        # player become untouchable when its eaten by ghost for 3 seconds
        # this condition is true as long as
        # check_player_timer didnt change the state
        if not self.player.touchable:
            self.player.check_player_timer()

    # colision methods
    def _check_ghosts_colision(self) -> None:
        # player positions: p_x1, p_x2, p_y1, p_y2
        x, y = self.player.player_pos()

        p_x = x + 0.5
        p_y = y + 0.5

        for ghost in self.ghosts:
            x, y = ghost.ghost_pos()

            g_x = x + 0.5
            g_y = y + 0.5

            if math.dist((p_x, p_y), (g_x, g_y)) <= 0.5:

                if ghost.mode == "chase":
                    self.player.lose_life()
                    self.player.touchable = False
                    self.player.respawn_timer = int(time.perf_counter())
                    return
                elif ghost.mode == "frightened":
                    ghost.mode = "eaten"
                    ghost.vitess = ghost.eaten_vitess
                    ghost.update_path(self.player.cell,
                                      self.player.move_direction)
                    Player.score += 20
                    return

    # pause time methods
    def save_pause_time(self) -> None:
        self.level.pause_start_time = int(time.perf_counter())

    def calculate_paused_time(self) -> None:
        paused_time = int(time.perf_counter()) - self.level.pause_start_time
        self.level.time_paused += paused_time

    # check level if finished or if the time is over
    def _check_level_state(self) -> None:
        level = self.level

        if level.total_gums == level.eaten_gums:
            print("you finished this level")
            sys.exit()

        now = time.perf_counter()
        level.passed_time = int(
            now - level.level_start_time - level.time_paused)

        if level.level_time - level.passed_time <= 0:
            raise ValueError("GAME OVER")

    # level info
    def _level_info(self) -> dict:
        return {
            "level": str(self.level.level_number),
            "lives": Player.lives,
            "time": self.level.level_time - self.level.passed_time,
            "score": Player.score,
            "mode": self.level.play_mode,
            "grid": self.level.grid
        }

    def _change_player_direction(self, event: pygame.event.Event) -> None:
        self.player.change_direction(event)

    def _change_game_mode(self) -> None:
        if self.level.play_mode == "normal":
            self.level.play_mode = "cheat"
        else:
            self.level.play_mode = "normal"

    def process_keydown(self, event: pygame.event.Event) -> None:
        if event.key == pygame.K_c:
            self._change_game_mode()
        else:
            self._change_player_direction(event)

    def _draw_elements(self) -> None:
        self.screen.blit(self.drawer.black_bg)
        self.drawer.draw_maze(self.screen, self.config["cell_size"],
                              self._level_info())
        self.drawer.draw_gums(self.screen, self.level.pacgums,
                              self.level.super_pacgums,
                              self.config["cell_size"])
        self.player.draw_player(self.screen, self.config["cell_size"])

        # draw ghosts
        for ghost in self.ghosts:
            ghost.draw(self.screen, self.config["cell_size"])
