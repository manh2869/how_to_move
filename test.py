import numpy as np
import random

# q_table = [[[0 for _ in range(4)] for _ in range(5)] for _ in range(5)]


# def policy(state):
#     if random.randint(0, 10) < 2:
#         return random.randint(0, 4)
#     return np.argmax(state)


# print(policy(q_table[1][1]))

state = np.array(
    [
        10,
    ],
    dtype=np.int32,
)

# print(state.shape)  # (2,)
# print(state.ndim)  # 1
# print(state.size)  # 2

# for i in state:
#     print(i)

# q_table = [[[0 for _ in range(4)] for _ in range(5)] for _ in range(5)]
# print(q_table)

# a=np.array([2,2], dtype=np.int32)
# print(a[0])
print(np.zeros((5, 5, 4), dtype=np.float32))
