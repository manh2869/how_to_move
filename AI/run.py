import pygame
# import model

pygame.init()

CELL = 60
GRID = 10

WIDTH = CELL * GRID
HEIGHT = CELL * GRID

screen = pygame.display.set_mode((WIDTH, HEIGHT))

clock = pygame.time.Clock()

running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((30, 30, 30))

    for i in range(GRID + 1):
        pygame.draw.line(screen, (150, 150, 150), (i * CELL, 0), (i * CELL, HEIGHT))
        pygame.draw.line(screen, (150, 150, 150), (0, i * CELL), (WIDTH, i * CELL))



    pygame.display.flip()
    clock.tick(60)

pygame.quit()
