class Ghosts():
    def __init__(self, spawn):
        self.spawn:tuple = spawn
        self.x , self.y = spawn
        self.path = self.set_path((9,9))

    def set_path(target):
        ...

class RedGhost(Ghosts):
    def __init__(self):
        super().__init__((0,0)) 

class BlueGhost(Ghosts):
    def __init__(self):
        super().__init__((0,19))

class OrangeGhost(Ghosts):
    def __init__(self):
        super().__init__((19,19))

class PinkGhost(Ghosts):
    def __init__(self):
        super().__init__((19,0))