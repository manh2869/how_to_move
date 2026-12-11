import pygame
import neuron
import torch


device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
params = torch.load(
    "/home/w/code/AI_move/AI/model.pth", map_location=device, weights_only=True
)
model = neuron.mynet().to(device)
model.load_state_dict(params)


CELL = 50
GRID = neuron.GRID
WALL = neuron.WALL
ACTION = neuron.ACTION

WIDTH = CELL * GRID
HEIGHT = CELL * GRID


x = neuron.onehot([0, 0])
y = neuron.onehot([7, 6])
z = torch.cat((x, y))
s = torch.tensor(z, device=device)

m = torch.argmax(model.forward(s)).item()
# print(m)


def step(state, a):
    i = min(GRID - 1, max(0, state[0] + ACTION[a][0]))
    j = min(GRID - 1, max(0, state[1] + ACTION[a][1]))
    return i, j


GOAL = [7, 6]
state = [0, 0]
model.eval()


screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()
running = True
pygame.init()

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
        state = [0, 0]

    m = model.forward(
        neuron.onehot(
            torch.tensor(
                torch.cat((neuron.onehot(state), neuron.onehot(GOAL))), device=device
            )
            .argmax()
            .item()
        )
    )
    state = list(step(state, m))
    print(state, m)

    clock.tick(60)

pygame.quit()
