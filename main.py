
import pygame

pygame.init()
# This part is to limit the display refresh rate without advancing a turn.
clock = pygame.time.Clock()

# Window setup
WIDTH = 1200
HEIGHT = 1000

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Sustainable city")

# Colors
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
GRAY = (225, 225, 225)
LIGHT_GRAY = (242, 242, 242)
GREEN = (145, 225, 145)
GAME_BACKGROUND = (220, 240, 220)
DARK_GREEN = (50, 120, 70)

# Fonts
title_font = pygame.font.SysFont("Arial", 18, bold=True)
heading_font = pygame.font.SysFont("Arial", 15, bold=True)
font = pygame.font.SysFont("Arial", 12)
small_font = pygame.font.SysFont("Arial", 12)

# Game variables
money = 200
workers = 40
environmental_score = 50
educated = 10
turn = 1


# This part is to define the End Turn button area for drawing and clicks.
# https://www.pygame.org/docs/ref/rect.html#pygame.Rect.collidepoint
end_turn_button = pygame.Rect(40, 755, 250, 40)

# This part is to store the training choices, cost, duration and progress.
# workers is the total headcount; educated workers are part of that total.
training_count = 4
training_cost = 2
training_duration = 5
training_queue = []
trained_this_turn = False
training_message = "Choose 1, 2 or 4 workers, then click START TRAINING."
# This part is to define the clickable areas for choosing 1, 2 or 4 workers.
training_buttons = {
    1: pygame.Rect(650, 148, 40, 24),
    2: pygame.Rect(700, 148, 40, 24),
    4: pygame.Rect(750, 148, 40, 24),
}
start_training_button = pygame.Rect(470, 218, 170, 24)


# This part is to count all workers who are currently in training.
def workers_in_training():
    return sum(batch["workers"] for batch in training_queue)


# This part is to count untrained workers who are available for training.
def available_untrained_workers():
    # Trainees cannot work, and educated workers cannot train a second time.
    return max(0, workers - educated - workers_in_training())


# This part is to check whether training is allowed and explain any limit.
def training_reason():
    if trained_this_turn:
        return "One training batch per turn. Click END TURN when ready."
    if money < training_count * training_cost:
        return "Not enough money for this training batch."
    if available_untrained_workers() < training_count:
        return "Not enough available untrained workers."
    return ""


# This part is to charge the training cost and add a new batch to the queue.
def start_training():
    global money, trained_this_turn, training_message

    reason = training_reason()
    if reason:
        training_message = reason
        return

    money -= training_count * training_cost
    training_queue.append({"workers": training_count,
                           "turns_left": training_duration})
    trained_this_turn = True
    training_message = f"{training_count} workers started training. Click END TURN when ready."


# This part is to reduce training time and graduate workers after five turns.
def update_training():
    global educated

    # Called only by take_turn(): five clicks on END TURN mean five turns.
    graduated = 0
    for batch in training_queue:
        batch["turns_left"] -= 1
        if batch["turns_left"] == 0:
            graduated += batch["workers"]

    educated += graduated
    training_queue[:] = [batch for batch in training_queue
                         if batch["turns_left"] > 0]
    return graduated


# This part is to update training and start the next turn when End Turn is clicked.
def take_turn():
    global turn, trained_this_turn, training_message

    # Only the END TURN button calls this function.
    # Charles can calculate this turn's energy and money here later.
    graduated = update_training()
    turn += 1
    trained_this_turn = False

    if graduated:
        training_message = f"{graduated} workers graduated and can work this turn."
    else:
        training_message = "Plan your actions, then click END TURN when ready."


def draw_text(text, x, y, font, color=BLACK):
    image = font.render(str(text), True, color)
    screen.blit(image, (x, y))


def draw_panel(x, y, width, height, title):
    pygame.draw.rect( screen, WHITE,  (x, y, width, height),   border_radius = 8 )

    pygame.draw.rect( screen, BLACK,  (x, y, width, height),   2,   border_radius = 8  )

    pygame.draw.rect(  screen, GRAY,   (x, y, width, 25),    border_radius=7 )

    draw_text(title, x + 10, y + 5, heading_font)


def draw_stat(x, title, value):
    pygame.draw.rect( screen, LIGHT_GRAY,  (x, 35, 150, 60),  border_radius=7  )

    pygame.draw.rect( screen, BLACK,    (x, 35, 150, 60),  2,  border_radius=7)

    draw_text(title, x + 10, 40, font)
    draw_text(value, x + 10, 60, title_font)


# This part is to wrap training messages inside Victoria's smaller panel.
def draw_training_message(text):
    words = text.split()
    line = ""
    y = 248
    for word in words:
        next_line = f"{line} {word}".strip()
        if small_font.size(next_line)[0] > 380 and line:
            draw_text(line, 470, y, small_font)
            y += small_font.get_linesize()
            line = word
        else:
            line = next_line
    if line:
        draw_text(line, 470, y, small_font)


def draw_game():
    screen.fill(GAME_BACKGROUND)
    bg_image = pygame.image.load("image.png").convert()
    bg_image = pygame.transform.scale(bg_image, (WIDTH, 500))

    screen.blit(bg_image, (0, 350))
    # Main heading
    draw_text(  "ENERGY TRANSITION", 40, 10, title_font)

    draw_text( f"Turn {turn}", WIDTH - 100, 35, heading_font)

    draw_text( "Allocate workers and resources to keep society running.", 42, 100, font )

    # Resource cards
    draw_stat(40, "Money", f"${money}")
    draw_stat(40 + 160*1, "Total workers", workers)
    draw_stat(40 + 160*2, "Educated workers", educated)
    draw_stat(40 + 160*3, "Environmental score", environmental_score)
    draw_stat(40 + 160*4, "Initial Income", "$20")

    # Infrastructure panel
    panel_x = 40
    panel_y = 120
    panel_width = 400
    panel_height = 200
    draw_panel( panel_x, panel_y, panel_width, panel_height, "INFRASTRUCTURE & WORKER ALLOCATION")

    draw_text(f"Facility", panel_x + 10, panel_y + 25, heading_font)
    draw_text(f"Workers", panel_x + 160, panel_y + 25, heading_font)
    draw_text(f"Energy", panel_x + 300, panel_y + 25, heading_font)

    draw_text(f"Fossil fuel plant                                {0}                                       {0}", panel_x + 10, panel_y + 60, font)
    draw_text(f"Solar farm                                       {0}                                       {0}", panel_x + 10, panel_y + 100, font)
    draw_text(f"Nuclear plant                                    {0}                                       {0}", panel_x + 10, panel_y + 140, font)
    # This part is to update the worker count in the new infrastructure layout.
    draw_text(f"Unassigned workers: {workers - workers_in_training()}",
              panel_x + 10, panel_y + 180, font)

    # Training panel
    panel2_x = panel_x + panel_width + 20
    draw_panel(panel2_x, panel_y, panel_width, panel_height, "TRAINING & HIRING")

    draw_text("Workers to train", panel2_x + 10, panel_y + 34, heading_font)

    # This part is to draw the 1, 2 and 4 choices inside the new training panel.
    for count, button in training_buttons.items():
        color = GREEN if training_count == count else LIGHT_GRAY
        pygame.draw.rect(screen, color, button, border_radius=5)
        pygame.draw.rect(screen, BLACK, button, 1, border_radius=5)
        label = heading_font.render(str(count), True, BLACK)
        screen.blit(label, label.get_rect(center=button.center))

    # This part is to show the batch cost, duration and available workers.
    draw_text(f"Cost: ${training_count * training_cost} ($2 each) | Duration: 5 turns",
              panel2_x + 10, panel_y + 60, font)
    draw_text(f"Available: {available_untrained_workers()} | In training: {workers_in_training()}",
              panel2_x + 10, panel_y + 78, font)

    # This part is to draw the Start Training button at its new clickable position.
    reason = training_reason()
    pygame.draw.rect(screen, GRAY if reason else GREEN,
                     start_training_button, border_radius=5)
    pygame.draw.rect(screen, BLACK, start_training_button, 1, border_radius=5)
    label = heading_font.render("START TRAINING", True, BLACK)
    screen.blit(label, label.get_rect(center=start_training_button.center))
    draw_training_message(reason or training_message)

    # This part is to fit up to five training batches into two small columns.
    if not training_queue:
        draw_text("Training queue: empty", panel2_x + 10, panel_y + 160, font)
    else:
        for index, batch in enumerate(training_queue):
            column = index // 3
            row = index % 3
            draw_text(f"{batch['workers']} workers | {batch['turns_left']} turns left",
                      panel2_x + 10 + column * 190,
                      panel_y + 156 + row * 14, small_font)

    # Game rules
    panel3_x = panel2_x + panel_width + 20
    draw_panel( panel3_x, panel_y, panel_width - 100, panel_height, "POPULATION RULES")
    draw_text("Lose 1 worker each turn", panel3_x + 10, panel_y + 25, font)
    draw_text("Gain 1 worker each turn", panel3_x + 10, panel_y + 60, font)
    draw_text("50% chance to gain 1 additional worker", panel3_x + 10, panel_y + 100, small_font)


# Main game area
    #draw_panel(40, 515, 1120, 220, "ENERGY TRANSITION SIMULATION")

#draw_panel( 600, 585, 560, 155,  "END-OF-TURN SUMMARY")

    #draw_text("Staffing check: —", 620, 635, font)
    #draw_text("Energy check: —", 620, 665, font)
    #draw_text("Income and expenses: —", 620, 695, font)

    # This part is to use the same rectangle for drawing and clicking End Turn.
    pygame.draw.rect(screen, GREEN, end_turn_button, border_radius=8)
    label = heading_font.render("END TURN", True, BLACK)
    screen.blit(label, label.get_rect(center=end_turn_button.center))
    draw_text("Time moves only when you click END TURN.", 315, 768, small_font)

    pygame.display.flip()


# Main game loop
running = True

while running:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        # This part is to handle a mouse click instead of advancing time automatically.
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                # This part is to end the current turn only when End Turn is clicked.
                if end_turn_button.collidepoint(event.pos):
                    take_turn()
                # This part is to start training without ending the current turn.
                elif start_training_button.collidepoint(event.pos):
                    start_training()
                # This part is to change the training choice before starting a batch.
                elif not trained_this_turn:
                    for count, button in training_buttons.items():
                        if button.collidepoint(event.pos):
                            training_count = count
                            training_message = "Choose your batch, then click START TRAINING."
                            break

    draw_game()
    # This part is to limit display refresh to 60 FPS, without advancing a game turn.
    clock.tick(60)

pygame.quit()