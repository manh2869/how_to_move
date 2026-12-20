import physic
import move
import DRAW


def create_player(space):
    rec_radius = 20
    r_main_body, r_main_shape = physic.Create_box(
        space, position=(40, 300), mass=10, width=rec_radius * 2, height=rec_radius * 2
    )
    r_main_shape.collision_type = 3
    barrel_shape = physic.create_barrel(space, r_main_body, rec_radius)
    return r_main_body, r_main_shape, barrel_shape


def draw_player(screen, body, shape, barrel_shape, color):
    DRAW.draw_box(screen, body, shape, color)
    DRAW.draw_box(screen, body, barrel_shape, (200, 200, 200))


def player_move(r_main_body, speed):
    move.move1(r_main_body, speed, 1)
