import random, pygame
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
        for y in gums:
            for x, col in enumerate(gums[y]):
                if col:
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

    def __init__(self, config: dict, player_speed: float, ghosts_speed: dict[str, float]):

        # maze + grid
        self.maze = Maze(config, config["width"], config["height"])
        self.grid = self.maze.grid
        
        # gums
        self.super_pacgums, self.pacgums = self.set_pacgums(self.grid)

        # player
        self.player = Player(self.grid, player_speed, config["cell_size"], respawn=(config["width"] // 2, config["height"] // 2))

        # ghosts
        self.ghosts = self._create_ghosts(ghosts_speed, config["cell_size"])

    def _create_ghosts(self, ghosts_speed: dict[str, float], cell_size):
        return [
            RedGhost(self.grid, ghosts_speed["red"], cell_size),
            OrangeGhost(self.grid, ghosts_speed["orange"], cell_size),
            PinkGhost(self.grid, ghosts_speed["pink"], cell_size),
            BlueGhost(self.grid, ghosts_speed["blue"], cell_size)
        ]

    @staticmethod
    def set_pacgums(grid: list[list[int]]) -> tuple[list[tuple], list[tuple]]:
        percentage = 50 / 100.0
        super_pacgums = [(0, 0), (0, len(grid) - 1), (len(grid[0]) - 1, 0), (len(grid[0]) - 1, len(grid) - 1)]
        pacgums = {}

        for y in range(len(grid)):
            pacgums[y] = []
            for x in range(len(grid[0])):
                if grid[y][x] == 15:
                    pacgums[y].append(False)
                    continue
                if (x, y) not in super_pacgums and random.random() < percentage :  # we can add a %80 of set pacgums or not
                    pacgums[y].append(True)
                else :
                    pacgums[y].append(False)

        return super_pacgums, pacgums
