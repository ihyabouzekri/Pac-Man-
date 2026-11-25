from src.bfs import pathfinding
import pygame
import time
from pygame import Vector2

Grid = list[list[int]]
Cell = tuple[int, int]


class Ghost:
    def __init__(self, spawn: Cell, grid: Grid, vitess: float,
                 image: str) -> None:
        self.grid = grid
        self.grid_x = len(grid[0]) - 1
        self.grid_y = len(grid) - 1
        self.spawn = spawn
        self.x, self.y = spawn
        self.mode = "chase"  # "chase", "frightened", "eaten"
        self.path: list[Cell] = []
        self.frightened_timer = 0.0
        try:
            self.image = pygame.image.load(image)
        except OSError as e:
            print(f"Error occured while loading the image."
                  f"{e}")
            pygame.quit()
            exit(1)

        # added this to make the move smooth
        self.vitess = vitess / 60
        self.normal_vitess = vitess / 60
        self.eaten_vitess = 4 / 60
        self.progress = 0.0
        self.old_cell = Vector2(spawn)

        # flags
        self.eaten_timer = 0.0

        # shared images
        try:
            self.frightened_image = pygame.image.load(
                "graphics/ghosts/frightened_ghost.png")
            self.eaten_image = pygame.image.load(
                "graphics/ghosts/eaten_ghost.png")
        except OSError as e:
            print(f"Error occured while loading the image."
                  f"{e}")
            pygame.quit()
            exit(1)

    def set_path(self, target: Vector2) -> list[Cell]:
        max_y = self.grid_x
        max_x = self.grid_y
        tx = int(max(0, min(target.x, max_x)))
        ty = int(max(0, min(target.y, max_y)))

        return pathfinding(self.grid, (self.x, self.y), (tx, ty))

    def get_target_cell(self, pacman_pos: Vector2, pacman_dir: Vector2
                        ) -> tuple[float, float]:
        raise NotImplementedError("Subclasses must implement get_target_cell")

    def _not_frightened(self) -> bool:
        now = time.perf_counter()
        return now - self.frightened_timer >= 8

    def find_frightened_target(self, pacman: Vector2) -> Cell:
        px, py = int(pacman.x), int(pacman.y)
        corners = [
            (0, 0),
            (0, self.grid_y),
            (self.grid_x, 0),
            (self.grid_x, self.grid_y)
        ]
        return max(corners,
                   key=lambda c: (c[0] - px) ** 2 + (c[1] - py) ** 2)

    def update_path(self, pacman: Vector2, direction: Vector2) -> None:
        if self.mode == "eaten":
            if (self.x, self.y) == self.spawn:
                if not self.eaten_timer:
                    self.eaten_timer = time.perf_counter()
                else:
                    now = time.perf_counter()
                    if now - self.eaten_timer > 3:
                        if self._not_frightened():
                            self.mode = "chase"
                        else:
                            self.mode = "frightened"
                        self.eaten_timer = 0
                        self.vitess = self.normal_vitess
                return

            self.path = self.set_path(Vector2(self.spawn))

        elif self.mode == "frightened":
            self.path = self.set_path(Vector2(
                self.find_frightened_target(pacman)))  # to aprove after

        elif self.mode == "chase":
            target = self.get_target_cell(pacman, direction)
            self.path = self.set_path(Vector2(target))[:4]
            if not self.path:
                self.path = self.set_path(Vector2(pacman))[:3]

    def move(self) -> None:
        if self.path:  # Check if there are still positions left in the path
            if self.progress >= 1:
                self.progress -= 1
                self.old_cell = Vector2(self.x, self.y)
                next_cell = self.path.pop(0)
                self.x, self.y = next_cell
            else:
                self.progress += self.vitess
        else:
            if self.progress <= 1:
                self.progress += self.vitess

    def ghost_pos(self) -> Vector2:
        next_cell = Vector2(self.x, self.y)
        direction = next_cell - self.old_cell

        return self.old_cell + self.progress * direction

    def draw(self, screen: pygame.Surface, cell_size: int) -> None:
        pos = self.ghost_pos()

        if self.mode == "chase":
            image = self.image
        elif self.mode == "frightened":
            image = self.frightened_image
        elif self.mode == "eaten":
            image = self.eaten_image

        screen.blit(image, (pos.x * cell_size + 238, pos.y * cell_size + 261))


class RedGhost(Ghost):
    def __init__(self, grid: Grid, speed: float,
                 image: str = "graphics/ghosts/red.png"):
        super().__init__((0, 0), grid, speed, image)

    def get_target_cell(self, pacman: Vector2, direction: Vector2
                        ) -> tuple[float, float]:
        return (pacman.x, pacman.y)


class OrangeGhost(Ghost):
    def __init__(self, grid: Grid, speed: float,
                 image: str = "graphics/ghosts/orange.png"):
        super().__init__((len(grid) - 1, len(grid[0]) - 1),
                         grid, speed, image)

    def get_target_cell(self, pacman: Vector2, direction: Vector2
                        ) -> tuple[float, float]:
        px, py = pacman
        dx, dy = direction
        return (px + 4*dx, py - 4*dy)


class PinkGhost(Ghost):
    def __init__(self, grid: Grid, speed: float,
                 image: str = "graphics/ghosts/pink.png"):
        super().__init__((len(grid) - 1, 0), grid, speed, image)

    def get_target_cell(self, pacman: Vector2, direction: Vector2
                        ) -> tuple[float, float]:
        px, py = pacman
        dx, dy = direction
        return (px + 4*dx, py + 4*dy)


class BlueGhost(Ghost):
    def __init__(self, grid: Grid, speed: float,
                 image: str = "graphics/ghosts/blue.png"):
        super().__init__((0, len(grid) - 1), grid, speed, image)

    def get_target_cell(self, pacman: Vector2, direction: Vector2
                        ) -> tuple[float, float]:
        px, py = pacman
        dx, dy = direction
        return (px - 4*dx, py - 4*dy)
