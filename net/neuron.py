from collections import deque
import copy
import random
import torch
import time

time_start = time.time()

GRID = 10
ACTION = [[1, 0], [0, 1], [-1, 0], [0, -1]]


class mynet(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.net = torch.nn.Sequential(
            torch.nn.Linear(GRID * GRID * 2, 128),
            torch.nn.ReLU(),
            torch.nn.Linear(128, 256),
            torch.nn.ReLU(),
            torch.nn.Linear(256, 128),
            torch.nn.ReLU(),
            torch.nn.Linear(128, 4),
        )

    def forward(self, x):
        return self.net(x)


def onehot(state):
    grid = torch.zeros(GRID * GRID)
    grid[state[0] * GRID + state[1]] = 1
    return grid


def onehot_batch(states):
    s = torch.tensor(states)
    return torch.nn.functional.one_hot(s[:, 0] * GRID + s[:, 1], GRID * GRID).float()


def step(state, a, goal):
    i = min(GRID - 1, max(0, state[0] + ACTION[a][0]))
    j = min(GRID - 1, max(0, state[1] + ACTION[a][1]))
    if [i, j] == goal:
        return [i, j], 10, True
    return [i, j], -1, False


def policy(state, goal, net, epsilon):
    if random.random() < epsilon:
        return random.randint(0, 3)
    with torch.no_grad():
        x = torch.cat((onehot(state), onehot(goal))).unsqueeze(0)
        return net(x).argmax(dim=1).item()


def train_step(online, target, optimizer, mb):
    states, goals, actions, rewards, next_states, dones = zip(*mb)
    states = onehot_batch(states)
    goals = onehot_batch(goals)
    next_states = onehot_batch(next_states)
    actions = torch.tensor(actions, dtype=torch.long)
    rewards = torch.tensor(rewards, dtype=torch.float32)
    dones = torch.tensor(dones, dtype=torch.float32)

    q = (
        online(torch.cat((states, goals), dim=1))
        .gather(1, actions.unsqueeze(1))
        .squeeze(1)
    )

    with torch.no_grad():
        next_q = target(torch.cat((next_states, goals), dim=1)).max(dim=1)[0]
        targets = rewards + 0.99 * next_q * (1 - dones)

    loss = torch.nn.functional.smooth_l1_loss(q, targets)
    optimizer.zero_grad()
    loss.backward()
    torch.nn.utils.clip_grad_norm_(online.parameters(), 10)
    optimizer.step()
    return loss.item()


def random_cell():
    return [random.randint(0, GRID - 1), random.randint(0, GRID - 1)]


def evaluate(net, n=100):
    """Tỉ lệ episode tới được goal khi không explore"""
    ok = 0
    for _ in range(n):
        state, goal = random_cell(), random_cell()
        if state == goal:
            continue
        for _ in range(50):
            a = policy(state, goal, net, 0.0)
            state, _, end = step(state, a, goal)
            if end:
                ok += 1
                break
    return ok / n


def train(net, optimizer, episodes=10000):
    memory = deque(maxlen=50000)
    target = copy.deepcopy(net)
    batch_size = 64
    total_steps = 0

    for ep in range(episodes):
        state, goal = random_cell(), random_cell()
        while goal == state:
            goal = random_cell()

        epsilon = max(0.05, 1 - ep / (episodes * 0.5))

        for _ in range(100):
            a = policy(state, goal, net, epsilon)
            next_state, r, end = step(state, a, goal)
            memory.append((state, goal, a, r, next_state, end))

            if len(memory) >= batch_size:
                train_step(net, target, optimizer, random.sample(memory, batch_size))

            total_steps += 1
            if total_steps % 10 == 0:
                target.load_state_dict(net.state_dict())

            if end:
                break
            state = next_state

        if ep % 200 == 0:
            print(f"ep {ep}  eps {epsilon:.2f}  success {evaluate(net):.2f}")


if __name__ == "__main__":
    net = mynet()
    optimizer = torch.optim.Adam(net.parameters(), lr=1e-3)
    train(net, optimizer)
    torch.save(net.state_dict(), "model.pth")

time_end = time.time()
print(f"total time  {time_end - time_start:.2f} seconds")
