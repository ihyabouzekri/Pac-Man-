class Player():

    def __init__(self, lives: int, respawn: tuple):
        self.x, self.y = respawn
        self.lives = lives
        self.score = 0

    def move_right(self):
        if self.x < 14:  # check walls
            self.x += 1

    def move_left(self):
        if self.x > 0:  # check walls
            self.x -= 1

    def move_up(self):
        if self.y > 0:  # check walls
            self.y -= 1

    def move_down(self):
        if self.y < 14:  # check walls
            self.y += 1

    def lose_life(self):
        if self.lives:
            self.lives -= 1
        else:
            raise ValueError("aaaaaaaaaaaaaaaaa !!!")

    def add2score(self, score):
        self.score += score
