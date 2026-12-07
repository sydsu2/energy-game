
from pathlib import Path

import pygame

pygame.init()
# This part is to limit the display refresh rate without advancing a turn.
clock = pygame.time.Clock()

# Window setup
WIDTH = 1200
HEIGHT = 1000

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Sustainable city")

# This part is to find the background beside main.py, regardless of the terminal folder.
background_path = Path(__file__).resolve().parent / "image.png"
# This part is to load and resize the background once instead of every frame.
bg_image = pygame.image.load(str(background_path)).convert()
bg_image = pygame.transform.scale(bg_image, (WIDTH, 500))


# Load energy infrastructure images
fossil_image = pygame.image.load("fossil_plant.png").convert_alpha()
solar_image = pygame.image.load("solar_farm.png").convert_alpha()
nuclear_image = pygame.image.load("nuclear_plant.png").convert_alpha()

# Resize images while keeping their proportions
def resize_building(image, height):
    width = int(image.get_width() * height / image.get_height())
    return pygame.transform.smoothscale(image, (width, height))

fossil_image = resize_building(fossil_image, 105)
solar_image = resize_building(solar_image, 100)
nuclear_image = resize_building(nuclear_image, 105)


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
game_over = False

#assigned workers
assigned_trained = 0
assigned_untrained = 0

#build message
build_message = "Click a Build button to construct a plant."

# Energy infrastructure variables 
fossil_plants = 0
solar_plants = 0
nuclear_plants = 0

# Building costs
fossil_cost = 10
solar_cost = 20
nuclear_cost = 20

#energy production and demand values
#demand
Energy_per_worker_demanded = 25000
#supply
Fossil_supply = 200000
Solar_supply = 100000
Nuclear_supply = 300000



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

# This part is to store the Rules tab state and its clickable areas.
show_rules = False
rules_button = pygame.Rect(960, 40, 110, 34)
rules_tab = pygame.Rect(180, 100, 840, 680)
rules_x_button = pygame.Rect(rules_tab.right - 48, rules_tab.top + 16, 30, 30)
rules_close_button = pygame.Rect(rules_tab.right - 136, rules_tab.bottom - 54, 112, 32)
rules_font = pygame.font.SysFont("Arial", 15)
rules_heading_font = pygame.font.SysFont("Arial", 17, bold=True)

# This part is to collect the current team rules in one place.
rules_sections = [
    ("GOAL", "Manage workers and energy resources to keep society running. "
     "Balance electricity supply, the budget and the environmental score."),
    ("STARTING RESOURCES", "$200, 40 total workers, 10 educated workers and "
     "an environmental score of 50. Educated workers are part of the total workforce."),
    ("TAKING A TURN", "Plan your actions first. Time moves only when you click END TURN. "
     "Reading or closing Rules does not advance the turn or change your resources."),
    ("WORKERS AND ENERGY", "The three facility types are fossil fuel, solar and nuclear. "
     "Workers in training are unavailable for work. Educated workers cannot train again."),
    ("TRAINING", "Choose 1, 2 or 4 workers, then click START TRAINING. "
     "Training costs $2 per worker and you may start one batch per turn. "
     "A batch graduates after five END TURN clicks and joins the educated workforce. "
     "You need enough money and available untrained workers to start."),
    ("POPULATION RULES", "Each turn, lose 1 worker and gain 1 worker. "
     "There is also a 50% chance to gain 1 additional worker."),
]



# this makes the buttons for building
build_buttons = {
    "fossil": pygame.Rect(345, 176, 85, 24),
    "solar": pygame.Rect(345, 216, 85, 24),
    "nuclear": pygame.Rect(345, 256, 85, 24),
}


# This part is to count all workers who are currently in training.
def workers_in_training():
    return sum(batch["workers"] for batch in training_queue)


# This part is to count untrained workers who are available for training.
def available_untrained_workers():
    # Trainees cannot work, and educated workers cannot train a second time.
    return max(0, workers - educated - workers_in_training() - assigned_untrained)

# this is to count the trained workers
def available_trained_workers():
    return max(0, educated - assigned_trained)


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

#this is to calculate energy demanded 
def energy_demand():
    return workers * Energy_per_worker_demanded

#this is to calculate the energy supplied 
def energy_supplied():
    return (
        fossil_plants * Fossil_supply
        + solar_plants * Solar_supply
        + nuclear_plants * Nuclear_supply
    )


# This part is to update training and start the next turn when End Turn is clicked.
def take_turn():
    global turn, trained_this_turn, training_message, money

#income and expences cost

    income = 0.5 * workers
    maintenance_cost = fossil_plants * 5 + solar_plants * 10 + nuclear_plants * 10
    expences = maintenance_cost


    money += income - expences


    # Only the END TURN button calls this function.
    # Charles can calculate this turn's energy and money here later.
    graduated = update_training()
    turn += 1
    trained_this_turn = False

    if graduated:
        training_message = f"{graduated} workers graduated and can work this turn."
    else:
        training_message = "Plan your actions, then click END TURN when ready."



#this builds the infrastructure (updated to account for the demand for both workers and money not just )
def build_energy(source):
    global money
    global fossil_plants, solar_plants, nuclear_plants
    global assigned_trained, assigned_untrained
    global build_message
    global environmental_score
    global game_over

    # Check whether there are enough workers and money.

    if source == "fossil":

        if money < fossil_cost:
            build_message = "Not enough money!"
            return

        if available_untrained_workers() >= 2:
            assigned_untrained += 2

        elif available_trained_workers() >= 1:
            assigned_trained += 1

        else:
            build_message = "Not enough available workers!"
            return

        money -= fossil_cost
        fossil_plants += 1
        environmental_score -= 7  # Fossil plants reduce environmental score
        if environmental_score <= 0:
            game_over = True
        build_message = "Fossil plant successfully built!"


    elif source == "solar":

        if money < solar_cost:
            build_message = "Not enough money!"
            return

        if available_untrained_workers() >= 2:
            assigned_trained += 2

        elif available_trained_workers() >= 1:
            assigned_trained += 1

        else:
            build_message = "Not enough available workers!"
            return

        money -= solar_cost
        solar_plants += 1
        build_message = "Solar plant successfully built!"


    elif source == "nuclear":

        if money < nuclear_cost:
            build_message = "Not enough money!"
            return

        # Option 1: Use 4 educated workers.
        if available_trained_workers() >= 4:
            assigned_trained += 4

        # Option 2: Use 2 educated and 4 uneducated.
        elif (
            available_trained_workers() >= 2
            and available_untrained_workers() >= 4
        ):
            assigned_trained += 2
            assigned_untrained += 4

        else:
            build_message = "Not enough workers for nuclear plant!"
            return

        money -= nuclear_cost
        nuclear_plants += 1
        environmental_score -= 5  # Nuclear plants reduce environmental score
        if environmental_score <= 0:
            game_over = True
        build_message = "Nuclear plant successfully built!"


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


# This part is to wrap rules text within the tab and return the next line position.
def draw_rules_text(text, x, y, width):
    line = ""
    for word in text.split():
        next_line = f"{line} {word}".strip()
        if rules_font.size(next_line)[0] > width and line:
            draw_text(line, x, y, rules_font)
            y += 22
            line = word
        else:
            line = next_line
    if line:
        draw_text(line, x, y, rules_font)
        y += 22
    return y


# This part is to draw a closable Rules tab above the game interface.
def draw_rules_tab():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 110))
    screen.blit(overlay, (0, 0))
    pygame.draw.rect(screen, WHITE, rules_tab, border_radius=12)
    pygame.draw.rect(screen, DARK_GREEN, rules_tab, 2, border_radius=12)
    draw_text("GAME RULES", rules_tab.x + 26, rules_tab.y + 22,
              rules_heading_font, DARK_GREEN)
    pygame.draw.line(screen, GRAY, (rules_tab.x + 24, rules_tab.y + 62),
                     (rules_tab.right - 24, rules_tab.y + 62), 1)

    pygame.draw.rect(screen, LIGHT_GRAY, rules_x_button, border_radius=5)
    label = rules_heading_font.render("X", True, BLACK)
    screen.blit(label, label.get_rect(center=rules_x_button.center))
    y = rules_tab.y + 82
    for heading, text in rules_sections:
        draw_text(heading, rules_tab.x + 26, y, rules_heading_font, DARK_GREEN)
        y = draw_rules_text(text, rules_tab.x + 26, y + 26, rules_tab.width - 52) + 14

    pygame.draw.rect(screen, GREEN, rules_close_button, border_radius=6)
    label = rules_heading_font.render("CLOSE", True, BLACK)
    screen.blit(label, label.get_rect(center=rules_close_button.center))
    draw_text("Press Esc or close this tab to return to your current turn.",
              rules_tab.x + 26, rules_tab.bottom - 47, rules_font)


def draw_energy_stat(x, title, value):
    pygame.draw.rect(screen, LIGHT_GRAY, (x, 35, 150, 60), border_radius=7)
    pygame.draw.rect(screen, BLACK, (x, 35, 150, 60), 2, border_radius=7)
    draw_text(title, x + 8, 40, small_font)
    draw_text(value, x + 8, 60, font)


def draw_built_plants():

    buildings = []

    # Add buildings according to the number constructed
    buildings.extend([fossil_image] * fossil_plants)
    buildings.extend([solar_image] * solar_plants)
    buildings.extend([nuclear_image] * nuclear_plants)

    # Display buildings in the city
    start_x = 100
    start_y = 630
    spacing = 120
    max_per_row = 8

    for i, building in enumerate(buildings):

        column = i % max_per_row
        row = i // max_per_row

        x = start_x + column * spacing
        y = start_y - row * 110

        screen.blit(building, (x, y))


def draw_game_over():

    # Dark transparent overlay
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 180))
    screen.blit(overlay, (0, 0))

    # Game over title
    game_over_font = pygame.font.SysFont("Arial", 65, bold=True)
    message_font = pygame.font.SysFont("Arial", 25)

    title = game_over_font.render("GAME OVER", True, (255, 80, 80))
    message = message_font.render(
        "Your environmental score has reached zero!",
        True, WHITE
    )

    screen.blit(
        title,
        title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40))
    )

    screen.blit(
        message,
        message.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 40))
    )


def draw_game():
    screen.fill(GAME_BACKGROUND)
    screen.blit(bg_image, (0, 350))

    # Display all constructed energy plants
    draw_built_plants()

    # Heading and stat cards
    draw_text("ENERGY TRANSITION", 40, 10, title_font)
    draw_text(f"Turn {turn}", WIDTH - 100, 10, heading_font)
    draw_text("Allocate workers and resources to keep society running.", 42, 100, font)

    draw_stat(40, "Money", f"${money}")
    draw_stat(40 + 160 * 1, "Total workers", workers)
    draw_stat(40 + 160 * 2, "Educated workers", educated)
    draw_stat(40 + 160 * 3, "Environmental score", environmental_score)
    draw_stat(40 + 160 * 4, "Initial Income", "$20")
    draw_energy_stat(840, "Energy demand", f"{energy_demand():,} MWh")
    draw_energy_stat(1000, "Energy supplied", f"{energy_supplied():,} MWh")

    # Infrastructure panel
    panel_x = 40
    panel_y = 120
    panel_width = 400
    panel_height = 215
    draw_panel(panel_x, panel_y, panel_width, panel_height, "INFRASTRUCTURE")
    draw_text("Facility", panel_x + 10, panel_y + 28, heading_font)
    draw_text("Number", panel_x + 160, panel_y + 28, heading_font)
    draw_text("Cost", panel_x + 300, panel_y + 28, heading_font)
    draw_text(f"Fossil fuel plant          {fossil_plants}", panel_x + 10, panel_y + 60, font)
    draw_text(f"Solar farm                    {solar_plants}", panel_x + 10, panel_y + 100, font)
    draw_text(f"Nuclear plant               {nuclear_plants}", panel_x + 10, panel_y + 140, font)

    # Build buttons
    costs = {"fossil": fossil_cost, "solar": solar_cost, "nuclear": nuclear_cost}
    for source, rect in build_buttons.items():
        pygame.draw.rect(screen, GREEN, rect, border_radius=5)
        pygame.draw.rect(screen, BLACK, rect, 1, border_radius=5)
        label = small_font.render(f"Build (${costs[source]})", True, BLACK)
        screen.blit(label, label.get_rect(center=rect.center))

    # Unassigned workers and build message
    unassigned = available_untrained_workers() + available_trained_workers()
    draw_text(f"Unassigned workers: {unassigned}", panel_x + 10, panel_y + 172, font)
    draw_text(build_message, panel_x + 10, panel_y + 192, small_font, DARK_GREEN)

    # Training panel
    panel2_x = panel_x + panel_width + 20
    draw_panel(panel2_x, panel_y, panel_width, panel_height, "TRAINING & HIRING")
    draw_text("Workers to train", panel2_x + 10, panel_y + 34, heading_font)

    for count, button in training_buttons.items():
        color = GREEN if training_count == count else LIGHT_GRAY
        pygame.draw.rect(screen, color, button, border_radius=5)
        pygame.draw.rect(screen, BLACK, button, 1, border_radius=5)
        label = heading_font.render(str(count), True, BLACK)
        screen.blit(label, label.get_rect(center=button.center))

    draw_text(f"Cost: ${training_count * training_cost} ($2 each) | Duration: 5 turns",
              panel2_x + 10, panel_y + 60, font)
    draw_text(f"Available: {available_untrained_workers()} | In training: {workers_in_training()}",
              panel2_x + 10, panel_y + 78, font)

    reason = training_reason()
    pygame.draw.rect(screen, GRAY if reason else GREEN, start_training_button, border_radius=5)
    pygame.draw.rect(screen, BLACK, start_training_button, 1, border_radius=5)
    label = heading_font.render("START TRAINING", True, BLACK)
    screen.blit(label, label.get_rect(center=start_training_button.center))
    draw_training_message(reason or training_message)

    if not training_queue:
        draw_text("Training queue: empty", panel2_x + 10, panel_y + 160, font)
    else:
        for index, batch in enumerate(training_queue):
            column = index // 3
            row = index % 3
            draw_text(f"{batch['workers']} workers | {batch['turns_left']} turns left",
                      panel2_x + 10 + column * 190,
                      panel_y + 156 + row * 14, small_font)

    # Rules button
    pygame.draw.rect(screen, GREEN, rules_button, border_radius=6)
    pygame.draw.rect(screen, DARK_GREEN, rules_button, 1, border_radius=6)
    label = heading_font.render("RULES", True, BLACK)
    screen.blit(label, label.get_rect(center=rules_button.center))

    # End Turn button
    pygame.draw.rect(screen, GREEN, end_turn_button, border_radius=8)
    label = heading_font.render("END TURN", True, BLACK)
    screen.blit(label, label.get_rect(center=end_turn_button.center))
    draw_text("Time moves only when you click END TURN.", 315, 768, small_font)

    # Rules tab goes last so it sits on top
    if show_rules:
        draw_rules_tab()

    # Displays GAME OVER when environmental score less or equal to zero
    if game_over:
        draw_game_over()

    pygame.display.flip()

# Main game loop
running = True

while running:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif game_over:
            pass

        # Close Rules with Esc
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            show_rules = False

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            # While the Rules tab is open, it gets the click and nothing underneath does
            if show_rules:
                if (rules_x_button.collidepoint(event.pos)
                        or rules_close_button.collidepoint(event.pos)
                        or not rules_tab.collidepoint(event.pos)):
                    show_rules = False

            elif rules_button.collidepoint(event.pos):
                show_rules = True

            elif end_turn_button.collidepoint(event.pos):
                take_turn()

            elif start_training_button.collidepoint(event.pos):
                start_training()

            else:
                # Build buttons
                for source, button in build_buttons.items():
                    if button.collidepoint(event.pos):
                        build_energy(source)
                        break

                # Training batch size buttons (1, 2, 4)
                if not trained_this_turn:
                    for count, button in training_buttons.items():
                        if button.collidepoint(event.pos):
                            training_count = count
                            training_message = "Choose your batch, then click START TRAINING."

    draw_game()
    clock.tick(60)

pygame.quit()
