from typing import TYPE_CHECKING
from src.validation import Highscores
import pygame

if TYPE_CHECKING:
    from src.game import Game

# wall bit flags
N, E, S, W = 1, 2, 4, 8


class Drawer:

    try:
        with open("pacman_scores.json", "r") as f:
            highscores = Highscores.validate_json(f.read())[:10]
    except Exception:
        print("Error: Invalid scores founded !!!")
        highscores = []

    try:
        alphanum = {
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
    except OSError as e:
        print(f"Error occured while loading the image."
              f"{e}")
        pygame.quit()
        exit(1)

    def load_images(self) -> None:
        self._load_wall_images()
        self._load_gums_images()
        self._load_maze_assets()

    def _load_maze_assets(self) -> None:
        # levels
        self.level_image = {
            "1": pygame.image.load("graphics/levels/level_1.png"),
            "2": pygame.image.load("graphics/levels/level_2.png"),
            "3": pygame.image.load("graphics/levels/level_3.png"),
            "4": pygame.image.load("graphics/levels/level_4.png"),
            "5": pygame.image.load("graphics/levels/level_5.png"),
            "6": pygame.image.load("graphics/levels/level_6.png"),
            "7": pygame.image.load("graphics/levels/level_7.png"),
            "8": pygame.image.load("graphics/levels/level_8.png"),
            "9": pygame.image.load("graphics/levels/level_9.png"),
            "10": pygame.image.load("graphics/levels/level_10.png")
        }

        # menu, pause ...
        self.menu = pygame.image.load("graphics/other_assets/game_menu.png")
        self.instr = pygame.image.load(
            "graphics/other_assets/instructions.png")
        self.pause = pygame.image.load("graphics/other_assets/pause.png")
        self.hscores = pygame.image.load(
            "graphics/other_assets/high_scores.png")
        self.black_bg = pygame.image.load("graphics/other_assets/black_bg.png")
        self.win = pygame.image.load("graphics/other_assets/you_win.png")
        self.lose = pygame.image.load("graphics/other_assets/you_lose.png")

        # other assets
        self.info_bar_image = pygame.image.load(
            "graphics/other_assets/info_bar.png")
        self.pause_icon = pygame.image.load(
            "graphics/other_assets/pause_icon.png")
        self.heart_image = pygame.image.load("graphics/other_assets/heart.png")
        self.level_mode_image = {
            "normal": pygame.image.load(
                "graphics/other_assets/mode_normal.png"),
            "cheat": pygame.image.load("graphics/other_assets/mode_cheat.png")
        }

    def _load_wall_images(self) -> None:
        self.horizontal = pygame.image.load(
            "graphics/walls/horizontal.png").convert_alpha()
        self.vertical = pygame.image.load(
            "graphics/walls/vertical.png").convert_alpha()
        self.full = pygame.image.load(
            "graphics/walls/full.png").convert_alpha()

    def _load_gums_images(self) -> None:
        self.gum = pygame.image.load("graphics/gums/pacgum.png")
        self.super_gum = pygame.image.load("graphics/gums/super_pacgum.png")

    def draw_gums(self, screen: pygame.Surface,
                  gums: dict, super_gums: list,
                  cell_size: int) -> None:
        for coord in gums:
            if gums[coord]:
                x, y = coord
                screen.blit(self.gum, (x * cell_size + 238,
                                       y * cell_size + 261))

        for gum in super_gums:
            x, y = gum
            screen.blit(self.super_gum, (x * cell_size + 238,
                                         y * cell_size + 261))

    def _draw_hearts(self, screen: pygame.Surface, lives: int) -> None:
        heart_off_set: float = 0
        for i in range(lives):
            screen.blit(self.heart_image, (292 + heart_off_set, 1556))
            heart_off_set += 57.5  # 57.5 lenght of heart icon

    def _draw_numbers(self, screen: pygame.Surface, number: int,
                      pos: tuple[float, float]) -> None:
        score_str = str(number)
        x, y = pos

        def _lenght(char: str) -> float:
            return 44.0 if char != "1" else 30.5

        t_len = sum(_lenght(c) for c in score_str) / 2

        number_off_set: float = 0  # 20.5 and 41 in case of other numbers
        for num in score_str:
            screen.blit(Drawer.alphanum[num], (x + number_off_set - t_len, y))
            if num != "1":
                number_off_set += 44
            else:
                number_off_set += 30.5

    def _draw_level_assets(self, screen: pygame.Surface, level: dict) -> None:
        # level Image + info bar + level mode
        screen.blit(self.pause_icon, (-20, -40))
        screen.blit(self.level_image[level["level"]], (543, 42))
        screen.blit(self.info_bar_image, (241, 1481))
        screen.blit(self.level_mode_image[level["mode"]], (1137.5, 1576))

        self._draw_hearts(screen, level["lives"])

        # score
        self._draw_numbers(screen, level["score"], (924, 1566))
        self._draw_numbers(screen, int(level["time"]), (650, 1566))

    def _draw_maze_walls(self, screen: pygame.Surface, cell_size: int,
                         grid: list) -> None:

        for y, row in enumerate(grid):
            for x, cell in enumerate(row):
                px, py = x * cell_size + 238, y * cell_size + 261

                # straight walls
                if (cell & N) and (cell & W) and (cell & E) and (cell & S):
                    screen.blit(self.full, (px, py))
                    continue
                if (cell & N) and grid[y - 1][x] != 15:
                    screen.blit(self.horizontal, (px, py))
                if (cell & W) and grid[y][x - 1] != 15:
                    screen.blit(self.vertical, (px, py))

                # draws borders
                if x == len(row) - 1:
                    screen.blit(self.vertical, (px + cell_size, py))
                if y == len(grid) - 1:
                    screen.blit(self.horizontal, (px, py + cell_size))

        # corners
        screen.blit(self.full, (len(grid[0]) * cell_size + 247, 196))
        screen.blit(self.full, (173, 196))
        screen.blit(self.full, (173, len(grid) * cell_size + 272))
        screen.blit(self.full, (
            len(grid[0]) * cell_size + 247,
            len(grid) * cell_size + 270))

    def draw_maze(self, screen: pygame.Surface,
                  cell_size: int, level: dict) -> None:

        self._draw_level_assets(screen, level)
        self._draw_maze_walls(screen, cell_size, level["grid"])

    @staticmethod
    def put_str(game: "Game", n: str, name: str, score: str, y: int) -> None:
        map = game.alphanum
        screen: pygame.Surface = game.screen
        x = 350
        for c in n:
            screen.blit(map[c], (x, y))
            x += 30
        x = 460
        for c in name:
            if c.isalpha():
                if c.isupper():
                    c = c.lower()
                screen.blit(map[c.lower()], (x, y))
                if c in ('m', 'M', 'w', 'W'):
                    x += 55
                elif c in ('i', 'I'):
                    x += 37
                else:
                    x += 45
            elif c.isdigit():
                screen.blit(map[c], (x, y))
                if c == '1':
                    x += 30
                else:
                    x += 45
            elif c == " ":
                x += 45
        x = 1050
        for c in score:
            screen.blit(map[c], (x, y))
            if c == '1':
                x += 30
            else:
                x += 45

    @staticmethod
    def put_name(game: "Game", x: int, y: int, score: str) -> None:
        map = game.alphanum
        screen: pygame.Surface = game.screen
        for c in game.name:
            if c.isalpha():
                if c.isupper():
                    c = c.lower()
                screen.blit(map[c], (x, y))
                if c in ('m', 'M', 'w', 'W'):
                    x += 55
                elif c in ('i', 'I'):
                    x += 37
                else:
                    x += 45
            elif c.isdigit():
                screen.blit(map[c], (x, y))
                if c == '1':
                    x += 30
                else:
                    x += 45
            elif c == " ":
                x += 50
        x, y = 463, 509
        for c in score:
            screen.blit(map[c], (x, y))
            if c == '1':
                x += 30
            else:
                x += 45
        x += 55

    @staticmethod
    def print_scores(game: "Game") -> None:
        y = 500
        n = 1
        scores = sorted(Drawer.highscores,
                        key=lambda x: x[1], reverse=True)[:10]
        for name, score in scores:
            Drawer.put_str(game, str(n), name, str(score), y)
            n += 1
            y += 80
