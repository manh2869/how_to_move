import pymunk
import time
import pygame


def create_ball(space, position, mass=1, radius=10, collision_type=2):
    moment = pymunk.moment_for_circle(mass, 0, radius)

    body = pymunk.Body(mass, moment)
    body.position = position

    shape = pymunk.Circle(body, radius)
    shape.elasticity = 0.75
    shape.friction = 1
    shape.collision_type = collision_type
    space.add(body, shape)

    return [body, shape]


def Create_box(space, position, mass=1, width=40, height=40):
    moment = pymunk.moment_for_box(mass, (width, height))

    body = pymunk.Body(mass, moment)
    body.position = position

    shape = pymunk.Poly.create_box(body, (width, height))
    shape.elasticity = 0.75
    shape.friction = 1

    space.add(body, shape)

    return body, shape


def create_wall(space, x, y, x1, y1, radius=10):
    shape = pymunk.Segment(space.static_body, (x, y), (x1, y1), radius)

    shape.friction = 1
    shape.elasticity = 0.75

    space.add(shape)

    return shape


def create_barrel(space, r_main_body, rec_radius, barrel_len=25, barrel_w=6):
    barrel_shape = pymunk.Poly(
        r_main_body,
        [
            (rec_radius, -barrel_w / 2),
            (rec_radius + barrel_len, -barrel_w / 2),
            (rec_radius + barrel_len, barrel_w / 2),
            (rec_radius, barrel_w / 2),
        ],
    )
    space.add(barrel_shape)
    return barrel_shape


def create_ground(space, W, H):
    create_wall(space, 0, H, W, H, 10)
    create_wall(space, 0, 0, 0, H, 10)
    create_wall(space, W, 0, W, H, 10)
    create_wall(space, 0, 0, W, 0, 10)


def shoot(space, screen, r_main_body, enemy_shape, bullet, rec_radius, running):
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                tip = r_main_body.local_to_world((rec_radius + 25 + 6, 0))
                bullet_body, bullet_shape = create_ball(
                    space, position=tip, mass=1, radius=5
                )
                bullet_body.velocity = pymunk.Vec2d(1200, 0).rotated(r_main_body.angle)
                bullet.append((bullet_body, bullet_shape, time.time()))

    draw_bullets(space, screen, bullet, (0, 255, 0))
    return running


def draw_bullets(space, screen, bullets, color):
    now = time.time()
    for bullet in bullets[:]:
        if now - bullet[2] >= 7:
            space.remove(bullet[0], bullet[1])
            bullets.remove(bullet)
        else:
            pygame.draw.circle(screen, color, bullet[0].position, 5)


def bullet_hit_enemy(arbiter, space, bullets):
    return _remove_bullet_on_collision(arbiter, space, bullets, 2, "hit")


def bullet_hit_player(arbiter, space, bullets):
    return _remove_bullet_on_collision(arbiter, space, bullets, 4, "player hit")


def _remove_bullet_on_collision(arbiter, space, bullets, bullet_type, message):
    bullet_shape = next(
        (shape for shape in arbiter.shapes if shape.collision_type == bullet_type),
        None,
    )
    bullet_item = next((item for item in bullets if item[1] is bullet_shape), None)
    if bullet_item is None:
        return False

    space.add_post_step_callback(
        _remove_bullet_after_step, id(bullet_shape), bullet_item, bullets
    )

    print(message)
    return False


def _remove_bullet_after_step(space, _key, bullet_item, bullets):
    if bullet_item in bullets:
        space.remove(bullet_item[0], bullet_item[1])
        bullets.remove(bullet_item)


# def create_maze(space):
#     walls = []
#     # Tường ngang
#     # walls.append(create_wall(space, 200, 200, 600, 200, 10))
#     # walls.append(create_wall(space, 700, 300, 1000, 300, 10))
#     walls.append(create_wall(space, 200, 500, 500, 500, 10))
#     # Tường dọc
#     walls.append(create_wall(space, 200, 200, 200, 450, 10))
#     # walls.append(create_wall(space, 600, 200, 600, 400, 10))
#     # walls.append(create_wall(space, 800, 400, 800, 700, 10))
#     return walls
