# select global dimentions
# generate the maze
# load walls + player images
# draw maze
# create player class
# add move draw, change direction methods to it
# run the game


import pygame
from mazegenerator.mazegenerator import MazeGenerator
from pygame import Vector2


WIDTH = 8
HIGHT = 8
CELL_SIZE = 65


N, E, S, W = 1, 2, 4, 8


class Player:
    def __init__(self, screen, grid):
        self.cell = Vector2(WIDTH // 2, HIGHT // 2)
        self.move_direction = Vector2(1, 0)
        self.progress = 0
        self.next_move = self.move_direction
        self.speed = 3 / 60
        self.screen = screen
        self.grid = grid
        self.player_image = pygame.image.load("graphics/pac_man/pac_right.png")

    def change_directtion(self, event):
        if event.key == pygame.K_UP:
            self.next_move = Vector2(0, -1)
        elif event.key == pygame.K_DOWN:
            self.next_move = Vector2(0, 1)
        elif event.key == pygame.K_RIGHT:
            self.next_move = Vector2(1, 0)
        elif event.key == pygame.K_LEFT:
            self.next_move = Vector2(-1, 0)

    def check_direction(self, direction):
        p_x, p_y = int(self.cell.x), int(self.cell.y)
        
        if direction == Vector2(0, -1):
            if not self.grid[p_y][p_x] & 1:
                return True

        elif direction == Vector2(0, 1):
            if not self.grid[p_y][p_x] & 4:
                return True

        elif direction == Vector2(1, 0):
            if not self.grid[p_y][p_x] & 2:
                return True

        elif direction == Vector2(-1, 0):
            if not self.grid[p_y][p_x] & 8:
                return True

        return False

    def move_player(self):
        # check if it can move then adjust progress if not return
        # check if we can update move direction

        if self.progress > 0 and self.move_direction == -self.next_move:
            self.cell += self.move_direction
            self.move_direction = self.next_move
            self.progress = 1 - self.progress

        if self.progress == 0:
            if self.check_direction(self.next_move):
                self.move_direction = self.next_move
        
        if not self.check_direction(self.move_direction):
            return

        self.progress += self.speed

        if self.progress >= 1:
            self.progress = 0
            self.cell += self.move_direction

    def draw_player(self):
        pos = self.cell + self.move_direction * self.progress

        self.screen.blit(self.player_image, (pos.x * CELL_SIZE, pos.y * CELL_SIZE))


class Engine:
    def __init__(self):
        self.vertical_wall = pygame.image.load("graphics/walls/vertical.png")
        self.horizontal_wall = pygame.image.load("graphics/walls/horizontal.png")


        self.grid = MazeGenerator((WIDTH, HIGHT), seed=42).maze

        self.screen = pygame.display.set_mode((WIDTH * CELL_SIZE + CELL_SIZE, HIGHT * CELL_SIZE + CELL_SIZE))
        self.player = Player(self.screen, self.grid)


    def draw_maze(self):
        self.screen.fill((0, 0, 0))
        # LOOP ON GRID AND DRAW THINGS
        for y, row in enumerate(self.grid):
            for x, col in enumerate(self.grid[y]):
                cell = self.grid[y][x]
                if cell & N:
                    self.screen.blit(self.horizontal_wall, (x * CELL_SIZE, y * CELL_SIZE))
                if cell & W:
                    self.screen.blit(self.vertical_wall, (x * CELL_SIZE, y * CELL_SIZE))


                if x == len(row) - 1:
                    self.screen.blit(self.vertical_wall, (x * CELL_SIZE + CELL_SIZE, y * CELL_SIZE))
                if y == len(row) - 1:
                    self.screen.blit(self.horizontal_wall, (x * CELL_SIZE, y * CELL_SIZE + CELL_SIZE))


def main():
    # prepare pygame
    pygame.init()

    engine = Engine()

    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.KEYDOWN:
                engine.player.change_directtion(event)

        engine.draw_maze()
        engine.player.move_player()
        engine.player.draw_player()

        pygame.display.update()
        clock.tick(60)


if __name__ == "__main__":

    main()
