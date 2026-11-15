from .bfs import pathfinding
import pygame
from pygame import Vector2


class Ghost:
    def __init__(self, spawn, grid, vitess, cell_size: int, image):
        self.grid = grid
        self.spawn = spawn
        self.x, self.y = spawn
        self.mode = "chase"  # "chase", "frightened", "eaten"
        self.path = []
        self.image = pygame.image.load(image)

        # added this to make the move smooth
        self.vitess = vitess / 60 / cell_size
        self.progress = 0
        self.old_cell = Vector2(spawn)

    def set_path(self, target):
        max_y = len(self.grid) - 1
        max_x = len(self.grid[0]) - 1
        tx = max(0, min(target.x, max_x))
        ty = max(0, min(target.y, max_y))

        self.path = pathfinding(self.grid, (self.x, self.y), (tx, ty))

    def get_target_cell(self, pacman_pos, pacman_dir):
        raise NotImplementedError("Subclasses must implement get_target_cell")

    def update_path(self, pacman, direction):
        if self.mode == "eaten":
            self.set_path(Vector2(self.spawn))
            if (self.x, self.y) == self.spawn:
                self.mode = "chase"
            return

        if self.mode == "frightened":
            self.set_path(Vector2(self.spawn))  # to aprove after

        if self.mode == "chase":
            target = self.get_target_cell(pacman, direction)
            self.set_path(Vector2(target))

    def move(self):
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


    def draw(self, screen, cell_size):
        direction = Vector2(self.x, self.y) - self.old_cell
        pos = self.old_cell + self.progress * direction
        
        screen.blit(self.image, ((pos.x + 1) * cell_size, (pos.y + 1) * cell_size))

# class ChaserGhost(Ghost):
#     def get_target_cell(self, pacman, direction):
#         return pacman


# class AmbusherGhost(Ghost):
#     def get_target_cell(self, pacman, direction):
#         px, py = pacman
#         dx, dy = direction
#         return (px + 4*dx, py + 4*dy)


class RedGhost(Ghost):
    def __init__(self, grid, speed, cell_size, image="graphics/ghosts/red.png"):
        super().__init__((0, 0), grid, speed, cell_size, image)

    def get_target_cell(self, pacman, direction):
            return pacman


class OrangeGhost(Ghost):
    def __init__(self, grid, speed, cell_size, image="graphics/ghosts/orange.png"):
        super().__init__((19, 19), grid, speed, cell_size, image)

    def get_target_cell(self, pacman, direction):
        px, py = pacman
        dx, dy = direction
        return (px + 3*dx, py - 3*dy)


class PinkGhost(Ghost):
    def __init__(self, grid, speed, cell_size, image="graphics/ghosts/pink.png"):
        super().__init__((19, 0), grid, speed, cell_size, image)

    def get_target_cell(self, pacman, direction):
            px, py = pacman
            dx, dy = direction
            return (px + 3*dx, py + 3*dy)


class BlueGhost(Ghost):
    def __init__(self, grid, speed, cell_size, image="graphics/ghosts/blue.png"):
        super().__init__((0, 19), grid, speed, cell_size, image)

    def get_target_cell(self, pacman, direction):
            px, py = pacman
            dx, dy = direction
            return (px - 3*dx, py - 3*dy)
