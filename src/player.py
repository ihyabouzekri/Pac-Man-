from pygame import Vector2
import pygame


# i use here the cell size (hard coded it, move method) so if you change cell size, it should be manualy change here too
class Player:
    def __init__(self, grid: list[list[int]],
                 vitess: float,
                 lives: int = 3,
                 respawn: Vector2 = Vector2(9, 9)):
        self.coord = respawn
        self.lives = lives
        self.score = 0
        self.vitess = vitess  # pixels/ms
        self.grid = grid  # The player needs access to the grid to check walls
        self.move_direction = Vector2(1, 0)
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
        self.facing_right = True
        self.changed_direction = False

    def lose_life(self):
        if self.lives > 0:
            self.lives -= 1
        else:
            raise ValueError("Game Over! (aaaaaaaaaaaaaaaaa !!!)")

    def add2score(self, score: int):
        self.score += score

    def change_direction(self, event):
        x = int(self.coord.x)
        y = int(self.coord.y)
        grid = self.grid

        new_direction = None
        if event.key == pygame.K_UP:
            if not grid[y][x] & 1 and y > 0:
                new_direction = Vector2(0, -1)

        elif event.key == pygame.K_DOWN:
            if not grid[y][x] & 4 and y < len(grid) - 1:
                new_direction = Vector2(0, 1)

        elif event.key == pygame.K_RIGHT:
            if not grid[y][x] & 2 and x < len(grid[0]) - 1:
                new_direction = Vector2(1, 0)

        elif event.key == pygame.K_LEFT:
            if not grid[y][x] & 8 and x > 0:
                new_direction = Vector2(-1, 0)

        if self.move_direction != new_direction and new_direction is not None:
            self.move_direction = new_direction
            self.changed_direction = True


    def move(self, distance: float):

        if self.changed_direction:
            self.coord = Vector2(int(self.coord.x), int(self.coord.y))
            self.changed_direction = False

        x, y = int(self.coord.x), int(self.coord.y)
        grid = self.grid
        d = self.move_direction

        if d.x > 0:    # right
            blocked = grid[y][x] & 2 or x == len(grid[0]) - 1
        elif d.x < 0:  # left
            blocked = grid[y][x] & 8 or x <= 0
        elif d.y < 0:  # up
            blocked = grid[y][x] & 1 or y <= 0
        else:          # down
            blocked = grid[y][x] & 4 or y == len(grid) - 1

        if not blocked:
            dx = d.x * distance
            dy = d.y * distance

            self.coord += Vector2(dx, dy)

        # remember which way we face horizontally (for up/down sprites)
        if d.x != 0:
            self.facing_right = d.x > 0

    def draw_player(self, screen, cell_size):
        d = self.move_direction

        if d.x > 0:
            image = self.pac_right
        elif d.x < 0:
            image = self.pac_left
        elif d.y < 0:
            image = self.pac_up_right if self.facing_right else self.pac_up_left
        else:
            image = self.pac_down_right if self.facing_right else self.pac_down_left

        screen.blit(image, (((self.coord.x + 1) * cell_size),
                    ((self.coord.y + 1) * cell_size)))


    # check for colision
