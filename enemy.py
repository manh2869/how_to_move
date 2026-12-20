from dataclasses import dataclass
import math

import pygame

import physic
import DRAW

ORANGE = (255, 165, 0)
GRAY = (128, 128, 128)


@dataclass
class Turret:
    angle: float = 0.0
    cooldown: float = 0.0


def create_enemy(space):
    rec_radius = 20

    r_main_body, r_main_shape = physic.Create_box(
        space, position=(400, 400), mass=10, width=rec_radius * 2, height=rec_radius * 2
    )
    r_main_shape.collision_type = 1
    turret = Turret(angle=r_main_body.angle)
    return r_main_body, r_main_shape, turret


def draw_enemy(screen, body, shape, turret, color):
    DRAW.draw_box(screen, body, shape, color)
    direction = (math.cos(turret.angle), math.sin(turret.angle))
    start = (
        int(body.position.x + direction[0] * 12),
        int(body.position.y + direction[1] * 12),
    )
    end = (
        int(body.position.x + direction[0] * 48),
        int(body.position.y + direction[1] * 48),
    )
    pygame.draw.line(screen, (200, 200, 200), start, end, 8)
