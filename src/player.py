import pygame
import time
from pygame import Vector2


# cell_size is only used to convert pixels/sec into cells/frame and for drawing
class Player:
    score = 0
    lives = 3

    def __init__(self, grid: list[list[int]],
                 speed: int,  # pixels/sec
                 cell_size: int,
                 respawn: Vector2):
        self.respawn = respawn
        # always integers (copy, so the default isn't shared)
        self.cell = Vector2(respawn)
        self.progress = 0.0           # 0..1 toward the next cell
        self.cell_size = cell_size
        self.speed = speed / 60 / cell_size  # cells per frame
        self.grid = grid  # The player needs access to the grid to check walls
        self.move_direction = Vector2(1, 0)
        self.next_direction = Vector2(1, 0)
        self.touchable = True
        self.respawn_timer = 0.0

        try:
            self.pac_left_down = pygame.image.load(
                "graphics/pac_man/pac_left_down.png")
            self.pac_right_down = pygame.image.load(
                "graphics/pac_man/pac_right_down.png")
            self.pac_left = pygame.image.load(
                "graphics/pac_man/pac_left.png")
            self.pac_right = pygame.image.load(
                "graphics/pac_man/pac_right.png")
            self.pac_right_up = pygame.image.load(
                "graphics/pac_man/pac_right_up.png")
            self.pac_left_up = pygame.image.load(
                "graphics/pac_man/pac_left_up.png")
            self.pac_back = pygame.image.load(
                "graphics/pac_man/pac_back.png")
        except OSError as e:
            print(f"Error occured while loading the image."
                  f"{e}")
            pygame.quit()
            exit(1)
        self.changed_direction = False
        self.facing_right = True
        self.close_mouth = True
        self.counter = 0

    def lose_life(self) -> None:
        if self.lives > 1:
            Player.lives -= 1
            self.cell = Vector2(self.respawn)
            self.progress = 0
        else:
            raise ValueError("Game Over! (aaaaaaaaaaaaaaaaa !!!)")

    def player_pos(self) -> Vector2:
        return self.cell + self.progress * self.move_direction

    def _close_mouth(self, screen: pygame.Surface, cell_size: int,
                     pos: Vector2) -> None:
        if self.close_mouth:
            screen.blit(self.pac_back, (pos.x * cell_size + 238,
                                        pos.y * cell_size + 261))
            self.close_mouth = False
        else:
            if self.counter == 13:
                self.close_mouth = True
                self.counter = 0
            else:
                self.counter += 1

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

    # only saves next_direction, move() applies it when possible
    def change_direction(self, event: pygame.event.Event) -> None:
        if event.key == pygame.K_UP:
            self.next_direction = Vector2(0, -1)
        elif event.key == pygame.K_DOWN:
            self.next_direction = Vector2(0, 1)
        elif event.key == pygame.K_RIGHT:
            self.next_direction = Vector2(1, 0)
        elif event.key == pygame.K_LEFT:
            self.next_direction = Vector2(-1, 0)

    def move(self) -> None:
        # reversing mid-way is always allowed: swap origin and target
        if self.progress > 0 and self.next_direction == -self.move_direction:
            self.cell += self.move_direction
            self.progress = 1 - self.progress
            self.move_direction = self.next_direction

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

        self.facing_right = False if self.move_direction.x == -1 else True

    def draw_player(self, screen: pygame.Surface, cell_size: int) -> None:
        pos = self.player_pos()

        if self.move_direction.y > 0:
            if self.facing_right:
                image = self.pac_right_down
            else:
                image = self.pac_left_down
        elif self.move_direction.y < 0:
            if self.facing_right:
                image = self.pac_right_up
            else:
                image = self.pac_left_up
        elif self.move_direction.x > 0:
            image = self.pac_right
        else:
            image = self.pac_left

        self._close_mouth(screen, cell_size, pos)

        screen.blit(image, (pos.x * cell_size + 238,
                            pos.y * cell_size + 261))

    def check_player_timer(self) -> None:
        now = time.perf_counter()

        if now - self.respawn_timer >= 5:
            self.touchable = True
    # check for colision (use self.coord, or compare self.cell
    # for exact grid collisions)
