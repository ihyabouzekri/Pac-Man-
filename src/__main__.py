from engine import Engine
from src.levels import Level
from src.validation import ConfigValidator
import commentjson
import sys
import pygame

BG = (25, 25, 25)

class Game():
    def __init__(self, width=1600, height=1800):
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Game Menu:")
        self.clock = pygame.time.Clock()
        self.state = "MENU"
        self.engine = Engine(get_config(sys.argv[1]))
        self.menu = pygame.image.load("graphics/other_assets/game_menu.png")
        self.instr = pygame.image.load("graphics/other_assets/instructions.png")
        self.pause = pygame.image.load("graphics/other_assets/pause.png")
        self.hscores = pygame.image.load("graphics/other_assets/high_scores.png")
        self.alphanum = {
                    "0": pygame.image.load("graphics/alphanumerique/0.png"),
                    "1": pygame.image.load("graphics/alphanumerique/1.png"),
                    "2": pygame.image.load("graphics/alphanumerique/2.png"),
                    "3": pygame.image.load("graphics/alphanumerique/3.png"),
                    "4": pygame.image.load("graphics/alphanumerique/4.png"),
                    "5": pygame.image.load("graphics/alphanumerique/5.png"),
                    "6": pygame.image.load("graphics/alphanumerique/6.png"),
                    "7": pygame.image.load("graphics/alphanumerique/7.png"),
                    "8": pygame.image.load("graphics/alphanumerique/8.png"),
                    "9": pygame.image.load("graphics/alphanumerique/9.png"),
                    "q": pygame.image.load("graphics/alphanumerique/Q.png"),
                    "w": pygame.image.load("graphics/alphanumerique/W.png"),
                    "e": pygame.image.load("graphics/alphanumerique/E.png"),
                    "r": pygame.image.load("graphics/alphanumerique/R.png"),
                    "t": pygame.image.load("graphics/alphanumerique/T.png"),
                    "y": pygame.image.load("graphics/alphanumerique/Y.png"),
                    "u": pygame.image.load("graphics/alphanumerique/U.png"),
                    "i": pygame.image.load("graphics/alphanumerique/I.png"),
                    "o": pygame.image.load("graphics/alphanumerique/O.png"),
                    "p": pygame.image.load("graphics/alphanumerique/P.png"),
                    "a": pygame.image.load("graphics/alphanumerique/A.png"),
                    "s": pygame.image.load("graphics/alphanumerique/S.png"),
                    "d": pygame.image.load("graphics/alphanumerique/D.png"),
                    "f": pygame.image.load("graphics/alphanumerique/F.png"),
                    "g": pygame.image.load("graphics/alphanumerique/G.png"),
                    "h": pygame.image.load("graphics/alphanumerique/H.png"),
                    "j": pygame.image.load("graphics/alphanumerique/J.png"),
                    "k": pygame.image.load("graphics/alphanumerique/K.png"),
                    "l": pygame.image.load("graphics/alphanumerique/L.png"),
                    "z": pygame.image.load("graphics/alphanumerique/Z.png"),
                    "x": pygame.image.load("graphics/alphanumerique/X.png"),
                    "c": pygame.image.load("graphics/alphanumerique/C.png"),
                    "v": pygame.image.load("graphics/alphanumerique/V.png"),
                    "b": pygame.image.load("graphics/alphanumerique/B.png"),
                    "n": pygame.image.load("graphics/alphanumerique/N.png"),
                    "m": pygame.image.load("graphics/alphanumerique/M.png")
                }


    @staticmethod
    def is_clicked(mx, my, bx, by, bw, bh):
        return bx <= mx <= bx + bw and by <= my <= by + bh

highscores = [
    ("ACEDFGHIJK", 9850),
    ("NEO", 8700),
    ("MAX", 7650),
    ("ZED", 6900),
    ("KAI", 6100),
    ("LUX", 5400),
    ("REX", 4800),
    ("SKY", 4200),
    ("SAM", 3500),
    ("BOB", 2900),
]

def put_str(game: Game, n, name, score, y):
    map = game.alphanum
    x = 350
    for c in n:
        game.screen.blit(map.get(c), (x, y))
        x += 30
    x = 460
    for c in name:
        if c.isalpha():
            game.screen.blit(map.get(c.lower()), (x, y))
            if c in ('m', 'M', 'w', 'W'):
                x += 55
            elif c in ('i', 'I'):
                x += 37
            else:
                x += 45
    x = 1050
    for c in score:
        game.screen.blit(map.get(c), (x, y))
        if c == '1':
            x += 30
        else:
            x += 45

def print_scores(game):
    y = 500
    n = 1
    for name , score in highscores:
        put_str(game, str(n), name, str(score), y)
        n += 1
        y += 80

def get_config(config: str) -> dict:
    try:
        with open(config, "r") as f:
            content = commentjson.load(f)
        ConfigValidator(**content)
    except Exception:
        raise ValueError("invalid format on config file:", config)
    return content

def draw_state(game:Game):
    if game.state == "MENU":
        game.screen.blit(game.menu)
    elif game.state == "GAME":
        try:
            game.engine.move_elements()
            game.engine.draw_elements()
            pygame.display.update()
        
        except SystemExit:
            if Level.level_number >= 10:
                return
            game.engine.lunch_new_level()
        
        except ValueError:
            print("Game Over!")
            return
    elif game.state == "SCORES":
        game.screen.blit(game.hscores)
        print_scores(game)
    elif game.state == "INSTR":
        game.screen.blit(game.instr)
    elif game.state == "PAUSE":
        game.screen.blit(game.pause)

def check_click(game, mx, my):
    if game.state == "MENU":
        if game.is_clicked(mx, my, 540, 700, 530, 122):# start game
            print("start game clicked")
            game.state = "GAME"
        elif game.is_clicked(mx, my, 440, 840, 735, 122):
            print("highscores clicked")
            game.state = "SCORES"
        elif game.is_clicked(mx, my, 510, 990, 605, 122):
            print("instructions clicked")
            game.state = "INSTR"
        elif game.is_clicked(mx, my, 672, 1133, 278, 122):
            print("exit clicked")
            pygame.quit()
            sys.exit()
    elif game.state == "SCORES":
        if game.is_clicked(mx, my, 670, 1425, 278, 122):
            game.state = "MENU"
    elif game.state == "INSTR":
        if game.is_clicked(mx, my, 670, 1425, 278, 122):
            game.state = "MENU"
    elif game.state == "GAME":
        if game.is_clicked(mx, my, 10, 10, 40, 40):
            game.state = "PAUSE"
    elif game.state == "PAUSE":
        if game.is_clicked(mx, my, 508, 796, 637, 161):
            game.state = "GAME"
        elif game.is_clicked(mx, my, 508, 985, 637, 161):
            game.state = "MENU"

def main():
    game = Game()
    game.engine.prepare_display(game.screen)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            # check mouse click
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos
                check_click(game, mx, my)

            elif game.state == "GAME":
                if event.type == pygame.KEYDOWN:
                    game.engine.change_player_direction(event)
        game.screen.fill(BG)
        draw_state(game)
        pygame.display.flip()
        game.clock.tick(60)

if __name__ == "__main__":
    main()
