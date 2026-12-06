import torch
import gymnasium


class mynet(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.layer1 = torch.nn.Linear(4, 8)
        self.layer2 = torch.nn.Linear(8, 16)
        self.layer3 = torch.nn.Linear(16, 4)
    

# print(torch.nn.Linear(2, 4).weight)
