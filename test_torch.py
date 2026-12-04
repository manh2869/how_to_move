import torch

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

w1 = torch.tensor([[0.2, 0.5], [0.1, 0.3], [0.4, 0.7]], requires_grad=True)

w2 = torch.tensor([[0.2, 0.4, 0.1], [0.5, 0.3, 0.6]], requires_grad=True)

b1 = torch.tensor([0.1, 0.2, 0.1], requires_grad=True)
b2 = torch.tensor([0.1, 0.2], requires_grad=True)

x = torch.tensor([2.0, 3.0], requires_grad=True)

z1 = w1 @ x + b1

a1 = torch.relu(z1)

z2 = w2 @ a1 + b2


target = torch.tensor([1, 2])
optimizer = torch.optim.SGD([w1, w2, b1, b2], lr=0.01)

for _ in range(100):
    z1 = w1 @ x + b1
    a1 = torch.relu(z1)
    z2 = w2 @ a1 + b2

    loss = ((z2 - target) ** 2).mean()

    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

    print(loss.item())

print(w1)
print(w2)
print(b1)
print(b2)
