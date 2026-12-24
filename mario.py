import os
import sys
import pygame

pygame.init()


WIDTH, HEIGHT = 960, 540
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Mario Adventure")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 34)


MARIO_FILE = "mario.png"
BACKGROUND_FILE = "background.png"


def load_picture(filename):
    if not os.path.isfile(filename):
        raise FileNotFoundError(
            f"Could not find '{filename}'. Put it in the same folder as this .py file."
        )
    return pygame.image.load(filename).convert_alpha()


try:
    mario_image = load_picture(MARIO_FILE)
    background_image = pygame.image.load(BACKGROUND_FILE).convert()
except (pygame.error, FileNotFoundError) as error:
    print(error)
    pygame.quit()
    sys.exit(1)
MARIO_HEIGHT = 64
ratio = MARIO_HEIGHT / mario_image.get_height()
mario_image = pygame.transform.smoothscale(
    mario_image,
    (round(mario_image.get_width() * ratio), MARIO_HEIGHT),
)


background_image = pygame.transform.smoothscale(background_image, (WIDTH, HEIGHT))


WORLD_WIDTH = 2200
FLOOR_Y = 455
platforms = [
    pygame.Rect(360, 365, 170, 24),
    pygame.Rect(700, 315, 170, 24),
    pygame.Rect(1080, 375, 170, 24),
    pygame.Rect(1450, 320, 170, 24),
]

player = pygame.Rect(90, FLOOR_Y - mario_image.get_height(), mario_image.get_width(), mario_image.get_height())
speed = 5
velocity_y = 0.0
gravity = 0.7
jump_power = -14
on_ground = False
camera_x = 0
won = False


coins = [pygame.Rect(x, y, 24, 24) for x, y in [(410, 325), (750, 275), (1130, 335), (1500, 280), (1800, 405)]]


flag = pygame.Rect(WORLD_WIDTH - 100, FLOOR_Y - 100, 18, 100)

running = True
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w) and on_ground:
                velocity_y = jump_power
                on_ground = False

    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        player.x -= speed
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        player.x += speed
    player.x = max(0, min(WORLD_WIDTH - player.width, player.x))

    
    previous_bottom = player.bottom
    velocity_y += gravity
    player.y += round(velocity_y)
    on_ground = False

    if velocity_y >= 0:
        if previous_bottom <= FLOOR_Y and player.bottom >= FLOOR_Y:
            player.bottom = FLOOR_Y
            velocity_y = 0
            on_ground = True
        for platform in platforms:
            if player.colliderect(platform) and previous_bottom <= platform.top + 8:
                player.bottom = platform.top
                velocity_y = 0
                on_ground = True

    
    if player.top > HEIGHT + 200:
        player.x = 90
        player.bottom = FLOOR_Y
        velocity_y = 0

    
    for coin in coins[:]:
        if player.colliderect(coin):
            coins.remove(coin)

    if player.colliderect(flag):
        won = True

    
    camera_x = max(0, min(player.centerx - WIDTH // 2, WORLD_WIDTH - WIDTH))

   
    screen.fill((100, 180, 255))
    for x in range(0, WORLD_WIDTH, WIDTH):
        screen.blit(background_image, (x - camera_x, 0))

    
    for platform in platforms:
        shown = platform.move(-camera_x, 0)
        pygame.draw.rect(screen, (145, 85, 40), shown)
        pygame.draw.rect(screen, (70, 180, 65), (shown.x, shown.y - 7, shown.width, 8))

    
    for coin in coins:
        cx = coin.centerx - camera_x
        pygame.draw.circle(screen, (255, 205, 25), (cx, coin.centery), 12)
        coin=pygame.draw.circle(screen, (255, 245, 125), (cx - 3, coin.centery - 3), 4)

    flag_screen = flag.move(-camera_x, 0)
    pygame.draw.rect(screen, (245, 245, 245), flag_screen)
    pygame.draw.polygon(screen, (40, 190, 80), [
        (flag_screen.right, flag_screen.top),
        (flag_screen.right + 45, flag_screen.top + 16),
        (flag_screen.right, flag_screen.top + 32),
    ])

    # Draw Mario's picture. The image is scaled to fit the player's rectangle.
    screen.blit(mario_image, (player.x - camera_x, player.y))

    hud = font.render(f"Coins: {5 - len(coins)}    Move: arrows / A-D    Jump: Space / Up", True, (255, 255, 255))
    screen.blit(hud, (18, 16))

    if won:
        message = font.render("You reached the flag!", True, (255, 255, 255))
        panel = pygame.Rect(WIDTH // 2 - 170, 100, 340, 55)
        pygame.draw.rect(screen, (30, 80, 40), panel, border_radius=10)
        screen.blit(message, (panel.x + 20, panel.y + 13))

    pygame.display.flip()

pygame.quit()
