import torch
import random

torch.manual_seed(42)

GRID = 5
ACTION = [
    [1, 0],
    [0, 1],
    [-1, 0],
    [0, -1],
]
START = [0, 0]
GOAL = [GRID - 1, GRID - 1]


class mynet(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.layer1 = torch.nn.Linear(GRID * GRID, 32)

        self.relu1 = torch.nn.ReLU()

        self.layer2 = torch.nn.Linear(32, 32)

        self.relu2 = torch.nn.ReLU()

        self.layer3 = torch.nn.Linear(32, 4)

    def forward(self, x):
        x = self.layer1(x)
        x = self.relu1(x)
        x = self.layer2(x)
        x = self.relu2(x)
        x = self.layer3(x)
        return x


def onehot(state):
    grid = torch.zeros([GRID * GRID])
    grid[state[0] * GRID + state[1]] = 1
    return grid


def onehot_batch(states):
    s = torch.tensor(states)
    return torch.nn.functional.one_hot(s[:, 0] * GRID + s[:, 1], GRID * GRID).float()


def step(state, a):
    i = min(GRID - 1, max(0, state[0] + ACTION[a][0]))
    j = min(GRID - 1, max(0, state[1] + ACTION[a][1]))

    if [i, j] == GOAL:
        return [i, j], 10, True

    return [i, j], -1, False


def policy(state, net, epsilon):
    if random.random() < epsilon:
        return random.randint(0, 3)
    with torch.no_grad():
        return net(onehot(state)).argmax().item()


def episode(net):
    state = START
    traj = []
    for _ in range(50):
        a = policy(state, net, 1)
        [i, j], r, end = step(state, a)
        traj.append([state, a, r, [i, j], end])
        if end:
            break
        state = [i, j]
    return traj


# net = mynet()

# x = torch.tensor([0, 0, 1, 0], dtype=torch.float32)

# print(net.forward(x))
