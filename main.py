import pygame
import os
import math

pygame.init()

# Window size
win_length = 800
win_height = 600
screen = pygame.display.set_mode((win_length, win_height))

# Button size
button_width = 60
button_height = 60

pygame.display.set_caption("Test")

DARK_GRAY = (40, 40, 40)
GRAY = (103, 108, 144)
WHITE = (255, 255, 255)
LIGHT_GREEN = (173,250,146)
GOLD = (226,190,98)

songs = []
for name in os.listdir("music"):
    if name.lower().endswith(".mp3"):
        path = os.path.join("music", name)
        songs.append(path)

current_index = 0
print(songs)

pygame.mixer.music.load(songs[current_index])
pygame.mixer.music.play(0)
pygame.mixer.music.set_volume(0.5)

# Control panel
panel_height = 100
panel_x = 0
panel_y = win_height - panel_height
control_panel_rect = pygame.Rect(panel_x, panel_y, win_length, panel_height)

# Buttons
button_gap = 20

prev_button = pygame.Rect(0, 0, button_width, button_height)
next_button = pygame.Rect(0, 0, button_width, button_height)
play_button = pygame.Rect(0, 0, button_width, button_height)

play_button.center = control_panel_rect.center
next_button.centery = play_button.centery
next_button.centerx = play_button.centerx + button_width + button_gap
prev_button.centery = play_button.centery
prev_button.centerx = play_button.centerx - button_width - button_gap

#Circle
circle_radius = 100
circle_x = win_length // 2
circle_y = panel_y  // 2

# Spinning record
angle = 0
spin_speed = 2

# Texts
font = pygame.font.SysFont("arial", 36)
text_surface = font.render("My MP3 Player", True, (255, 255, 255))
small_font = pygame.font.SysFont("arial", 24)

scroll_x = 0
scroll_speed = 1

paused = False
stopped = False

clock = pygame.time.Clock() 

running = True

# queue
queue_x = 550
queue_y = 60
row_height = 30
queue_width = 230
queue_height = 400
queue_text_width = queue_width - 20

# Progress bar
bar_x = 50
bar_width = win_length - 100
bar_height = 10
bar_y = panel_y - 30
song_length = pygame.mixer.Sound(songs[current_index]).get_length()

def clean_name(path):
    return os.path.splitext(os.path.basename(path))[0]

def toggle_paused():
    global paused, stopped
    paused = not paused
    if not stopped:
        if paused:
            pygame.mixer.music.pause()
        else:
            pygame.mixer.music.unpause()

def play_song(index):
    global current_index, paused, stopped, scroll_x, song_length
    current_index = index
    pygame.mixer.music.load(songs[current_index])
    pygame.mixer.music.play(0)
    paused = False
    stopped = False
    scroll_x = 0
    song_length = pygame.mixer.Sound(songs[current_index]).get_length()

def stop_music():
    global paused, stopped
    stopped = not stopped
    if stopped:
        pygame.mixer.music.stop()
        paused = False
    else:
        pygame.mixer.music.play(0)

def next_song():
    new_index = current_index + 1
    if new_index >= len(songs):
        new_index = 0 
    play_song(new_index)

def previous_song():
    new_index = current_index - 1
    if new_index < 0:
        new_index = len(songs) - 1
    play_song(new_index)

name_box = pygame.Rect(50, 100, 240, 30)
row_rects = []
for i in range(len(songs)):
    rect = pygame.Rect(queue_x, queue_y + i * row_height, queue_text_width, row_height)
    row_rects.append(rect)

volume = 0.5
slider_rect = pygame.Rect(0, 0, 120, 10)
slider_rect.centery = play_button.centery
slider_rect.x = win_length - 170
slider_hit_rect = slider_rect.inflate(0, 20) 
dragging = False

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                toggle_paused()
            elif event.key == pygame.K_s:
                stop_music()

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

                for i, rect in enumerate(row_rects):
                    if rect.collidepoint(event.pos):
                        play_song(i)

        elif event.type == pygame.MOUSEBUTTONUP:
            dragging = False

    # continues the song iff finished
    if not pygame.mixer.music.get_busy() and not paused and not stopped:
        next_song()

    if paused:
        circle_color = WHITE
    else:
        circle_color = GOLD

    screen.fill(LIGHT_GREEN)
    song_path = songs[current_index]
    song_name = clean_name(songs[current_index])
    song_surface = small_font.render(song_name, True, WHITE)

    if song_surface.get_width() > name_box.width:
        scroll_x = scroll_x - scroll_speed
        if scroll_x < -song_surface.get_width():
            scroll_x = 0
        text_x = name_box.x + scroll_x
    else:
        text_x = name_box.x

    # Display the song name
    screen.blit(text_surface, (50, 50))

    screen.set_clip(name_box)
    screen.blit(song_surface, (text_x, name_box.y))
    screen.set_clip(None)

    # Spinning if playing
    if not paused and not stopped:
        angle = (angle + spin_speed) % 360

    # CONTROL BAR
    pygame.draw.rect(screen, DARK_GRAY, (panel_x, panel_y, win_length, panel_height))

    # Draw the buttons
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

    # Formula: pygame.draw.circle(surface, color, (x, y), radius)
    # Circle
    pygame.draw.circle(screen, circle_color, (circle_x, circle_y), circle_radius)

    # Grooves
    pygame.draw.circle(screen, GRAY, (circle_x, circle_y), circle_radius - 15, 2)
    pygame.draw.circle(screen, GRAY, (circle_x, circle_y), circle_radius - 30, 2)

    # Center label (turns gray when paused, same as before)
    pygame.draw.circle(screen, circle_color, (circle_x, circle_y), 35)

    # Orbiting dots
    for offset in (0, 180):
        dot_x = circle_x + 60 * math.cos(math.radians(angle + offset))
        dot_y = circle_y + 60 * math.sin(math.radians(angle + offset))
        pygame.draw.circle(screen, WHITE, (int(dot_x), int(dot_y)), 5)

    # Queueing songs
    pygame.draw.rect(screen, DARK_GRAY, (queue_x - 10, queue_y - 10, queue_width, queue_height), border_radius=15)
    for i, path in enumerate(songs):
        if i == current_index:
            row_color = WHITE
        else:
            row_color = GRAY
        
        row_y = queue_y + i * row_height
        row_box = pygame.Rect(queue_x, row_y, queue_width - 20, row_height)
        row_surface = small_font.render(clean_name(path), True, row_color)

        screen.set_clip(row_box)
        screen.blit(row_surface, (queue_x, row_y))
        screen.set_clip(None)
    
    # Volume slide
    if dragging:
        mouse_x = pygame.mouse.get_pos()[0]
        volume = (mouse_x - slider_rect.x) / slider_rect.width
        volume = max(0, min(1, volume))
        pygame.mixer.music.set_volume(volume)
    
    # Progress bar
    played_ms = pygame.mixer.music.get_pos() 
    if stopped or played_ms < 0:
        progress = 0
    else:
        progress = min(played_ms / 1000 / song_length, 1)
    pygame.draw.rect(screen, DARK_GRAY, (bar_x, bar_y, bar_width, bar_height), border_radius=5)
    
    fill_width = int(bar_width * progress)
    if fill_width > 0:
        pygame.draw.rect(screen, GOLD, (bar_x, bar_y, fill_width, bar_height), border_radius=5)

    # Volume bar draw 
    pygame.draw.rect(screen, GRAY, slider_rect, border_radius=5)

    fill_width = int(slider_rect.width * volume)
    if fill_width > 0:
        fill_rect = pygame.Rect(slider_rect.x, slider_rect.y, fill_width, slider_rect.height)
        pygame.draw.rect(screen, GOLD, fill_rect, border_radius=5)

    knob_x = slider_rect.x + fill_width
    pygame.draw.circle(screen, WHITE, (knob_x, slider_rect.centery), 9)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()