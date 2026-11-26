"""Rendering helpers for the Pac-Man game built on pygame.

Defines the `Drawer` class, which loads the game's graphics and draws the
maze, collectibles, and the high-score screen.
"""

from typing import TYPE_CHECKING
import sys
from src.validation import Highscores
import pygame
from pathlib import Path

if TYPE_CHECKING:
    from src.game import Game

# wall bit flags
N, E, S, W = 1, 2, 4, 8
FILE = str(Path(__file__).parents[1]) + "/"


class Drawer:
    """Load graphics and draw the game's maze, HUD, and score screens.

    Class-level attributes are loaded once, at import time:

    * ``highscores``: the top 10 entries read from ``pacman_scores.json``
      (empty if the file is missing or invalid).
    * ``alphanum``: a mapping from lowercase letters and digits to the
      glyph images in ``graphics/alphanumerique``. If an image cannot be
      loaded, the program prints an error and exits.

    Instance-level images (walls, gums, levels, menus, and so on) are
    only available after `load_images` has been called.
    """

    try:
        with open("pacman_scores.json", "r") as f:
            highscores = Highscores.validate_json(f.read())[:10]

    except OSError:
        print("Error opening 'pacman_scores.json'")
        highscores = []

    except Exception:
        print("Error: Invalid scores founded !!!")
        highscores = []

    try:
        alphanum = {
            "0": pygame.image.load(FILE + "graphics/alphanumerique/0.png"),
            "1": pygame.image.load(FILE + "graphics/alphanumerique/1.png"),
            "2": pygame.image.load(FILE + "graphics/alphanumerique/2.png"),
            "3": pygame.image.load(FILE + "graphics/alphanumerique/3.png"),
            "4": pygame.image.load(FILE + "graphics/alphanumerique/4.png"),
            "5": pygame.image.load(FILE + "graphics/alphanumerique/5.png"),
            "6": pygame.image.load(FILE + "graphics/alphanumerique/6.png"),
            "7": pygame.image.load(FILE + "graphics/alphanumerique/7.png"),
            "8": pygame.image.load(FILE + "graphics/alphanumerique/8.png"),
            "9": pygame.image.load(FILE + "graphics/alphanumerique/9.png"),
            "q": pygame.image.load(FILE + "graphics/alphanumerique/Q.png"),
            "w": pygame.image.load(FILE + "graphics/alphanumerique/W.png"),
            "e": pygame.image.load(FILE + "graphics/alphanumerique/E.png"),
            "r": pygame.image.load(FILE + "graphics/alphanumerique/R.png"),
            "t": pygame.image.load(FILE + "graphics/alphanumerique/T.png"),
            "y": pygame.image.load(FILE + "graphics/alphanumerique/Y.png"),
            "u": pygame.image.load(FILE + "graphics/alphanumerique/U.png"),
            "i": pygame.image.load(FILE + "graphics/alphanumerique/I.png"),
            "o": pygame.image.load(FILE + "graphics/alphanumerique/O.png"),
            "p": pygame.image.load(FILE + "graphics/alphanumerique/P.png"),
            "a": pygame.image.load(FILE + "graphics/alphanumerique/A.png"),
            "s": pygame.image.load(FILE + "graphics/alphanumerique/S.png"),
            "d": pygame.image.load(FILE + "graphics/alphanumerique/D.png"),
            "f": pygame.image.load(FILE + "graphics/alphanumerique/F.png"),
            "g": pygame.image.load(FILE + "graphics/alphanumerique/G.png"),
            "h": pygame.image.load(FILE + "graphics/alphanumerique/H.png"),
            "j": pygame.image.load(FILE + "graphics/alphanumerique/J.png"),
            "k": pygame.image.load(FILE + "graphics/alphanumerique/K.png"),
            "l": pygame.image.load(FILE + "graphics/alphanumerique/L.png"),
            "z": pygame.image.load(FILE + "graphics/alphanumerique/Z.png"),
            "x": pygame.image.load(FILE + "graphics/alphanumerique/X.png"),
            "c": pygame.image.load(FILE + "graphics/alphanumerique/C.png"),
            "v": pygame.image.load(FILE + "graphics/alphanumerique/V.png"),
            "b": pygame.image.load(FILE + "graphics/alphanumerique/B.png"),
            "n": pygame.image.load(FILE + "graphics/alphanumerique/N.png"),
            "m": pygame.image.load(FILE + "graphics/alphanumerique/M.png")
        }
    except OSError as e:
        print(f"Error occured while loading the image."
              f"{e}")
        pygame.quit()
        sys.exit(1)

    def load_images(self) -> None:
        """Load every image the drawer needs as instance attributes.

        Loads the wall, gum, and maze/menu assets. Wall images are
        converted with ``convert_alpha``, so a pygame display must
        already be initialized before calling this method.
        """
        self._load_wall_images()
        self._load_gums_images()
        self._load_maze_assets()

    def _load_maze_assets(self) -> None:
        """Load level, menu, and HUD images.

        Sets ``level_image`` (levels "1" to "10"), the menu, instruction,
        pause, high-score, background, win and lose screens, plus the
        info bar, pause icon, heart icon, and ``level_mode_image``
        ("normal" and "cheat").
        """
        self.level_image = {
            "1": pygame.image.load(FILE + "graphics/levels/level_1.png"),
            "2": pygame.image.load(FILE + "graphics/levels/level_2.png"),
            "3": pygame.image.load(FILE + "graphics/levels/level_3.png"),
            "4": pygame.image.load(FILE + "graphics/levels/level_4.png"),
            "5": pygame.image.load(FILE + "graphics/levels/level_5.png"),
            "6": pygame.image.load(FILE + "graphics/levels/level_6.png"),
            "7": pygame.image.load(FILE + "graphics/levels/level_7.png"),
            "8": pygame.image.load(FILE + "graphics/levels/level_8.png"),
            "9": pygame.image.load(FILE + "graphics/levels/level_9.png"),
            "10": pygame.image.load(FILE + "graphics/levels/level_10.png")
        }

        # menu, pause ...
        self.menu = pygame.image.load(
            FILE + "graphics/other_assets/game_menu.png")
        self.instr = pygame.image.load(
            FILE + "graphics/other_assets/instructions.png")
        self.pause = pygame.image.load(
            FILE + "graphics/other_assets/pause.png")
        self.hscores = pygame.image.load(
            FILE + "graphics/other_assets/high_scores.png")
        self.black_bg = pygame.image.load(
            FILE + "graphics/other_assets/black_bg.png")
        self.win = pygame.image.load(
            FILE + "graphics/other_assets/you_win.png")
        self.lose = pygame.image.load(
            FILE + "graphics/other_assets/you_lose.png")

        # other assets
        self.info_bar_image = pygame.image.load(
            FILE + "graphics/other_assets/info_bar.png")
        self.pause_icon = pygame.image.load(
            FILE + "graphics/other_assets/pause_icon.png")
        self.heart_image = pygame.image.load(
            FILE + "graphics/other_assets/heart.png")
        self.level_mode_image = {
            "normal": pygame.image.load(
                FILE + "graphics/other_assets/mode_normal.png"),
            "cheat": pygame.image.load(
                FILE + "graphics/other_assets/mode_cheat.png")
        }

    def _load_wall_images(self) -> None:
        """Load the wall sprites (horizontal, vertical, and full block).

        The images are converted with ``convert_alpha`` for faster
        blitting, which requires an initialized display.
        """
        self.horizontal = pygame.image.load(
            FILE + "graphics/walls/horizontal.png").convert_alpha()
        self.vertical = pygame.image.load(
            FILE + "graphics/walls/vertical.png").convert_alpha()
        self.full = pygame.image.load(
            FILE + "graphics/walls/full.png").convert_alpha()

    def _load_gums_images(self) -> None:
        """Load the sprites for regular and super pac-gums."""
        self.gum = pygame.image.load(
            FILE + "graphics/gums/pacgum.png")
        self.super_gum = pygame.image.load(
            FILE + "graphics/gums/super_pacgum.png")

    def draw_gums(self, screen: pygame.Surface,
                  gums: dict, super_gums: list,
                  cell_size: int) -> None:
        """Draw the remaining pac-gums and super pac-gums on the maze.

        Args:
            screen: The surface to draw on.
            gums: A mapping from ``(x, y)`` cell coordinates to a truthy
                value if the gum is still present. Falsy entries (eaten
                gums) are skipped.
            super_gums: The ``(x, y)`` cell coordinates of the super
                gums to draw.
            cell_size: The width and height of one maze cell, in pixels.
        """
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
        """Draw one heart icon per remaining life in the info bar.

        Args:
            screen: The surface to draw on.
            lives: The number of lives remaining, i.e. hearts to draw.
        """
        heart_off_set: float = 0
        for i in range(lives):
            screen.blit(self.heart_image, (292 + heart_off_set, 1556))
            heart_off_set += 57.5  # 57.5 lenght of heart icon

    def _draw_numbers(self, screen: pygame.Surface, number: int,
                      pos: tuple[float, float]) -> None:
        """Draw an integer using the glyph images, centered on ``pos``.

        The digit "1" is narrower than the others (30.5 px versus 44 px),
        so the total width is computed first and the text is shifted
        left by half of it to center it horizontally.

        Args:
            screen: The surface to draw on.
            number: The non-negative integer to display. A negative sign
                has no glyph and would raise a `KeyError`.
            pos: The ``(x, y)`` position, in pixels. ``x`` is the
                horizontal center of the text and ``y`` is its top edge.
        """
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
        """Draw the level image and the HUD (info bar, lives, score, time).

        Args:
            screen: The surface to draw on.
            level: The level state. Expected keys:

                * ``"level"``: the level key into ``level_image``
                  (a string such as ``"1"``).
                * ``"mode"``: ``"normal"`` or ``"cheat"``.
                * ``"lives"``: the number of lives remaining.
                * ``"score"``: the current score.
                * ``"time"``: the elapsed or remaining time, convertible
                  to ``int``.
        """
        screen.blit(self.pause_icon, (-20, -40))
        screen.blit(self.level_image[level["level"]], (543, 42))
        screen.blit(self.info_bar_image, (241, 1481))
        screen.blit(self.level_mode_image[level["mode"]], (1137.5, 1576))

        self._draw_hearts(screen, level["lives"])

        self._draw_numbers(screen, level["score"], (924, 1566))
        self._draw_numbers(screen, int(level["time"]), (650, 1566))

    def _draw_maze_walls(self, screen: pygame.Surface, cell_size: int,
                         grid: list) -> None:
        """Draw the maze walls, outer borders, and corner pieces.

        Each cell is a bitmask of wall flags (``N``=1, ``E``=2, ``S``=4,
        ``W``=8). A fully enclosed cell (value 15) is drawn as a full
        block. Otherwise, a horizontal or vertical segment is drawn for
        the north and west walls, unless the neighboring cell above or to
        the left is a full block. The east and south borders are drawn
        after the last column and last row.

        Args:
            screen: The surface to draw on.
            cell_size: The width and height of one maze cell, in pixels.
            grid: A rectangular 2D list indexed as ``grid[y][x]`` of
                wall bitmasks.
        """
        for y, row in enumerate(grid):
            for x, cell in enumerate(row):
                px, py = x * cell_size + 238, y * cell_size + 261

                # straight walls
                if (cell & 15) == 15:
                    screen.blit(self.full, (px, py))
                    continue
                if (cell & N):
                    screen.blit(self.horizontal, (px, py))
                if (cell & W):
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
        """Draw the full level view: HUD assets, then the maze walls.

        Args:
            screen: The surface to draw on.
            cell_size: The width and height of one maze cell, in pixels.
            level: The level state, as described in
                `_draw_level_assets`, with the additional key
                ``"grid"`` holding the maze's wall bitmasks.
        """
        self._draw_level_assets(screen, level)
        self._draw_maze_walls(screen, cell_size, level["grid"])

    @staticmethod
    def put_str(game: "Game", n: str, name: str, score: str, y: int) -> None:
        """Draw one row of the high-score table.

        A row has three columns, drawn from left to right: the rank at
        x=350, the player name at x=460, and the score at x=1050. Glyph
        spacing depends on the character (for example, "m" and "w" are
        wider, "i" and "1" are narrower). Letters are lowercased to match
        the glyph keys, spaces advance the cursor without drawing, and
        any other characters are ignored.

        Args:
            game: The game object, providing the ``alphanum`` glyph
                mapping and the ``screen`` surface.
            n: The rank, as a string of digits.
            name: The player name.
            score: The score, as a string of digits.
            y: The vertical pixel position of the row.
        """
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
        """Draw the current player's name and score.

        The name (``game.name``) is drawn starting at ``(x, y)``. The
        score is then drawn at the fixed position ``(463, 509)``,
        regardless of ``x`` and ``y``. Glyph spacing follows the same
        rules as in `put_str`, except that spaces advance by 50 px.

        Args:
            game: The game object, providing the ``alphanum`` glyph
                mapping, the ``screen`` surface, and the player's
                ``name``.
            x: The horizontal pixel position where the name starts.
            y: The vertical pixel position where the name is drawn.
            score: The score to display, as a string of digits.
        """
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
        x, y = 463, 504
        for c in score:
            screen.blit(map[c], (x, y))
            if c == '1':
                x += 30
            else:
                x += 45
        x += 55

    @staticmethod
    def print_scores(game: "Game") -> None:
        """Draw the top 10 high scores, highest first.

        Sorts ``Drawer.highscores`` by score in descending order and
        draws each entry as a numbered row, starting at y=500 with 80 px
        between rows.

        Args:
            game: The game object, passed through to `put_str` for the
                glyph mapping and screen surface.
        """
        y = 500
        n = 1
        scores = sorted(Drawer.highscores,
                        key=lambda x: x[1], reverse=True)[:10]
        for name, score in scores:
            Drawer.put_str(game, str(n), name, str(score), y)
            n += 1
            y += 80
