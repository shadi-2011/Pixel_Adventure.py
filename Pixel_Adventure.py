
import pygame
import random
import math
from array import array

pygame.init()

# -------------------------
# WINDOW
# -------------------------

WIDTH = 800
HEIGHT = 600

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("PIXEL QUEST")

clock = pygame.time.Clock()

# -------------------------
# COLORS
# -------------------------

BLACK = (15, 15, 25)
WHITE = (255, 255, 255)
RED = (255, 50, 50)
YELLOW = (255, 220, 0)
BLUE = (50, 150, 255)
GREEN = (50, 220, 100)
GRAY = (100, 100, 120)

# -------------------------
# FONTS
# -------------------------

font = pygame.font.SysFont("arial", 30, bold=True)
small_font = pygame.font.SysFont("arial", 22)
big_font = pygame.font.SysFont("arial", 60, bold=True)

# -------------------------
# SOUND GENERATOR
# -------------------------

music_sound = None
coin_sound = None
music_on = False

def create_tone(frequencies, duration, volume=0.15):
    sample_rate = 22050
    samples = array("h")

    for frequency in frequencies:
        count = int(sample_rate * duration)

        for i in range(count):
            fade_in = min(1, i / (sample_rate * 0.02))
            fade_out = min(1, (count - i) / (sample_rate * 0.04))
            envelope = min(fade_in, fade_out)

            value = math.sin(2 * math.pi * frequency * i / sample_rate)
            samples.append(int(32767 * volume * envelope * value))

    return pygame.mixer.Sound(buffer=samples.tobytes())


try:
    if not pygame.mixer.get_init():
        pygame.mixer.init()

    music_sound = create_tone(
        [262, 330, 392, 330, 294, 349, 440, 349],
        0.25,
        0.10
    )

    coin_sound = create_tone([660, 880], 0.10, 0.20)

    music_sound.play(loops=-1)
    music_on = True

except pygame.error:
    print("Sound is unavailable. The game will run without sound.")

# -------------------------
# PLAYER
# -------------------------

player = pygame.Rect(100, 100, 40, 40)
player_speed = 5

# -------------------------
# ENEMY
# -------------------------

enemy = pygame.Rect(400, 300, 45, 45)
enemy_direction = 1

# -------------------------
# COIN
# -------------------------

coin = pygame.Rect(
    random.randint(50, WIDTH - 70),
    random.randint(100, HEIGHT - 70),
    25,
    25
)

# -------------------------
# GAME SETTINGS
# -------------------------

score = 0
best_score = 0
lives = 3
level = 1

running = True
game_over = False

last_hit_time = -2000
hit_cooldown = 1000

# Background stars
random.seed(10)

stars = []

for i in range(60):
    stars.append((
        random.randint(0, WIDTH),
        random.randint(0, HEIGHT)
    ))

# -------------------------
# GAME LOOP
# -------------------------

while running:

    clock.tick(60)

    # ---------------------
    # EVENTS
    # ---------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_m and music_sound:
                if music_on:
                    music_sound.stop()
                    music_on = False
                else:
                    music_sound.play(loops=-1)
                    music_on = True

            if event.key == pygame.K_r and game_over:

                player.x = 100
                player.y = 100

                enemy.x = 400
                enemy.y = 300

                score = 0
                lives = 3
                level = 1

                enemy_direction = 1
                last_hit_time = -2000

                game_over = False

    # ---------------------
    # PLAYER MOVEMENT
    # ---------------------

    if not game_over:

        keys = pygame.key.get_pressed()

        if keys[pygame.K_RIGHT]:
            player.x += player_speed

        if keys[pygame.K_LEFT]:
            player.x -= player_speed

        if keys[pygame.K_UP]:
            player.y -= player_speed

        if keys[pygame.K_DOWN]:
            player.y += player_speed

        # Keep player inside window

        player.clamp_ip(screen.get_rect())

        # -----------------
        # ENEMY MOVEMENT
        # -----------------

        enemy_speed = 3 + (level - 1) * 0.7

        enemy.x += enemy_speed * enemy_direction

        if enemy.right >= WIDTH:
            enemy.right = WIDTH
            enemy_direction = -1

        if enemy.left <= 0:
            enemy.left = 0
            enemy_direction = 1

        # -----------------
        # COLLECT COIN
        # -----------------

        if player.colliderect(coin):

            score += 1
            best_score = max(best_score, score)

            if coin_sound:
                coin_sound.play()

            coin.x = random.randint(30, WIDTH - 50)
            coin.y = random.randint(100, HEIGHT - 50)

            level = score // 5 + 1

        # -----------------
        # ENEMY COLLISION
        # -----------------

        current_time = pygame.time.get_ticks()

        if (
            player.colliderect(enemy)
            and current_time - last_hit_time > hit_cooldown
        ):

            lives -= 1
            last_hit_time = current_time

            player.x = 100
            player.y = 100

            if lives <= 0:
                game_over = True

    # -------------------------
    # DRAW BACKGROUND
    # -------------------------

    screen.fill(BLACK)

    for star in stars:
        pygame.draw.circle(screen, GRAY, star, 2)

    # -------------------------
    # DRAW COIN
    # -------------------------

    pygame.draw.circle(
        screen,
        YELLOW,
        coin.center,
        14
    )

    pygame.draw.circle(
        screen,
        WHITE,
        coin.center,
        14,
        2
    )

    # -------------------------
    # DRAW ENEMY
    # -------------------------

    pygame.draw.rect(
        screen,
        GREEN,
        enemy,
        border_radius=8
    )

    # Enemy eyes
    pygame.draw.circle(
        screen,
        WHITE,
        (enemy.x + 12, enemy.y + 13),
        5
    )

    pygame.draw.circle(
        screen,
        WHITE,
        (enemy.x + 32, enemy.y + 13),
        5
    )

    # -------------------------
    # DRAW PLAYER
    # -------------------------

    # Blink while protected after a hit
    show_player = (
        pygame.time.get_ticks() - last_hit_time > 1000
        or (pygame.time.get_ticks() // 150) % 2 == 0
    )

    if show_player and not game_over:

        pygame.draw.rect(
            screen,
            RED,
            player,
            border_radius=8
        )

        pygame.draw.circle(
            screen,
            WHITE,
            (player.x + 12, player.y + 13),
            5
        )

        pygame.draw.circle(
            screen,
            WHITE,
            (player.x + 28, player.y + 13),
            5
        )

    # -------------------------
    # GAME INFORMATION
    # -------------------------

    score_text = font.render(
        f"Score: {score}",
        True,
        WHITE
    )

    level_text = font.render(
        f"Level: {level}",
        True,
        YELLOW
    )

    lives_text = font.render(
        f"Lives: {lives}",
        True,
        RED
    )

    best_text = small_font.render(
        f"Best: {best_score}",
        True,
        WHITE
    )

    screen.blit(score_text, (20, 15))
    screen.blit(level_text, (320, 15))
    screen.blit(lives_text, (650, 15))
    screen.blit(best_text, (20, 55))

    music_text = small_font.render(
        "Music: ON (M)" if music_on else "Music: OFF (M)",
        True,
        WHITE
    )

    screen.blit(music_text, (630, 55))

    # -------------------------
    # GAME OVER SCREEN
    # -------------------------

    if game_over:

        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(190)
        overlay.fill(BLACK)

        screen.blit(overlay, (0, 0))

        game_over_text = big_font.render(
            "GAME OVER",
            True,
            RED
        )

        final_score = font.render(
            f"Your Score: {score}",
            True,
            WHITE
        )

        restart_text = small_font.render(
            "Press R to play again",
            True,
            YELLOW
        )

        screen.blit(
            game_over_text,
            game_over_text.get_rect(center=(WIDTH // 2, 240))
        )

        screen.blit(
            final_score,
            final_score.get_rect(center=(WIDTH // 2, 320))
        )

        screen.blit(
            restart_text,
            restart_text.get_rect(center=(WIDTH // 2, 390))
        )

    # -------------------------
    # UPDATE SCREEN
    # -------------------------

    pygame.display.flip()

# -------------------------
# QUIT
# -------------------------

pygame.quit()
