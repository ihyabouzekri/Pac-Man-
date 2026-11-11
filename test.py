import pygame, sys, time


pygame.init()
screen = pygame.display.set_mode((1000, 1000))

old_frame = time.perf_counter()
v = 0.15
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    current_frame = time.perf_counter()
    dt = (current_frame - old_frame) * 1000
    d = v * dt

    print(d)

    screen.fill(pygame.Color('green'))
    pygame.display.update()
    old_frame = time.perf_counter()
