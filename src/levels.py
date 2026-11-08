from mazegenerator.mazegenerator import MazeGenerator
from player import Player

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
        super_pacgums = [(0, 0), (0, 14), (14, 0), (14, 14)]
        pacgums = []
        
        for y in range(len(grid)):
            for x in range(len(grid[0])):
                if (x, y) not in super_pacgums: # we can add a %80 of set pacgums or not
                    pacgums.append((x, y))
                    
        return super_pacgums, pacgums
