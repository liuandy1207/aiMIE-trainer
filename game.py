import pygame
import random
import csv
import os
import time

# --- CONFIG ---
TARGET_RADIUS = 30
TOTAL_TARGETS = 30
PRACTICE_TARGETS = 5
FPS = 60
CSV_FILE = "results.csv"
BEEP_FILE = "beep.wav"

pygame.init()
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = screen.get_size()
pygame.display.set_caption("Target Game")

font = pygame.font.SysFont(None, 36)
big_font = pygame.font.SysFont(None, 200)
clock = pygame.time.Clock()

pygame.mixer.init()
try:
    beep = pygame.mixer.Sound(BEEP_FILE)
except:
    beep = None

# --- HELPERS ---
def draw_text(text, y):
    txt = font.render(text, True, (0, 0, 0))
    rect = txt.get_rect(center=(WIDTH // 2, y))
    screen.blit(txt, rect)

def draw_button(text, rect):
    pygame.draw.rect(screen, (200, 200, 200), rect)
    pygame.draw.rect(screen, (0, 0, 0), rect, 2)
    txt = font.render(text, True, (0, 0, 0))
    screen.blit(txt, txt.get_rect(center=rect.center))

def random_target():
    return (
        random.randint(TARGET_RADIUS, WIDTH - TARGET_RADIUS),
        random.randint(TARGET_RADIUS, HEIGHT - TARGET_RADIUS)
    )

def get_last_mode():
    modes = ["timer", "metronome", "baseline"]
    if not os.path.exists(CSV_FILE):
        return "timer"
    try:
        with open(CSV_FILE, 'r') as f:
            rows = list(csv.reader(f))
            if len(rows) <= 1:
                return "timer"
            last = rows[-1][-1]
            return modes[(modes.index(last) + 1) % len(modes)]
    except:
        return "timer"

def append_result(name, elapsed, accuracy, miss_rate, misses, total_shots, mode):
    file_exists = os.path.exists(CSV_FILE)
    with open(CSV_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["name", "time", "accuracy", "miss_rate", "misses", "total_shots", "mode"])
        writer.writerow([name, round(elapsed, 2), round(accuracy, 3),
                         round(miss_rate, 3), misses, total_shots, mode])

def countdown(seconds, message=""):
    for i in range(seconds, 0, -1):
        screen.fill((255, 255, 255))
        if message:
            draw_text(message, HEIGHT//2 - 50)
        draw_text(str(i), HEIGHT//2 + 20)
        pygame.display.flip()
        pygame.time.delay(1000)

# Countdown specifically for timer minigame
def countdown_timer_minigame(seconds, message=""):
    for i in range(seconds, 0, -1):
        screen.fill((255, 255, 255))
        if message:
            draw_text(message, HEIGHT//2 - 50)
        draw_text(str(i), HEIGHT//2 + 20)
        pygame.display.flip()
        pygame.time.delay(1000)

def draw_timer_overlay(remaining):
    remaining_int = int(remaining) + 1
    flash_times = [15, 10, 5, 3, 2, 1, 0]  # flashing times including 0

    if remaining_int in flash_times or remaining_int <= 0:
        # flash effect
        if int(time.time() * 6) % 2 == 0:
            color = (180, 180, 180)
        else:
            color = (255, 0, 0)
    else:
        color = (200, 200, 200)

    text = big_font.render(str(max(0, remaining_int)), True, color)
    rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    screen.blit(text, rect)

# --- GAME LOGIC ---
def run_game(mode, name):
    pygame.mouse.set_visible(True)
    hits = 0
    misses = 0
    target = random_target()
    start_time = time.time()
    last_beep = time.time()

    while hits < TOTAL_TARGETS:  # continue until all targets are hit
        screen.fill((255, 255, 255))
        elapsed = time.time() - start_time

        # METRONOME MODE
        if mode == "metronome" and beep:
            duration = 30
            start_bpm = 60
            end_bpm = 120
            t = min(elapsed, duration)
            bpm = start_bpm + (end_bpm - start_bpm) * (t / duration)
            interval = 60 / bpm
            if time.time() - last_beep >= interval:
                last_beep = time.time()
                beep.play()

        # Draw target
        pygame.draw.circle(screen, (255, 0, 0), target, TARGET_RADIUS)

        # Draw timer overlay for info/flash if timer mode
        if mode == "timer":
            remaining = 20 - elapsed
            draw_timer_overlay(remaining)

        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                dist = ((mx - target[0])**2 + (my - target[1])**2)**0.5
                if dist <= TARGET_RADIUS:
                    hits += 1
                    target = random_target()
                else:
                    misses += 1

        pygame.display.flip()
        clock.tick(FPS)

    # End stats
    elapsed = time.time() - start_time
    total = hits + misses
    accuracy = hits / total if total > 0 else 0
    miss_rate = misses / total if total > 0 else 0
    append_result(name, elapsed, accuracy, miss_rate, misses, total, mode)
    return hits, misses, accuracy, elapsed

def end_screen(name, hits, misses, accuracy, elapsed):
    button = pygame.Rect(WIDTH//2 - 120, HEIGHT//2 + 120, 240, 60)
    while True:
        screen.fill((255, 255, 255))
        draw_text(f"{name}'s Results", HEIGHT//2 - 140)
        draw_text(f"Hits: {hits}", HEIGHT//2 - 70)
        draw_text(f"Misses: {misses}", HEIGHT//2 - 30)
        draw_text(f"Accuracy: {round(accuracy*100,1)}%", HEIGHT//2 + 10)
        draw_text(f"Time: {round(elapsed,2)}s", HEIGHT//2 + 50)
        draw_button("Main Menu", button)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if button.collidepoint(event.pos):
                    return
        pygame.display.flip()
        clock.tick(FPS)

# --- PRACTICE ---
def practice():
    countdown(5, "Practice shooting targets.")  # keep practice at 5s countdown
    count = 0
    target = random_target()
    while count < PRACTICE_TARGETS:
        screen.fill((255, 255, 255))
        draw_text(f"Practice {count+1}/{PRACTICE_TARGETS}", 80)
        pygame.draw.circle(screen, (255, 0, 0), target, TARGET_RADIUS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                dist = ((mx - target[0])**2 + (my - target[1])**2)**0.5
                if dist <= TARGET_RADIUS:
                    count += 1
                    target = random_target()

        pygame.display.flip()
        clock.tick(FPS)

# --- MAIN MENU ---
def main_menu():
    name = ""
    while True:
        screen.fill((255, 255, 255))
        draw_text("Enter Name:", 240)
        draw_text(name, 300)
        draw_text("Press ENTER to start", 480)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and name:
                    return name
                elif event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                else:
                    name += event.unicode

        pygame.display.flip()
        clock.tick(FPS)

# --- MAIN LOOP ---
def main():
    while True:
        name = main_menu()
        practice()
        countdown_timer_minigame(5, "Shoot the targets for real!")  # 20s countdown for timer mode
        mode = get_last_mode()
        hits, misses, accuracy, elapsed = run_game(mode, name)
        end_screen(name, hits, misses, accuracy, elapsed)

if __name__ == "__main__":
    main()