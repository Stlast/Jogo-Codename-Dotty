import pygame

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
DARK_GRAY = (60, 60, 60)
GRAY = (130, 130, 130)
LIGHT_GRAY = (200, 200, 200)
MID_GRAY = (100, 100, 100)


def _px(surface, x, y, color, size=1):
    if size == 1:
        surface.set_at((x, y), color)
    else:
        pygame.draw.rect(surface, color, (x, y, size, size))


def draw_hero(surface, x, y, facing, state, frame):
    """Draw detective mouse hero (Dotty) - pixel art style"""
    s = pygame.Surface((32, 48), pygame.SRCALPHA)

    # Body - coat
    coat_color = DARK_GRAY
    coat_light = GRAY
    # Legs animation offset
    if state == "walk":
        offsets = [(0, 2), (2, 0), (0, 2), (-2, 0)]
        leg_anim = offsets[frame % 4]
    elif state == "run":
        offsets = [(0, 3), (3, 0), (0, 3), (-3, 0)]
        leg_anim = offsets[frame % 4]
    else:
        leg_anim = (0, 0)

    # Shadow
    pygame.draw.ellipse(s, (180, 180, 180, 120), (4, 44, 24, 5))

    # Legs
    leg_colors = [DARK_GRAY, BLACK]
    # left leg
    lx = 8 + leg_anim[0]
    ly = 32
    pygame.draw.rect(s, leg_colors[0], (lx, ly, 6, 12))
    pygame.draw.rect(s, BLACK, (lx, ly + 10, 8, 4))  # shoe
    # right leg
    rx = 18 - leg_anim[0]
    ry = 32
    pygame.draw.rect(s, leg_colors[0], (rx, ry, 6, 12))
    pygame.draw.rect(s, BLACK, (rx - 2, ry + 10, 8, 4))  # shoe

    # Coat body
    pygame.draw.rect(s, coat_color, (6, 16, 20, 20))
    # Coat lapels
    pygame.draw.polygon(s, coat_light, [(6, 16), (14, 24), (6, 28)])
    pygame.draw.polygon(s, coat_light, [(26, 16), (18, 24), (26, 28)])
    # Belt
    pygame.draw.rect(s, BLACK, (6, 28, 20, 3))
    pygame.draw.rect(s, GRAY, (14, 28, 4, 3))

    # Arm / gun
    if state == "shoot":
        arm_x = 26 if facing == 1 else 2
        pygame.draw.rect(s, coat_color, (arm_x - 2, 20, 8, 5))
        pygame.draw.rect(s, BLACK, (arm_x + (4 if facing == 1 else -6), 21, 8, 3))
        # muzzle flash
        if frame % 2 == 0:
            fx = arm_x + (12 if facing == 1 else -14)
            for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2), (0, 0)]:
                if 0 <= fx + dx < 32 and 0 <= 21 + dy < 48:
                    s.set_at((fx + dx, 21 + dy), LIGHT_GRAY)
    else:
        # Normal arm
        arm_off = leg_anim[1]
        pygame.draw.rect(s, coat_color, (4, 18 + arm_off, 5, 10))
        pygame.draw.rect(s, coat_color, (23, 18 - arm_off, 5, 10))
        # Gun in hand
        pygame.draw.rect(s, BLACK, (2, 24 + arm_off, 7, 3))

    # Head
    head_color = LIGHT_GRAY
    pygame.draw.ellipse(s, head_color, (7, 4, 18, 16))
    # Ears (round mouse ears)
    pygame.draw.circle(s, head_color, (7, 6), 5)
    pygame.draw.circle(s, head_color, (25, 6), 5)
    pygame.draw.circle(s, BLACK, (7, 6), 5, 1)
    pygame.draw.circle(s, BLACK, (25, 6), 5, 1)

    # Hat (fedora)
    pygame.draw.rect(s, BLACK, (5, 4, 22, 7))   # brim
    pygame.draw.rect(s, BLACK, (9, 0, 14, 8))   # crown
    pygame.draw.rect(s, GRAY, (9, 5, 14, 2))    # hatband

    # Face
    # Eyes
    eye_x = 19 if facing == 1 else 11
    pygame.draw.rect(s, BLACK, (eye_x, 9, 3, 3))
    pygame.draw.rect(s, WHITE, (eye_x + 1, 9, 1, 1))
    # Nose
    pygame.draw.rect(s, DARK_GRAY, (15 if facing == 1 else 14, 14, 4, 2))
    # Mouth expression
    exp_x = 14
    if state == "hurt":
        pygame.draw.rect(s, BLACK, (exp_x, 16, 4, 2))
        pygame.draw.rect(s, WHITE, (exp_x + 1, 16, 2, 1))
    else:
        pygame.draw.line(s, BLACK, (exp_x, 17), (exp_x + 3, 16), 1)

    # Tie
    pygame.draw.polygon(s, BLACK, [(15, 24), (17, 24), (16, 30), (14, 30)])

    # Flip for direction
    if facing == -1:
        s = pygame.transform.flip(s, True, False)

    # Jump bob
    if state == "jump":
        y -= 4

    surface.blit(s, (x, y))


def draw_villain(surface, x, y, facing, state, frame):
    """Draw bully dog villain - pixel art style"""
    s = pygame.Surface((36, 56), pygame.SRCALPHA)

    # Shadow
    pygame.draw.ellipse(s, (160, 160, 160, 100), (4, 52, 28, 5))

    # Walk animation
    if state == "walk":
        off = [(0, 3), (3, 0), (0, 3), (-3, 0), (0, 3), (-3, 0)]
        lo = off[frame % 6]
    else:
        lo = (0, 0)

    # Legs
    pygame.draw.rect(s, DARK_GRAY, (6 + lo[0], 38, 8, 14))
    pygame.draw.rect(s, BLACK, (4 + lo[0], 50, 12, 4))
    pygame.draw.rect(s, DARK_GRAY, (22 - lo[0], 38, 8, 14))
    pygame.draw.rect(s, BLACK, (20 - lo[0], 50, 12, 4))

    # Pinstripe suit body
    pygame.draw.rect(s, DARK_GRAY, (4, 18, 28, 24))
    # Pinstripes
    for px in range(6, 30, 5):
        for py in range(18, 42):
            if 0 <= px < 36 and 0 <= py < 56:
                s.set_at((px, py), GRAY)

    # Vest
    pygame.draw.rect(s, GRAY, (12, 20, 12, 18))
    # Lapels
    pygame.draw.polygon(s, LIGHT_GRAY, [(4, 18), (14, 26), (4, 32)])
    pygame.draw.polygon(s, LIGHT_GRAY, [(32, 18), (22, 26), (32, 32)])
    # Belt
    pygame.draw.rect(s, BLACK, (4, 36, 28, 3))
    pygame.draw.rect(s, GRAY, (16, 36, 5, 3))
    # Tie
    pygame.draw.polygon(s, BLACK, [(17, 22), (19, 22), (18, 32), (16, 32)])

    # Arms
    arm_off = lo[1]
    pygame.draw.rect(s, DARK_GRAY, (0, 20 + arm_off, 7, 14))
    pygame.draw.rect(s, DARK_GRAY, (29, 20 - arm_off, 7, 14))
    # Gun
    pygame.draw.rect(s, BLACK, (-2, 31 + arm_off, 10, 4))

    # Bulldog head - big and round
    pygame.draw.ellipse(s, LIGHT_GRAY, (4, 0, 28, 24))
    # Ears
    pygame.draw.ellipse(s, GRAY, (1, 2, 10, 8))
    pygame.draw.ellipse(s, GRAY, (25, 2, 10, 8))

    # Hat
    pygame.draw.rect(s, BLACK, (2, 6, 32, 8))   # brim
    pygame.draw.rect(s, BLACK, (7, 0, 22, 10))  # crown
    pygame.draw.rect(s, DARK_GRAY, (7, 8, 22, 2))  # band

    # Face - bulldog scowl
    eye_x = 22 if facing == 1 else 10
    pygame.draw.rect(s, BLACK, (eye_x, 10, 4, 4))
    pygame.draw.rect(s, WHITE, (eye_x + 1, 10, 2, 1))
    # Snout
    pygame.draw.rect(s, GRAY, (11, 16, 14, 8))
    pygame.draw.rect(s, BLACK, (11, 16, 14, 8), 1)
    # Nostrils
    pygame.draw.rect(s, DARK_GRAY, (13, 17, 3, 2))
    pygame.draw.rect(s, DARK_GRAY, (20, 17, 3, 2))
    # Scowl lines
    pygame.draw.line(s, DARK_GRAY, (10, 12), (14, 14), 1)
    pygame.draw.line(s, DARK_GRAY, (26, 12), (22, 14), 1)
    # Teeth
    pygame.draw.rect(s, WHITE, (14, 22, 3, 3))
    pygame.draw.rect(s, WHITE, (19, 22, 3, 3))

    if facing == -1:
        s = pygame.transform.flip(s, True, False)

    surface.blit(s, (x, y))


def draw_bullet(surface, x, y):
    YELLOW = (255, 220, 0)
    YELLOW_DARK = (200, 160, 0)
    pygame.draw.ellipse(surface, YELLOW_DARK, (x - 5, y - 2, 10, 4))
    pygame.draw.ellipse(surface, YELLOW, (x - 3, y - 1, 4, 2))


def draw_background(surface, camera_x, width, height, ground_y):
    # Sky gradient (simulate with bands)
    for row in range(0, ground_y, 4):
        t = row / ground_y
        val = int(240 - t * 50)
        col = (val, val, val)
        pygame.draw.rect(surface, col, (0, row, width, 4))

    # Hills (parallax layers)
    _draw_hills(surface, camera_x, width, ground_y)

    # Clouds
    _draw_clouds(surface, camera_x, width)


def _draw_hills(surface, camera_x, width, ground_y):
    # Background hills (slow parallax)
    bg_off = int(camera_x * 0.3) % (width * 2)
    hill_color = GRAY
    for i in range(6):
        cx = i * 350 - bg_off % 350
        top = ground_y - 120 - (i % 3) * 40
        pygame.draw.ellipse(surface, hill_color, (cx - 150, top, 300, 200))

    # Small rocks/pebbles
    rock_off = int(camera_x * 0.5) % 200
    for i in range(10):
        rx = (i * 200 - rock_off) % (width + 50) - 25
        ry = ground_y - 14
        pygame.draw.ellipse(surface, LIGHT_GRAY, (rx, ry, 12, 8))
        pygame.draw.ellipse(surface, GRAY, (rx, ry, 12, 8), 1)


def _draw_clouds(surface, camera_x, width):
    cloud_positions = [(400, 60), (900, 40), (1400, 70), (1800, 50), (2300, 60), (2800, 45), (3400, 65)]
    for cx_world, cy in cloud_positions:
        cx = cx_world - int(camera_x * 0.15)
        cx = cx % (width + 200) - 100
        _draw_cloud(surface, cx, cy)


def _draw_cloud(surface, x, y):
    col = WHITE
    outline = GRAY
    for dx, dy, r in [(0, 0, 22), (-20, 8, 16), (20, 8, 16), (-10, 12, 13), (10, 12, 13)]:
        pygame.draw.circle(surface, col, (x + dx, y + dy), r)
        pygame.draw.circle(surface, outline, (x + dx, y + dy), r, 1)


def draw_ground(surface, camera_x, width, height, ground_y, world_width):
    # Grass strip
    pygame.draw.rect(surface, DARK_GRAY, (0, ground_y, width, 8))
    # Dirt
    pygame.draw.rect(surface, GRAY, (0, ground_y + 8, width, height - ground_y - 8))
    # Grass tufts
    for i in range(0, width + 30, 24):
        bx = (i - camera_x % 24)
        pygame.draw.rect(surface, BLACK, (bx, ground_y - 2, 2, 4))
        pygame.draw.rect(surface, BLACK, (bx + 5, ground_y - 3, 2, 5))
        pygame.draw.rect(surface, BLACK, (bx + 10, ground_y - 2, 2, 3))
    # Ground outline
    pygame.draw.line(surface, BLACK, (0, ground_y), (width, ground_y), 2)


def draw_door(surface, x, y, locked):
    if x < -60 or x > 860:
        return
    # Door frame
    pygame.draw.rect(surface, BLACK, (x, y, 48, 80), 3)
    # Door fill
    fill = DARK_GRAY if locked else GRAY
    pygame.draw.rect(surface, fill, (x + 3, y + 3, 42, 74))
    # Panels
    pygame.draw.rect(surface, BLACK, (x + 6, y + 8, 16, 28), 2)
    pygame.draw.rect(surface, BLACK, (x + 26, y + 8, 16, 28), 2)
    pygame.draw.rect(surface, BLACK, (x + 6, y + 44, 36, 26), 2)
    # Knob
    knob_col = LIGHT_GRAY if locked else WHITE
    pygame.draw.circle(surface, knob_col, (x + 38, y + 44), 4)
    pygame.draw.circle(surface, BLACK, (x + 38, y + 44), 4, 1)
    # Lock icon
    if locked:
        # Padlock
        lx, ly = x + 18, y + 34
        pygame.draw.rect(surface, LIGHT_GRAY, (lx, ly, 12, 10))
        pygame.draw.rect(surface, BLACK, (lx, ly, 12, 10), 1)
        pygame.draw.arc(surface, BLACK, (lx + 2, ly - 7, 8, 10), 0, 3.14, 2)
        # Keyhole
        pygame.draw.circle(surface, BLACK, (lx + 6, ly + 4), 2)
        pygame.draw.rect(surface, BLACK, (lx + 5, ly + 5, 2, 4))
    # Label
    font = pygame.font.SysFont("Courier", 10, bold=True)
    col = WHITE if locked else BLACK
    label = "LOCKED" if locked else "OPEN"
    t = font.render(label, True, col)
    surface.blit(t, (x + 24 - t.get_width() // 2, y + 64))


def draw_coin(surface, x, y):
    pygame.draw.circle(surface, DARK_GRAY, (x, y), 6)
    pygame.draw.circle(surface, GRAY, (x, y), 6, 1)
    pygame.draw.circle(surface, LIGHT_GRAY, (x - 1, y - 1), 3)