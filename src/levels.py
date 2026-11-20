import random, pygame, time, sys, math
from mazegenerator.mazegenerator import MazeGenerator
from .player import Player
from src.ghosts import *


class Level:

    def __init__(self, config: dict, level_num: int):

        # config
        self.config = config
        self.speed = 1 + (level_num * 0.25)
        self.level_number = level_num

        # speeds
        self.player_speed = 4 * config["cell_size"]
        self.ghosts_speed = {
                "red": 1 * self.speed * config["cell_size"],
                "orange": 1 * self.speed * config["cell_size"],
                "blue": 1 * self.speed * config["cell_size"],
                "pink": 1 * self.speed * config["cell_size"]
                }

        # grid
        self.grid = self._create_maze()
        
        # gums
        self.super_pacgums, self.pacgums = self.set_pacgums(self.grid)
        self.total_gums = self._count_gums(self.pacgums)
        self.eaten_gums = 0

        # player
        self.player = Player(self.grid, self.player_speed, config["cell_size"], respawn=(config["width"] // 2, config["height"] // 2))
        self.play_mode = config["difficulty"]

        # ghosts
        self.ghosts = self._create_ghosts(self.ghosts_speed, config["cell_size"])
        self.ghosts_mode = "chase"

        # level_timer
        self.level_time = 110
        self.level_start_time = time.perf_counter()
        self.passed_time = 0

        # pause time
        self.time_paused = 0
        self.pause_start_time = 0

    def _create_maze(self):
        seed = 0 if self.level_number > 1 else self.config.get("seed", 42)
        maze_obj = MazeGenerator(seed = seed, 
                    size=(self.config["width"], self.config["height"]), perfect=False)

        return maze_obj.maze

    @staticmethod
    def _count_gums(pacgums):
        total = 0
        for coord in pacgums:
            if pacgums[coord]:
                total += 1

        return total
    
    def check_gums(self):
        gums = self.pacgums
        player = (int(self.player.cell.x), int(self.player.cell.y))

        if gums[player]:
            gums[player] = False
            self.eaten_gums += 1
            Player.score += 1

    def check_supergums(self):
        player = (int(self.player.cell.x), int(self.player.cell.y))
        super_gums = self.super_pacgums

        for index, gum in enumerate(super_gums):
            if player == gum:
                super_gums.pop(index)
                Player.score += 5

                # update ghost state and path (superpac gum was eaten by the player)
                self.change_ghosts_state("frightened")

    def _create_ghosts(self, ghosts_speed: dict[str, float], cell_size):
        return [
            RedGhost(self.grid, ghosts_speed["red"], cell_size),
            OrangeGhost(self.grid, ghosts_speed["orange"], cell_size),
            PinkGhost(self.grid, ghosts_speed["pink"], cell_size),
            BlueGhost(self.grid, ghosts_speed["blue"], cell_size)
        ]
    
    def change_ghosts_state(self, mode):
        self.ghosts_mode = mode
        
        for ghost in self.ghosts:
            if ghost.mode != "eaten":
                ghost.mode = mode
                ghost.update_path(self.player.cell, self.player.move_direction)
            # start a counter
            self.start_time = time.perf_counter()
        
    def check_ghosts_timer(self):
        if self.ghosts_mode == "frightened":
            current = time.perf_counter()

            if current - self.start_time >= 8:
                self.change_ghosts_state("chase")


    def check_ghosts_colision(self):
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
                    self.player.respawn_timer = time.perf_counter()
                    return
                elif ghost.mode == "frightened":
                    ghost.mode = "eaten"
                    ghost.update_path(self.player.cell, self.player.move_direction)
                    Player.score += 20
                    return

        # loop on ghosts
        # ghost positions: g_x1, g_x2, g_y1, g_y2
        # check against player postions (if (p_x1 < g_x1 < px2 or p_x1 < g_x2 < px2) and (p_y1 < g_y1 < py2 or p_y1 < g_y2 < py2))
            # ghost_mode = "chase": lose life + respawn player (after 2 seconds)
            # ghost_mode = "friethned": change ghost_mode = "eaten" + its path + respawn (after 2 seconds)

    @staticmethod
    def set_pacgums(grid: list[list[int]]) -> tuple[list[tuple], dict[tuple, bool]]:
        percentage = 50 / 100.0
        super_pacgums = [(0, 0), (0, len(grid) - 1), (len(grid[0]) - 1, 0), (len(grid[0]) - 1, len(grid) - 1)]
        pacgums = {}

        for y in range(len(grid)):
            for x in range(len(grid[0])):
                if grid[y][x] == 15:
                    pacgums[(x, y)] = False
                    continue
                if (x, y) not in super_pacgums and random.random() < percentage :  # we can add a %80 of set pacgums or not
                    pacgums[(x, y)] = True
                else :
                    pacgums[(x, y)] = False

        return super_pacgums, pacgums
