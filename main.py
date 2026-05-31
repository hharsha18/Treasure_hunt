import pygame
import random
import heapq
import sys
import os

# Resolve paths for local files and PyInstaller bundles
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = os.path.abspath(os.path.dirname(__file__))
    return os.path.join(base_path, relative_path)

# Initialize pygame
pygame.init()

# Initialize audio safely (some environments may not support audio)
audio_enabled = True
try:
    pygame.mixer.init()
except pygame.error:
    audio_enabled = False

# Screen settings
WIDTH = 800
HEIGHT = 640

ROWS = 10
COLS = 10
CELL_SIZE = 64

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AI Treasure Hunt")

clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK = (20, 20, 20)
GRID = (40, 40, 40)
RED = (255, 0, 0)

# Load images
player_img = pygame.image.load(resource_path("assets/player.png"))
wall_img = pygame.image.load(resource_path("assets/wall.png"))
treasure_img = pygame.image.load(resource_path("assets/treasure.png"))
ground_img = pygame.image.load(resource_path("assets/ground.png"))
monster_img = pygame.image.load(resource_path("assets/monster.png"))

# Resize images
player_img = pygame.transform.scale(player_img, (CELL_SIZE, CELL_SIZE))
wall_img = pygame.transform.scale(wall_img, (CELL_SIZE, CELL_SIZE))
treasure_img = pygame.transform.scale(treasure_img, (CELL_SIZE, CELL_SIZE))
ground_img = pygame.transform.scale(ground_img, (CELL_SIZE, CELL_SIZE))
monster_img = pygame.transform.scale(monster_img, (CELL_SIZE, CELL_SIZE))

# Load sounds
wall_sound = None
trap_sound = None
if audio_enabled:
    try:
        wall_sound = pygame.mixer.Sound(resource_path("assets/wall.wav"))
        trap_sound = pygame.mixer.Sound(resource_path("assets/trap.wav"))
    except pygame.error:
        wall_sound = None
        trap_sound = None

# Grid values
EMPTY = 0
WALL = 1
TRAP = 2
TREASURE = 3

# Create grid
grid = [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]

# Add walls
for _ in range(20):

    x = random.randint(0, ROWS - 1)
    y = random.randint(0, COLS - 1)

    if (x, y) != (0, 0):
        grid[x][y] = WALL

# Add traps
for _ in range(10):

    x = random.randint(0, ROWS - 1)
    y = random.randint(0, COLS - 1)

    if grid[x][y] == EMPTY and (x, y) != (0, 0):
        grid[x][y] = TRAP

# Random treasure location
while True:

    treasure_x = random.randint(0, ROWS - 1)
    treasure_y = random.randint(0, COLS - 1)

    if (
        grid[treasure_x][treasure_y] == EMPTY
        and (treasure_x, treasure_y) != (0, 0)
    ):

        grid[treasure_x][treasure_y] = TREASURE
        break

# Player position
player_x = 0
player_y = 0

# Monster position
monster_x = ROWS - 1
monster_y = 0

# Score and health
score = 100
health = 100

# Font
font = pygame.font.SysFont(None, 36)

# AI path
ai_path = []

# Visibility radius
VISION_RADIUS = 1

# Restart game
def restart_game():

    python = sys.executable

    os.execl(python, python, *sys.argv)

# Draw retry and exit buttons
def draw_buttons():

    retry_button = pygame.Rect(250, 500, 120, 50)

    exit_button = pygame.Rect(420, 500, 120, 50)

    pygame.draw.rect(screen, (0, 180, 0), retry_button)

    pygame.draw.rect(screen, (180, 0, 0), exit_button)

    retry_text = font.render("Retry", True, WHITE)

    exit_text = font.render("Exit", True, WHITE)

    screen.blit(retry_text, (275, 510))

    screen.blit(exit_text, (455, 510))

    return retry_button, exit_button

# End screen
def end_screen(message, color):

    screen.fill(BLACK)

    text = font.render(message, True, color)

    screen.blit(text, (180, 300))

    retry_button, exit_button = draw_buttons()

    pygame.display.update()

    waiting = True

    while waiting:

        for e in pygame.event.get():

            if e.type == pygame.QUIT:

                pygame.quit()
                sys.exit()

            if e.type == pygame.MOUSEBUTTONDOWN:

                mouse_pos = pygame.mouse.get_pos()

                # Retry
                if retry_button.collidepoint(mouse_pos):

                    restart_game()

                # Exit
                if exit_button.collidepoint(mouse_pos):

                    pygame.quit()
                    sys.exit()

# Heuristic function
def heuristic(a, b):

    return abs(a[0] - b[0]) + abs(a[1] - b[1])

# A* Algorithm
def astar(grid, start, goal):

    open_set = []

    heapq.heappush(open_set, (0, start))

    came_from = {}

    g_score = {start: 0}

    f_score = {
        start: heuristic(start, goal)
    }

    while open_set:

        current = heapq.heappop(open_set)[1]

        if current == goal:

            path = []

            while current in came_from:

                path.append(current)

                current = came_from[current]

            path.reverse()

            return path

        neighbors = [
            (current[0] + 1, current[1]),
            (current[0] - 1, current[1]),
            (current[0], current[1] + 1),
            (current[0], current[1] - 1)
        ]

        for neighbor in neighbors:

            row, col = neighbor

            if 0 <= row < ROWS and 0 <= col < COLS:

                if grid[row][col] == WALL:
                    continue

                move_cost = 5 if grid[row][col] == TRAP else 1

                tentative_g_score = (
                    g_score[current] + move_cost
                )

                if (
                    neighbor not in g_score
                    or tentative_g_score < g_score[neighbor]
                ):

                    came_from[neighbor] = current

                    g_score[neighbor] = tentative_g_score

                    f_score[neighbor] = (
                        tentative_g_score
                        + heuristic(neighbor, goal)
                    )

                    heapq.heappush(
                        open_set,
                        (f_score[neighbor], neighbor)
                    )

    return []

# Monster movement
def move_monster():

    global monster_x, monster_y

    directions = [
        (1, 0),
        (-1, 0),
        (0, 1),
        (0, -1)
    ]

    random.shuffle(directions)

    for dx, dy in directions:

        new_x = monster_x + dx
        new_y = monster_y + dy

        if 0 <= new_x < ROWS and 0 <= new_y < COLS:

            if grid[new_x][new_y] != WALL:

                monster_x = new_x
                monster_y = new_y
                break

# Game loop
running = True

while running:

    clock.tick(60)

    screen.fill(BLACK)

    # Draw map with limited visibility
    for row in range(ROWS):
        for col in range(COLS):

            x = col * CELL_SIZE
            y = row * CELL_SIZE

            distance = max(
                abs(row - player_x),
                abs(col - player_y)
            )

            if distance <= VISION_RADIUS:

                screen.blit(ground_img, (x, y))

                if grid[row][col] == WALL:
                    screen.blit(wall_img, (x, y))

                elif grid[row][col] == TREASURE:
                    screen.blit(treasure_img, (x, y))

            else:

                pygame.draw.rect(
                    screen,
                    DARK,
                    (x, y, CELL_SIZE, CELL_SIZE)
                )

                pygame.draw.rect(
                    screen,
                    GRID,
                    (x, y, CELL_SIZE, CELL_SIZE),
                    1
                )

    # Draw player
    screen.blit(
        player_img,
        (player_y * CELL_SIZE, player_x * CELL_SIZE)
    )

    # Draw monster
    screen.blit(
        monster_img,
        (monster_y * CELL_SIZE, monster_x * CELL_SIZE)
    )

    # Score
    score_text = font.render(
        f"Score: {score}",
        True,
        WHITE
    )

    screen.blit(score_text, (620, 10))

    # Health
    health_text = font.render(
        f"Health: {health}",
        True,
        WHITE
    )

    screen.blit(health_text, (620, 50))

    # Instructions
    info_text = font.render(
        "SPACE = AI Solve",
        True,
        WHITE
    )

    screen.blit(info_text, (500, 100))

    # Events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False

        if event.type == pygame.KEYDOWN:

            # AI Solve
            if event.key == pygame.K_SPACE:

                start = (player_x, player_y)

                goal = (treasure_x, treasure_y)

                ai_path = astar(grid, start, goal)

            new_x = player_x
            new_y = player_y

            # Movement
            if event.key == pygame.K_UP:
                new_x -= 1

            elif event.key == pygame.K_DOWN:
                new_x += 1

            elif event.key == pygame.K_LEFT:
                new_y -= 1

            elif event.key == pygame.K_RIGHT:
                new_y += 1

            # Boundary check
            if 0 <= new_x < ROWS and 0 <= new_y < COLS:

                # Wall collision
                if grid[new_x][new_y] == WALL:
                    if wall_sound:
                        wall_sound.play()
                else:

                    player_x = new_x
                    player_y = new_y

                    # Trap collision
                    if grid[player_x][player_y] == TRAP:
                        if trap_sound:
                            trap_sound.play()
                        score -= 10
                        health -= 20

                    # Treasure reached
                    if grid[player_x][player_y] == TREASURE:

                        end_screen(
                            "YOU FOUND THE TREASURE!",
                            WHITE
                        )

            # Move monster
            move_monster()

    # AI movement
    if ai_path:

        next_move = ai_path.pop(0)

        player_x, player_y = next_move

        move_monster()

        # Trap hit
        if grid[player_x][player_y] == TRAP:
            if trap_sound:
                trap_sound.play()
            score -= 10
            health -= 20

        # Treasure reached
        if grid[player_x][player_y] == TREASURE:

            end_screen(
                "AI FOUND THE TREASURE!",
                WHITE
            )

        pygame.time.delay(150)

    # Monster catches player
    if player_x == monster_x and player_y == monster_y:

        end_screen(
            "MONSTER CAUGHT YOU!",
            RED
        )

    # Health game over
    if health <= 0:

        end_screen(
            "GAME OVER!",
            RED
        )

    pygame.display.update()

pygame.quit()