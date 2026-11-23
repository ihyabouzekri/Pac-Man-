import random
import time
import pygame
from src.player import Player
from src.ghosts import RedGhost, BlueGhost, PinkGhost, OrangeGhost


class Level:

    def __init__(self, config: dict, level_num: int):

        # config
        self.config = config

        self.speed = 0.5 + (level_num * 0.25)  # cells per 60 frames
        self.level_number = level_num

        # speeds
        self.player_speed = 4 * config["cell_size"]
        self.ghosts_speed = {
                "red": 1 * self.speed,
                "orange": 1 * self.speed,
                "blue": 1 * self.speed,
                "pink": 1 * self.speed
                }

        # grid
        self.grid = self._create_maze()

        # gums
        self.super_pacgums, self.pacgums = self.set_pacgums(self.grid)
        self.total_gums = self._count_gums(self.pacgums)
        self.eaten_gums = 0

        # player
        self.player = Player(self.grid,
                             self.player_speed, config["cell_size"],
                             respawn=pygame.Vector2(config["width"] // 2,
                                                    config["height"] // 2))
        self.play_mode = config["difficulty"]

        # ghosts
        self.ghosts = self._create_ghosts(self.ghosts_speed,
                                          config["cell_size"])
        self.ghosts_mode = "chase"

        # level_timer
        self.level_time = 110
        self.level_start_time = time.perf_counter()
        self.passed_time = 0

        # pause time
        self.time_paused = 0
        self.pause_start_time = 0

    def _create_maze(self) -> list[list[int]]:
        seed = 0 if self.level_number > 1 else self.config.get("seed", 42)
        try:
            from mazegenerator.mazegenerator import MazeGenerator
            maze_obj = MazeGenerator(seed=seed,
                                     size=(self.config["width"],
                                           self.config["height"]),
                                     perfect=False)

        except Exception as e:
            print("Error generating maze:", e)
            pygame.quit()
            exit(1)

        return maze_obj.maze

    def _create_ghosts(self, ghosts_speed: dict[str, float], cell_size: int
                       ) -> list[RedGhost | OrangeGhost | PinkGhost |
                                 BlueGhost]:
        return [
            RedGhost(self.grid, ghosts_speed["red"], cell_size),
            OrangeGhost(self.grid, ghosts_speed["orange"], cell_size),
            PinkGhost(self.grid, ghosts_speed["pink"], cell_size),
            BlueGhost(self.grid, ghosts_speed["blue"], cell_size)
        ]

    @staticmethod
    def _count_gums(pacgums: dict[tuple[int, int], bool]) -> int:
        total = 0
        for coord in pacgums:
            if pacgums[coord]:
                total += 1

        return total

    def check_gums(self) -> None:
        gums = self.pacgums
        player = (int(self.player.cell.x), int(self.player.cell.y))

        if gums[player]:
            gums[player] = False
            self.eaten_gums += 1
            Player.score += 1

    # ghost mode change methods
    def change_ghosts_mode(self, mode: str) -> None:
        self.ghosts_mode = mode

        for ghost in self.ghosts:
            if ghost.mode != "eaten":
                ghost.mode = mode
                ghost.update_path(self.player.cell, self.player.move_direction)

    def check_ghosts_timer(self) -> None:
        current = time.perf_counter()

        if current - self.frightened_timer >= 8:
            self.change_ghosts_mode("chase")

    def check_supergums(self) -> None:
        player = (int(self.player.cell.x), int(self.player.cell.y))
        super_gums = self.super_pacgums

        for index, gum in enumerate(super_gums):
            if player == gum:
                super_gums.pop(index)
                Player.score += 5

                # update ghost state and path
                # (superpac gum was eaten by the player)
                self.change_ghosts_mode("frightened")

                # start a timer for frightened mode, so we can change the
                # ghosts mode back to chase after 8 seconds
                self.frightened_timer = time.perf_counter()
                for ghost in self.ghosts:
                    ghost.frightened_timer = self.frightened_timer

    @staticmethod
    def set_pacgums(grid: list[list[int]]) -> tuple[list[tuple],
                                                    dict[tuple, bool]]:
        percentage = 50 / 100.0
        super_pacgums = [(0, 0), (0, len(grid) - 1), (len(grid[0]) - 1, 0),
                         (len(grid[0]) - 1, len(grid) - 1)]
        pacgums = {}

        for y in range(len(grid)):
            for x in range(len(grid[0])):
                if grid[y][x] == 15:
                    pacgums[(x, y)] = False
                    continue
                if (x, y) not in super_pacgums and (
                        random.random() < percentage):
                    pacgums[(x, y)] = True
                else:
                    pacgums[(x, y)] = False

        return super_pacgums, pacgums
