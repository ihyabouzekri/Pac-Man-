"""Game engine that runs a level of the Pac-Man game.

Defines the `Engine` class, which moves the player and ghosts, handles
collisions, timers, and level state, and draws each frame.
"""

import sys
import time
import math
import pygame
from src.player import Player
from src.levels import Level
from src.drawer import Drawer


class Engine:
    """Coordinate the update and drawing of a single running level.

    The engine owns the `Drawer` and the current `Level`, and exposes
    `run_game` as the per-frame entry point. Lives and score are stored
    on the `Player` class, so they persist across levels.

    Attributes:
        config: The game configuration. ``cell_size``, ``width`` and
            ``height`` are overwritten in the constructor.
        screen: The surface everything is drawn on.
        drawer: The `Drawer` used to render the maze, HUD, and gums.
        level: The current `Level`. Set by `lunch_new_level`.
        player: The current level's player. Set by `lunch_new_level`.
        ghosts: The current level's ghosts. Set by `lunch_new_level`.
    """

    def __init__(self, config: dict, screen: pygame.Surface) -> None:
        """Initialize the engine and load the drawer's images.

        Overwrites ``cell_size`` (65), ``width`` (17) and ``height`` (17)
        in ``config``. If an image fails to load, the program prints an
        error and exits.

        Args:
            config: The game configuration dictionary. It is modified
                in place.
            screen: The pygame surface to draw on.
        """
        config["cell_size"], config["width"], config["height"] = 65, 17, 17
        self.config = config
        self.screen = screen
        self.drawer = Drawer()
        try:
            self.drawer.load_images()
        except OSError as e:
            print(f"Error occured while loading the image."
                  f"{e}")
            pygame.quit()
            sys.exit(1)

    def lunch_new_level(self, level_num: int) -> None:
        """Create a new level and refresh the player and ghost references.

        Args:
            level_num: The number of the level to start.
        """
        self.level = Level(self.config, level_num)

        # update attributes
        self.player = self.level.player
        self.ghosts = self.level.ghosts

    def run_game(self) -> None:
        """Run one frame: move, check collisions and timers, then draw.

        Raises:
            ValueError: If the level's time has run out (game over).
            SystemExit: If all the gums of the level have been eaten.
        """
        self._move_elements()
        self._check_colisions()
        self._check_timers()
        self._check_level_state()  # valueError or exit
        self._draw_elements()

    def _move_elements(self) -> None:
        """Move the player and all the ghosts by one step."""
        self.player.move()
        self._move_ghosts()

    def _move_ghosts(self) -> None:
        """Move each ghost, first recomputing its path if it has none."""
        for ghost in self.ghosts:
            if not ghost.path:  # if the ghost has no path, update it
                ghost.update_path(
                    self.player.cell, self.player.move_direction)
            ghost.move()

    def _check_colisions(self) -> None:
        """Handle gum pickups and, when applicable, ghost collisions.

        Updates the eaten gums and super gums on the level. Ghost
        collisions are only checked in ``"normal"`` mode and while the
        player is touchable.
        """
        # incease gums eated +1 if normal gum,
        self.level.check_gums()
        # change ghost ghosts.mode + ghost.update_path()
        self.level.check_supergums()

        # colision with ghosts (only if the mode is not cheat)
        # for cheat mode
        if Level.play_mode == "normal" and self.player.touchable:
            self._check_ghosts_colision()

    # player timer + ghosts timer
    def _check_timers(self) -> None:
        """Update the ghosts' frightened timer and the player's timer.

        The ghosts' timer is only checked while they are ``"frightened"``.
        The player's timer is only checked while the player is untouchable
        (after being hit by a ghost).
        """
        if self.level.ghosts_mode == "frightened":
            self.level.check_ghosts_timer()

        # player become untouchable when its eaten by ghost for 5 seconds
        # this condition is true as long as
        # check_player_timer didnt change the state
        if not self.player.touchable:
            self.player.check_player_timer()

    # colision methods
    def _check_ghosts_colision(self) -> None:
        """Resolve the first collision between the player and a ghost.

        A collision occurs when the centers of the player and a ghost are
        at most half a cell apart. The outcome depends on the ghost's
        mode:

        * ``"chase"``: the player loses a life and becomes untouchable
          until its respawn timer expires.
        * ``"frightened"``: the ghost becomes ``"eaten"``, switches to
          its eaten speed, gets a new path, and 20 points are added to
          the score.

        Only one collision is handled per call.
        """
        # player positions: p_x1, p_x2, p_y1, p_y2
        x, y = self.player.player_pos()

        p_x = x + 0.5
        p_y = y + 0.5

        for ghost in self.ghosts:
            x, y = ghost.ghost_pos()

            g_x = x + 0.5
            g_y = y + 0.5

            if math.dist((p_x, p_y), (g_x, g_y)) <= 0.5:

                if ghost.mode == "chase":
                    self.player.lose_life()
                    self.player.touchable = False
                    self.player.respawn_timer = int(time.perf_counter())
                    return
                elif ghost.mode == "frightened":
                    ghost.mode = "eaten"
                    ghost.vitess = ghost.eaten_vitess
                    ghost.update_path(self.player.cell,
                                      self.player.move_direction)
                    Player.score += 20
                    return

    # pause time methods
    def save_pause_time(self) -> None:
        """Record the moment the game was paused."""
        self.level.pause_start_time = int(time.perf_counter())

    def calculate_paused_time(self) -> None:
        """Add the time spent paused to the level's frightened timer.

        This keeps the level timer from counting time spent in the pause
        menu. It must be called after `save_pause_time`.
        """
        paused_time = int(time.perf_counter()) - self.level.pause_start_time

        # update timers after pause
        self.level.frightened_timer += paused_time

        for ghost in self.ghosts:
            ghost.frightened_timer += paused_time

        self.player.respawn_timer += paused_time

    # check level if finished or if the time is over
    def _check_level_state(self) -> None:
        """Update the elapsed time and check for a win or a loss.

        Raises:
            SystemExit: If every gum of the level has been eaten.
            ValueError: If the level's remaining time has reached zero.
        """
        level = self.level

        if level.total_gums == level.eaten_gums:
            print("you finished this level")
            sys.exit()

        now = time.perf_counter()
        level.passed_time = int(now - level.level_start_time)

        if level.level_time - level.passed_time <= 0:
            raise ValueError("GAME OVER")

    # level info
    def _level_info(self) -> dict:
        """Collect the level state needed by the `Drawer`.

        Returns:
            A dictionary with the keys ``"level"`` (the level number as a
            string), ``"lives"``, ``"time"`` (the remaining time in
            seconds), ``"score"``, ``"mode"`` (``"normal"`` or
            ``"cheat"``), and ``"grid"`` (the maze's wall bitmasks).
        """
        return {
            "level": str(self.level.level_number),
            "lives": Player.lives,
            "time": self.level.level_time - self.level.passed_time,
            "score": Player.score,
            "mode": Level.play_mode,
            "grid": self.level.grid
        }

    def _change_player_direction(self, event: pygame.event.Event) -> None:
        """Forward a key event to the player to change its direction.

        Args:
            event: The pygame ``KEYDOWN`` event.
        """
        self.player.change_direction(event)

    def _change_game_mode(self) -> None:
        """Toggle the level's play mode between ``"normal"``
            and ``"cheat"``.
        """
        if Level.play_mode == "normal":
            Level.play_mode = "cheat"
        else:
            Level.play_mode = "normal"

    def process_keydown(self, event: pygame.event.Event) -> None:
        """Handle a key press during the game.

        The ``C`` key toggles the game mode. Any other key is passed to
        the player as a possible direction change.

        Args:
            event: The pygame ``KEYDOWN`` event.
        """
        if event.key == pygame.K_c:
            self._change_game_mode()
        else:
            self._change_player_direction(event)

    def _draw_elements(self) -> None:
        """Draw a full frame.

        Draws, in order: the black background, the maze and HUD, the
        gums, the player, and the ghosts.
        """
        self.screen.blit(self.drawer.black_bg)
        self.drawer.draw_maze(self.screen, self.config["cell_size"],
                              self._level_info())
        self.drawer.draw_gums(self.screen, self.level.pacgums,
                              self.level.super_pacgums,
                              self.config["cell_size"])
        self.player.draw_player(self.screen, self.config["cell_size"])

        # draw ghosts
        for ghost in self.ghosts:
            ghost.draw(self.screen, self.config["cell_size"])
