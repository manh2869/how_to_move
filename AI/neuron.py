import torch
import random
import copy

torch.manual_seed(1)
rng = random.Random(1)

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


GRID = 10
ACTION = [
    [1, 0],
    [0, 1],
    [-1, 0],
    [0, -1],
]

START = [0, 0]
GOAL = [9, 9]
WALL = [[5, 3], [5, 4], [5, 5], [5, 6], [5, 7]]


class mynet(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.layer1b = torch.nn.Linear(GRID * GRID, 32)
        self.layer1a = torch.nn.Linear(GRID * GRID, 32)

        self.relu1 = torch.nn.ReLU()

        self.layer2 = torch.nn.Linear(64, 64)

        self.relu2 = torch.nn.ReLU()

        self.layer3 = torch.nn.Linear(64, 64)

        self.relu3 = torch.nn.ReLU()

        self.layer4 = torch.nn.Linear(64, 4)

    def forward(self, x):

        x = torch.cat(self.layer1b, self.layer1a)
        x = self.relu1(x)
        x = self.layer2(x)
        x = self.relu2(x)
        x = self.layer3(x)
        x = self.relu3(x)
        x = self.layer4(x)
        return x


def onehot(state):
    grid = torch.zeros([GRID * GRID], device=device)
    grid[state[0] * GRID + state[1]] = 1
    return grid


def onehot_batch(states):
    s = torch.tensor(states, device=device)
    return torch.nn.functional.one_hot(s[:, 0] * GRID + s[:, 1], GRID * GRID).float()


def step(state, a, goal):
    i = min(GRID - 1, max(0, state[0] + ACTION[a][0]))
    j = min(GRID - 1, max(0, state[1] + ACTION[a][1]))

    if [i, j] == goal:
        return [i, j], 10, True
    # if (
    #     [i, j] == WALL[0]
    #     or [i, j] == WALL[1]
    #     or [i, j] == WALL[2]
    #     or [i, j] == WALL[3]
    #     or [i, j] == WALL[4]
    # ):
    #     return [i, j], -10, True

    return [i, j], -1, False


def policy(state, net, epsilon):
    if rng.random() < epsilon:
        return rng.randint(0, 3)
    with torch.no_grad():
        return net(onehot(state)).argmax().item()


def clone(net):
    target = copy.deepcopy(net)
    target.eval()
    return target


def train_step(online, target, optimizer, mb):
    states, actions, rewards, next_states, dones = zip(*mb)

    states = onehot_batch(states)
    next_states = onehot_batch(next_states)

    actions = torch.tensor(actions, dtype=torch.long, device=device)
    rewards = torch.tensor(rewards, dtype=torch.float32, device=device)
    dones = torch.tensor(dones, dtype=torch.float32, device=device)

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


def replay_buffer(net, optimizer):
    memory = []
    target = clone(net)
    batch_size = 32
    for s in range(1000):
        goal = [rng.randint(0, 9), rng.randint(0, 9)]
        epsilon = max(0.05, 1 - s / 200)
        state = START
        for _ in range(100):
            a = policy(state, net, epsilon)
            [i, j], r, end = step(state, a, goal)
            memory.append([state, a, r, [i, j], end])
            if len(memory) > 1000:
                memory.pop(0)
            if len(memory) > batch_size:
                mb = rng.sample(memory, batch_size)
                loss = train_step(net, target, optimizer, mb)
            if end:
                break
            state = [i, j]
        if s % 10 == 0:
            target.load_state_dict(net.state_dict())
        print(loss)


if __name__ == "__main__":
    online = mynet().to(device)
    optimizer = torch.optim.Adam(online.parameters(), lr=0.001)
    replay_buffer(online, optimizer)
    torch.save(online.state_dict(), "/home/w/code/AI_move/AI/model.pth")


# params = torch.load("/home/w/code/AI_move/AI/model.pth", weights_only=False)

# a = ["down", "right", "up", "left"]
# for i in range(GRID):
#     for j in range(GRID):
#         print(a[params.forward(onehot([i, j])).argmax().item()], end=" ")
#     print()
# print(torch.cuda.is_available())
