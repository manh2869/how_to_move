import torch

# torch.manual_seed(42)


class mynet(torch.nn.Module):
    def __init__(self):
        super().__init__()

        self.layer1 = torch.nn.Linear(2, 4)

        self.relu = torch.nn.ReLU()

        self.layer2 = torch.nn.Linear(4, 2)
        
        # self.dropout = torch.nn.Dropout(p=0.5)

    def forward(self, x):
        x = self.layer1(x)
        x = self.relu(x)
        # x = self.dropout(x)
        x = self.layer2(x)
        return x
