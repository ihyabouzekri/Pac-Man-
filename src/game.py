import os
import time
import pygame

def draw(screen: pygame.Surface, photo: pygame.Surface) -> None:
    """Draws the character to the screen."""
    screen.blit(photo, (0, 0))
    pygame.display.update()

def main() -> None:
    """Initialize the game and run the main loop."""
    pygame.init()
    screen: pygame.Surface = pygame.display.set_mode((1600, 1200))
    pygame.display.set_caption("My Pygame Window")
    
    BASE_DIR: str = os.path.dirname(os.path.abspath(__file__))
    image_path: str = os.path.join(BASE_DIR, "pacman.png")
    
    # Project requirement: Handle exceptions gracefully to avoid crashes
    try:
        character: pygame.Surface = pygame.image.load(image_path).convert_alpha()
    except FileNotFoundError:
        print(f"Error: Missing asset '{image_path}'.")
        pygame.quit()
        return

    running: bool = True
    
    # MLX-compliant frame rate controller using time.time()
    target_fps: int = 60
    frame_time: float = 1.0 / target_fps
    last_time: float = time.time()

    while running:
        current_time: float = time.time()
        elapsed: float = current_time - last_time
        
        # Only update and draw if enough time has passed (locks to 60 FPS)
        if elapsed >= frame_time:
            last_time = current_time
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    break

            # Always clear the screen before drawing the next frame
            screen.fill((0, 0, 0)) 
            draw(screen, character)

    pygame.quit()

if __name__ == "__main__":
    main()