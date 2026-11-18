import sys
import pygame

# 1. mlx_init() & mlx_new_window()
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Game Menu")

# Fixed font (equivalent to mlx_string_put)
FIXED_FONT = pygame.font.Font(None, 24)

# Colors
BG_COLOR = (25, 25, 35)
BTN_COLOR = (60, 110, 160)
TEXT_COLOR = (255, 255, 255)
ACCENT_COLOR = (255, 215, 0)

# Button Dimensions & Coordinates (x, y, w, h)
BTN_W, BTN_H = 240, 45
BTN_X = (WIDTH - BTN_W) // 2

START_Y = 200
SCORES_Y = 265
INSTR_Y = 330
EXIT_Y = 395

# "Back" button for sub-menus
BACK_X, BACK_Y, BACK_W, BACK_H = 300, 500, 200, 45

# Sample Top 10 Highscores Data (Name, Score)
highscores = [
    ("ACE", 9850),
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

# States: "MENU", "GAME", "HIGHSCORES", "INSTRUCTIONS"
state = "MENU"


# Equivalent to filling an MLX image buffer + mlx_put_image_to_window
def put_box(surface, x, y, w, h, color):
  img = pygame.Surface((w, h))
  for py in range(h):
    for px in range(w):
      img.set_at((px, py), color)
  surface.blit(img, (x, y))


# Equivalent to mlx_string_put(mlx, win, x, y, color, string)
def string_put(surface, x, y, color, text):
  text_surf = FIXED_FONT.render(text, False, color)
  surface.blit(text_surf, (x, y))


# Manual bounds check
def is_inside(mx, my, bx, by, bw, bh):
  return bx <= mx <= bx + bw and by <= my <= by + bh


def render_frame():
  # Equivalent to mlx_clear_window
  screen.fill(BG_COLOR)

  if state == "MENU":
    string_put(screen, 345, 110, ACCENT_COLOR, "MAIN MENU")

    put_box(screen, BTN_X, START_Y, BTN_W, BTN_H, BTN_COLOR)
    string_put(screen, BTN_X + 68, START_Y + 15, TEXT_COLOR, "START GAME")

    put_box(screen, BTN_X, SCORES_Y, BTN_W, BTN_H, BTN_COLOR)
    string_put(
        screen, BTN_X + 42, SCORES_Y + 15, TEXT_COLOR, "VIEW HIGHSCORES"
    )

    put_box(screen, BTN_X, INSTR_Y, BTN_W, BTN_H, BTN_COLOR)
    string_put(screen, BTN_X + 58, INSTR_Y + 15, TEXT_COLOR, "INSTRUCTIONS")

    put_box(screen, BTN_X, EXIT_Y, BTN_W, BTN_H, BTN_COLOR)
    string_put(screen, BTN_X + 98, EXIT_Y + 15, TEXT_COLOR, "EXIT")

  elif state == "GAME":
    string_put(screen, 310, 260, ACCENT_COLOR, "NEW GAME STARTED!")
    string_put(
        screen, 260, 300, TEXT_COLOR, "Press ESC to return to Main Menu"
    )

  elif state == "HIGHSCORES":
    string_put(screen, 305, 60, ACCENT_COLOR, "TOP 10 HIGHSCORES")

    # Render Top 10 rows using manual Y offset
    start_list_y = 120
    row_spacing = 34
    for i in range(len(highscores)):
      name, score = highscores[i]
      rank_str = f"{i + 1:2d}.  {name:<6}  -  {score}"
      string_put(
          screen, 290, start_list_y + (i * row_spacing), TEXT_COLOR, rank_str
      )

    put_box(screen, BACK_X, BACK_Y, BACK_W, BACK_H, BTN_COLOR)
    string_put(screen, BACK_X + 75, BACK_Y + 15, TEXT_COLOR, "BACK")

  elif state == "INSTRUCTIONS":
    string_put(screen, 315, 80, ACCENT_COLOR, "INSTRUCTIONS")

    # Controls
    string_put(screen, 200, 160, ACCENT_COLOR, "CONTROLS:")
    string_put(screen, 200, 195, TEXT_COLOR, "W / UP ARROW     - Move Up")
    string_put(screen, 200, 225, TEXT_COLOR, "S / DOWN ARROW   - Move Down")
    string_put(screen, 200, 255, TEXT_COLOR, "A / LEFT ARROW   - Move Left")
    string_put(screen, 200, 285, TEXT_COLOR, "D / RIGHT ARROW  - Move Right")
    string_put(screen, 200, 315, TEXT_COLOR, "ESC              - Pause / Menu")

    # Rules
    string_put(screen, 200, 370, ACCENT_COLOR, "RULES:")
    string_put(
        screen, 200, 405, TEXT_COLOR, "1. Collect items to increase your score."
    )
    string_put(
        screen, 200, 435, TEXT_COLOR, "2. Avoid obstacles or the game ends."
    )

    put_box(screen, BACK_X, BACK_Y, BACK_W, BACK_H, BTN_COLOR)
    string_put(screen, BACK_X + 75, BACK_Y + 15, TEXT_COLOR, "BACK")

  pygame.display.flip()


# Initial render
render_frame()

# Main Event Loop (mlx_loop)
while True:
  for event in pygame.event.get():
    if event.type == pygame.QUIT:
      pygame.quit()
      sys.exit()

    # Mouse Click Hook
    if event.type == pygame.MOUSEBUTTONDOWN:
      mx, my = event.pos

      if state == "MENU":
        if is_inside(mx, my, BTN_X, START_Y, BTN_W, BTN_H):
          state = "GAME"
          render_frame()
        elif is_inside(mx, my, BTN_X, SCORES_Y, BTN_W, BTN_H):
          state = "HIGHSCORES"
          render_frame()
        elif is_inside(mx, my, BTN_X, INSTR_Y, BTN_W, BTN_H):
          state = "INSTRUCTIONS"
          render_frame()
        elif is_inside(mx, my, BTN_X, EXIT_Y, BTN_W, BTN_H):
          pygame.quit()
          sys.exit()

      elif state in ("HIGHSCORES", "INSTRUCTIONS"):
        if is_inside(mx, my, BACK_X, BACK_Y, BACK_W, BACK_H):
          state = "MENU"
          render_frame()

    # Key Press Hook (ESC works from any sub-screen)
    if event.type == pygame.KEYDOWN:
      if event.key == pygame.K_ESCAPE and state != "MENU":
        state = "MENU"
        render_frame()