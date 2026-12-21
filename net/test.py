import torch

GRID = 10


def onehot_batch(states):
    s = torch.tensor(states)
    return torch.nn.functional.one_hot(s[:, 0] * GRID + s[:, 1], GRID * GRID).float()


print(torch.nn.functional.one_hot(torch.tensor(2), 10))
