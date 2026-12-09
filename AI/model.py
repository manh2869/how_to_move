import torch
import maze

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def m1():
    params = torch.load(
        "/home/w/code/AI_move/AI/model.pth", map_location=device, weights_only=True
    )
    model = maze.mynet().to(device)
    model.load_state_dict(params)
    return model


def onehot(GRID, state):
    grid = torch.zeros([GRID * GRID], device=device)
    grid[state[0] * GRID + state[1]] = 1
    return grid
