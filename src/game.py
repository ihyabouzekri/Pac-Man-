"""Entry point logic for the Pac-Man game: configuration and main window.

Provides `get_config`, which reads and validates the JSON configuration
file, and the `Game` class, which owns the window, the menu state
machine, click handling, and the per-frame drawing of each screen.
"""

import json
import pygame
import sys
import commentjson
import pathlib
from src.validation import ConfigValidator
from src.engine import Engine
from src.drawer import Drawer
from src.player import Player
from pydantic import ValidationError


class ConfigLoader:
    @staticmethod
    def get_config(config: list[str]) -> dict:
        """Load and validate the game configuration from a JSON file.

        The file may contain comments (it is parsed with ``commentjson``)
        and must not contain duplicate keys. The program exits if the
        command line does not have exactly one argument, if the path does
        not end in ``.json``, or if the file cannot be opened. If the file
        is invalid (bad syntax, duplicate keys, or failed validation), an
        error is printed and the default configuration is returned instead.

        Args:
            config: The path to the JSON configuration file.

        Returns:
            The configuration as a dictionary. When the file is invalid, the
            default ``{"difficulty": "normal", "seed": 42}``.

        Raises:
            SystemExit: If the usage is wrong, the extension is not
                ``.json``, or the file cannot be read.
        """
        if len(sys.argv) != 2:
            print("Usage: python3 pac-man.py config.json")
            sys.exit(1)

        config_path = pathlib.Path(config[1])
        if config_path.suffix != ".json":
            print("Config file must be a JSON file")
            sys.exit(1)

        def reject_duplicates(pairs: dict) -> dict:
            """Build a dictionary from key/value pairs, rejecting duplicates.

            Used as the ``object_pairs_hook`` when parsing the JSON file.

            Args:
                pairs: The ``(key, value)`` pairs of one JSON object, in
                    file order.

            Returns:
                A dictionary built from the pairs.

            Raises:
                ValueError: If a key appears more than once.
            """
            result = {}
            for key, value in pairs:
                if key in result:
                    raise ValueError(f"Duplicate key: {key}")
                result[key] = value
            return result

        try:
            with open(config[1], "r") as f:
                content = commentjson.load(f,
                                           object_pairs_hook=reject_duplicates)
            ConfigValidator(**content)
            return dict(content)

        except OSError:
            print(f"Error: Config file not found: {config[1]}")
            sys.exit(1)

        except ValidationError as e:
            for error in e.errors():
                print(
                    f"Config validation error: {error['loc']} - {error['msg']}"
                    )
            print("Switch to using default config")
            return {
                "difficulty": "normal",
                "seed": 42
            }

        except commentjson.commentjson.JSONLibraryException:
            print("Error in config file (invalid syntax)"
                  " using default config")
            return {
                "difficulty": "normal",
                "seed": 42
            }

        except Exception:
            print("Error reading config file, using default config")
            return {
                "difficulty": "normal",
                "seed": 42
            }


class Game():
    """The main game window and its screen state machine.

    The game is always in one of these states, stored in ``state``:
    ``"MENU"``, ``"GAME"``, ``"PAUSE"``, ``"SCORES"``, ``"INSTR"``,
    ``"WIN"`` or ``"LOSE"``. `draw_state` draws the current state each
    frame and `check_click` handles mouse clicks to move between states.

    Attributes:
        config: The validated game configuration.
        screen: The pygame window surface.
        clock: The pygame clock, used to limit the frame rate.
        state: The current state of the game (see above).
        name: The player name being entered on the win/lose screens.
        score: The final score of the last finished game.
        scores: A list of scores (currently unused).
        engine: The `Engine` that runs the levels.
        alphanum: The glyph images used to draw text and numbers.
        levels: An iterator over the level numbers 1 to 10.
    """

    def __init__(self, width: int = 1600, height: int = 1700) -> None:
        """Read the configuration, open the window, and build the engine.

        The configuration file path is taken from ``sys.argv[1]``.

        Args:
            width: The window width, in pixels.
            height: The window height, in pixels.
        """

        loader = ConfigLoader()
        self.config = loader.get_config(sys.argv)
        pygame.init()
        pygame.display.set_caption("Our PacMan :D")
        self.screen: pygame.Surface = pygame.display.set_mode((width, height))
        self.state = "MENU"
        self.name = ""
        self.score = 0
        self.scores: list[int] = []
        self.engine = Engine(self.config, self.screen)
        self.alphanum = Drawer.alphanum
        self.levels = iter([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])
        self.clock = pygame.time.Clock()

    @staticmethod
    def is_clicked(mx: int, my: int, bx: int, by: int, bw: int, bh: int
                   ) -> bool:
        """Check whether a point lies inside a rectangular button.

        The edges of the rectangle are inclusive.

        Args:
            mx: The x coordinate of the point (usually the mouse).
            my: The y coordinate of the point.
            bx: The x coordinate of the button's top-left corner.
            by: The y coordinate of the button's top-left corner.
            bw: The width of the button.
            bh: The height of the button.

        Returns:
            True if the point is inside the button, False otherwise.
        """
        return bx <= mx <= bx + bw and by <= my <= by + bh

    def reset_game(self, state: str) -> None:
        """End the current run and switch to a new state.

        Saves the player's score in ``self.score``, then resets the
        player's score and lives and restarts the level sequence from
        level 1.

        Args:
            state: The state to switch to, such as ``"MENU"``,
                ``"WIN"`` or ``"LOSE"``.
        """
        self.state = state
        self.score = Player.score
        Player.score = 0
        Player.lives = 3
        self.levels = iter([1, 2, 3, 4, 5, 6, 7, 8, 9, 10])

    def draw_state(self) -> None:
        """Draw the current state for one frame.

        Clears the screen, then draws the screen matching ``state``. In
        the ``"GAME"`` state this also advances the game by one frame.
        The engine signals the end of a level with `SystemExit`, which
        loads the next level (or switches to ``"WIN"`` after the last
        one), and the end of the game with `ValueError`, which switches
        to ``"LOSE"``.
        """
        engine = self.engine
        self.screen.blit(engine.drawer.black_bg)

        if self.state == "MENU":
            self.screen.blit(engine.drawer.menu)

        elif self.state == "GAME":

            try:
                engine.run_game()
            except SystemExit:
                try:
                    level_num = next(self.levels)
                except StopIteration:
                    self.reset_game("WIN")
                    return

                engine.lunch_new_level(level_num)
            except ValueError:
                self.reset_game("LOSE")

        elif self.state == "SCORES":
            self.screen.blit(engine.drawer.hscores)
            engine.drawer.print_scores(self)

        elif self.state == "INSTR":
            self.screen.blit(engine.drawer.instr)

        elif self.state == "PAUSE":
            self.screen.blit(engine.drawer.pause)

        elif self.state == "WIN":
            self.screen.blit(engine.drawer.win)
            engine.drawer.put_name(self, 186, 768, str(self.score))

        elif self.state == "LOSE":
            self.screen.blit(engine.drawer.lose)
            engine.drawer.put_name(self, 186, 768, str(self.score))

    def check_click(self, pos: tuple) -> None:
        """Handle a mouse click according to the current state.

        Each state has its own clickable buttons:

        * ``"MENU"``: start the game, open the scores, open the
          instructions, or quit (saving the top 10 scores to
          ``pacman_scores.json`` first).
        * ``"SCORES"`` and ``"INSTR"``: go back to the menu.
        * ``"GAME"``: the pause icon pauses the game.
        * ``"PAUSE"``: resume the game or return to the menu.
        * ``"WIN"`` and ``"LOSE"``: confirm the name (at least 3
          characters), save the score, and return to the menu.

        Clicks outside of any button are ignored.

        Args:
            pos: The ``(x, y)`` position of the click, in pixels.

        Raises:
            SystemExit: If the quit button is clicked.
        """
        mx, my = pos

        if self.state == "MENU":

            if self.is_clicked(mx, my, 540, 700, 530, 122):
                self.state = "GAME"
                level_num = next(self.levels)

                self.engine.lunch_new_level(level_num)

            elif self.is_clicked(mx, my, 440, 840, 735, 122):
                self.state = "SCORES"

            elif self.is_clicked(mx, my, 510, 990, 605, 122):
                self.state = "INSTR"

            elif self.is_clicked(mx, my, 672, 1133, 278, 122):
                with open("pacman_scores.json", "w") as f:
                    json.dump(sorted(self.engine.drawer.highscores,
                                     key=lambda x: x[1], reverse=True)[:10], f)
                pygame.quit()
                sys.exit()

        elif self.state == "SCORES":
            if self.is_clicked(mx, my, 670, 1425, 278, 122):
                self.state = "MENU"

        elif self.state == "INSTR":
            if self.is_clicked(mx, my, 670, 1425, 278, 122):
                self.state = "MENU"

        elif self.state == "GAME":
            if self.is_clicked(mx, my, 0, 0, 90, 110):
                self.state = "PAUSE"
                self.engine.save_pause_time()

        elif self.state == "PAUSE":
            if self.is_clicked(mx, my, 508, 796, 637, 161):
                self.state = "GAME"
                self.engine.calculate_paused_time()

            elif self.is_clicked(mx, my, 508, 985, 637, 161):
                self.reset_game("MENU")

        elif self.state in ("WIN", "LOSE"):
            if self.is_clicked(mx, my, 446, 1004,
                               314, 114) and len(self.name) >= 3:
                self.state = "MENU"
                self.engine.drawer.highscores.append((self.name, self.score))
                self.name = ""
