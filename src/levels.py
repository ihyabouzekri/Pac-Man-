import random
from mazegenerator.mazegenerator import MazeGenerator
from .player import Player


class Level:
    def __init__(self, config: dict):
        self.grid = self.set_grid(config)
        # Pass starting lives and the respawn coordinate (e.g., center of the 15x15 maze)
        self.player = Player(lives=3, respawn=(7, 7), grid=self.grid)
        self.super_pacgums, self.pacgums = self.set_pucgums(self.grid)

        # Ghost initialization can go here later
        # self.rghost = RedGhost()
        # ...

    @staticmethod
    def set_grid(config: dict) -> list[list[int]]:
        size = (15, 15)
        seed = config.get("seed", 42)
        # generate() returns None, so we instantiate and then grab the .maze property
        maze_gen = MazeGenerator(size=size, perfect=False, seed=seed)
        return maze_gen.maze

    @staticmethod
    def set_pucgums(grid: list[list[int]]) -> tuple[list[tuple], list[tuple]]:
        percentage = 80 / 100.0
        super_pacgums = [(0, 0), (0, 14), (14, 0), (14, 14)]
        pacgums = {}

        for y in range(len(grid)):
            pacgums[y] = []
            for x in range(len(grid[0])):
                if (x, y) not in super_pacgums and random.random() < percentage:  # we can add a %80 of set pacgums or not
                    pacgums[y].append(True)
                else :
                    pacgums[y].append(False)

        return super_pacgums, pacgums
if __name__ == "__main__":
    level = Level()

# def main():
#     config = get_config(sys.argv[1])
#     engine = Engine(config)

#     engine.prepare_display()

#     clock = pygame.time.Clock()
#     while True:
#         for event in pygame.event.get():  # does this anything to do with condition varaibel and mutex of queue?
#             if event.type == pygame.QUIT:
#                 pygame.quit()
#                 sys.exit()

#             if event.type == pygame.KEYDOWN:
#                 engine.change_player_direction(event)

#         # count distance + update player corrdinate (move player)
#         engine.move_elements()
#         engine.draw_elements()
#         pygame.display.update()

#         clock.tick(60)


# if __name__ == "__main__":

#     main()