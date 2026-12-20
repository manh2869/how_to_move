import math

import torch


WORLD_SIZE = 500.0
MAX_RELATIVE_SPEED = 600.0
SHOT_COOLDOWN = 0.8
STATE_SIZE = 7

AIM_LEFT = 0
AIM_RIGHT = 1
AIM_HOLD = 2
AIM_FIRE = 3
ACTION_COUNT = 4


class AimNet(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.net = torch.nn.Sequential(
            torch.nn.Linear(STATE_SIZE, 128),
            torch.nn.ReLU(),
            torch.nn.Linear(128, 128),
            torch.nn.ReLU(),
            torch.nn.Linear(128, ACTION_COUNT),
        )

    def forward(self, x):
        return self.net(x)


def encode_state(enemy_body, target_body, turret_angle, cooldown):
    dx = target_body.position.x - enemy_body.position.x
    dy = target_body.position.y - enemy_body.position.y
    relative_vx = target_body.velocity.x - enemy_body.velocity.x
    relative_vy = target_body.velocity.y - enemy_body.velocity.y
    angle_error = math.atan2(dy, dx) - turret_angle

    return torch.tensor(
        [
            dx / WORLD_SIZE,
            dy / WORLD_SIZE,
            relative_vx / MAX_RELATIVE_SPEED,
            relative_vy / MAX_RELATIVE_SPEED,
            math.sin(angle_error),
            math.cos(angle_error),
            max(0.0, min(1.0, cooldown / SHOT_COOLDOWN)),
        ],
        dtype=torch.float32,
    )
