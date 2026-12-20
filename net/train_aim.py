import argparse
import copy
import math
import random
from collections import deque
from pathlib import Path

import pymunk
import torch

from net import aim_model


DT = 1 / 30
MAX_STEPS = 600
TURN_RATE = 2.5
BULLET_SPEED = 1200.0
OPPONENT_BULLET_SPEED = 500.0
REPLAY_CAPACITY = 50_000
BATCH_SIZE = 64
GAMMA = 0.99

MODEL_PATH = Path(__file__).resolve().parent.parent / "model" / "aim_v1.pth"


def _wrapped_angle(angle):
    return math.atan2(math.sin(angle), math.cos(angle))


def _random_velocity(min_speed, max_speed):
    angle = random.uniform(-math.pi, math.pi)
    speed = random.uniform(min_speed, max_speed)
    return pymunk.Vec2d(math.cos(angle), math.sin(angle)) * speed


class AimEnvironment:
    def __init__(self):
        self.space = pymunk.Space()
        self.space.damping = 1.0
        self._create_walls()

        enemy_moment = pymunk.moment_for_box(10, (40, 40))
        self.enemy_body = pymunk.Body(10, enemy_moment)
        self.enemy_shape = pymunk.Poly.create_box(self.enemy_body, (40, 40))
        self.enemy_shape.collision_type = 1
        self.enemy_shape.elasticity = 0.8
        self.enemy_shape.friction = 0

        self.target_body = pymunk.Body(5, pymunk.moment_for_circle(5, 0, 15))
        self.target_shape = pymunk.Circle(self.target_body, 15)
        self.target_shape.collision_type = 3
        self.target_shape.elasticity = 0.9
        self.target_shape.friction = 0
        self.space.add(
            self.enemy_body,
            self.enemy_shape,
            self.target_body,
            self.target_shape,
        )

        self.projectiles = []
        self.incoming_projectiles = []
        self.space.on_collision(3, 4, begin=self._target_hit, data=self)
        self.space.on_collision(1, 5, begin=self._enemy_hit, data=self)

    def _create_walls(self):
        for start, end in (
            ((0, 0), (500, 0)),
            ((500, 0), (500, 500)),
            ((500, 500), (0, 500)),
            ((0, 500), (0, 0)),
        ):
            wall = pymunk.Segment(self.space.static_body, start, end, 10)
            wall.elasticity = 0.8
            wall.friction = 0
            self.space.add(wall)

    def reset(self):
        enemy_position = pymunk.Vec2d(
            random.uniform(70, 430), random.uniform(70, 430)
        )
        target_position = pymunk.Vec2d(
            random.uniform(70, 430), random.uniform(70, 430)
        )
        while (target_position - enemy_position).length < 150:
            target_position = pymunk.Vec2d(
                random.uniform(70, 430), random.uniform(70, 430)
            )

        self.enemy_body.position = enemy_position
        self.enemy_body.velocity = _random_velocity(30, 120)
        self.enemy_body.angle = random.uniform(-math.pi, math.pi)
        self.target_body.position = target_position
        self.target_body.velocity = _random_velocity(80, 200)

        self.turret_angle = random.uniform(-math.pi, math.pi)
        self.cooldown = 0.0
        self.elapsed = 0.0
        self.steps = 0
        self.next_enemy_turn = random.uniform(0.5, 1.5)
        self.next_target_turn = random.uniform(0.5, 1.5)
        self.next_opponent_shot = random.uniform(2.0, 3.5)
        self.hit_target = False
        self.hit_enemy = False
        return self.state()

    def state(self):
        return aim_model.encode_state(
            self.enemy_body,
            self.target_body,
            self.turret_angle,
            self.cooldown,
        )

    def _target_angle_error(self):
        dx = self.target_body.position.x - self.enemy_body.position.x
        dy = self.target_body.position.y - self.enemy_body.position.y
        return _wrapped_angle(math.atan2(dy, dx) - self.turret_angle)

    def _fire(self, source, target, projectile_list, collision_type, speed):
        delta = target.position - source.position
        if delta.length == 0:
            return

        direction = delta.normalized()
        muzzle = source.position + direction * (45 if source is self.enemy_body else 20)
        body = pymunk.Body(1, pymunk.moment_for_circle(1, 0, 5))
        body.position = muzzle
        body.velocity = direction * speed
        shape = pymunk.Circle(body, 5)
        shape.collision_type = collision_type
        shape.sensor = True
        self.space.add(body, shape)
        projectile_list.append((body, shape, self.elapsed + 5.0))

    def _aim_fire(self):
        direction = pymunk.Vec2d(math.cos(self.turret_angle), math.sin(self.turret_angle))
        body = pymunk.Body(1, pymunk.moment_for_circle(1, 0, 5))
        body.position = self.enemy_body.position + direction * 45
        body.velocity = direction * BULLET_SPEED + self.enemy_body.velocity
        shape = pymunk.Circle(body, 5)
        shape.collision_type = 4
        shape.sensor = True
        self.space.add(body, shape)
        self.projectiles.append((body, shape, self.elapsed + 5.0))

    @staticmethod
    def _target_hit(arbiter, space, env):
        env.hit_target = True
        env._schedule_bullet_removal(arbiter, env.projectiles, 4)
        return False

    @staticmethod
    def _enemy_hit(arbiter, space, env):
        env.hit_enemy = True
        env._schedule_bullet_removal(arbiter, env.incoming_projectiles, 5)
        return False

    def _schedule_bullet_removal(self, arbiter, bullets, collision_type):
        bullet_shape = next(
            (shape for shape in arbiter.shapes if shape.collision_type == collision_type),
            None,
        )
        bullet = next((item for item in bullets if item[1] is bullet_shape), None)
        if bullet is not None:
            self.space.add_post_step_callback(
                self._remove_bullet, id(bullet_shape), bullet, bullets
            )

    @staticmethod
    def _remove_bullet(space, _key, bullet, bullets):
        if bullet in bullets:
            space.remove(bullet[0], bullet[1])
            bullets.remove(bullet)

    def _expire_projectiles(self):
        missed_shots = 0
        for bullets, is_agent_bullet in (
            (self.projectiles, True),
            (self.incoming_projectiles, False),
        ):
            for bullet in bullets[:]:
                if self.elapsed >= bullet[2]:
                    self.space.remove(bullet[0], bullet[1])
                    bullets.remove(bullet)
                    if is_agent_bullet:
                        missed_shots += 1
        return missed_shots

    def step(self, action):
        reward = -0.005
        previous_error = abs(self._target_angle_error())

        self.cooldown = max(0.0, self.cooldown - DT)
        if action == aim_model.AIM_LEFT:
            self.turret_angle += TURN_RATE * DT
        elif action == aim_model.AIM_RIGHT:
            self.turret_angle -= TURN_RATE * DT
        elif action == aim_model.AIM_FIRE:
            if self.cooldown <= 0:
                self._aim_fire()
                self.cooldown = aim_model.SHOT_COOLDOWN
                reward -= 0.08

        if self.elapsed >= self.next_enemy_turn:
            self.enemy_body.velocity = _random_velocity(30, 120)
            self.next_enemy_turn = self.elapsed + random.uniform(0.5, 1.5)
        if self.elapsed >= self.next_target_turn:
            self.target_body.velocity = _random_velocity(80, 200)
            self.next_target_turn = self.elapsed + random.uniform(0.5, 1.5)
        if self.elapsed >= self.next_opponent_shot:
            self._fire(
                self.target_body,
                self.enemy_body,
                self.incoming_projectiles,
                collision_type=5,
                speed=OPPONENT_BULLET_SPEED,
            )
            self.next_opponent_shot = self.elapsed + random.uniform(2.0, 3.5)

        self.space.step(DT)
        self.elapsed += DT
        self.steps += 1
        missed_shots = self._expire_projectiles()

        reward += 0.05 * (previous_error - abs(self._target_angle_error()))
        reward -= 0.5 * missed_shots
        done = False
        if self.hit_target:
            reward += 12.0
            done = True
        elif self.hit_enemy:
            reward -= 6.0
            done = True
        elif self.steps >= MAX_STEPS:
            done = True

        return self.state(), reward, done


def _optimize(model, target, optimizer, batch):
    states, actions, rewards, next_states, dones = zip(*batch)
    states = torch.stack(states)
    actions = torch.tensor(actions, dtype=torch.long)
    rewards = torch.tensor(rewards, dtype=torch.float32)
    next_states = torch.stack(next_states)
    dones = torch.tensor(dones, dtype=torch.float32)

    current_q = model(states).gather(1, actions.unsqueeze(1)).squeeze(1)
    with torch.no_grad():
        next_q = target(next_states).max(dim=1).values
        expected_q = rewards + GAMMA * next_q * (1 - dones)

    loss = torch.nn.functional.smooth_l1_loss(current_q, expected_q)
    optimizer.zero_grad()
    loss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(), 10)
    optimizer.step()


def _evaluate(model, episodes=20):
    hits = 0
    for _ in range(episodes):
        env = AimEnvironment()
        state = env.reset()
        for _ in range(MAX_STEPS):
            with torch.no_grad():
                action = model(state.unsqueeze(0)).argmax(dim=1).item()
            state, _, done = env.step(action)
            if done:
                hits += int(env.hit_target)
                break
    return hits / episodes


def train(episodes=3000):
    model = aim_model.AimNet()
    target = copy.deepcopy(model)
    optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
    replay = deque(maxlen=REPLAY_CAPACITY)
    total_steps = 0

    for episode in range(episodes):
        env = AimEnvironment()
        state = env.reset()
        epsilon = max(0.05, 1.0 - episode / max(1, episodes * 0.7))
        episode_reward = 0.0

        for _ in range(MAX_STEPS):
            if random.random() < epsilon:
                action = random.randrange(aim_model.ACTION_COUNT)
            else:
                with torch.no_grad():
                    action = model(state.unsqueeze(0)).argmax(dim=1).item()

            next_state, reward, done = env.step(action)
            replay.append((state, action, reward, next_state, done))
            state = next_state
            episode_reward += reward
            total_steps += 1

            if len(replay) >= BATCH_SIZE and total_steps % 4 == 0:
                _optimize(
                    model,
                    target,
                    optimizer,
                    random.sample(replay, BATCH_SIZE),
                )
            if total_steps % 500 == 0:
                target.load_state_dict(model.state_dict())
            if done:
                break

        if (episode + 1) % 100 == 0:
            hit_rate = _evaluate(model)
            print(
                f"episode {episode + 1}/{episodes} "
                f"epsilon={epsilon:.2f} reward={episode_reward:.2f} "
                f"hit_rate={hit_rate:.0%}"
            )

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), MODEL_PATH)
    print(f"Saved aiming model to {MODEL_PATH}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train the tank aiming DQN.")
    parser.add_argument("--episodes", type=int, default=3000)
    args = parser.parse_args()
    train(episodes=args.episodes)
