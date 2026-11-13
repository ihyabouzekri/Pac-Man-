from pygame import Vector2
import pygame, math


# i use here the cell size (hard coded it, move method) so if you change cell size, it should be manualy change here too
class Player:
    def __init__(self, grid: list[list[int]],
                 speed: int,  # pixels/sec
                 cell_size: int,
                 lives: int = 3,
                 respawn: Vector2 = Vector2(9, 9)):
        self.coord = respawn
        self.lives = lives
        self.score = 0
        self.cell_size = cell_size
        self.speed = speed / 60 / cell_size  # distance/frame (should be 0.0416 per frame * cell_size will give 2.5pixel per frame)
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

    def lose_life(self):
        if self.lives > 0:
            self.lives -= 1
        else:
            raise ValueError("Game Over! (aaaaaaaaaaaaaaaaa !!!)")

    def add2score(self, score: int):
        self.score += score

    def current_cell(self):
        direc = self.move_direction
        # select x and y of the cell
        cell = self.coord
        
        if direc.x == 0 and direc.y < 0:
            return (cell.x, math.ceil(cell.y))
        elif direc.y == 0 and direc.x < 0:
            return (math.ceil(cell.x), cell.y)

        return (int(cell.x), int(cell.y))


    def check_direction(self, direct: Vector2) -> bool:
        # x, y of player
        # grid (to get cells)

        # current cell
        x, y = self.current_cell()
        x, y = int(x), int(y)
        grid = self.grid

        # check x, y of direc and based on it you check walls and boundries and return True or False
        if direct.x > 0:
            if not grid[y][x] & 2 and x < len(grid[0]) - 1:
                return True
        elif direct.x < 0:
            if not grid[y][x] & 8 and x > 0:
                return True
        elif direct.y > 0:
            if not grid[y][x] & 4 and y < len(grid) - 1:
                return True
        elif direct.y < 0:
            if not grid[y][x] & 1 and y > 0:
                return True

        return False

    def change_direction(self, event):  # this should save only next_direction, next direction should be updated in one case

        if event.key == pygame.K_UP:
            self.next_direction = Vector2(0, -1)
        elif event.key == pygame.K_DOWN:
            self.next_direction = Vector2(0, 1)
        elif event.key == pygame.K_RIGHT:
            self.next_direction = Vector2(1, 0)
        elif event.key == pygame.K_LEFT:
            self.next_direction = Vector2(-1, 0)

    def update_move_direction(self):
        # check if we can move to that direction
        # select which coord to check then change direction after and norm player coord
        # change direction
        old_dir = self.move_direction
        player = self.coord

        if not self.check_direction(self.next_direction):
            return

        if old_dir == -self.next_direction:
            self.move_direction = self.next_direction
            return

        # you should check if the coordinate == 0 (in case direction is 90)
        if self.next_direction in (Vector2(1, 0), Vector2(-1, 0)):
            self.move_direction = self.next_direction if player.y % 1 == 0 else old_dir
        elif self.next_direction in (Vector2(0, 1), Vector2(0, -1)):
            self.move_direction = self.next_direction if player.x % 1 == 0 else old_dir

    def move(self):

        # here you should try to update the move_direction
        # move in the direction selected

        # check if possible to use next dir (player shouldnt exceed 15% of the current cell and < 10%) + next is not None + is valid to move in the new direction
        # if so update move direction
        self.update_move_direction()

        if self.check_direction(self.move_direction):
            self.coord.x += self.speed * self.move_direction.x
            self.coord.y += self.speed * self.move_direction.y

    def draw_player(self, screen, cell_size):
        image = self.pac_right

        screen.blit(image, (((self.coord.x + 1) * cell_size),
                    ((self.coord.y + 1) * cell_size)))

    # check for colision
