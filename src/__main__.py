from mazegenerator import MazeGenerator
import commentjson
from src.validation import ConfigValidator
import sys, time
import pygame
from src.player import Player
from src.ghosts import *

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
        self.cell_size = 65
        self.width = 15
        self.height = 15
        self.maze = Maze(config, self.width, self.height)
        self.player = Player(self.maze.maze, 3 * self.cell_size, self.cell_size)
        self.ghosts = self._create_ghosts()

    def prepare_display(self):
        pygame.init()
        self.screen = pygame.display.set_mode(
            ((self.width * self.cell_size) + (self.cell_size * 2),
             (self.height * self.cell_size) + (self.cell_size * 2)))
        pygame.display.set_caption("My Pygame Window")
        self.maze.load_images()

    def _create_ghosts(self):
        return [
            RedGhost(self.maze.maze, 2.5 * self.cell_size, self.cell_size),
            OrangeGhost(self.maze.maze, 2.5 * self.cell_size, self.cell_size),
            PinkGhost(self.maze.maze, 2.5 * self.cell_size, self.cell_size),
            BlueGhost(self.maze.maze, 2.5 * self.cell_size, self.cell_size)
        ]

    def draw_elements(self):
        self.screen.fill((10, 5, 5))
        self.maze.draw_maze(self.screen, self.cell_size)
        self.player.draw_player(self.screen, self.cell_size)

        # draw ghosts
        for ghost in self.ghosts:
            ghost.draw(self.screen, self.cell_size)

    def change_player_direction(self, event):
        self.player.change_direction(event)

    def _move_player(self):
        self.player.move()
    
    def _move_ghosts(self):
        for ghost in self.ghosts:
            if not ghost.path:  # if the ghost has no path, update it
                ghost.update_path(
                    self.player.cell, self.player.move_direction)

            ghost.move()
    
    def move_elements(self):
        self._move_player()
        self._move_ghosts()


def main():
    # import the config from argv[1]
    config = get_config(sys.argv[1])
    # create the engine (maze, )
    engine = Engine(config)

    engine.prepare_display()

    clock = pygame.time.Clock()
    while True:
        for event in pygame.event.get():  # does this anything to do with condition varaibel and mutex of queue?
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                engine.change_player_direction(event)

        # count distance + update player corrdinate (move player)
        engine.move_elements()
        engine.draw_elements()
        pygame.display.update()

        clock.tick(60)


if __name__ == "__main__":

    main()
