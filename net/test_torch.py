import torch

# import model

# device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# w1 = torch.tensor([[0.2, 0.5], [0.1, 0.3], [0.4, 0.7]], requires_grad=True)

# w2 = torch.tensor([[0.2, 0.4, 0.1], [0.5, 0.3, 0.6]], requires_grad=True)

# b1 = torch.tensor([0.1, 0.2, 0.1], requires_grad=True)
# b2 = torch.tensor([0.1, 0.2], requires_grad=True)

# x = torch.tensor([2.0, 3.0], requires_grad=True)

# target = torch.tensor([1, 2])
# optimizer = torch.optim.SGD([w1, w2, b1, b2], lr=0.01)

# for _ in range(100):

#     z1 = w1 @ x + b1
#     a1 = torch.relu(z1)
#     z2 = w2 @ a1 + b2

#     loss = ((z2 - target) ** 2).mean()

#     optimizer.zero_grad()
#     loss.backward()
#     optimizer.step()

#     print(loss.item())

# print(w1)
# print(w2)
# print(b1)
# print(b2)


# x = torch.tensor(3.0, requires_grad=True)

# y = x**2

# z = y.detach()

# print(x)
# print(y)
# print(z)

# torch.manual_seed(42)


# layer = torch.nn.Linear(2, 3)

# print(layer.weight)  #  tensor([[-0.0303,  0.6443],
#                             [-0.1927, -0.6909],
#                             [ 0.5270,  0.1694]], requires_grad=True)

# print(layer.bias)  # tensor([0.5929, 0.3164, 0.5020], requires_grad=True)

# y = layer(x)
# print(y)  # tensor([2.4977, 2.0326, 0.7415], grad_fn=<UnsafeViewBackward0>)


# relu = torch.nn.ReLU()

# x = torch.tensor([-3.0, -1.0, 0.0, 2.0, 5.0])

# a = relu(x)

# print(a) tensor([0., 0., 0., 2., 5.])

# 4. nn.Sigmoid   1/1+e^-x    convert any number into (0,1)

# layer1 = torch.nn.Linear(2, 4)
# layer2 = torch.nn.Linear(4, 2)
# layer3 = torch.nn.Linear(2, 4)

# r = torch.nn.ReLU()

# x = torch.tensor([2.0, 3.0])

# net = torch.nn.Sequential(layer1, r, layer2, layer3)

# print(net[0].weight)
# print(net[0].bias)
# print(net[2].weight)
# print(net[2].bias)

# x = torch.tensor([2.0, 3.0])

# net = model.mynet()
# net.train()

# for _ in range(10):
#     print(net.forward(x))

# dropout = torch.nn.Dropout(p=0.5)

# x = torch.ones(10)

# dropout.train()
# print("Train:", dropout(x))
# Train: tensor([2., 0., 0., 0., 0., 0., 0., 2., 2., 0.])

# dropout.eval()
# print("Eval:", dropout(x))
# Eval: tensor([1., 1., 1., 1., 1., 1., 1., 1., 1., 1.])


# torch.save(net, "layer.pth")                                  save model net
# torch.save(net.state_dict(), "weight_bias.pth")               save  weight, bias

# params = torch.load("layer.pth", weights_only=False)
# print(params)

# for param in net.parameters():
#     print(param)

# for name, param in net.named_parameters():
#     print(name, param.shape)
# layer1.weight torch.Size([4, 2])
# layer1.bias torch.Size([4])
# layer2.weight torch.Size([2, 4])
# layer2.bias torch.Size([2])


# x = torch.tensor([[[1], [2], [3]], [[1], [2], [3]]])


# y = torch.tensor([[[1], [2], [3]]])


# z = torch.tensor([[1], [2], [3]])

# x = torch.tensor([[[1, 2, 3]]])

# print(x.shape)   shape 1,1,3
# x = x.squeeze()  delete all dim =1
# print(x.shape)

# print(x.shape)
# x = x.unsqueeze(3)   add 1dim in index 3  (start at 0)
# print(x.shape)

# import torch

# x = torch.tensor([[10, 20, 30], [40, 50, 60], [70, 80, 90]])

# index = torch.tensor([[0], [1], [2]])

# y = x.gather(0, index)   (1 : collum 0 : row , position ) tensor([[10],
#                                                                   [40],
#                                                                   [70]])

# print(y)


# import torch

# x = torch.tensor([[1, 8, 3, 5], [9, 2, 4, 6], [3, 7, 5, 2]])

# result = x.max(dim=1)   values=tensor([8, 9, 7]),
#                         indices=tensor([1, 0, 1]))

# print(result)


# GRID = 10


# def onehot(state):
#     grid = torch.zeros([GRID * GRID])
#     grid[state[0] * GRID + state[1]] = 1
#     return grid


# # concaternate /kənˈkæt.ə.neɪts/   moc noi ghep


# def encode_state(state, goal):
#     s_vec = onehot(state)  # shape: [100]
#     g_vec = onehot(goal)  # shape: [100]
#     return torch.cat([s_vec, g_vec], dim=0)  # shape: [200]


# print(encode_state([2, 2], [5, 5]).shape)
