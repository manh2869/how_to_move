import random
import gymnasium as gym
from gymnasium import spaces
import numpy as np


class MyEnv(gym.Env):
    def __init__(self):
        super().__init__()
        self.action_space = spaces.Discrete(4)
        self.observation_space = spaces.Box(low=0, high=4, shape=(2,), dtype=np.int32)
        self.x = 0
        self.y = 0
        self.goal = (4, 4)
        self.count = 0
        self.q_table = np.zeros((5, 5, 4), dtype=np.float32)

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed, options=options)
        self.x = 0
        self.y = 0
        self.count = 0
        return np.array([self.x, self.y], dtype=np.int32), {}

    def step(self, action):
        if action == 0:
            self.y -= 1
        elif action == 1:
            self.y += 1
        elif action == 2:
            self.x -= 1
        elif action == 3:
            self.x += 1

        self.x = max(0, min(4, self.x))
        self.y = max(0, min(4, self.y))
        self.count += 1

        terminated = (self.x, self.y) == self.goal
        truncated = self.count >= 100
        reward = 10 if terminated else -1

        state = np.array([self.x, self.y], dtype=np.int32)
        return state, reward, terminated, truncated, {}

    def policy(self, q_values):
        # Epsilon-greedy: ~20% chọn ngẫu nhiên, ~80% chọn theo Q-table
        if random.random() < 0.2:
            return int(self.action_space.sample())
        return int(np.argmax(q_values))

    def rollout(self, max_steps=500):
        state, _ = self.reset()
        trajectory = []
        for _ in range(max_steps):
            x, y = int(state[0]), int(state[1])
            action = self.policy(self.q_table[x][y])
            next_state, reward, terminated, truncated, _ = self.step(action)
            trajectory.append([x, y, action, reward])
            state = next_state
            if terminated or truncated:
                break
        return trajectory


env = MyEnv()
state, info = env.reset()
while True:
    action = env.action_space.sample()
    state, reward, terminated, truncated, info = env.step(action)
    print(state, reward, terminated, truncated, info)
    if terminated or truncated:
        print("end")
        break
env.close()