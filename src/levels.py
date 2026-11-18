import random, pygame, time, sys, math
from mazegenerator.mazegenerator import MazeGenerator
from .player import Player
from src.ghosts import *


# wall bit flags
N, E, S, W = 1, 2, 4, 8


class Maze:

    def __init__(self, config: dict, width: int = 15, height: int = 15):
        self.grid = self.prepare_maze(config, width, height)

    def prepare_maze(self, config: dict, width: int, height: int
                     ) -> list[list[int]]:
        maze_obj = MazeGenerator(
                    size=(width, height), seed=config.get("seed", 42), perfect=False)

        return maze_obj.maze

    def load_images(self):
        self._load_wall_images()
        self._load_gums_images()
    
    def _load_wall_images(self):
        self.horizontal = pygame.image.load(
            "graphics/walls/horizontal.png").convert_alpha()
        self.vertical = pygame.image.load(
            "graphics/walls/vertical.png").convert_alpha()
        self.full = pygame.image.load(
            "graphics/walls/full.png").convert_alpha()
    
    def _load_gums_images(self):
        self.gum = pygame.image.load("graphics/gums/pacgum.png")
        self.super_gum = pygame.image.load("graphics/gums/super_pacgum.png")
    
    def draw_gums(self, screen, gums, super_gums, cell_size: int):
        for coord in gums:
            if gums[coord]:
                x, y = coord
                screen.blit(self.gum, (x * cell_size + cell_size, y * cell_size + cell_size))
        
        for gum in super_gums:
            x, y = gum
            screen.blit(self.super_gum, (x * cell_size + cell_size, y * cell_size + cell_size))

    def draw_maze(self, screen, cell_size: int):
        for y, row in enumerate(self.grid):
            for x, cell in enumerate(row):
                px, py = x * cell_size + cell_size, y * cell_size + cell_size

                # straight walls
                if (cell & N) and (cell & W) and (cell & E) and (cell & S):
                    screen.blit(self.full, (px, py))
                    continue
                if cell & N and y != 0 and self.grid[y - 1][x] != 15:
                    screen.blit(self.horizontal, (px, py))
                if cell & W and x != 0 and self.grid[y][x - 1] != 15:
                    screen.blit(self.vertical, (px, py))
                
                # this draws borders
                if x == len(row) - 1:
                    screen.blit(self.full, (px + cell_size, py))
                if y == len(self.grid) - 1:
                    screen.blit(self.full, (px, py + cell_size))
                if y == 0:
                    screen.blit(self.full, (px, py - cell_size))
                if x == 0:
                    screen.blit(self.full, (px - cell_size, py))

        # corners, drawn last so they cover the ends of the walls
        screen.blit(self.full, (len(self.grid[0]) * cell_size + cell_size, 0))
        screen.blit(self.full, (0, 0))
        screen.blit(self.full, (0, len(self.grid) * cell_size + cell_size))
        screen.blit(self.full, (
            len(self.grid[0]) * cell_size + cell_size,
            len(self.grid) * cell_size + cell_size))


class Level:

    level_number = 1
    speed = 1.25

    def __init__(self, config: dict):

        # config
        self.config = config

        # speeds
        self.player_speed = 4 * config["cell_size"]
        self.ghosts_speed = {
                "red": 1 * Level.speed * config["cell_size"],
                "orange": 1 * Level.speed * config["cell_size"],
                "blue": 1 * Level.speed * config["cell_size"],
                "pink": 1 * Level.speed * config["cell_size"]
                }

        # maze + grid
        self.maze = Maze(config, config["width"], config["height"])
        self.grid = self.maze.grid
        
        # gums
        self.super_pacgums, self.pacgums = self.set_pacgums(self.grid)
        self.total_gums = self._count_gums()
        self.eaten_gums = 0

        # player
        self.player = Player(self.grid, self.player_speed, config["cell_size"], respawn=(config["width"] // 2, config["height"] // 2))
        self.play_mode = "normal"

        # ghosts
        self.ghosts = self._create_ghosts(self.ghosts_speed, config["cell_size"])
        self.ghosts_mode = "chase"

    def _count_gums(self):
        total = 0
        for coord in self.pacgums:
            if self.pacgums[coord]:
                total += 1

        return total
    
    def check_gums(self):
        gums = self.pacgums
        player = (int(self.player.cell.x), int(self.player.cell.y))

        if gums[player]:
            gums[player] = False
            self.eaten_gums += 1

    def check_supergums(self):
        player = (int(self.player.cell.x), int(self.player.cell.y))
        super_gums = self.super_pacgums

        for index, gum in enumerate(super_gums):
            if player == gum:
                super_gums.pop(index)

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
    
    def check_level_state(self):
        if self.total_gums == self.eaten_gums:
            print("you finished this level")
            sys.exit()
        
    def check_ghosts_timer(self):
        if self.ghosts_mode == "frightened":
            current = time.perf_counter()

            if current - self.start_time >= 8:
                self.change_ghosts_state("chase")
    
    def check_player_timer(self):
        now = time.perf_counter()

        if now - self.player.respawn_timer >= 5:
            self.player.touchable = True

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
