"""
SNAKE - Jeu complet en Pygame (compatible Desktop ET Navigateur)
=================================================================
Fonctionnalités :
- Menu principal (Jouer / Quitter)
- Snake animé (tête distincte, effet de "pulse" sur la nourriture)
- Sons générés par code (pas besoin de fichiers audio externes)
- Score en temps réel
- Sauvegarde du meilleur score (fichier local en desktop / mémoire en navigateur)
- Écran de Game Over avec meilleur score

Compatibilité web :
Ce fichier utilise asyncio (await asyncio.sleep(0) dans chaque boucle) afin
d'être compilable en WebAssembly avec pygbag : https://github.com/pygame-web/pygbag
Commande de build web :  python -m pygbag main.py

Commandes :
- Flèches directionnelles ou Z/Q/S/D pour déplacer le serpent
- ENTRÉE pour valider dans les menus
- ÉCHAP pour quitter / revenir au menu
"""

import asyncio
import os
import random
import sys

import numpy as np
import pygame

# ----------------------------------------------------------------------
# INITIALISATION
# ----------------------------------------------------------------------
pygame.init()
try:
    pygame.mixer.init(frequency=44100, size=-16, channels=1)
    AUDIO_OK = True
except pygame.error:
    AUDIO_OK = False  # certains environnements navigateur/CI n'ont pas d'audio

CELL_SIZE = 24
GRID_W, GRID_H = 25, 20
WIDTH, HEIGHT = CELL_SIZE * GRID_W, CELL_SIZE * GRID_H + 60
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake - Pygame")
clock = pygame.time.Clock()

BG_COLOR = (18, 22, 28)
GRID_COLOR = (28, 34, 42)
SNAKE_HEAD = (110, 231, 183)
SNAKE_BODY = (56, 161, 133)
FOOD_COLOR = (240, 92, 92)
TEXT_COLOR = (235, 235, 235)
ACCENT = (110, 231, 183)
DIM = (140, 145, 150)

FONT_BIG = pygame.font.SysFont("arial", 56, bold=True)
FONT_MED = pygame.font.SysFont("arial", 30, bold=True)
FONT_SMALL = pygame.font.SysFont("arial", 20)

# Sur navigateur (pygbag), l'écriture de fichiers n'est pas persistante entre
# sessions -> on garde quand même un fallback fichier local pour le desktop.
HIGHSCORE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "highscore.txt")
IS_WEB = sys.platform == "emscripten"

# ----------------------------------------------------------------------
# SONS GÉNÉRÉS PAR CODE
# ----------------------------------------------------------------------
def make_beep(freq=440, duration_ms=100, volume=0.4, wave="square"):
    if not AUDIO_OK:
        return None
    sample_rate = 44100
    n_samples = int(sample_rate * duration_ms / 1000)
    t = np.linspace(0, duration_ms / 1000, n_samples, False)

    if wave == "square":
        tone = np.sign(np.sin(2 * np.pi * freq * t))
    else:
        tone = np.sin(2 * np.pi * freq * t)

    fade = max(1, n_samples // 20)
    envelope = np.ones(n_samples)
    envelope[:fade] = np.linspace(0, 1, fade)
    envelope[-fade:] = np.linspace(1, 0, fade)
    tone = tone * envelope

    audio = (tone * volume * 32767).astype(np.int16)
    try:
        return pygame.sndarray.make_sound(audio)
    except Exception:
        return None


def play_sound(snd):
    if snd is not None:
        try:
            snd.play()
        except Exception:
            pass


SND_EAT = make_beep(freq=880, duration_ms=90, volume=0.35, wave="square")
SND_GAMEOVER = make_beep(freq=140, duration_ms=400, volume=0.35, wave="square")
SND_MOVE_SELECT = make_beep(freq=600, duration_ms=60, volume=0.25, wave="sine")


# ----------------------------------------------------------------------
# SAUVEGARDE DU MEILLEUR SCORE
# ----------------------------------------------------------------------
def load_highscore():
    if IS_WEB:
        return 0  # pas de stockage fichier persistant simple sous navigateur
    try:
        with open(HIGHSCORE_FILE, "r") as f:
            return int(f.read().strip())
    except (FileNotFoundError, ValueError):
        return 0


def save_highscore(score):
    if IS_WEB:
        return
    try:
        with open(HIGHSCORE_FILE, "w") as f:
            f.write(str(score))
    except OSError:
        pass


# ----------------------------------------------------------------------
# CLASSE SNAKE
# ----------------------------------------------------------------------
class Snake:
    def __init__(self):
        cx, cy = GRID_W // 2, GRID_H // 2
        self.body = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.grow_pending = 0

    def set_direction(self, new_dir):
        if (new_dir[0] * -1, new_dir[1] * -1) != self.direction:
            self.next_direction = new_dir

    def move(self):
        self.direction = self.next_direction
        head_x, head_y = self.body[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)
        self.body.insert(0, new_head)
        if self.grow_pending > 0:
            self.grow_pending -= 1
        else:
            self.body.pop()

    def grow(self, amount=1):
        self.grow_pending += amount

    def check_self_collision(self):
        return self.body[0] in self.body[1:]

    def check_wall_collision(self):
        x, y = self.body[0]
        return x < 0 or x >= GRID_W or y < 0 or y >= GRID_H


def spawn_food(snake_body):
    while True:
        pos = (random.randint(0, GRID_W - 1), random.randint(0, GRID_H - 1))
        if pos not in snake_body:
            return pos


# ----------------------------------------------------------------------
# AFFICHAGE
# ----------------------------------------------------------------------
def draw_grid():
    screen.fill(BG_COLOR)
    for x in range(GRID_W):
        for y in range(GRID_H):
            if (x + y) % 2 == 0:
                rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE + 60, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(screen, GRID_COLOR, rect)


def draw_snake(snake):
    for i, (x, y) in enumerate(snake.body):
        rect = pygame.Rect(x * CELL_SIZE + 1, y * CELL_SIZE + 60 + 1, CELL_SIZE - 2, CELL_SIZE - 2)
        color = SNAKE_HEAD if i == 0 else SNAKE_BODY
        radius = 8 if i == 0 else 6
        pygame.draw.rect(screen, color, rect, border_radius=radius)

        if i == 0:
            eye_color = (10, 10, 10)
            dx, dy = snake.direction
            cx, cy = rect.center
            offset = 5
            eye1 = (cx + dx * offset - dy * 4, cy + dy * offset - dx * 4)
            eye2 = (cx + dx * offset + dy * 4, cy + dy * offset + dx * 4)
            pygame.draw.circle(screen, eye_color, eye1, 2)
            pygame.draw.circle(screen, eye_color, eye2, 2)


def draw_food(food_pos, pulse_timer):
    x, y = food_pos
    pulse = 2 * abs(np.sin(pulse_timer * 4))
    size = CELL_SIZE - 6 + pulse
    cx = x * CELL_SIZE + CELL_SIZE // 2
    cy = y * CELL_SIZE + 60 + CELL_SIZE // 2
    pygame.draw.circle(screen, FOOD_COLOR, (cx, cy), size / 2)
    pygame.draw.circle(screen, (255, 180, 180), (cx - 3, cy - 3), size / 6)


def draw_score_bar(score, highscore):
    pygame.draw.rect(screen, (12, 15, 19), (0, 0, WIDTH, 60))
    pygame.draw.line(screen, ACCENT, (0, 60), (WIDTH, 60), 2)
    score_surf = FONT_MED.render(f"Score : {score}", True, TEXT_COLOR)
    screen.blit(score_surf, (20, 15))
    hs_surf = FONT_SMALL.render(f"Meilleur : {highscore}", True, ACCENT)
    screen.blit(hs_surf, (WIDTH - hs_surf.get_width() - 20, 20))


def draw_center_text(text, font, color, y_offset=0):
    surf = font.render(text, True, color)
    rect = surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + y_offset))
    screen.blit(surf, rect)


# ----------------------------------------------------------------------
# ÉCRAN : MENU PRINCIPAL
# ----------------------------------------------------------------------
async def menu_screen(highscore):
    selected = 0
    options = ["JOUER", "QUITTER"]
    title_bounce = 0.0

    while True:
        dt = clock.tick(60) / 1000
        title_bounce += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_z, pygame.K_w):
                    selected = (selected - 1) % len(options)
                    play_sound(SND_MOVE_SELECT)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    selected = (selected + 1) % len(options)
                    play_sound(SND_MOVE_SELECT)
                elif event.key == pygame.K_RETURN:
                    return options[selected]
                elif event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()

        screen.fill(BG_COLOR)

        bounce = int(6 * np.sin(title_bounce * 2))
        title_surf = FONT_BIG.render("SNAKE", True, ACCENT)
        title_rect = title_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 120 + bounce))
        screen.blit(title_surf, title_rect)

        subtitle = FONT_SMALL.render("Un classique revisité en Pygame", True, DIM)
        screen.blit(subtitle, subtitle.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 70)))

        for i, opt in enumerate(options):
            color = ACCENT if i == selected else TEXT_COLOR
            prefix = "▶ " if i == selected else "   "
            surf = FONT_MED.render(prefix + opt, True, color)
            screen.blit(surf, surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + i * 50)))

        hs_surf = FONT_SMALL.render(f"Meilleur score : {highscore}", True, DIM)
        screen.blit(hs_surf, hs_surf.get_rect(center=(WIDTH // 2, HEIGHT - 40)))

        info_surf = FONT_SMALL.render("Flèches : naviguer   |   Entrée : valider", True, DIM)
        screen.blit(info_surf, info_surf.get_rect(center=(WIDTH // 2, HEIGHT - 15)))

        pygame.display.flip()
        await asyncio.sleep(0)


# ----------------------------------------------------------------------
# ÉCRAN : GAME OVER
# ----------------------------------------------------------------------
async def game_over_screen(score, highscore, new_record):
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return "RESTART"
                elif event.key == pygame.K_ESCAPE:
                    return "MENU"

        screen.fill(BG_COLOR)
        draw_center_text("GAME OVER", FONT_BIG, (230, 90, 90), -80)
        draw_center_text(f"Score : {score}", FONT_MED, TEXT_COLOR, -20)

        if new_record:
            draw_center_text("Nouveau meilleur score !", FONT_SMALL, ACCENT, 20)
        else:
            draw_center_text(f"Meilleur score : {highscore}", FONT_SMALL, DIM, 20)

        draw_center_text("Entrée : Rejouer   |   Échap : Menu", FONT_SMALL, DIM, 80)
        pygame.display.flip()
        clock.tick(60)
        await asyncio.sleep(0)


# ----------------------------------------------------------------------
# BOUCLE DE JEU PRINCIPALE
# ----------------------------------------------------------------------
async def play_game(highscore):
    snake = Snake()
    food = spawn_food(snake.body)
    score = 0
    move_timer = 0
    move_interval = 0.12
    pulse_timer = 0.0

    while True:
        dt = clock.tick(60) / 1000
        move_timer += dt
        pulse_timer += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_z, pygame.K_w):
                    snake.set_direction((0, -1))
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    snake.set_direction((0, 1))
                elif event.key in (pygame.K_LEFT, pygame.K_q, pygame.K_a):
                    snake.set_direction((-1, 0))
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    snake.set_direction((1, 0))
                elif event.key == pygame.K_ESCAPE:
                    return score, "MENU"

        if move_timer >= move_interval:
            move_timer = 0
            snake.move()

            if snake.check_wall_collision() or snake.check_self_collision():
                play_sound(SND_GAMEOVER)
                for _ in range(18):  # petite pause non-bloquante (~300ms à 60fps)
                    clock.tick(60)
                    await asyncio.sleep(0)
                return score, "GAMEOVER"

            if snake.body[0] == food:
                snake.grow(1)
                score += 10
                play_sound(SND_EAT)
                food = spawn_food(snake.body)
                move_interval = max(0.06, move_interval * 0.97)

        draw_grid()
        draw_food(food, pulse_timer)
        draw_snake(snake)
        draw_score_bar(score, highscore)
        pygame.display.flip()
        await asyncio.sleep(0)


# ----------------------------------------------------------------------
# PROGRAMME PRINCIPAL
# ----------------------------------------------------------------------
async def main():
    highscore = load_highscore()

    while True:
        choice = await menu_screen(highscore)

        if choice == "QUITTER":
            pygame.quit()
            sys.exit()

        if choice == "JOUER":
            while True:
                score, reason = await play_game(highscore)

                new_record = score > highscore
                if new_record:
                    highscore = score
                    save_highscore(highscore)

                if reason == "MENU":
                    break

                result = await game_over_screen(score, highscore, new_record)
                if result == "MENU":
                    break


if __name__ == "__main__":
    asyncio.run(main())
