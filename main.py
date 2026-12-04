
import pygame

pygame.init()
# This part is to create a clock for the display refresh rate.
clock = pygame.time.Clock()

# Window setup
WIDTH = 1200
HEIGHT = 1600

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Energy Transition")

# Colors
WHITE = (255, 255, 255)
BLACK = (20, 20, 20)
GRAY = (225, 225, 225)
LIGHT_GRAY = (242, 242, 242)
GREEN = (145, 225, 145)

# Fonts
title_font = pygame.font.SysFont("Arial", 34, bold=True)
heading_font = pygame.font.SysFont("Arial", 22, bold=True)
font = pygame.font.SysFont("Arial", 18)
small_font = pygame.font.SysFont("Arial", 15)

# Game variables
money = 200
workers = 40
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
    1: pygame.Rect(900, 270, 65, 38),
    2: pygame.Rect(980, 270, 65, 38),
    4: pygame.Rect(1060, 270, 65, 38),
}
start_training_button = pygame.Rect(790, 395, 250, 40)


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
    pygame.draw.rect( screen, WHITE,  (x, y, width, height),   border_radius=8 )

    pygame.draw.rect( screen, BLACK,  (x, y, width, height),   2,   border_radius=8  )

    pygame.draw.rect(  screen, GRAY,   (x, y, width, 35),    border_radius=7 )

    draw_text(title, x + 12, y + 5, heading_font)


def draw_stat(x, title, value):
    pygame.draw.rect(   screen, LIGHT_GRAY,  (x, 115, 270, 75),  border_radius=7  )

    pygame.draw.rect( screen, BLACK,    (x, 115, 270, 75),  2,  border_radius=7)

    draw_text(title, x + 15, 122, font)
    draw_text(value, x + 15, 150, title_font)


def draw_game():
    screen.fill(WHITE)

    # Main heading
    draw_text(  "ENERGY TRANSITION", 40, 25, title_font)

    draw_text( f"Turn {turn}", 490, 35, heading_font)

    draw_text( "Allocate workers and resources to keep society running.", 42, 75, font )

    # Resource cards
    draw_stat(40, "Money", f"${money}")
    draw_stat(330, "Total workers", workers)
    draw_stat(620, "Educated workers", educated)
    draw_stat(910, "Income / turn", "$20")

    # Infrastructure panel
    draw_panel( 40, 220, 550, 340, "INFRASTRUCTURE & WORKER ALLOCATION")

    draw_text("Facility", 60, 270, heading_font)
    draw_text("Workers", 230, 270, heading_font)
    draw_text("Energy", 400, 270, heading_font)

    draw_text("Fossil fuel plant", 60, 320, font)
    draw_text("Solar farm", 60, 370, font)
    draw_text("Nuclear plant", 60, 420, font)

    for y in [310, 360, 410]:
        pygame.draw.line(  screen, GRAY,  (55, y + 35), (570, y + 35), 1)

    # This part is to show the number of workers not currently in training.
    draw_text(f"Unassigned workers: {workers - workers_in_training()}", 60, 485, font)

    # Training panel
    draw_panel(620, 220, 540, 340, "TRAINING & HIRING")

    draw_text("Workers to train", 645, 275, heading_font)

    # This part is to draw the training choices and highlight the selected number.
    for count, button in training_buttons.items():
        color = GREEN if training_count == count else LIGHT_GRAY
        pygame.draw.rect(screen, color, button, border_radius=7)
        pygame.draw.rect(screen, BLACK, button, 1, border_radius=7)
        label = heading_font.render(str(count), True, BLACK)
        screen.blit(label, label.get_rect(center=button.center))

    # This part is to show the selected batch, total cost and available workers.
    draw_text(f"Selected: {training_count} workers | Total cost: ${training_count * training_cost}",
              645, 320, font)
    draw_text("Cost: $2 per worker | Duration: 5 turns", 645, 346, font)
    draw_text(f"Available for training: {available_untrained_workers()}",
              645, 371, small_font)

    # This part is to draw Start Training and show why training is unavailable.
    reason = training_reason()
    button_color = GRAY if reason else GREEN
    pygame.draw.rect(screen, button_color, start_training_button, border_radius=8)
    label = heading_font.render("START TRAINING", True, BLACK)
    screen.blit(label, label.get_rect(center=start_training_button.center))
    draw_text(reason or training_message, 645, 445, small_font)

    # This part is to show each training batch and its remaining turns.
    if not training_queue:
        draw_text("Training queue: empty", 645, 478, font)
    else:
        for index, batch in enumerate(training_queue):
            draw_text(f"{batch['workers']} workers | {batch['turns_left']} turns left",
                      645, 471 + index * 16, small_font)

    # Bottom panels
    draw_panel( 40, 585, 530, 155, "POPULATION RULES")

    draw_text("Lose 1 worker each turn", 60, 635, font)
    draw_text("Gain 1 worker each turn", 60, 665, font)
    draw_text("50% chance to gain 1 additional worker", 60, 695, small_font)

    draw_panel( 600, 585, 560, 155,  "END-OF-TURN SUMMARY")

    draw_text("Staffing check: —", 620, 635, font)
    draw_text("Energy check: —", 620, 665, font)
    draw_text("Income and expenses: —", 620, 695, font)

    # This part is to draw End Turn and remind the player that turns are manual.
    pygame.draw.rect( screen, GREEN, end_turn_button, border_radius=8)

    draw_text("END TURN", 105, 762, heading_font)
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

