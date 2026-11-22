from .bfs import pathfinding
import pygame, time
from pygame import Vector2


class Ghost:
    def __init__(self, spawn, grid, vitess, cell_size: int, image):
        self.grid = grid
        self.grid_x = len(grid[0]) - 1
        self.grid_y = len(grid) - 1
        self.spawn = spawn
        self.x, self.y = spawn
        self.mode = "chase"  # "chase", "frightened", "eaten"
        self.path = []
        self.image = pygame.image.load(image)

        # added this to make the move smooth
        self.vitess = vitess / 60 / cell_size
        self.progress = 0
        self.old_cell = Vector2(spawn)

        # flags
        self.eaten_timer = 0

        # shared images
        self.frightened_image = pygame.image.load("graphics/ghosts/frightened_ghost.png")
        self.eaten_image = pygame.image.load("graphics/ghosts/eaten_ghost.png")

    def set_path(self, target):
        max_y = self.grid_x
        max_x = self.grid_y
        tx = max(0, min(target.x, max_x))
        ty = max(0, min(target.y, max_y))

        return pathfinding(self.grid, (self.x, self.y), (tx, ty))

    def get_target_cell(self, pacman_pos, pacman_dir):
        raise NotImplementedError("Subclasses must implement get_target_cell")
    
    def ghost_pos(self) -> Vector2:
        current_cell = Vector2(self.x, self.y)
        direction = current_cell - self.old_cell  

        return self.old_cell + self.progress * direction

    def _not_frightened(self):
        now = time.perf_counter()
        return now - self.frightened_timer >= 8

    def find_frightened_target(self, pacman):
        px, py = int(pacman.x), int(pacman.y)
        corners = [
            (0,0),
            (0, self.grid_y),
            (self.grid_x, 0),
            (self.grid_x, self.grid_y)
        ]
        return max([((x - px) ^ 2 + (y - py) ^ 2) for x, y in corners])

    def update_path(self, pacman, direction):
        if self.mode == "eaten":
            if (self.x, self.y) == self.spawn:
                if not self.eaten_timer:
                    self.eaten_timer = time.perf_counter()
                else:
                    now = time.perf_counter()
                    if now - self.eaten_timer > 3:
                        self.mode = "chase" if self._not_frightened() else "frightened"
                        self.eaten_timer = 0
                return
            
            self.path = self.set_path(Vector2(self.spawn))

        elif self.mode == "frightened":
            self.path = self.set_path(Vector2(self.find_frightened_target(pacman)))  # to aprove after

        elif self.mode == "chase":
            target = self.get_target_cell(pacman, direction)
            self.path = self.set_path(Vector2(target))[:4]
            if not self.path:
                self.path = self.set_path(Vector2(pacman))[:3]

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
        pos = self.ghost_pos()
        
        if self.mode == "chase":    
            image = self.image
        elif self.mode == "frightened":
            image = self.frightened_image
        elif self.mode == "eaten":
            image = self.eaten_image

        screen.blit(image, (pos.x * cell_size + 238, pos.y * cell_size + 261))


class RedGhost(Ghost):
    def __init__(self, grid, speed, cell_size, image="graphics/ghosts/red.png"):
        super().__init__((0, 0), grid, speed, cell_size, image)

    def get_target_cell(self, pacman, direction):
            return pacman


class OrangeGhost(Ghost):
    def __init__(self, grid, speed, cell_size, image="graphics/ghosts/orange.png"):
        super().__init__((len(grid) - 1, len(grid[0]) - 1), grid, speed, cell_size, image)

    def get_target_cell(self, pacman, direction):
        px, py = pacman
        dx, dy = direction
        return (px + 4*dx, py - 4*dy)


class PinkGhost(Ghost):
    def __init__(self, grid, speed, cell_size, image="graphics/ghosts/pink.png"):
        super().__init__((len(grid) - 1, 0), grid, speed, cell_size, image)

    def get_target_cell(self, pacman, direction):
            px, py = pacman
            dx, dy = direction
            return (px + 4*dx, py + 4*dy)


class BlueGhost(Ghost):
    def __init__(self, grid, speed, cell_size, image="graphics/ghosts/blue.png"):
        super().__init__((0, len(grid) - 1), grid, speed, cell_size, image)

    def get_target_cell(self, pacman, direction):
            px, py = pacman
            dx, dy = direction
            return (px - 4*dx, py - 4*dy)
