"""
Pac-Man style renderer for a cell maze stored as wall bit flags.

Assumes each cell is an int where a SET bit means "wall on that side":
    N=1, E=2, S=4, W=8   (15 = fully closed cell, e.g. the "42" pattern)

How it works:
  1. cells_to_tiles() turns the (w x h) cell grid into a (2w+1 x 2h+1) tile grid:
     cells sit on odd coordinates, walls on even ones.
  2. MazeRenderer draws every wall tile as a rounded blue "pipe", then draws a
     smaller black pipe on top, leaving a hollow neon outline. No PNGs needed.
  3. The result is rendered ONCE onto a surface; you just blit it each frame.
"""
import pygame

N, E, S, W = 1, 2, 4, 8
WALL_COLOR = (33, 33, 255)
BG_COLOR = (0, 0, 0)
PELLET_COLOR = (255, 184, 174)


def cells_to_tiles(maze: list[list[int]]) -> list[list[bool]]:
    """Return a tile grid where True = wall tile, False = floor tile."""
    h, w = len(maze), len(maze[0])
    rows, cols = 2 * h + 1, 2 * w + 1
    grid = [[False] * cols for _ in range(rows)]

    for y, row in enumerate(maze):
        for x, cell in enumerate(row):
            tx, ty = 2 * x + 1, 2 * y + 1
            if cell == 15:                 # fully closed cell -> solid block
                grid[ty][tx] = True
            if cell & N:
                grid[ty - 1][tx] = True
            if cell & S:
                grid[ty + 1][tx] = True
            if cell & W:
                grid[ty][tx - 1] = True
            if cell & E:
                grid[ty][tx + 1] = True

    # corner posts (even, even): solid if any orthogonal neighbour is a wall
    for ty in range(0, rows, 2):
        for tx in range(0, cols, 2):
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = tx + dx, ty + dy
                if 0 <= nx < cols and 0 <= ny < rows and grid[ny][nx]:
                    grid[ty][tx] = True
                    break
    return grid


class MazeRenderer:
    def __init__(self, maze, tile: int = 22, pellets: bool = True,
                 hollow: bool = True):
        self.grid = cells_to_tiles(maze)
        self.rows, self.cols = len(self.grid), len(self.grid[0])
        self.tile = tile
        self.line = max(2, round(tile * 0.1))
        self.hollow = hollow
        self.size = (self.cols * tile, self.rows * tile)
        self.surface = self._render(pellets)

    # ---- helpers ---------------------------------------------------------
    def is_wall(self, tx: int, ty: int) -> bool:
        return (0 <= ty < self.rows and 0 <= tx < self.cols
                and self.grid[ty][tx])

    def tile_center(self, tx: int, ty: int) -> tuple[int, int]:
        """Pixel centre of a tile (handy for placing Pac-Man / the path)."""
        return tx * self.tile + self.tile // 2, ty * self.tile + self.tile // 2

    def cell_center(self, x: int, y: int) -> tuple[int, int]:
        """Pixel centre of maze cell (x, y)."""
        return self.tile_center(2 * x + 1, 2 * y + 1)

    def _draw_pipes(self, surf, color, radius):
        t, half = self.tile, self.tile // 2
        for ty in range(self.rows):
            for tx in range(self.cols):
                if not self.grid[ty][tx]:
                    continue
                cx, cy = tx * t + half, ty * t + half
                pygame.draw.circle(surf, color, (cx, cy), radius)
                right, down = self.is_wall(tx + 1, ty), self.is_wall(tx, ty + 1)
                if right:
                    pygame.draw.rect(surf, color, (cx, cy - radius, t, radius * 2))
                if down:
                    pygame.draw.rect(surf, color, (cx - radius, cy, radius * 2, t))
                if right and down and self.is_wall(tx + 1, ty + 1):
                    pygame.draw.rect(surf, color, (cx, cy, t, t))

    def _render(self, pellets: bool) -> pygame.Surface:
        surf = pygame.Surface(self.size)
        surf.fill(BG_COLOR)

        outer = self.tile // 2
        if self.hollow:
            self._draw_pipes(surf, WALL_COLOR, outer)
            self._draw_pipes(surf, BG_COLOR, outer - self.line)
        else:  # single thin neon line along the wall centres
            self._draw_pipes(surf, WALL_COLOR, self.line)

        if pellets:
            for ty in range(self.rows):
                for tx in range(self.cols):
                    # floor tile on a cell centre or on an open passage
                    if self.grid[ty][tx] or (tx % 2 == 0 and ty % 2 == 0):
                        continue
                    pygame.draw.circle(surf, PELLET_COLOR,
                                       self.tile_center(tx, ty),
                                       max(2, self.tile // 10))
        return surf

    def draw(self, screen, offset=(0, 0)):
        screen.blit(self.surface, offset)