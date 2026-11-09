from bfs import pathfinding


class Ghost:
    def __init__(self, spawn, target, grid):
        self.grid = grid
        self.spawn = spawn
        self.x, self.y = spawn
        self.mode = "chase"  # "scatter"
        self.set_path(target)

    def set_path(self, target):
        self.path = pathfinding(self.grid, (self.x, self.y), target)


class RedGhost(Ghost):
    def __init__(self, target, grid):
        super().__init__((0, 0), target, grid)

    def update_path(self, target):
        px, py = target
        super().set_path((px, py))


class BlueGhost(Ghost):
    def __init__(self, target, grid):
        super().__init__((0, 19), target, grid)

    def update_path(self, target):
        px, py = target
        super().set_path((px, py))


class OrangeGhost(Ghost):
    def __init__(self, target, grid):
        super().__init__((19, 19), target, grid)

    def update_path(self, target):
        px, py = target
        super().set_path((px, py))


class PinkGhost(Ghost):
    def __init__(self, target, grid):
        super().__init__((19, 0), target, grid)

    def update_path(self, target):
        px, py = target
        super().set_path((px, py))
