from collections import deque
import copy
import random
import torch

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
        self.net = torch.nn.Sequential(
            torch.nn.Linear(GRID * GRID * 2, 128),
            torch.nn.ReLU(),
            torch.nn.Linear(128, 128),
            torch.nn.ReLU(),
            torch.nn.Linear(128, 64),
            torch.nn.ReLU(),
            torch.nn.Linear(64, 4),
        )

    def forward(self, x):
        return self.net(x)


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
    # Mở comment dưới nếu muốn phạt khi đâm vào tường:
    # if [i, j] in WALL:
    #     return state.copy(), -5, False
    return [i, j], -1, False


def policy(state, goal, net, epsilon):
    if random.random() < epsilon:
        return random.randint(0, 3)
    with torch.no_grad():
        return (
            net(torch.cat((onehot(state), onehot(goal))).unsqueeze(0))
            .argmax(dim=1)
            .item()
        )


def clone(net):
    target = copy.deepcopy(net)
    target.eval()
    return target


def train_step(online, target, optimizer, mb):
    states, goal, actions, rewards, next_states, dones = zip(*mb)

    states = onehot_batch(states)
    goal = onehot_batch(goal)
    next_states = onehot_batch(next_states)

    actions = torch.tensor(actions, dtype=torch.long, device=device)
    rewards = torch.tensor(rewards, dtype=torch.float32, device=device)
    dones = torch.tensor(dones, dtype=torch.float32, device=device)

    q_values = online(torch.cat((states, goal), dim=1))
    q_values = q_values.gather(1, actions.unsqueeze(1)).squeeze(1)

    with torch.no_grad():
        next_q = target(torch.cat((next_states, goal), dim=1)).max(dim=1)[0]
        targets = rewards + 0.99 * next_q * (1 - dones)

    loss = torch.nn.functional.mse_loss(q_values, targets)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

    return loss.item()


def replay_buffer(net, optimizer):
    memory = deque(maxlen=20000)
    target = clone(net)
    batch_size = 64

    for s in range(500):
        goal = [random.randint(0, GRID - 1), random.randint(0, GRID - 1)]
        while goal in WALL or goal == START:
            goal = [random.randint(0, GRID - 1), random.randint(0, GRID - 1)]

        epsilon = max(0.05, 1 - s / 2000)
        state = START.copy()
        loss = None

        for _ in range(100):
            a = policy(state, goal, net, epsilon)
            next_state, r, end = step(state, a, goal)
            memory.append((state, goal, a, r, next_state, end))

            if len(memory) >= batch_size:
                mb = random.sample(memory, batch_size)
                loss = train_step(net, target, optimizer, mb)

            if end:
                break
            state = next_state

        if s % 20 == 0:
            target.load_state_dict(net.state_dict())

        if loss is not None:
            print(loss)


if __name__ == "__main__":
    online = mynet().to(device)
    optimizer = torch.optim.Adam(online.parameters(), lr=0.001)
    replay_buffer(online, optimizer)
    torch.save(online.state_dict(), "/home/w/code/AI_move/AI/model.pth")
