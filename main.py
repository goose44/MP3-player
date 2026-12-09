import pygame
import os
import math
import random

pygame.init()

# ============================================================
# SETTINGS
# ============================================================
win_length = 800
win_height = 600
screen = pygame.display.set_mode((win_length, win_height))
pygame.display.set_caption("Test")

DARK_GRAY = (40, 40, 40)
GRAY = (103, 108, 144)
WHITE = (255, 255, 255)
LIGHT_GREEN = (173, 250, 146)
GOLD = (226, 190, 98)

clock = pygame.time.Clock()

# ============================================================
# PLAYLIST
# ============================================================
songs = []
if os.path.isdir("music"):
    for name in os.listdir("music"):
        if name.lower().endswith(".mp3"):
            songs.append(os.path.join("music", name))

if len(songs) == 0:
    print("No MP3 files found. Put some in the 'music' folder and run again.")
    pygame.quit()
    raise SystemExit

current_index = 0
song_length = pygame.mixer.Sound(songs[current_index]).get_length()

# ============================================================
# LAYOUT
# ============================================================
# Control panel
panel_height = 100
panel_x = 0
panel_y = win_height - panel_height
control_panel_rect = pygame.Rect(panel_x, panel_y, win_length, panel_height)

# Buttons
button_width = 60
button_height = 60
button_gap = 20

prev_button = pygame.Rect(0, 0, button_width, button_height)
next_button = pygame.Rect(0, 0, button_width, button_height)
play_button = pygame.Rect(0, 0, button_width, button_height)

play_button.center = control_panel_rect.center
next_button.centery = play_button.centery
next_button.centerx = play_button.centerx + button_width + button_gap
prev_button.centery = play_button.centery
prev_button.centerx = play_button.centerx - button_width - button_gap

# Record
circle_radius = 100
circle_x = win_length // 2
circle_y = panel_y // 2
angle = 0
spin_speed = 2

# Visualizer
num_bars = 8
vis_bar_width = 20
vis_gap = 8
vis_x = 50
vis_baseline = 400
vis_max_height = 150
bar_heights = [5] * num_bars
bar_targets = [5] * num_bars

# Text
font = pygame.font.SysFont("arial", 36)
small_font = pygame.font.SysFont("arial", 24)
text_surface = font.render("My MP3 Player", True, WHITE)

name_box = pygame.Rect(50, 100, 240, 30)
scroll_x = 0
scroll_speed = 0.5

# Queue
queue_x = 550
queue_y = 60
row_height = 30
queue_width = 230
queue_height = 400
queue_text_width = queue_width - 20
queue_scroll_x = 0

row_rects = []
for i in range(len(songs)):
    row_rects.append(pygame.Rect(queue_x, queue_y + i * row_height, queue_text_width, row_height))

# Progress bar
bar_x = 50
bar_width = win_length - 100
bar_height = 10
bar_y = panel_y - 30
bar_hit_rect = pygame.Rect(bar_x, bar_y, bar_width, bar_height).inflate(0, 20)
seek_offset = 0  

# Volume slider
volume = 0.5
slider_rect = pygame.Rect(0, 0, 120, 10)
slider_rect.centery = play_button.centery
slider_rect.x = win_length - 170
slider_hit_rect = slider_rect.inflate(0, 20)
dragging = False

# Shuffle / repeat buttons 
shuffle_button = pygame.Rect(0, 0, 80, 36)
repeat_button = pygame.Rect(0, 0, 80, 36)
shuffle_button.center = (140, play_button.centery)
repeat_button.center = (230, play_button.centery)

# ============================================================
# STATE
# ============================================================
running = True
paused = False
stopped = False
shuffle = False
repeat = False

pygame.mixer.music.load(songs[current_index])
pygame.mixer.music.set_volume(volume)
pygame.mixer.music.play(0)

# ============================================================
# MUSIC FUNCTIONS
# ============================================================
def clean_name(path):
    return os.path.splitext(os.path.basename(path))[0]

def play_song(index):
    global current_index, paused, stopped, scroll_x, song_length, seek_offset, queue_scroll_x
    current_index = index
    pygame.mixer.music.load(songs[current_index])
    pygame.mixer.music.play(0)
    paused = False
    stopped = False
    scroll_x = 0
    seek_offset = 0
    queue_scroll_x = 0
    song_length = pygame.mixer.Sound(songs[current_index]).get_length()

def toggle_shuffle():
    global shuffle
    shuffle = not shuffle

def toggle_repeat():
    global repeat
    repeat = not repeat

def next_song():
    if shuffle and len(songs) > 1:
        # pick any song except the current one
        choices = [i for i in range(len(songs)) if i != current_index]
        new_index = random.choice(choices)
    else:
        new_index = current_index + 1
        if new_index >= len(songs):
            new_index = 0
    play_song(new_index)

def previous_song():
    new_index = current_index - 1
    if new_index < 0:
        new_index = len(songs) - 1
    play_song(new_index)

def toggle_paused():
    global paused, stopped
    paused = not paused
    if not stopped:
        if paused:
            pygame.mixer.music.pause()
        else:
            pygame.mixer.music.unpause()

def stop_music():
    global paused, stopped, seek_offset
    stopped = not stopped
    if stopped:
        pygame.mixer.music.stop()
        paused = False
    else:
        pygame.mixer.music.play(0)
        seek_offset = 0

# ============================================================
# EVENTS AND UPDATE
# ============================================================
def format_time(seconds):
    mins = int(seconds) // 60
    secs = int(seconds) % 60
    return f"{mins}:{secs:02d}"


def get_position():
    """Current position in the song, in seconds."""
    played_ms = pygame.mixer.music.get_pos()
    if stopped or played_ms < 0:
        return 0
    return min(seek_offset + played_ms / 1000, song_length)


def seek_to(mouse_x):
    global seek_offset, paused, stopped
    fraction = max(0, min(1, (mouse_x - bar_x) / bar_width))
    target_seconds = fraction * song_length
    pygame.mixer.music.play(start=target_seconds)
    seek_offset = target_seconds
    paused = False
    stopped = False

def handle_events():
    global running, dragging
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                toggle_paused()
            elif event.key == pygame.K_s:
                stop_music()
            elif event.key == pygame.K_h:
                toggle_shuffle()
            elif event.key == pygame.K_r:
                toggle_repeat()

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if play_button.collidepoint(event.pos):
                    toggle_paused()
                elif next_button.collidepoint(event.pos):
                    next_song()
                elif prev_button.collidepoint(event.pos):
                    previous_song()
                elif slider_hit_rect.collidepoint(event.pos):
                    dragging = True
                elif bar_hit_rect.collidepoint(event.pos):
                    seek_to(event.pos[0])
                elif shuffle_button.collidepoint(event.pos):
                    toggle_shuffle()
                elif repeat_button.collidepoint(event.pos):
                    toggle_repeat()

                for i, rect in enumerate(row_rects):
                    if rect.collidepoint(event.pos):
                        play_song(i)

        elif event.type == pygame.MOUSEBUTTONUP:
            dragging = False

def update_visualizer():
    for i in range(num_bars):
        if not paused and not stopped:
            # about 10% of the time, pick a new random target
            if random.random() < 0.1:
                bar_targets[i] = random.randint(10, vis_max_height)
        else:
            bar_targets[i] = 5

        # ease toward the target
        bar_heights[i] = bar_heights[i] + (bar_targets[i] - bar_heights[i]) * 0.2

def update():
    global angle, volume

    # Move to the next song when one finishes
    if not pygame.mixer.music.get_busy() and not paused and not stopped:
        if repeat:
            play_song(current_index)
        else:
            next_song()

    # Spin the record only while playing
    if not paused and not stopped:
        angle = (angle + spin_speed) % 360

    # Volume dragging
    if dragging:
        mouse_x = pygame.mouse.get_pos()[0]
        volume = max(0, min(1, (mouse_x - slider_rect.x) / slider_rect.width))
        pygame.mixer.music.set_volume(volume)


# ============================================================
# DRAW FUNCTIONS
# ============================================================
def draw_title():
    global scroll_x
    screen.blit(text_surface, (50, 50))

    song_surface = small_font.render(clean_name(songs[current_index]), True, WHITE)
    if song_surface.get_width() > name_box.width:
        scroll_x = scroll_x - scroll_speed
        if scroll_x < -song_surface.get_width():
            scroll_x = 0
        text_x = name_box.x + scroll_x
    else:
        text_x = name_box.x

    screen.set_clip(name_box)
    screen.blit(song_surface, (text_x, name_box.y))
    screen.set_clip(None)

def draw_controls():
    # Panel
    pygame.draw.rect(screen, DARK_GRAY, (panel_x, panel_y, win_length, panel_height))

    # Buttons
    pygame.draw.rect(screen, WHITE, play_button, border_radius=15)
    pygame.draw.rect(screen, WHITE, next_button, border_radius=button_width // 2)
    pygame.draw.rect(screen, WHITE, prev_button, border_radius=button_width // 2)

    # Play/Pause icon
    playx = play_button.centerx
    playy = play_button.centery
    s = 12
    if paused or stopped:
        pygame.draw.polygon(screen, DARK_GRAY, [
            (playx - s + 3, playy - s),
            (playx - s + 3, playy + s),
            (playx + s + 3, playy),
        ])
    else:
        pygame.draw.rect(screen, DARK_GRAY, (playx - 9, playy - s, 6, s * 2))
        pygame.draw.rect(screen, DARK_GRAY, (playx + 3, playy - s, 6, s * 2))

    # Next icon
    cx = next_button.centerx
    cy = next_button.centery
    s = 10
    pygame.draw.polygon(screen, DARK_GRAY, [
        (cx - s - 3, cy - s),
        (cx - s - 3, cy + s),
        (cx + s - 3, cy),
    ])
    pygame.draw.rect(screen, DARK_GRAY, (cx + s - 1, cy - s, 4, s * 2))

    # Previous icon
    px = prev_button.centerx
    py = prev_button.centery
    pygame.draw.rect(screen, DARK_GRAY, (px - s - 3, py - s, 4, s * 2))
    pygame.draw.polygon(screen, DARK_GRAY, [
        (px + s + 3, py - s),
        (px + s + 3, py + s),
        (px - s + 3, py),
    ])

def draw_record():
    circle_color = WHITE if paused else GOLD
    pygame.draw.circle(screen, circle_color, (circle_x, circle_y), circle_radius)

    # Grooves
    pygame.draw.circle(screen, GRAY, (circle_x, circle_y), circle_radius - 15, 2)
    pygame.draw.circle(screen, GRAY, (circle_x, circle_y), circle_radius - 30, 2)

    # Center label
    pygame.draw.circle(screen, circle_color, (circle_x, circle_y), 35)

    # Orbiting dots
    for offset in (0, 180):
        dot_x = circle_x + 60 * math.cos(math.radians(angle + offset))
        dot_y = circle_y + 60 * math.sin(math.radians(angle + offset))
        pygame.draw.circle(screen, WHITE, (int(dot_x), int(dot_y)), 5)

def draw_queue():
    global queue_scroll_x
    pygame.draw.rect(screen, DARK_GRAY, (queue_x - 10, queue_y - 10, queue_width, queue_height), border_radius=15)

    for i, path in enumerate(songs):
        row_color = WHITE if i == current_index else GRAY
        row_y = queue_y + i * row_height
        row_box = pygame.Rect(queue_x, row_y, queue_text_width, row_height)
        row_surface = small_font.render(clean_name(path), True, row_color)

        # Only the playing song scrolls, and only if it's too long
        if i == current_index and row_surface.get_width() > queue_text_width:
            queue_scroll_x = queue_scroll_x - scroll_speed
            if queue_scroll_x < -row_surface.get_width():
                queue_scroll_x = 0
            text_x = queue_x + queue_scroll_x
        else:
            text_x = queue_x

        screen.set_clip(row_box)
        screen.blit(row_surface, (text_x, row_y))
        screen.set_clip(None)

def draw_progress_bar():
    position = get_position()
    progress = position / song_length

    pygame.draw.rect(screen, DARK_GRAY, (bar_x, bar_y, bar_width, bar_height), border_radius=5)
    fill_width = int(bar_width * progress)
    if fill_width > 0:
        pygame.draw.rect(screen, GOLD, (bar_x, bar_y, fill_width, bar_height), border_radius=5)

    time_text = format_time(position) + " / " + format_time(song_length)
    time_surface = small_font.render(time_text, True, DARK_GRAY)
    screen.blit(time_surface, (bar_x, bar_y - 28))


def draw_volume_slider():
    pygame.draw.rect(screen, GRAY, slider_rect, border_radius=5)

    vol_fill_width = int(slider_rect.width * volume)
    if vol_fill_width > 0:
        fill_rect = pygame.Rect(slider_rect.x, slider_rect.y, vol_fill_width, slider_rect.height)
        pygame.draw.rect(screen, GOLD, fill_rect, border_radius=5)

    pygame.draw.circle(screen, WHITE, (slider_rect.x + vol_fill_width, slider_rect.centery), 9)

def draw_visualizer():
    for i in range(num_bars):
        x = vis_x + i * (vis_bar_width + vis_gap)
        h = int(bar_heights[i])
        y = vis_baseline - h
        pygame.draw.rect(screen, GOLD, (x, y, vis_bar_width, h), border_radius=4)

def draw_mode_buttons():
    for rect, label, is_on in (
        (shuffle_button, "Shuffle", shuffle),
        (repeat_button, "Repeat", repeat),
    ):
        color = GOLD if is_on else GRAY
        pygame.draw.rect(screen, color, rect, border_radius=18)
        text = small_font.render(label, True, DARK_GRAY)
        screen.blit(text, text.get_rect(center=rect.center))

# ============================================================
# MAIN LOOP
# ============================================================
while running:
    handle_events()
    update()
    update_visualizer() 

    screen.fill(LIGHT_GREEN)
    draw_title()
    draw_controls()
    draw_record()
    draw_queue()
    draw_progress_bar()
    draw_volume_slider()
    draw_visualizer()
    draw_controls()
    draw_mode_buttons()

    pygame.display.flip()
    clock.tick(60)

pygame.quit()