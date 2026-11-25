"""Ghost enemies for the Pac-Man game.

Defines the `Ghost` base class, which handles movement, pathfinding,
behavior modes, and drawing, plus four subclasses (`RedGhost`,
`OrangeGhost`, `PinkGhost`, `BlueGhost`) that differ in their spawn
corner and in how they choose a target while chasing.
"""

from src.bfs import Bfs
import pygame
import sys
import time
from pathlib import Path
from pygame import Vector2

Grid = list[list[int]]
Cell = tuple[int, int]

FILE = str(Path(__file__).parents[1]) + "/"


class Ghost:
    """Base class for a ghost that moves through the maze.

    A ghost is always in one of three modes, stored in ``mode``:

    * ``"chase"``: it follows a path toward a target computed by
      `get_target_cell`.
    * ``"frightened"``: it runs toward the corner farthest from the
      player.
    * ``"eaten"``: it goes back to its spawn cell, waits there for
      3 seconds, then returns to ``"chase"`` or ``"frightened"``.

    Movement is smooth: the ghost logically occupies one cell (``x``,
    ``y``), while ``progress`` (0 to 1) says how far it has moved from
    ``old_cell`` toward that cell. `ghost_pos` returns the interpolated
    position used for drawing and collisions.

    Subclasses must implement `get_target_cell`.

    Attributes:
        grid: The maze, as a grid of wall bitmasks.
        grid_x: The largest valid x index (width - 1).
        grid_y: The largest valid y index (height - 1).
        spawn: The ``(x, y)`` cell where the ghost starts and respawns.
        x: The x coordinate of the ghost's current cell.
        y: The y coordinate of the ghost's current cell.
        mode: The current mode (see above).
        path: The cells left to walk through, not including the current
            cell.
        frightened_timer: The `time.perf_counter` value at which the
            frightened state started (set from outside this class).
        image: The sprite used in ``"chase"`` mode.
        frightened_image: The sprite used in ``"frightened"`` mode.
        eaten_image: The sprite used in ``"eaten"`` mode.
        vitess: The current speed, in cells per frame.
        normal_vitess: The default speed, in cells per frame.
        eaten_vitess: The speed while ``"eaten"``, in cells per frame.
        progress: The fraction (0 to 1) of the move from ``old_cell`` to
            the current cell that has been completed.
        old_cell: The cell the ghost is moving away from.
        eaten_timer: The `time.perf_counter` value at which the ghost
            reached its spawn after being eaten, or ``0.0`` if unset.
    """
    def __init__(self, spawn: Cell, grid: Grid, vitess: float,
                 image: str) -> None:
        """Create a ghost at its spawn cell and load its sprites.

        If an image cannot be loaded, the program prints an error and
        exits.

        Args:
            spawn: The ``(x, y)`` cell where the ghost starts.
            grid: The maze, as a rectangular grid of wall bitmasks.
            vitess: The ghost's speed in cells per second, assuming 60
                frames per second (it is divided by 60 internally).
            image: The path to the sprite used in ``"chase"`` mode.
        """
        self.bfs = Bfs()
        self.grid = grid
        self.grid_x = len(grid[0]) - 1
        self.grid_y = len(grid) - 1
        self.spawn = spawn
        self.x, self.y = spawn
        self.mode = "chase"  # "chase", "frightened", "eaten"
        self.path: list[Cell] = []
        self.frightened_timer = 0.0
        try:
            self.image = pygame.image.load( FILE + image)
        except OSError as e:
            print(f"Error occured while loading the image."
                  f"{e}")
            pygame.quit()
            sys.exit(1)

        # added this to make the move smooth
        self.vitess = vitess / 60
        self.normal_vitess = vitess / 60
        self.eaten_vitess = 4 / 60
        self.progress = 0.0
        self.old_cell = Vector2(spawn)

        # flags
        self.eaten_timer = 0.0

        # shared images
        try:
            self.frightened_image = pygame.image.load( FILE +
                "graphics/ghosts/frightened_ghost.png")
            self.eaten_image = pygame.image.load( FILE +
                "graphics/ghosts/eaten_ghost.png")
        except OSError as e:
            print(f"Error occured while loading the image."
                  f"{e}")
            pygame.quit()
            sys.exit(1)

    def set_path(self, target: Vector2) -> list[Cell]:
        """Compute a shortest path from the ghost's cell to a target.

        The target is first clamped to the grid bounds, so it may safely
        lie outside the maze.

        Args:
            target: The desired destination, in cell coordinates.

        Returns:
            The cells to walk through to reach the (clamped) target,
            excluding the current cell. The list is empty if the target
            is the current cell or is unreachable.
        """
        max_y = self.grid_x
        max_x = self.grid_y
        tx = int(max(0, min(target.x, max_x)))
        ty = int(max(0, min(target.y, max_y)))

        return self.bfs.pathfinding(self.grid, (self.x, self.y), (tx, ty))

    def get_target_cell(self, pacman_pos: Vector2, pacman_dir: Vector2
                        ) -> tuple[float, float]:
        """Return the cell this ghost aims for while chasing.

        Must be overridden by subclasses.

        Args:
            pacman_pos: The player's position, in cell coordinates.
            pacman_dir: The player's current movement direction.

        Returns:
            The ``(x, y)`` target. It may be outside the grid, since it
            is clamped later by `set_path`.

        Raises:
            NotImplementedError: Always, in the base class.
        """
        raise NotImplementedError("Subclasses must implement get_target_cell")

    def _not_frightened(self) -> bool:
        """Check whether the frightened period has ended.

        Returns:
            True if at least 8 seconds have passed since
            ``frightened_timer``, False otherwise.
        """
        now = time.perf_counter()
        return now - self.frightened_timer >= 8

    def find_frightened_target(self, pacman: Vector2) -> Cell:
        """Pick the maze corner farthest from the player.

        Args:
            pacman: The player's position, in cell coordinates.

        Returns:
            The ``(x, y)`` corner with the largest squared distance to
            the player's (truncated) cell.
        """
        px, py = int(pacman.x), int(pacman.y)
        corners = [
            (0, 0),
            (0, self.grid_y),
            (self.grid_x, 0),
            (self.grid_x, self.grid_y)
        ]
        return max(corners,
                   key=lambda c: (c[0] - px) ** 2 + (c[1] - py) ** 2)

    def update_path(self, pacman: Vector2, direction: Vector2) -> None:
        """Recompute ``path`` according to the ghost's mode.

        * ``"eaten"``: head to the spawn cell. Once there, start a timer
          and, after 3 seconds, revive the ghost: back to ``"chase"``
          (or ``"frightened"`` if the frightened period is still
          active) at normal speed. No path is set while waiting.
        * ``"frightened"``: head to the corner farthest from the player.
        * ``"chase"``: follow up to 4 cells of the path toward
          `get_target_cell`. If that path is empty, follow up to 3
          cells of the path toward the player directly.

        Args:
            pacman: The player's position, in cell coordinates.
            direction: The player's current movement direction.
        """
        if self.mode == "eaten":
            if (self.x, self.y) == self.spawn:
                if not self.eaten_timer:
                    self.eaten_timer = time.perf_counter()
                else:
                    now = time.perf_counter()
                    if now - self.eaten_timer > 3:
                        if self._not_frightened():
                            self.mode = "chase"
                        else:
                            self.mode = "frightened"
                        self.eaten_timer = 0
                        self.vitess = self.normal_vitess
                return

            self.path = self.set_path(Vector2(self.spawn))

        elif self.mode == "frightened":
            self.path = self.set_path(Vector2(
                self.find_frightened_target(pacman)))  # to aprove after

        elif self.mode == "chase":
            target = self.get_target_cell(pacman, direction)
            self.path = self.set_path(Vector2(target))[:4]
            if not self.path:
                self.path = self.set_path(Vector2(pacman))[:3]

    def move(self) -> None:
        """Advance the ghost by one frame.

        While ``progress`` is below 1, it increases by ``vitess``. Once
        it reaches 1 and the path is not empty, the ghost steps into the
        next cell of the path and ``progress`` wraps around. If the path
        is empty, the ghost just finishes its current move.
        """
        if self.path:  # Check if there are still positions left in the path
            if self.progress >= 1:
                self.progress -= 1
                self.old_cell = Vector2(self.x, self.y)
                next_cell = self.path.pop(0)
                self.x, self.y = next_cell
            else:
                self.progress += self.vitess
        else:
            if self.progress <= 1:
                self.progress += self.vitess

    def ghost_pos(self) -> Vector2:
        """Return the ghost's interpolated position.

        Returns:
            The position, in (fractional) cell coordinates, between
            ``old_cell`` and the current cell, according to
            ``progress``.
        """
        next_cell = Vector2(self.x, self.y)
        direction = next_cell - self.old_cell

        return self.old_cell + self.progress * direction

    def draw(self, screen: pygame.Surface, cell_size: int) -> None:
        """Draw the ghost with the sprite matching its mode.

        Args:
            screen: The surface to draw on.
            cell_size: The width and height of one maze cell, in pixels.
        """
        pos = self.ghost_pos()

        if self.mode == "chase":
            image = self.image
        elif self.mode == "frightened":
            image = self.frightened_image
        elif self.mode == "eaten":
            image = self.eaten_image

        screen.blit(image, (pos.x * cell_size + 238, pos.y * cell_size + 261))


class RedGhost(Ghost):
    """A ghost that spawns at ``(0, 0)`` and chases the player directly."""
    def __init__(self, grid: Grid, speed: float,
                 image: str = "graphics/ghosts/red.png"):
        """Create the red ghost.

        Args:
            grid: The maze, as a grid of wall bitmasks.
            speed: The ghost's speed, in cells per second.
            image: The path to the ghost's sprite.
        """
        super().__init__((0, 0), grid, speed, image)

    def get_target_cell(self, pacman: Vector2, direction: Vector2
                        ) -> tuple[float, float]:
        """Target the player's current position.

        Args:
            pacman: The player's position, in cell coordinates.
            direction: The player's direction (unused).

        Returns:
            The player's ``(x, y)`` position.
        """
        return (pacman.x, pacman.y)


class OrangeGhost(Ghost):
    """A ghost that spawns at the ``(len(grid) - 1, len(grid[0]) - 1)`` corner.

    It targets a cell 4 steps ahead of the player horizontally and 4
    steps in the opposite vertical direction.
    """
    def __init__(self, grid: Grid, speed: float,
                 image: str = "graphics/ghosts/orange.png"):
        """Create the orange ghost.

        Args:
            grid: The maze, as a grid of wall bitmasks.
            speed: The ghost's speed, in cells per second.
            image: The path to the ghost's sprite.
        """
        super().__init__((len(grid) - 1, len(grid[0]) - 1),
                         grid, speed, image)

    def get_target_cell(self, pacman: Vector2, direction: Vector2
                        ) -> tuple[float, float]:
        """Target ``(px + 4*dx, py - 4*dy)``.

        Args:
            pacman: The player's position, in cell coordinates.
            direction: The player's direction.

        Returns:
            The target ``(x, y)``, which may lie outside the grid.
        """
        px, py = pacman
        dx, dy = direction
        return (px + 4*dx, py - 4*dy)


class PinkGhost(Ghost):
    """A ghost that spawns at the ``(len(grid) - 1, 0)`` corner.

    It targets the cell 4 steps ahead of the player, so it tends to cut
    the player off.
    """
    def __init__(self, grid: Grid, speed: float,
                 image: str = "graphics/ghosts/pink.png"):
        """Create the pink ghost.

        Args:
            grid: The maze, as a grid of wall bitmasks.
            speed: The ghost's speed, in cells per second.
            image: The path to the ghost's sprite.
        """
        super().__init__((len(grid) - 1, 0), grid, speed, image)

    def get_target_cell(self, pacman: Vector2, direction: Vector2
                        ) -> tuple[float, float]:
        """Target ``(px + 4*dx, py + 4*dy)``.

        Args:
            pacman: The player's position, in cell coordinates.
            direction: The player's direction.

        Returns:
            The target ``(x, y)``, which may lie outside the grid.
        """
        px, py = pacman
        dx, dy = direction
        return (px + 4*dx, py + 4*dy)


class BlueGhost(Ghost):
    """A ghost that spawns at the ``(0, len(grid) - 1)`` corner.

    It targets the cell 4 steps behind the player, so it approaches
    from the opposite side of the pink ghost.
    """
    def __init__(self, grid: Grid, speed: float,
                 image: str = "graphics/ghosts/blue.png"):
        """Create the blue ghost.

        Args:
            grid: The maze, as a grid of wall bitmasks.
            speed: The ghost's speed, in cells per second.
            image: The path to the ghost's sprite.
        """
        super().__init__((0, len(grid) - 1), grid, speed, image)

    def get_target_cell(self, pacman: Vector2, direction: Vector2
                        ) -> tuple[float, float]:
        """Target ``(px - 4*dx, py - 4*dy)``.

        Args:
            pacman: The player's position, in cell coordinates.
            direction: The player's direction.

        Returns:
            The target ``(x, y)``, which may lie outside the grid.
        """
        px, py = pacman
        dx, dy = direction
        return (px - 4*dx, py - 4*dy)
