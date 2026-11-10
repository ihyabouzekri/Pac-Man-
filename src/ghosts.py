from bfs import pathfinding


class Ghost:
    def __init__(self, spawn, target, grid):
        self.grid = grid
        self.spawn = spawn
        self.x, self.y = spawn
        self.mode = "chase"  # "chase", "frightened", "eaten"
        self.path = []

    def set_path(self, target):
        max_y = len(self.grid) - 1
        max_x = len(self.grid[0]) - 1
        tx = max(0, min(target[0], max_x))
        ty = max(0, min(target[1], max_y))

        self.path = pathfinding(self.grid, (self.x, self.y), (tx, ty))

    def get_target_cell(self, pacman_pos, pacman_dir):
        raise NotImplementedError("Subclasses must implement get_target_cell")

    def update_path(self, pacman, direction):
        if self.mode == "eaten":
            self.set_path(self.spawn)
            if (self.x, self.y == self.spawn):
                self.mode = "chase"
            return

        if self.mode == "frightened":
            self.set_path(self.spawn) # to aprove after

        if self.mode == "chase":
            target = self.get_target_cell(pacman, direction)
            self.set_path(target)


class ChaserGhost(Ghost):
    def get_target_cell(self, pacman, direction):
        return pacman


class AmbusherGhost(Ghost):
    def get_target_cell(self, pacman, direction):
        px, py = pacman
        dx, dy = direction
        return (px + 4*dx, py + 4*dy)


class RedGhost(ChaserGhost):
    def __init__(self, target, grid):
        super().__init__((0, 0), target, grid)


class OrangeGhost(ChaserGhost):
    def __init__(self, target, grid):
        super().__init__((19, 19), target, grid)


class PinkGhost(AmbusherGhost):
    def __init__(self, target, grid):
        super().__init__((19, 0), target, grid)


class BlueGhost(AmbusherGhost):
    def __init__(self, target, grid):
        super().__init__((0, 19), target, grid)
