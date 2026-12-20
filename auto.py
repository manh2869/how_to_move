import math
import os
import time
from pathlib import Path

import torch
from net import aim_model, neuron
import physic

# _MODEL_PATH = os.path.join(
#     os.path.dirname(os.path.abspath(__file__)), "net", "model.pth"
# )
_MODEL_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "/home/w/code/AI_move/model/model_v0.pth",
)

_model = neuron.mynet()
_model.load_state_dict(torch.load(_MODEL_PATH, weights_only=True))
_model.eval()

_AIM_MODEL_PATH = Path(__file__).resolve().parent / "model" / "aim_v1.pth"
_aim_model = None


def _clamp_cell(value):
    return max(0, min(neuron.GRID - 1, value))


def _pos_to_cell(pos, cell_size):
    col = _clamp_cell(int(pos.x // cell_size))
    row = _clamp_cell(int(pos.y // cell_size))
    return [row, col]


def _wrap_angle(angle):
    return (angle + math.pi) % (2 * math.pi) - math.pi


def _steer_toward(body, target_x, target_y, speed, turn_speed, move=True):
    dx = target_x - body.position.x
    dy = target_y - body.position.y
    target_angle = math.atan2(dy, dx)
    diff = _wrap_angle(target_angle - body.angle)

    body.angular_velocity = max(-turn_speed, min(turn_speed, diff * 4.0))

    if move and abs(diff) <= math.pi / 4:
        scale = max(0.0, math.cos(diff))
        body.velocity = (
            math.cos(body.angle) * speed * scale,
            math.sin(body.angle) * speed * scale,
        )
    else:
        body.velocity = (0, 0)


def auto(enemy_body, player_body, speed=180, turn_speed=3.0, cell_size=50):
    """Dieu khien enemy_body di chuyen ve phia player_body bang model DQN."""
    state = _pos_to_cell(enemy_body.position, cell_size)
    goal = _pos_to_cell(player_body.position, cell_size)

    if state == goal:
        _steer_toward(
            enemy_body,
            player_body.position.x,
            player_body.position.y,
            speed=0,
            turn_speed=turn_speed,
            move=False,
        )
        return

    with torch.no_grad():
        x = torch.cat((neuron.onehot(state), neuron.onehot(goal))).unsqueeze(0)
        action_idx = _model(x).argmax(dim=1).item()

    dr, dc = neuron.ACTION[action_idx]
    next_row = _clamp_cell(state[0] + dr)
    next_col = _clamp_cell(state[1] + dc)

    # Giu tam muc tieu cach mep tuong (radius=10, nua than xe=20) de tranh ket goc
    margin = 35
    world_size = neuron.GRID * cell_size
    target_x = max(margin, min(world_size - margin, (next_col + 0.5) * cell_size))
    target_y = max(margin, min(world_size - margin, (next_row + 0.5) * cell_size))

    _steer_toward(enemy_body, target_x, target_y, speed, turn_speed, move=True)


def aim(enemy_body, turret, player_body, dt, space, bullets, turn_speed=2.5):
    global _aim_model
    if _aim_model is None:
        if not _AIM_MODEL_PATH.is_file():
            raise FileNotFoundError(
                f"Aiming model not found at {_AIM_MODEL_PATH}. "
                "Train it first with: python -m net.train_aim"
            )
        _aim_model = aim_model.AimNet()
        _aim_model.load_state_dict(
            torch.load(_AIM_MODEL_PATH, map_location="cpu", weights_only=True)
        )
        _aim_model.eval()

    turret.cooldown = max(0.0, turret.cooldown - dt)
    state = aim_model.encode_state(
        enemy_body, player_body, turret.angle, turret.cooldown
    ).unsqueeze(0)
    with torch.no_grad():
        action = _aim_model(state).argmax(dim=1).item()

    if action == aim_model.AIM_LEFT:
        turret.angle += turn_speed * dt
    elif action == aim_model.AIM_RIGHT:
        turret.angle -= turn_speed * dt
    elif action == aim_model.AIM_FIRE and turret.cooldown <= 0:
        dx = math.cos(turret.angle)
        dy = math.sin(turret.angle)
        muzzle = (
            enemy_body.position.x + dx * 45,
            enemy_body.position.y + dy * 45,
        )
        bullet_body, bullet_shape = physic.create_ball(
            space, muzzle, mass=1, radius=5, collision_type=4
        )
        bullet_body.velocity = (
            dx * 1200 + enemy_body.velocity.x,
            dy * 1200 + enemy_body.velocity.y,
        )
        bullets.append((bullet_body, bullet_shape, time.time()))
        turret.cooldown = aim_model.SHOT_COOLDOWN
