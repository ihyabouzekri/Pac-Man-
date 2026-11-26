"""Level setup and state for the Pac-Man game.

Defines the `Level` class, which builds the maze, the pac-gums, the
player, and the ghosts for one level, and tracks gum pickups, ghost
modes, and the level timer.
"""

import random
import time
import math
import sys
import pygame
from src.player import Player
from src.ghosts import RedGhost, BlueGhost, PinkGhost, OrangeGhost


class Level:
    """The state of a single level of the game.

    Creating a `Level` generates a new maze, places the gums, and
    spawns the player and the four ghosts. Ghost speed grows with the
    level number. Score is stored on the `Player` class, not here.

    Attributes:
        config: The game configuration dictionary.
        speed: The base ghost speed for this level, in cells per second
            (``0.5 + level_num * 0.25``).
        level_number: The number of this level.
        player_speed: The player's speed, in pixels per second
            (``4 * cell_size``).
        ghosts_speed: A mapping from ghost color (``"red"``,
            ``"orange"``, ``"blue"``, ``"pink"``) to its speed.
        grid: The maze, as a grid of wall bitmasks indexed as
            ``grid[y][x]``.
        super_pacgums: The ``(x, y)`` cells of the super gums still on
            the board.
        pacgums: A mapping from ``(x, y)`` cells to True if a regular gum
            is still there, False otherwise.
        total_gums: The number of regular gums placed at the start.
        eaten_gums: The number of regular gums eaten so far.
        player: The `Player` for this level.
        play_mode: The current play mode, taken from
            ``config["difficulty"]`` and toggled by the engine
            (``"normal"`` or ``"cheat"``).
        ghosts: The four ghosts (red, orange, pink, blue).
        ghosts_mode: The mode the ghosts were last set to as a group
            (``"chase"`` or ``"frightened"``).
        level_time: The time allowed for the level, in seconds.
        level_start_time: The `time.perf_counter` value when the level
            started.
        passed_time: The seconds elapsed, excluding paused time.
        pause_start_time: The `time.perf_counter` value (as an int) when
            the current pause began.
        frightened_timer: The `time.perf_counter` value when the last
            super gum was eaten. Only defined after the first super gum
            is eaten.
    """

    play_mode = None

    def __init__(self, config: dict, level_num: int):
        """Build the maze, gums, player, and ghosts for a level.

        Args:
            config: The game configuration. Must contain the keys
                ``"cell_size"``, ``"width"``, ``"height"`` and
                ``"difficulty"``, and may contain ``"seed"``.
            level_num: The number of the level (1 for the first one).
        """

        # config
        self.config = config

        self.speed = 0.5 + (level_num * 0.25)  # cells per 60 frames
        self.level_number = level_num

        # speeds
        self.player_speed = 4 * config["cell_size"]
        self.ghosts_speed = {
                "red": 1 * self.speed,
                "orange": 1 * self.speed,
                "blue": 1 * self.speed,
                "pink": 1 * self.speed
                }

        # grid
        self.grid = self._create_maze()

        # gums
        self.super_pacgums, self.pacgums = self.set_pacgums(self.grid)
        self.total_gums = self._count_gums(self.pacgums)
        self.eaten_gums = 0

        # player
        self.player = Player(self.grid,
                             self.player_speed, config["cell_size"],
                             respawn=pygame.Vector2(config["width"] // 2,
                                                    config["height"] // 2))
        if not Level.play_mode:
            Level.play_mode = config["difficulty"]

        # ghosts
        self.ghosts = self._create_ghosts(self.ghosts_speed,
                                          config["cell_size"])
        self.ghosts_mode = "chase"

        # level_timer
        self.level_time = 110
        self.level_start_time = time.perf_counter()
        self.passed_time = 0
        self.frightened_timer = 0

        # pause time
        self.pause_start_time = 0

    def _create_maze(self) -> list[list[int]]:
        """Generate the maze for this level.

        The configured seed (default 42) is used for level 1 only; every
        later level uses seed 0. The maze is imperfect (it contains
        loops). If generation fails, the program prints an error and
        exits.

        Returns:
            The maze as a grid of wall bitmasks, indexed as
            ``grid[y][x]``, with the size given by ``config["width"]``
            and ``config["height"]``.
        """

        seed = 0 if self.level_number > 1 else self.config.get("seed", 42)
        try:
            from mazegenerator.mazegenerator import MazeGenerator
            maze_obj = MazeGenerator(seed=seed,
                                     size=(self.config["width"],
                                           self.config["height"]),
                                     perfect=False)

        except Exception as e:
            print("Error generating maze:", e)
            pygame.quit()
            sys.exit(1)

        return maze_obj.maze

    def _create_ghosts(self, ghosts_speed: dict[str, float], cell_size: int
                       ) -> list[RedGhost | OrangeGhost | PinkGhost |
                                 BlueGhost]:
        """Create the four ghosts, one in each corner of the maze.

        Args:
            ghosts_speed: A mapping from ghost color to speed, with the
                keys ``"red"``, ``"orange"``, ``"pink"`` and ``"blue"``.
            cell_size: The size of a cell, in pixels (currently unused).

        Returns:
            The list ``[red, orange, pink, blue]``.
        """
        return [
            RedGhost(self.grid, ghosts_speed["red"]),
            OrangeGhost(self.grid, ghosts_speed["orange"]),
            PinkGhost(self.grid, ghosts_speed["pink"]),
            BlueGhost(self.grid, ghosts_speed["blue"])
        ]

    @staticmethod
    def _count_gums(pacgums: dict[tuple[int, int], bool]) -> int:
        """Count the gums that are still present.

        Args:
            pacgums: A mapping from ``(x, y)`` cells to True if a gum is
                present.

        Returns:
            The number of cells whose value is True.
        """
        total = 0
        for coord in pacgums:
            if pacgums[coord]:
                total += 1

        return total

    def check_gums(self) -> None:
        """Eat the regular gum under the player, if there is one.

        If a gum is present on the player's cell, it is removed, the
        eaten counter is incremented, and 1 point is added to the score.

        Raises:
            KeyError: If the player's cell is outside the grid.
        """
        gums = self.pacgums
        player_cell = (int(self.player.cell.x), int(self.player.cell.y))
        player_pos = self.player.player_pos()

        if gums[player_cell]:
            if math.dist(player_pos, player_cell) <= 0.3:
                gums[player_cell] = False
                self.eaten_gums += 1
                Player.score += 1

    # ghost mode change methods
    def change_ghosts_mode(self, mode: str) -> None:
        """Set the mode of every ghost that has not been eaten.

        Eaten ghosts keep their mode, so they can finish returning to
        their spawn. Each updated ghost also gets a fresh path.

        Args:
            mode: The new mode, ``"chase"`` or ``"frightened"``.
        """
        self.ghosts_mode = mode

        for ghost in self.ghosts:
            if ghost.mode != "eaten":
                ghost.mode = mode
                ghost.update_path(self.player.cell, self.player.move_direction)

    def check_ghosts_timer(self) -> None:
        """End the frightened mode once 8 seconds have passed.

        Switches all ghosts back to ``"chase"`` when the time since the
        last super gum was eaten reaches 8 seconds. It should only be
        called while the ghosts are frightened, since
        ``frightened_timer`` must already be set.
        """
        current = time.perf_counter()

        if current - self.frightened_timer >= 8:
            self.change_ghosts_mode("chase")

    def check_supergums(self) -> None:
        """Eat the super gum under the player, if there is one.

        When a super gum is eaten, it is removed, 5 points are added to
        the score, all ghosts become ``"frightened"``, and the
        frightened timer is started on the level and on each ghost.
        """
        player_pos = self.player.player_pos()
        super_gums = self.super_pacgums

        for index, gum in enumerate(super_gums):
            if math.dist(player_pos, gum) <= 0.3:
                super_gums.pop(index)
                Player.score += 5

                # update ghost state and path
                # (superpac gum was eaten by the player)
                self.change_ghosts_mode("frightened")

                # start a timer for frightened mode, so we can change the
                # ghosts mode back to chase after 8 seconds
                self.frightened_timer = int(time.perf_counter())
                for ghost in self.ghosts:
                    ghost.frightened_timer = self.frightened_timer

    @staticmethod
    def set_pacgums(grid: list[list[int]]) -> tuple[list[tuple],
                                                    dict[tuple, bool]]:
        """Place the super gums and randomly scatter the regular gums.

        The four super gums are placed in the corners of the maze. Every
        other cell gets a regular gum with a 50% chance, except fully
        enclosed cells (value 15), which never get one. The placement
        uses the global `random` module, so it is not tied to the maze
        seed.

        Args:
            grid: The maze, as a rectangular grid of wall bitmasks
                indexed as ``grid[y][x]``.

        Returns:
            A tuple ``(super_pacgums, pacgums)``:

            * ``super_pacgums``: the list of the four corner cells.
            * ``pacgums``: a mapping from every ``(x, y)`` cell to True
              if it holds a regular gum, False otherwise.
        """
        percentage = 50 / 100.0
        super_pacgums = [(0, 0), (0, len(grid) - 1), (len(grid[0]) - 1, 0),
                         (len(grid[0]) - 1, len(grid) - 1)]
        pacgums = {}

        for y in range(len(grid)):
            for x in range(len(grid[0])):
                if grid[y][x] == 15:
                    pacgums[(x, y)] = False
                    continue
                if (x, y) not in super_pacgums and (
                        random.random() < percentage):
                    pacgums[(x, y)] = True
                else:
                    pacgums[(x, y)] = False

        return super_pacgums, pacgums
