import neuron
import torch

# device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
params = torch.load("/home/w/code/AI_move/AI/model.pth", weights_only=True)
model = neuron.mynet()
model.load_state_dict(params)

x = neuron.onehot([0, 0])
y = neuron.onehot([7, 6])
z = torch.cat((x, y))

print(model.forward(z))
