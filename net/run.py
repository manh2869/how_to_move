import pygame
import neuron_move as neuron_move
import torch

params = torch.load("model/model_v3.pth", weights_only=True)
model = neuron_move.mynet()
model.load_state_dict(params)
model.eval()

CELL = 50
GRID = neuron_move.GRID
ACTION = neuron_move.ACTION
WIDTH = CELL * GRID
HEIGHT = CELL * GRID
MAX_STEPS = 60


def step(state, a):
    i = min(GRID - 1, max(0, state[0] + ACTION[a][0]))
    j = min(GRID - 1, max(0, state[1] + ACTION[a][1]))
    return [i, j]


GOAL = [9, 9]
state = [0, 0]
steps = 0

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            x, y = event.pos
            if event.button == 1:  # chuột trái: đặt goal
                GOAL = [y // CELL, x // CELL]
            elif event.button == 3:  # chuột phải: đặt vị trí agent
                state = [y // CELL, x // CELL]
            steps = 0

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
        continue  # tới goal rồi thì đứng yên chờ click goal mới

    if steps >= MAX_STEPS:
        print("kẹt, không tới được goal")
        continue

    with torch.no_grad():
        s = torch.cat((neuron_move.onehot(state), neuron_move.onehot(GOAL)))
        m = torch.argmax(model(s)).item()

    state = step(state, m)
    steps += 1

    clock.tick(8)

pygame.quit()
