from src.engine import Engine
from src.levels import Level
from src.validation import ConfigValidator
import commentjson
import sys
import pygame

WIDTH, HEIGHT = 1600, 1700
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Game Menu:")
clock = pygame.time.Clock()

TITLE_FONT = pygame.font.Font(None, 200)
SUB_TITLE_FONT = pygame.font.Font(None, 100)
SCORES_FONT = pygame.font.Font(None, 60)

BTN_W = 300
BTN_H = 40
BTN_X = (WIDTH - BTN_W) // 2

TITLE_COLOR = (255, 255, 0)
ACCENT = (255, 184, 82)

BACK_X, BACK_Y, BACK_W, BACK_H = 200, 400, 400, 40
BACK_COLOR = (0, 100, 100)

BTN_COLOR = (33, 33, 222)       # classic maze blue
BTN_HOVER = (60, 60, 255)       # lighter blue when the mouse is over it
BTN_BORDER = (255, 255, 0)      # yellow outline (optional)
BACK_COLOR = (120, 0, 0)        # dark red for Back / Exit buttons

TEXT_DIM = (150, 150, 170)      # gray, for hints like "Press ESC"
TEXT_COLOR = (255, 255, 255)    # white
BG = (0, 0, 20)

def put_box(surface, x, y, w, h, color):
    box = pygame.Surface((w, h))
    for by in range(h):
        for bx in range(w):
            box.set_at((bx, by), color)
    surface.blit(box, (x, y))

def put_string(surface, x, y , text, color, font):
    text_surf = font.render(text, False, color)
    surface.blit(text_surf, (x, y))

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

def get_config(config: str) -> dict:
    try:
        with open(config, "r") as f:
            content = commentjson.load(f)
        ConfigValidator(**content)
    except Exception:
        raise ValueError("invalid format on config file:", config)
    return content

state = "MENU"
config = get_config(sys.argv[1])
    # create the engine (maze, )
engine = Engine(config)

def draw_state():
    if state == "MENU":
        # put_box(screen, 0, 200, 1600, 200, BTN_COLOR)
        put_string(screen, 360, 250, "GAME MENU", TITLE_COLOR, TITLE_FONT)
    
        put_box(screen, 500, 700, 600, 150, BTN_COLOR)
        put_string(screen, 610, 750, "Start Game", TITLE_COLOR, SUB_TITLE_FONT)
    
        put_box(screen, 500, 900, 600, 150, BTN_COLOR)
        put_string(screen, 530, 950, "View Highscores", TITLE_COLOR, SUB_TITLE_FONT)
    
        put_box(screen, 500, 1100, 600, 150, BTN_COLOR)
        put_string(screen, 600, 1150, "Instructions", TITLE_COLOR, SUB_TITLE_FONT)
    
        put_box(screen, 500, 1300, 600, 150, BTN_COLOR)
        put_string(screen, 720, 1350, "Exit", TITLE_COLOR, SUB_TITLE_FONT)
    elif state == "GAME":
        try:
            engine.move_elements()
            engine.draw_elements()
            pygame.display.update()
        
        except SystemExit:
            if Level.level_number >= 10:
                return
            engine.lunch_new_level()
        
        except ValueError:
            print("Game Over!")
            return
    elif state == "SCORES":
        put_box(screen, 0, 200, 1600, 200, BTN_COLOR)
        put_string(screen, 360, 250, "High Scores:", TITLE_COLOR, TITLE_FONT)

        y = 600
        x = 500
        for idx, mem in enumerate(highscores[:10]):
            name, score = mem

            put_box(screen, x, y, 600, 60, BTN_COLOR)
            put_string(screen, x + 20, y + 10, f"{idx + 1}_{name}-{score}pts", TITLE_COLOR, SCORES_FONT)
            y += 80

        put_box(screen, 500, 1500, 600, 150, BTN_COLOR)
        put_string(screen, 720, 1550, "BACK", TITLE_COLOR, SUB_TITLE_FONT)

def main():
    global state
    engine.prepare_display(screen)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = event.pos

                if state == "MENU":
                    if is_clicked(mx, my, 500, 700, 600, 150):# start game
                        print("start game clicked")
                        state = "GAME"
                    elif is_clicked(mx, my, 500, 900, 600, 150):
                        print("highscores clicked")
                        state = "SCORES"
                    elif is_clicked(mx, my, 500, 1100, 600, 150):
                        print("instructions clicked")
                    elif is_clicked(mx, my, 500, 1300, 600, 150):
                        print("exit clicked")
                        pygame.quit()
                        sys.exit()
                elif state == "SCORES":
                    if is_clicked(mx, my, 500, 1500, 600, 150):
                        state = "MENU"
            elif state == "GAME":
                if event.type == pygame.KEYDOWN:
                    engine.change_player_direction(event)
        screen.fill(BG)
        # if state == "MENU":
        #     #read clicks
        #     ...
        # else:
        #     #wait for esc
        #     ...
        draw_state()
        pygame.display.flip()
        clock.tick(60)

if __name__ == "__main__":
    main()
