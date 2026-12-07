import torch
import random
import copy

torch.manual_seed(42)
rng = random.Random(1)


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


def clone(net):
    target = copy.deepcopy(net)
    target.eval()
    return target


def train_step(online, target, mb):
    states, actions, rewards, next_states, dones = zip(*mb)

    states = onehot_batch(states)
    next_states = onehot_batch(next_states)

    actions = torch.tensor(actions, dtype=torch.long)
    rewards = torch.tensor(rewards, dtype=torch.float32)
    dones = torch.tensor(dones, dtype=torch.float32)

    q_values = online(states)
    q_values = q_values.gather(1, actions.unsqueeze(1)).squeeze(1)

    with torch.no_grad():
        next_q = target(next_states).max(dim=1)[0]
        targets = rewards + 0.99 * next_q * (1 - dones)
    loss = torch.nn.functional.mse_loss(q_values, targets)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

    return loss.item()


online = mynet()
optimizer = torch.optim.Adam(online.parameters(), lr=0.01)


def replay_buffer(net):
    memory = []
    target = clone(net)
    batch_size = 32
    for s in range(100):
        epsilon = max(0.05, 1 - s / 200)
        state = START
        for _ in range(50):
            a = policy(state, net, epsilon)
            [i, j], r, end = step(state, a)
            memory.append([state, a, r, [i, j], end])
            if len(memory) > 500:
                memory.pop(0)
            if len(memory) > batch_size:
                mb = rng.sample(memory, batch_size)
                train_step(online, target, mb)
            if end:
                break
            state = [i, j]
    return mb


for _ in range(100):
    print(train_step(online, clone(online), replay_buffer(online)))
