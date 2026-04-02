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

# --- COUNTERBALANCING ---
def get_condition_order():
    cycle = [
        ["baseline", "timer"],
        ["timer", "baseline"],
        ["baseline", "metronome"],
        ["metronome", "baseline"]
    ]

    if not os.path.exists(CSV_FILE):
        return cycle[0]

    try:
        with open(CSV_FILE, 'r') as f:
            rows = list(csv.reader(f))[1:]  # skip header

            # need at least one full pair
            if len(rows) < 2:
                return cycle[0]

            # get last COMPLETE pair (last two entries)
            last_pair = [rows[-2][6], rows[-1][6]]

            # find it in cycle
            for i, pair in enumerate(cycle):
                if pair == last_pair:
                    return cycle[(i + 1) % len(cycle)]

            # fallback if mismatch (corrupted sequence etc.)
            return cycle[0]

    except:
        return cycle[0]

def append_result(name, elapsed, accuracy, miss_rate, misses, total_shots,
                  mode, avg_shot_time, age, sleep_hrs, gaming_hrs):
    file_exists = os.path.exists(CSV_FILE)
    with open(CSV_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow([
                "name", "time", "accuracy", "miss_rate",
                "misses", "total_shots", "mode",
                "avg_shot_time", "age", "sleep_hrs", "gaming_hrs"
            ])
        writer.writerow([
            name, round(elapsed, 2), round(accuracy, 3),
            round(miss_rate, 3), misses, total_shots,
            mode, round(avg_shot_time, 3),
            age, sleep_hrs, gaming_hrs
        ])

def countdown(seconds, message=""):
    for i in range(seconds, 0, -1):
        screen.fill((255, 255, 255))
        if message:
            draw_text(message, HEIGHT//2 - 50)
        draw_text(str(i), HEIGHT//2 + 20)
        pygame.display.flip()
        pygame.time.delay(1000)

def draw_timer_overlay(remaining):
    remaining_int = int(remaining) + 1
    text = big_font.render(str(max(0, remaining_int)), True, (0, 0, 0))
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

    shot_times = []
    last_shot_time = None

    while hits < TOTAL_TARGETS:
        screen.fill((255, 255, 255))
        elapsed = time.time() - start_time

        # --- METRONOME (constant 60 BPM) ---
        if mode == "metronome" and beep:
            interval = 1.0  # 60 BPM
            if time.time() - last_beep >= interval:
                last_beep = time.time()
                beep.play()

        pygame.draw.circle(screen, (255, 0, 0), target, TARGET_RADIUS)

        # --- TIMER MODE ---
        if mode == "timer":
            remaining = 30 - elapsed
            draw_timer_overlay(remaining)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                now = time.time()

                if last_shot_time is not None:
                    shot_times.append(now - last_shot_time)
                last_shot_time = now

                mx, my = pygame.mouse.get_pos()
                dist = ((mx - target[0])**2 + (my - target[1])**2)**0.5

                if dist <= TARGET_RADIUS:
                    hits += 1
                    target = random_target()
                else:
                    misses += 1

        pygame.display.flip()
        clock.tick(FPS)

    elapsed = time.time() - start_time
    total = hits + misses

    accuracy = hits / total if total > 0 else 0
    miss_rate = misses / total if total > 0 else 0
    avg_shot_time = sum(shot_times)/len(shot_times) if shot_times else 0

    return hits, misses, accuracy, elapsed, avg_shot_time

def end_screen(name, hits, misses, accuracy, elapsed):
    button = pygame.Rect(WIDTH//2 - 120, HEIGHT//2 + 120, 240, 60)
    while True:
        screen.fill((255, 255, 255))
        draw_text(f"{name}'s Results", HEIGHT//2 - 140)
        draw_text(f"Hits: {hits}", HEIGHT//2 - 70)
        draw_text(f"Misses: {misses}", HEIGHT//2 - 30)
        draw_text(f"Accuracy: {round(accuracy*100,1)}%", HEIGHT//2 + 10)
        draw_text(f"Time: {round(elapsed,2)}s", HEIGHT//2 + 50)
        draw_button("Continue", button)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if button.collidepoint(event.pos):
                    return

        pygame.display.flip()
        clock.tick(FPS)

# --- SURVEY ---
def ask_question(prompt):
    user_input = ""
    while True:
        screen.fill((255, 255, 255))
        draw_text(prompt, 300)
        draw_text(user_input, 360)
        draw_text("Press ENTER to confirm", 500)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    return user_input
                elif event.key == pygame.K_BACKSPACE:
                    user_input = user_input[:-1]
                else:
                    user_input += event.unicode

        pygame.display.flip()
        clock.tick(FPS)

def survey_screen():
    age = float(ask_question("Enter your age:") or 0)
    sleep = float(ask_question("Hours of sleep last night:") or 0)
    gaming = float(ask_question("Hours of shooting games/week:") or 0)
    return age, sleep, gaming

# --- PRACTICE ---
def practice():
    countdown(5, "Practice shooting targets.")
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

# --- MENU ---
def main_menu():
    name = ""
    while True:
        screen.fill((255, 255, 255))
        title = big_font.render("aiMIE trainer", True, (0, 0, 0))
        screen.blit(title, title.get_rect(center=(WIDTH // 2, 150)))

        draw_text("Enter Name:", 300)
        draw_text(name, 360)
        draw_text("Press ENTER to start", 520)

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

# --- MAIN ---
def main():
    while True:
        name = main_menu()
        practice()

        order = get_condition_order()
        results = []

        for mode in order:
            countdown(5, "Shoot the targets!")
            hits, misses, acc, t, avg_shot = run_game(mode, name)
            end_screen(name, hits, misses, acc, t)
            results.append((mode, hits, misses, acc, t, avg_shot))

        age, sleep_hrs, gaming_hrs = survey_screen()

        for mode, hits, misses, acc, t, avg_shot in results:
            total = hits + misses
            miss_rate = misses / total if total > 0 else 0
            append_result(name, t, acc, miss_rate, misses, total,
                          mode, avg_shot, age, sleep_hrs, gaming_hrs)

if __name__ == "__main__":
    main()