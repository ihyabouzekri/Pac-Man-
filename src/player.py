import pygame
from pygame import Vector2


# cell_size is only used to convert pixels/sec into cells/frame and for drawing
class Player:
    def __init__(self, grid: list[list[int]],
                 speed: int,  # pixels/sec
                 cell_size: int,
                 lives: int = 3,
                 respawn: Vector2 = Vector2(9, 9)):
        self.cell = Vector2(respawn)  # always integers (copy, so the default isn't shared)
        self.progress = 0.0           # 0..1 toward the next cell
        self.lives = lives
        self.score = 0
        self.cell_size = cell_size
        self.speed = speed / 60 / cell_size  # cells per frame
        self.grid = grid  # The player needs access to the grid to check walls
        self.move_direction = Vector2(1, 0)
        self.next_direction = Vector2(1, 0)

        self.pac_down_left = pygame.image.load(
            "graphics/pac_man/pac_down_left.png")
        self.pac_down_right = pygame.image.load(
            "graphics/pac_man/pac_down_right.png")
        self.pac_left = pygame.image.load(
            "graphics/pac_man/pac_left.png")
        self.pac_right = pygame.image.load(
            "graphics/pac_man/pac_right.png")
        self.pac_up_right = pygame.image.load(
            "graphics/pac_man/pac_up_right.png")
        self.pac_up_left = pygame.image.load(
            "graphics/pac_man/pac_up_left.png")
        self.changed_direction = False

    @property
    def coord(self) -> Vector2:
        """Smooth position, for drawing and collisions."""
        return self.cell + self.move_direction * self.progress

    @coord.setter
    def coord(self, value: Vector2):
        """Teleport / respawn: put the player exactly on a cell."""
        self.cell = Vector2(int(value.x), int(value.y))
        self.progress = 0.0

    def lose_life(self):
        if self.lives > 0:
            self.lives -= 1
        else:
            raise ValueError("Game Over! (aaaaaaaaaaaaaaaaa !!!)")

    def add2score(self, score: int):
        self.score += score

    def check_direction(self, direct: Vector2) -> bool:
        # the player is exactly on self.cell when this is used, so no guessing
        x, y = int(self.cell.x), int(self.cell.y)
        grid = self.grid

        # check walls and boundaries in the given direction
        if direct.x > 0:
            return not grid[y][x] & 2 and x < len(grid[0]) - 1
        if direct.x < 0:
            return not grid[y][x] & 8 and x > 0
        if direct.y > 0:
            return not grid[y][x] & 4 and y < len(grid) - 1
        if direct.y < 0:
            return not grid[y][x] & 1 and y > 0
        return False

    def change_direction(self, event):  # only saves next_direction, move() applies it when possible
        if event.key == pygame.K_UP:
            self.next_direction = Vector2(0, -1)
        elif event.key == pygame.K_DOWN:
            self.next_direction = Vector2(0, 1)
        elif event.key == pygame.K_RIGHT:
            self.next_direction = Vector2(1, 0)
        elif event.key == pygame.K_LEFT:
            self.next_direction = Vector2(-1, 0)

    def move(self):
        # reversing mid-way is always allowed: swap origin and target
        if self.progress > 0 and self.next_direction == -self.move_direction:
            self.cell += self.move_direction
            self.move_direction = self.next_direction
            self.progress = 1 - self.progress

        # at a cell center: the only place where we turn or hit walls
        if self.progress == 0:
            if self.check_direction(self.next_direction):
                self.move_direction = self.next_direction
            if not self.check_direction(self.move_direction):
                return  # blocked by a wall, stay put

        self.progress += self.speed
        if self.progress >= 1:
            self.cell += self.move_direction  # arrived at the next cell
            self.progress = 0.0

    def draw_player(self, screen, cell_size):
        pos = self.coord
        image = self.pac_right

        screen.blit(image, ((pos.x + 1) * cell_size,
                            (pos.y + 1) * cell_size))

    # check for colision (use self.coord, or compare self.cell for exact grid collisions)