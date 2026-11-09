class Player:
    def __init__(self, lives: int, respawn: tuple[int, int],
                 grid: list[list[int]]):
        self.x, self.y = respawn
        self.lives = lives
        self.score = 0
        self.grid = grid

    def move_up(self):
        # Check if the North wall bit (1) is NOT set
        if self.y > 0 and (self.grid[self.y][self.x] & 1) == 0:
            self.y -= 1

    def move_right(self):
        # Check if the East wall bit (2) is NOT set
        if self.x < len(self.grid[0]
                        ) - 1 and (self.grid[self.y][self.x] & 2) == 0:
            self.x += 1

    def move_down(self):
        # Check if the South wall bit (4) is NOT set
        if self.y < len(self.grid
                        ) - 1 and (self.grid[self.y][self.x] & 4) == 0:
            self.y += 1

    def move_left(self):
        # Check if the West wall bit (8) is NOT set
        if self.x > 0 and (self.grid[self.y][self.x] & 8) == 0:
            self.x -= 1

    def lose_life(self):
        if self.lives > 0:
            self.lives -= 1
        else:
            raise ValueError("Game Over! (aaaaaaaaaaaaaaaaa !!!)")

    def add2score(self, score: int):
        self.score += score
