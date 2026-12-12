
import asyncio
import pygame
import random
import math
import os

pygame.init()

# ==========================================
# MYSTIC QUEST - THE ENCHANTED KINGDOM
# ==========================================

WIDTH = 1000
HEIGHT = 600
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("MYSTIC QUEST - THE ENCHANTED KINGDOM")
clock = pygame.time.Clock()

WHITE = (255, 255, 255)
GOLD = (255, 215, 70)
PURPLE = (160, 100, 255)
BLUE = (80, 170, 255)
RED = (240, 70, 80)
DARK = (15, 12, 35)

font = pygame.font.SysFont("georgia", 25, bold=True)
small_font = pygame.font.SysFont("georgia", 17)
big_font = pygame.font.SysFont("georgia", 55, bold=True)

# ==========================================
# LOAD ASSETS
# ==========================================

def load_image(path, size):
    if os.path.exists(path):
        image = pygame.image.load(path).convert_alpha()
        return pygame.transform.smoothscale(image, size)
    return None


bg_img = None

if os.path.exists("assets/bg.png"):
    original_bg = pygame.image.load("assets/bg.png").convert()
    bg_img = pygame.transform.smoothscale(original_bg, (1200, HEIGHT))
    bg_width = bg_img.get_width()
else:
    bg_width = WIDTH

luna_img = load_image("assets/luna.png", (160, 100))
stella_img = load_image("assets/stella.png", (165, 115))

# ==========================================
# LEVEL INFORMATION
# ==========================================

LEVELS = [
    {
        "name": "Enchanted Forest",
        "goal": 5,
        "world": 2200,
        "speed": 5,
        "gravity": 0.65,
        "jump": -13,
        "platforms": [
            (0, 530, 550, 70),
            (650, 470, 350, 130),
            (1100, 520, 450, 80),
            (1650, 455, 350, 145),
            (2050, 520, 150, 80)
        ],
        "coins": [
            (220, 480), (420, 480), (760, 420),
            (1250, 470), (1800, 405)
        ],
        "hazards": []
    },
    {
        "name": "Shadow Forest",
        "goal": 7,
        "world": 2500,
        "speed": 5.5,
        "gravity": 0.72,
        "jump": -14,
        "platforms": [
            (0, 530, 350, 70),
            (430, 470, 250, 130),
            (760, 410, 240, 190),
            (1080, 480, 280, 120),
            (1450, 420, 250, 180),
            (1800, 470, 250, 130),
            (2150, 520, 350, 80)
        ],
        "coins": [
            (140, 480), (500, 420), (820, 360),
            (1160, 430), (1510, 370), (1880, 420),
            (2300, 470)
        ],
        "hazards": [
            (300, 510, 45, 20),
            (680, 450, 40, 20),
            (1700, 400, 45, 20)
        ]
    },
    {
        "name": "Frozen Mountains",
        "goal": 9,
        "world": 2800,
        "speed": 6,
        "gravity": 0.78,
        "jump": -14,
        "platforms": [
            (0, 530, 280, 70),
            (360, 460, 220, 140),
            (650, 390, 210, 210),
            (940, 470, 200, 130),
            (1220, 390, 220, 210),
            (1520, 450, 210, 150),
            (1810, 370, 220, 230),
            (2110, 460, 250, 140),
            (2450, 520, 350, 80)
        ],
        "coins": [
            (100, 480), (420, 410), (700, 340),
            (990, 420), (1270, 340), (1570, 400),
            (1860, 320), (2200, 410), (2600, 470)
        ],
        "hazards": [
            (240, 510, 40, 20),
            (570, 440, 40, 20),
            (1120, 450, 40, 20),
            (1740, 350, 40, 20),
            (2350, 440, 40, 20)
        ]
    },
    {
        "name": "Dragon's Kingdom",
        "goal": 12,
        "world": 3200,
        "speed": 6.5,
        "gravity": 0.82,
        "jump": -15,
        "platforms": [
            (0, 530, 250, 70),
            (320, 450, 190, 150),
            (580, 380, 190, 220),
            (850, 470, 190, 130),
            (1120, 370, 200, 230),
            (1400, 450, 200, 150),
            (1680, 350, 200, 250),
            (1960, 440, 200, 160),
            (2240, 360, 200, 240),
            (2520, 450, 200, 150),
            (2800, 510, 400, 90)
        ],
        "coins": [
            (80, 480), (370, 400), (620, 330),
            (890, 420), (1160, 320), (1440, 400),
            (1720, 300), (2000, 390), (2280, 310),
            (2560, 400), (2850, 460), (3050, 460)
        ],
        "hazards": [
            (220, 510, 45, 20),
            (500, 430, 40, 20),
            (770, 360, 40, 20),
            (1040, 450, 40, 20),
            (1320, 350, 40, 20),
            (1600, 430, 40, 20),
            (1880, 330, 40, 20),
            (2160, 420, 40, 20),
            (2440, 340, 40, 20),
            (2720, 430, 40, 20)
        ]
    }
]

# ==========================================
# GAME VARIABLES
# ==========================================

level_number = 0
world_width = 2200
level_goal = 5
level_name = ""

platforms = []
coins = []
hazards = []

player = pygame.Rect(100, 450, 48, 65)

player_speed = 5
gravity = 0.65
jump_power = -13
velocity_y = 0
jumps = 0
max_jumps = 2

camera_x = 0
facing_right = True
is_moving = False

current_character = "LUNA"

health = 5
score = 0
level_coins = 0

magic_energy = 100
flight_energy = 100
is_flying = False

game_over = False
victory = False
paused = False
level_up = False
level_up_timer = 0
hazard_cooldown = 0

# ==========================================
# LOAD A LEVEL
# ==========================================

def load_level(number):
    global world_width, level_goal, level_name
    global platforms, coins, hazards
    global player, velocity_y, jumps, camera_x
    global level_coins, level_up, is_flying
    global player_speed, gravity, jump_power

    data = LEVELS[number]

    level_name = data["name"]
    level_goal = data["goal"]
    world_width = data["world"]

    player_speed = data["speed"]
    gravity = data["gravity"]
    jump_power = data["jump"]

    platforms = [
        pygame.Rect(x, y, w, h)
        for x, y, w, h in data["platforms"]
    ]

    coins = [
        pygame.Rect(x, y, 22, 22)
        for x, y in data["coins"]
    ]

    hazards = [
        pygame.Rect(x, y, w, h)
        for x, y, w, h in data["hazards"]
    ]

    player = pygame.Rect(100, 450, 48, 65)

    velocity_y = 0
    jumps = 0
    camera_x = 0
    level_coins = 0
    level_up = False
    is_flying = False


# ==========================================
# RESET GAME
# ==========================================

def reset_game():
    global level_number, health, score
    global magic_energy, flight_energy
    global current_character
    global game_over, victory, paused
    global facing_right, is_moving, hazard_cooldown

    level_number = 0
    health = 5
    score = 0

    magic_energy = 100
    flight_energy = 100

    current_character = "LUNA"

    game_over = False
    victory = False
    paused = False

    facing_right = True
    is_moving = False
    hazard_cooldown = 0

    load_level(level_number)


# ==========================================
# LEVEL UP
# ==========================================

def next_level():
    global level_number, victory, health
    global magic_energy, flight_energy
    global level_up, level_up_timer

    if level_number < len(LEVELS) - 1:
        level_number += 1

        health = min(5, health + 1)
        magic_energy = 100
        flight_energy = 100

        load_level(level_number)

        level_up = True
        level_up_timer = pygame.time.get_ticks()

    else:
        victory = True


# ==========================================
# BACKGROUND
# ==========================================

def draw_background():
    if bg_img:
        bg_x = -(int(camera_x * 0.25) % bg_width)

        screen.blit(bg_img, (bg_x, 0))
        screen.blit(bg_img, (bg_x + bg_width, 0))

        if bg_x + bg_width < WIDTH:
            screen.blit(bg_img, (bg_x + bg_width * 2, 0))
    else:
        screen.fill((35, 30, 75))


# ==========================================
# DRAW PLATFORMS
# ==========================================

def draw_platforms():
    for platform in platforms:
        x = platform.x - camera_x

        pygame.draw.rect(
            screen,
            (45, 95, 65),
            (x, platform.y, platform.width, platform.height),
            border_radius=10
        )

        pygame.draw.rect(
            screen,
            (100, 180, 110),
            (x, platform.y, platform.width, 12),
            border_radius=6
        )


# ==========================================
# DRAW COINS
# ==========================================

def draw_coins():
    for coin in coins:
        x = coin.x - camera_x

        pygame.draw.circle(
            screen, GOLD,
            (x + 11, coin.y + 11), 12
        )

        pygame.draw.circle(
            screen, WHITE,
            (x + 11, coin.y + 11), 5
        )


# ==========================================
# DRAW HAZARDS
# ==========================================

def draw_hazards():
    for hazard in hazards:
        x = hazard.x - camera_x

        points = [
            (x, hazard.bottom),
            (x + hazard.width // 2, hazard.top),
            (x + hazard.width, hazard.bottom)
        ]

        pygame.draw.polygon(screen, RED, points)


# ==========================================
# DRAW LUNA
# ==========================================

def draw_luna(x, y):
    t = pygame.time.get_ticks()

    bob = math.sin(t * 0.015) * 4 if is_moving else 0

    pygame.draw.ellipse(
        screen, (30, 25, 45),
        (x - 55, y + 58, 120, 17)
    )

    if luna_img:
        image = luna_img

        if is_moving:
            image = pygame.transform.rotate(
                image, math.sin(t * 0.02) * 4
            )

        if not facing_right:
            image = pygame.transform.flip(image, True, False)

        rect = image.get_rect(
            center=(x, y + 15 + int(bob))
        )

        screen.blit(image, rect)

    else:
        pygame.draw.ellipse(
            screen, WHITE, (x - 45, y - 5, 85, 48)
        )

        pygame.draw.circle(
            screen, WHITE, (x + 35, y - 15), 23
        )

        pygame.draw.polygon(
            screen, GOLD,
            [(x + 35, y - 35),
             (x + 45, y - 70),
             (x + 49, y - 32)]
        )

        for i, color in enumerate([
            (255, 140, 200),
            (170, 130, 255),
            (100, 210, 255)
        ]):
            pygame.draw.circle(
                screen, color,
                (x + 15 - i * 7, y - 15 + i * 5), 13
            )

        for leg_x in [-25, 5, 25]:
            pygame.draw.line(
                screen, WHITE,
                (x + leg_x, y + 28),
                (x + leg_x - 4, y + 60), 7
            )


# ==========================================
# DRAW STELLA
# ==========================================

def draw_stella(x, y):
    t = pygame.time.get_ticks()
    wing_move = math.sin(t * 0.015) * 12

    pygame.draw.ellipse(
        screen, (30, 25, 45),
        (x - 55, y + 58, 120, 17)
    )

    if stella_img:
        image = stella_img

        if not facing_right:
            image = pygame.transform.flip(image, True, False)

        rect = image.get_rect(center=(x, y + 10))
        screen.blit(image, rect)

    else:
        pygame.draw.ellipse(
            screen, WHITE, (x - 45, y - 5, 85, 48)
        )

        pygame.draw.circle(
            screen, WHITE, (x + 35, y - 15), 22
        )

        pygame.draw.ellipse(
            screen, (220, 225, 255),
            (x - 25, y - 35 - wing_move, 65, 45)
        )

        pygame.draw.ellipse(
            screen, (150, 160, 255),
            (x - 15, y - 40 - wing_move, 45, 25)
        )

        pygame.draw.circle(
            screen, PURPLE, (x + 18, y - 28), 15
        )

        pygame.draw.circle(
            screen, BLUE, (x + 35, y - 25), 11
        )

        for leg_x in [-25, 5, 25]:
            pygame.draw.line(
                screen, WHITE,
                (x + leg_x, y + 28),
                (x + leg_x - 4, y + 60), 7
            )


# ==========================================
# UI
# ==========================================

def draw_bar(x, y, width, value, color):
    pygame.draw.rect(
        screen, (60, 55, 80),
        (x, y, width, 13), border_radius=6
    )

    pygame.draw.rect(
        screen, color,
        (x, y, int(width * max(0, value) / 100), 13),
        border_radius=6
    )


def draw_ui():
    draw_text("MYSTIC QUEST", 20, 12, GOLD)

    draw_text(
        f"LEVEL {level_number + 1}: {level_name}",
        20, 50
    )

    draw_text(
        f"Coins: {level_coins}/{level_goal}",
        20, 85
    )

    draw_text(f"Total Score: {score}", 20, 120)
    draw_text(f"Health: {health}/5", 20, 155)

    draw_text("Magic", 790, 15)
    draw_bar(790, 43, 170, magic_energy, PURPLE)

    draw_text("Flight", 790, 70)
    draw_bar(790, 98, 170, flight_energy, BLUE)

    draw_text(
        "A/D: Move   UP / SPACE: Jump   Q: Switch",
        220, 555, WHITE, small_font
    )

    draw_text(
        "E: Power   ESC: Pause",
        365, 578, GOLD, small_font
    )


def draw_text(text, x, y, color=WHITE, font_type=None):
    if font_type is None:
        font_type = font

    image = font_type.render(text, True, color)
    screen.blit(image, (x, y))


# ==========================================
# MAIN GAME
# ==========================================

async def main():
    global velocity_y, jumps, camera_x
    global facing_right, is_moving
    global health, score, level_coins
    global magic_energy, flight_energy
    global current_character, is_flying
    global game_over, victory, paused
    global level_up, hazard_cooldown

    reset_game()
    running = True

    while running:
        clock.tick(FPS)
        current_time = pygame.time.get_ticks()

        # ----------------------------------
        # EVENTS
        # ----------------------------------

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    if not game_over and not victory:
                        paused = not paused

                if event.key == pygame.K_r and (game_over or victory):
                    reset_game()

                if not game_over and not victory and not paused and not level_up:

                    # UP ARROW OR SPACEBAR TO JUMP
                    if event.key in (pygame.K_UP, pygame.K_SPACE):
                        if jumps < max_jumps:
                            velocity_y = jump_power
                            jumps += 1

                    # SWITCH CHARACTERS
                    if event.key == pygame.K_q:
                        if current_character == "LUNA":
                            current_character = "STELLA"
                        else:
                            current_character = "LUNA"

                        is_flying = False

                    # SPECIAL POWER
                    if event.key == pygame.K_e:

                        if current_character == "LUNA":
                            if magic_energy >= 25 and health < 5:
                                health += 1
                                magic_energy -= 25

                        elif current_character == "STELLA":
                            if flight_energy > 0:
                                is_flying = True

        keys = pygame.key.get_pressed()

        # ----------------------------------
        # LEVEL UP SCREEN
        # ----------------------------------

        if level_up:
            if current_time - level_up_timer > 1800:
                level_up = False

        # ----------------------------------
        # GAME MOVEMENT
        # ----------------------------------

        if not game_over and not victory and not paused and not level_up:

            is_moving = False

            if keys[pygame.K_a] or keys[pygame.K_LEFT]:
                player.x -= player_speed
                facing_right = False
                is_moving = True

            if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                player.x += player_speed
                facing_right = True
                is_moving = True

            player.x = max(0, min(player.x, world_width - player.width))

            # STELLA FLIGHT
            if (
                current_character == "STELLA"
                and keys[pygame.K_e]
                and flight_energy > 0
            ):
                is_flying = True
                velocity_y = -3
                flight_energy = max(0, flight_energy - 0.8)

            else:
                is_flying = False
                velocity_y += gravity

            if not keys[pygame.K_e]:
                flight_energy = min(100, flight_energy + 0.15)

            magic_energy = min(100, magic_energy + 0.1)

            # APPLY GRAVITY
            player.y += int(velocity_y)

            # PLATFORM COLLISIONS
            for platform in platforms:
                if player.colliderect(platform):
                    if velocity_y > 0 and player.bottom - velocity_y <= platform.top + 5:
                        player.bottom = platform.top
                        velocity_y = 0
                        jumps = 0

            # COLLECT COINS
            for coin in coins[:]:
                if player.colliderect(coin):
                    coins.remove(coin)
                    score += 10
                    level_coins += 1

            # LEVEL PROGRESSION
            if level_coins >= level_goal:
                next_level()

            # HAZARD COLLISIONS
            if current_time > hazard_cooldown:
                for hazard in hazards:
                    if player.colliderect(hazard):
                        health -= 1
                        hazard_cooldown = current_time + 1200

                        player.x = max(0, player.x - 100)
                        player.y = 350
                        velocity_y = 0
                        jumps = 0

                        break

            # FALLING
            if player.y > HEIGHT + 100:
                health -= 1
                player.x = max(0, player.x - 150)
                player.y = 350
                velocity_y = 0
                jumps = 0

            if health <= 0:
                game_over = True

            # CAMERA
            camera_x = player.x - WIDTH // 2
            camera_x = max(0, min(camera_x, world_width - WIDTH))

        # ----------------------------------
        # DRAW WORLD
        # ----------------------------------

        draw_background()
        draw_platforms()
        draw_coins()
        draw_hazards()

        draw_x = player.x - camera_x
        draw_y = player.y

        # Character drawing
        if current_character == "LUNA":
            draw_luna(draw_x + 24, draw_y)
        else:
            draw_stella(draw_x + 24, draw_y)

        # Flash after hazard damage
        if current_time < hazard_cooldown:
            if current_time // 100 % 2 == 0:
                pygame.draw.rect(
                    screen, RED,
                    (draw_x, draw_y, 48, 65), 2
                )

        draw_ui()

        # ----------------------------------
        # LEVEL UP MESSAGE
        # ----------------------------------

        if level_up:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(190)
            overlay.fill(DARK)
            screen.blit(overlay, (0, 0))

            draw_text(
                "LEVEL UP!",
                WIDTH // 2 - 130, 220, GOLD, big_font
            )

            draw_text(
                f"Welcome to {level_name}!",
                WIDTH // 2 - 175, 300
            )

            draw_text(
                "Your next adventure begins!",
                WIDTH // 2 - 160, 350
            )

        # ----------------------------------
        # PAUSE
        # ----------------------------------

        if paused:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(190)
            overlay.fill(DARK)
            screen.blit(overlay, (0, 0))

            draw_text(
                "PAUSED",
                WIDTH // 2 - 110, 240, GOLD, big_font
            )

            draw_text(
                "Press ESC to continue",
                WIDTH // 2 - 120, 320
            )

        # ----------------------------------
        # GAME OVER
        # ----------------------------------

        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(190)
            overlay.fill(DARK)
            screen.blit(overlay, (0, 0))

            draw_text(
                "GAME OVER",
                WIDTH // 2 - 170, 220, RED, big_font
            )

            draw_text(
                f"Final Score: {score}",
                WIDTH // 2 - 100, 310
            )

            draw_text(
                "Press R to restart",
                WIDTH // 2 - 115, 370
            )

        # ----------------------------------
        # FINAL VICTORY
        # ----------------------------------

        if victory:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(190)
            overlay.fill(DARK)
            screen.blit(overlay, (0, 0))

            draw_text(
                "KINGDOM SAVED!",
                WIDTH // 2 - 240, 220, GOLD, big_font
            )

            draw_text(
                f"Final Score: {score}",
                WIDTH // 2 - 100, 310
            )

            draw_text(
                "You are the heroes of the kingdom!",
                WIDTH // 2 - 200, 350
            )

            draw_text(
                "Press R to play again",
                WIDTH // 2 - 120, 410
            )

        pygame.display.flip()
        await asyncio.sleep(0)

    pygame.quit()


asyncio.run(main())
