import pygame
import model
import torch

move = [[1, 0], [0, 1], [-1, 0], [0, -1]]
pygame.init()

net = model.m1()


CELL = 50
GRID = 10

WIDTH = CELL * GRID
HEIGHT = CELL * GRID

screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
running = True
# running = False

m = torch.argmax(net.forward(model.onehot(GRID, [0, 0]))).item()


def step(state, a):
    i = min(GRID - 1, max(0, state[0] + move[a][0]))
    j = min(GRID - 1, max(0, state[1] + move[a][1]))
    return i, j


GOAL = [GRID - 1, GRID - 1]
state = [0, 0]
net.eval()

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((30, 30, 30))
    for l in range(GRID + 1):
        pygame.draw.line(screen, (150, 150, 150), (l * CELL, 0), (l * CELL, HEIGHT))
        pygame.draw.line(screen, (150, 150, 150), (0, l * CELL), (WIDTH, l * CELL))

    pygame.draw.rect(
        screen, (0, 200, 0), (GOAL[1] * CELL + 5, GOAL[0] * CELL + 5, 40, 40)
    )
    pygame.draw.rect(
        screen, (255, 255, 0), (state[1] * CELL + 5, state[0] * CELL + 5, 40, 40)
    )
    pygame.display.flip()

    if state == GOAL:
        state = [0, 0]  # hoặc break nếu muốn dừng hẳn
    else:
        with torch.no_grad():
            m = net(model.onehot(GRID, state)).argmax().item()
        state = list(step(state, m))  
        print(state, m)

    clock.tick(60)
pygame.quit()
