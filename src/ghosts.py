class Ghosts():
    def __init__(self, spawn):
        self.spawn:tuple = spawn
        self.x , self.y = spawn

class RedGhost(Ghosts):
    def __init__(self):
        super().__init__((0,0))

class BlueGhost(Ghosts):
    def __init__(self):
        super().__init__((0,14))

class OrangeGhost(Ghosts):
    def __init__(self):
        super().__init__((14,14))

class PinkGhost(Ghosts):
    def __init__(self):
        super().__init__((14,0))