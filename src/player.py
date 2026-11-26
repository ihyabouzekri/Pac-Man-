"""Player (Pac-Man) logic for the Pac-Man game.

Defines the `Player` class, which handles movement through the maze,
direction changes, lives, the respawn/invulnerability timer, and drawing
of the player's sprite.
"""
import pygame
import time
import sys
from pathlib import Path
from pygame import Vector2

FILE = str(Path(__file__).parents[1]) + "/"
# cell_size is only used to convert pixels/sec into cells/frame and for drawing


class Player:
    """The player-controlled Pac-Man.

    The player logically sits on a cell (``cell``) and moves toward the
    next one in ``move_direction``. ``progress`` (0 to 1) says how far it
    has gone, which gives smooth movement between cells. Turns and wall
    checks only happen when ``progress`` is exactly 0, that is, when the
    player is at the center of a cell. Reversing direction is allowed at
    any time.

    Score and lives are class attributes, so they are shared by all
    instances and persist across levels. They are reset by
    ``Game.reset_game``.

    Class attributes:
        score: The current score.
        lives: The number of lives remaining.

    Attributes:
        respawn: The cell where the player respawns after losing a life.
        cell: The cell the player is moving away from (or standing on),
            as integer-valued coordinates.
        progress: The fraction (0 to 1) of the move toward the next cell
            that has been completed.
        cell_size: The size of one maze cell, in pixels.
        speed: The speed, in cells per frame (assuming 60 FPS).
        grid: The maze, as a grid of wall bitmasks indexed as
            ``grid[y][x]``.
        move_direction: The unit vector of the current movement.
        next_direction: The unit vector requested by the player, applied
            as soon as it is possible.
        touchable: False while the player is temporarily invulnerable
            after being hit by a ghost.
        respawn_timer: The `time.perf_counter` value at which the player
            was last hit.
        pac_left_down: The sprite for moving down while facing left.
        pac_right_down: The sprite for moving down while facing right.
        pac_left: The sprite for moving left.
        pac_right: The sprite for moving right.
        pac_right_up: The sprite for moving up while facing right.
        pac_left_up: The sprite for moving up while facing left.
        pac_back: The extra sprite drawn underneath the main one for the
            mouth animation.
        changed_direction: Currently unused.
        facing_right: True if the player last moved right (or vertically
            after moving right), False if it last moved left.
        close_mouth: Whether the `pac_back` sprite is due to be drawn on
            the next frame.
        counter: The number of frames waited since `pac_back` was last
            drawn.
    """

    score = 0
    lives = 3

    def __init__(self, grid: list[list[int]],
                 speed: int,  # pixels/sec
                 cell_size: int,
                 respawn: Vector2):
        """Create the player on its respawn cell and load its sprites.

        If an image cannot be loaded, the program prints an error and
        exits.

        Args:
            grid: The maze, as a rectangular grid of wall bitmasks.
            speed: The speed in pixels per second. It is converted to
                cells per frame by dividing by 60 and by ``cell_size``.
            cell_size: The size of one maze cell, in pixels.
            respawn: The cell where the player starts and respawns.
        """
        self.respawn = respawn
        # always integers (copy, so the default isn't shared)
        self.cell = Vector2(respawn)
        self.progress = 0.0           # 0..1 toward the next cell
        self.cell_size = cell_size
        self.speed = speed / 60 / cell_size  # cells per frame
        self.grid = grid  # The player needs access to the grid to check walls
        self.move_direction = Vector2(1, 0)
        self.next_direction = Vector2(1, 0)
        self.touchable = True
        self.respawn_timer = 0.0

        try:
            self.pac_left_down = pygame.image.load(
                FILE + "graphics/pac_man/pac_left_down.png")
            self.pac_right_down = pygame.image.load(
                FILE + "graphics/pac_man/pac_right_down.png")
            self.pac_left = pygame.image.load(
                FILE + "graphics/pac_man/pac_left.png")
            self.pac_right = pygame.image.load(
                FILE + "graphics/pac_man/pac_right.png")
            self.pac_right_up = pygame.image.load(
                FILE + "graphics/pac_man/pac_right_up.png")
            self.pac_left_up = pygame.image.load(
                FILE + "graphics/pac_man/pac_left_up.png")
            self.pac_back = pygame.image.load(
                FILE + "graphics/pac_man/pac_back.png")
        except OSError as e:
            print(f"Error occured while loading the image."
                  f"{e}")
            pygame.quit()
            sys.exit(1)
        self.changed_direction = False
        self.facing_right = True
        self.close_mouth = True
        self.counter = 0

    def lose_life(self) -> None:
        """Remove one life and send the player back to its respawn cell.

        If the player has more than one life left, a life is removed and
        the player is placed on its respawn cell with no progress. If
        this was the last life, nothing is changed and an exception is
        raised.

        Raises:
            ValueError: If the player had only one life left (game
                over).
        """
        if self.lives > 1:
            Player.lives -= 1
            self.cell = Vector2(self.respawn)
            self.progress = 0
        else:
            raise ValueError("Game Over! (aaaaaaaaaaaaaaaaa !!!)")

    def player_pos(self) -> Vector2:
        """Return the player's interpolated position.

        Returns:
            The position, in (fractional) cell coordinates, between
            ``cell`` and the next cell in ``move_direction``.
        """
        return self.cell + self.progress * self.move_direction

    def _close_mouth(self, screen: pygame.Surface, cell_size: int,
                     pos: Vector2) -> None:
        """Run the mouth animation timer and draw `pac_back` when due.

        The `pac_back` sprite is drawn for one frame, then skipped for
        14 frames, repeating in a 15-frame cycle.

        Args:
            screen: The surface to draw on.
            cell_size: The width and height of one maze cell, in pixels.
            pos: The player's position, in cell coordinates.
        """
        if self.close_mouth:
            screen.blit(self.pac_back, (pos.x * cell_size + 238,
                                        pos.y * cell_size + 261))
            self.close_mouth = False
        else:
            if self.counter == 13:
                self.close_mouth = True
                self.counter = 0
            else:
                self.counter += 1

    def check_direction(self, direct: Vector2) -> bool:
        """Check whether the player can leave its cell in a direction.

        A move is allowed if the wall on that side of the current cell
        is absent and the move stays inside the grid. It must only be
        called when the player is exactly on ``cell`` (``progress`` is
        0).

        Args:
            direct: The direction to test. Only the sign of ``x`` or
                ``y`` matters; ``x`` is checked before ``y``.

        Returns:
            True if the player can move in that direction, False if it
            is blocked or if ``direct`` is the zero vector.
        """
        # the player is exactly on self.cell when this is used, so no guessing
        x, y = int(self.cell.x), int(self.cell.y)
        grid = self.grid

        # check walls and boundaries in the given direction
        if direct.x > 0:
            return not grid[y][x] & 2 and x < len(grid[0]) - 1
        if direct.x < 0:
            return not grid[y][x] & 8 and x > 0
        if direct.y > 0:
            return not grid[y][x] & 4 and y < len(grid) - 1
        if direct.y < 0:
            return not grid[y][x] & 1 and y > 0
        return False

    # only saves next_direction, move() applies it when possible
    def change_direction(self, event: pygame.event.Event) -> None:
        """Request a direction change from an arrow key press.

        Only stores the request in ``next_direction``; `move` applies it
        as soon as the maze allows it. Other keys are ignored.

        Args:
            event: A pygame ``KEYDOWN`` event.
        """
        if event.key == pygame.K_UP:
            self.next_direction = Vector2(0, -1)
        elif event.key == pygame.K_DOWN:
            self.next_direction = Vector2(0, 1)
        elif event.key == pygame.K_RIGHT:
            self.next_direction = Vector2(1, 0)
        elif event.key == pygame.K_LEFT:
            self.next_direction = Vector2(-1, 0)

    def move(self) -> None:
        """Advance the player by one frame.

        * If the requested direction is the opposite of the current one
          and the player is between two cells, the player reverses
          immediately: origin and target are swapped.
        * If the player is at a cell center, the requested direction is
          adopted when it is open. If the current direction is then
          blocked by a wall, the player stays in place.
        * Otherwise ``progress`` increases by ``speed``. When it reaches
          1, the player lands on the next cell and ``progress`` is reset
          to 0.

        ``facing_right`` is updated whenever the player actually moves.
        """
        # reversing mid-way is always allowed: swap origin and target
        if self.progress > 0 and self.next_direction == -self.move_direction:
            self.cell += self.move_direction
            self.progress = 1 - self.progress
            self.move_direction = self.next_direction

        # at a cell center: the only place where we turn or hit walls
        if self.progress == 0:
            if self.check_direction(self.next_direction):
                self.move_direction = self.next_direction
            if not self.check_direction(self.move_direction):
                return  # blocked by a wall, stay put

        self.progress += self.speed
        if self.progress >= 1:
            self.cell += self.move_direction  # arrived at the next cell
            self.progress = 0.0

        self.facing_right = False if self.move_direction.x == -1 else True

    def draw_player(self, screen: pygame.Surface, cell_size: int) -> None:
        """Draw the player with the sprite matching its direction.

        Vertical movement uses the up or down sprite that matches the
        last horizontal facing. The mouth animation sprite is drawn
        first, so the directional sprite is drawn on top of it.

        Args:
            screen: The surface to draw on.
            cell_size: The width and height of one maze cell, in pixels.
        """
        pos = self.player_pos()

        if self.move_direction.y > 0:
            if self.facing_right:
                image = self.pac_right_down
            else:
                image = self.pac_left_down
        elif self.move_direction.y < 0:
            if self.facing_right:
                image = self.pac_right_up
            else:
                image = self.pac_left_up
        elif self.move_direction.x > 0:
            image = self.pac_right
        else:
            image = self.pac_left

        self._close_mouth(screen, cell_size, pos)

        screen.blit(image, (pos.x * cell_size + 238,
                            pos.y * cell_size + 261))

    def check_player_timer(self) -> None:
        """Make the player touchable again after 5 seconds.

        Sets ``touchable`` to True once at least 5 seconds have passed
        since ``respawn_timer``. It is meant to be called while the
        player is untouchable.
        """
        now = time.perf_counter()

        if now - self.respawn_timer >= 5:
            self.touchable = True
    # check for colision (use self.coord, or compare self.cell
    # for exact grid collisions)
