import torch

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

w1 = torch.tensor([[0.2, 0.5], [0.1, 0.3], [0.4, 0.7]])

w2 = torch.tensor([[0.2, 0.4, 0.1], [0.5, 0.3, 0.6]])

b1 = torch.tensor([0.1, 0.2, 0.1])
b2 = torch.tensor([0.1, 0.2])

x = torch.tensor([2.0, 3.0], requires_grad=True)

z1 = w1 @ x + b1

a1 = torch.relu(z1)

z2 = w2 @ a1 + b2


target = 2


for _ in range(100):

    z1 = w1 @ x + b1

    a1 = torch.relu(z1)

    z2 = w2 @ a1 + b2

    loss = (z2.max() - target) ** 2
    loss.backward()
    with torch.no_grad():
        x -= 0.1 * x.grad
    x.grad.zero_()

    print(loss.item())
print(x)
print(w1)
print(w2)
print(b1)
print(b2)
