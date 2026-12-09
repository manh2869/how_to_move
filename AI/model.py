import torch


device = torch.device("cuda" if torch.cuda.is_available() else "cpu")


params = torch.load(
    "/home/w/code/AI_move/AI/model.pth", map_location=device, weights_only=True
)

def onehot(state):
    grid = torch.zeros([10 * 10], device=device)
    grid[state[0] * 10 + state[1]] = 1
    return grid


x = onehot([5, 5])
print(params.forward(x))
