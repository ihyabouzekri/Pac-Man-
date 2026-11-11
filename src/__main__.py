from mazegenerator import MazeGenerator
import commentjson
from .validation import ConfigValidator
import sys, time
import pygame
from player import Player
from ghosts import *

def get_config(config: str) -> dict:
    try:
        with open(config, "r") as f:
            content = commentjson.load(f)
        ConfigValidator(**content)
    except Exception:
        raise ValueError("invalid format on config file:", config)
    return content


# wall bit flags
N, E, S, W = 1, 2, 4, 8


class Maze:

    def __init__(self, config: dict, width: int = 20, height: int = 20):
        self.maze = self.prepare_maze(config, width, height)

    def prepare_maze(self, config: dict, width: int, height: int
                     ) -> list[list[int]]:
        maze_obj = MazeGenerator(
                    size=(width, height), seed=config.get("seed", 42))

        return maze_obj.maze

    def load_images(self):
        self.horizontal = pygame.image.load(
            "graphics/walls/horizontal.png").convert_alpha()
        self.vertical = pygame.image.load(
            "graphics/walls/vertical.png").convert_alpha()
        self.full = pygame.image.load(
            "graphics/walls/full.png").convert_alpha()

    def draw_maze(self, screen, cell_size: int):
        for y, row in enumerate(self.maze):
            for x, cell in enumerate(row):
                px, py = x * cell_size + cell_size, y * cell_size + cell_size

                # straight walls
                if (cell & N) and (cell & W) and (cell & E) and (cell & S):
                    screen.blit(self.full, (px, py))
                    continue
                if cell & N and y != 0 and self.maze[y - 1][x] != 15:
                    screen.blit(self.horizontal, (px, py))
                if cell & W and x != 0 and self.maze[y][x - 1] != 15:
                    screen.blit(self.vertical, (px, py))
                if x == len(row) - 1:
                    screen.blit(self.full, (px + cell_size, py))
                if y == len(self.maze) - 1:
                    screen.blit(self.full, (px, py + cell_size))
                if y == 0:
                    screen.blit(self.full, (px, py - cell_size))
                if x == 0:
                    screen.blit(self.full, (px - cell_size, py))

                # corners, drawn last so they cover the ends of the walls
        screen.blit(self.full, (len(self.maze[0]) * cell_size + cell_size, 0))
        screen.blit(self.full, (0, 0))
        screen.blit(self.full, (0, len(self.maze) * cell_size + cell_size))
        screen.blit(self.full, (
            len(self.maze[0]) * cell_size + cell_size,
            len(self.maze) * cell_size + cell_size))


class Engine:

    def __init__(self, config: dict):
        self.cell_size = 60
        self.width = 20
        self.height = 20
        self.maze = Maze(config, self.width, self.height)
        self.player = Player(self.maze.maze, 0.45)  # 60 pixel / 400 ms = 0.15

    def prepare_display(self):
        pygame.init()
        self.screen = pygame.display.set_mode(
            ((self.width * self.cell_size) + (self.cell_size * 2),
             (self.height * self.cell_size) + (self.cell_size * 2)))
        pygame.display.set_caption("My Pygame Window")
        self.maze.load_images()

    def draw_elements(self):
        self.screen.fill((10, 5, 5))
        self.maze.draw_maze(self.screen, self.cell_size)
        self.player.draw_player(self.screen, self.cell_size)

    def change_player_direction(self, event):
        self.player.change_direction(event)

    def move_player(self):
        self.player.move()

    def update_player_coordinates(self, old_frame: float):
        # calculate dT (delta time) to use it to calculate distance
        current_frame = time.perf_counter()
        dt = (current_frame - old_frame) * 1000  # convert to ms (its in seconds)
        distance = self.player.vitess * dt

        self.player.move(distance)


def main():
    config = get_config(sys.argv[1])
    engine = Engine(config)

    engine.prepare_display()

    old_frame = time.perf_counter()  # time in seconds
    print(old_frame)
    while True:
        for event in pygame.event.get():  # does this anything to do with condition varaibel and mutex of queue?
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                engine.change_player_direction(event)

        # count distance + update player corrdinate (move player)
        engine.update_player_coordinates(old_frame)
        engine.draw_elements()
        pygame.display.update()
        old_frame = time.perf_counter()


if __name__ == "__main__":

    main()
