"""Entry point of the Pac-Man game.

Run it with ``python3 pac-man.py config.json``. It checks that pygame is
installed, creates the `Game`, and runs the main loop: event handling,
drawing, and frame-rate limiting.
"""
import sys
try:
    import pygame
except ImportError:
    print("pygame is not installed. Please install it to run the game.")
    sys.exit(1)

import json
from src.game import Game


def main() -> None:
    """Run the main loop of the game until the window is closed.

    Each iteration of the loop does the following:

    * Closing the window saves the top 10 high scores to
      ``pacman_scores.json`` and ends the loop.
    * A mouse click is passed to `Game.check_click`.
    * In the ``"GAME"`` state, key presses are passed to the engine
      (arrow keys change direction, ``C`` toggles cheat mode).
    * In the ``"WIN"`` and ``"LOSE"`` states, key presses edit the
      player's name: backspace deletes a character, and letters, digits
      and spaces are appended up to 10 characters.
    * The current state is drawn, the display is updated, and the frame
      rate is capped at 60 FPS.

    The `Game` is created from the configuration file given on the
    command line (``sys.argv[1]``).
    """
    game = Game()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                with open("pacman_scores.json", "w") as f:
                    json.dump(sorted(game.engine.drawer.highscores,
                                     key=lambda x: x[1], reverse=True)[:10], f)
                return

            # check mouse click
            if event.type == pygame.MOUSEBUTTONDOWN:
                game.check_click(event.pos)

            elif game.state == "GAME":
                if event.type == pygame.KEYDOWN:
                    game.engine.process_keydown(event)

            elif game.state in ("WIN", "LOSE"):
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_BACKSPACE and game.name:
                        game.name = game.name[:-1]
                    elif len(game.name) < 10 and (event.unicode.isalnum(
                    ) or event.unicode == " "):
                        game.name += event.unicode

        game.draw_state()

        pygame.display.update()
        game.clock.tick(60)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, Exception) as e:
        print("An error occurred:", e)

    pygame.quit()
