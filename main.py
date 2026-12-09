from pathlib import Path
import pygame
import random
pygame.init()

# This part is to limit the display refresh rate without advancing a turn.
clock = pygame.time.Clock()

# Window setup
WIDTH = 1280
HEIGHT = 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Sustainable city")

# This part is to find the background beside main.py, regardless of the terminal folder.
background_path = Path(__file__).resolve().parent / "image.png"

# This part is to load and resize the background once instead of every frame.
bg_image = pygame.image.load(str(background_path)).convert()
picture_scale = min(788 / bg_image.get_width(), 310 / bg_image.get_height())
bg_image = pygame.transform.smoothscale(bg_image,
    (round(bg_image.get_width() * picture_scale), round(bg_image.get_height() * picture_scale)))

# Load energy infrastructure images
fossil_image = pygame.image.load(str(background_path.parent / "fossil_plant.png")).convert_alpha()
solar_image = pygame.image.load(str(background_path.parent / "solar_farm.png")).convert_alpha()
nuclear_image = pygame.image.load(str(background_path.parent / "nuclear_plant.png")).convert_alpha()

# Resize images while keeping their proportions
def resize_building(image, height):
    width = int(image.get_width() * height / image.get_height())
    return pygame.transform.smoothscale(image, (width, height))
fossil_image = resize_building(fossil_image, 100)
solar_image = resize_building(solar_image, 90)
nuclear_image = resize_building(nuclear_image, 100)
factory_icons = {
    "fossil": resize_building(fossil_image, 70),
    "solar": resize_building(solar_image, 70),
    "nuclear": resize_building(nuclear_image, 70),
}

# Colors
WHITE = (255, 255, 255)
BLACK = (32, 60, 52)
GRAY = (221, 229, 220)
LIGHT_GRAY = (240, 245, 239)
GREEN = (34, 105, 78)
GAME_BACKGROUND = (242, 245, 241)
DARK_GREEN = (34, 105, 78)
MUTED = (104, 122, 112)
RED = (182, 78, 66)

# Fonts
title_font = pygame.font.SysFont("Arial", 30, bold=True)
heading_font = pygame.font.SysFont("Arial", 18, bold=True)
font = pygame.font.SysFont("Arial", 16)
small_font = pygame.font.SysFont("Arial", 13)
label_font = pygame.font.SysFont("Arial", 12)
button_font = pygame.font.SysFont("Arial", 14, bold=True)
number_font = pygame.font.SysFont("Arial", 24, bold=True)

# random chance for workers
chance_add_extra_worker = 0.50
chance_lose_extra_worker = 0.0

# Game variables
money = 200
workers = 40
environmental_score = 100
educated = 10
turn = 1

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
#seasonal demand
season = 0
seasonal_energy_per_worker_demanded  = [25000, 30000, 20000, 35000]

#supply
Fossil_supply = 200000
Solar_supply = 100000
Nuclear_supply = 300000


#this is for energy trade in event of a shortage
energy_price = 0.00005
energy_bought = 0
energy_shortage = 0



# This part is to define the End Turn button area for drawing and clicks.
# https://www.pygame.org/docs/ref/rect.html#pygame.Rect.collidepoint
end_turn_button = pygame.Rect(987, 746, 265, 44)

# This part is to store the training choices, cost, duration and progress.
# workers is the total headcount; educated workers are part of that total.
training_count = 4
training_cost = 2
training_duration = 5
training_queue = []
trained_this_turn = False
low_environment_turns = 0
game_over = False
failure_message = ""
message = ""
message_until = 0
plant_staff = {"fossil": [], "solar": [], "nuclear": []}
training_message = "Choose 1, 2 or 4 workers, then click START TRAINING."

# This part is to define the clickable areas for choosing 1, 2 or 4 workers.
training_buttons = {
    1: pygame.Rect(850, 512, 52, 36),
    2: pygame.Rect(912, 512, 52, 36),
    4: pygame.Rect(974, 512, 52, 36),
}
start_training_button = pygame.Rect(850, 568, 384, 38)

# This part is to store the Rules tab state and its clickable areas.
show_rules = True
rules_button = pygame.Rect(747, 750, 98, 38)
new_game_button = pygame.Rect(857, 750, 116, 38)
restart_button = pygame.Rect(460, 445, 280, 40)
rules_tab = pygame.Rect(180, 80, 920, 680)
rules_x_button = pygame.Rect(rules_tab.right - 48, rules_tab.top + 16, 30, 30)
rules_close_button = pygame.Rect(rules_tab.right - 136, rules_tab.bottom - 54, 112, 32)
rules_font = pygame.font.SysFont("Arial", 15)
rules_heading_font = pygame.font.SysFont("Arial", 17, bold=True)

# This part is to collect the current team rules in one place.
rules_sections = [
    ("GOAL", "Keep running: meet energy demand, earn money and avoid heavy pollution. There is no turn limit. Start with $200 and 40 workers, including 10 trained workers."),
    ("PLANTS", "Fossil: $10, 200,000 MWh, $5 upkeep per turn; this is the polluting type. Solar: $20, 100,000 MWh, $10 upkeep. Nuclear: $20, 300,000 MWh, $10 upkeep. Solar and nuclear are clean in this game."),
    ("STAFF", "Fossil and solar use 2 ordinary workers or 1 trained worker. Nuclear uses 4 trained workers, or 2 trained plus 4 ordinary. Remove a plant to release its staff and recover 25% of its build cost."),
    ("TRAINING", "Choose 1, 2 or 4 workers. Training costs $2 each and takes five End Turn clicks. One batch per turn. Trainees cannot work. Graduates become trained workers within the same total workforce."),
    ("SCORE", "Environment = 100 x (1 - fossil plants / all plants). No plants means a score of 100. For example, 1 fossil and 1 solar gives 50."),
    ("END TURN", "Income = $0.50 x total workers, minus plant upkeep. Only End Turn advances time. Money below $0, or a score below 20 for five consecutive turns, ends the game. Click New game to restart."),
]

# this makes the buttons for building
build_buttons = {
    "fossil": pygame.Rect(44, 371, 211, 30),
    "solar": pygame.Rect(458, 371, 211, 30),
    "nuclear": pygame.Rect(872, 371, 211, 30),
}
remove_buttons = {
    "fossil": pygame.Rect(267, 371, 141, 30),
    "solar": pygame.Rect(681, 371, 141, 30),
    "nuclear": pygame.Rect(1095, 371, 141, 30),
}

# This part is to count all workers who are currently in training.
def workers_in_training():
    return sum(batch["workers"] for batch in training_queue)

# This part is to count untrained workers who are available for training.
def available_untrained_workers():
    return max(0, workers - educated - workers_in_training() - assigned_untrained)

# this is to count the trained workers
def available_trained_workers():
    return max(0, educated - assigned_trained)

# This part is to check whether training is allowed and explain any limit.
def training_reason():
    if game_over:
        return "This game has ended."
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
    return workers * seasonal_energy_per_worker_demanded[season]

#this is to calculate the energy supplied
def energy_supplied():
    return (
        fossil_plants * Fossil_supply
        + solar_plants * Solar_supply
        + nuclear_plants * Nuclear_supply
    )






# This part is to update training and start the next turn when End Turn is clicked.
def take_turn():
    global season
    global turn, trained_this_turn, training_message, money
    global low_environment_turns, game_over, failure_message
    if game_over:
        return


#this part adds workers
    global workers

    # always gain 1 worker
    workers += 1
    
    # chance for a extra worker
    if random.random() < chance_add_extra_worker:
        workers += 1

#this affects chance to lose a extra worker


    global chance_lose_extra_worker 
    chance_lose_extra_worker = (100 - environmental_score)/100

#this part loses workers

#loses a worker

    if workers > 0:
        workers -= 1

#chance to lose 1 more depending on score 

    if workers > 0 and random.random() < chance_lose_extra_worker:
        workers -= 1


    buy_energy()
    
    # This part is to keep Charles's income and maintenance calculation.
    income = 0.5 * workers
    maintenance_cost = fossil_plants * 5 + solar_plants * 10 + nuclear_plants * 10
    money += income - maintenance_cost
    graduated = update_training()
    if graduated:
        training_message = f"{graduated} workers graduated and can work this turn."
        show_message(training_message)
    else:
        training_message = ""
    update_environment()
    if environmental_score < 20:
        low_environment_turns += 1
    else:
        low_environment_turns = 0
    if money < 0:
        failure_message = "Money is below $0. Your game has ended."
    elif low_environment_turns >= 5:
        failure_message = "Environment stayed below 20 for five turns. Your game has ended."
    game_over = bool(failure_message)
    if not game_over:
        turn += 1
        if (turn - 1) % 3 == 0:
            season = (season + 1) % 4
        trained_this_turn = False

#this builds the infrastructure (updated to account for the demand for both workers and money not just )
def build_energy(source):
    global money
    global fossil_plants, solar_plants, nuclear_plants
    global assigned_trained, assigned_untrained
    global build_message
    staff_before = (assigned_untrained, assigned_trained)
    if game_over:
        return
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
        build_message = "Fossil plant successfully built!"
    elif source == "solar":
        if money < solar_cost:
            build_message = "Not enough money!"
            return
        if available_untrained_workers() >= 2:
            assigned_untrained += 2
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
        if available_trained_workers() >= 4:
            assigned_trained += 4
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
        build_message = "Nuclear plant successfully built!"
    # This part is to remember staff so removal can return the exact workers.
    plant_staff[source].append((assigned_untrained - staff_before[0],
                                assigned_trained - staff_before[1]))
#removed this bc it caused a bug
#     update_environment()

# This part is to score only the share of clean factories. (old score system)
#def update_environment():
#    global environmental_score
#    total = fossil_plants + solar_plants + nuclear_plants
#    environmental_score = round(100 * (1 - fossil_plants / total), 1) if total else 100

#updated environmental score

def update_environment():


    global environmental_score
    current_score = environmental_score
    total = fossil_plants + solar_plants + nuclear_plants
    if total <= 0:
        change = 5.0
    else:
        fossil_percent = (fossil_plants/total) * 100

        if fossil_percent == 0:
            change = 5.0
        elif fossil_percent <= 5.0:
            change = 4.0
        elif fossil_percent <= 10.0:
            change = 3.0
        elif fossil_percent <= 15:
            change = 2.0
        else:
            change = -(fossil_percent * 0.05)

    environmental_score = round(max(0.0, min(100.0, current_score + change)), 1)







#this is the shortage(if there is one) in energy

def calculate_energy_shortage():
    global energy_shortage
    energy_shortage = max (0, energy_demand() - energy_supplied())
    return energy_shortage

#this part is to buy energy
def buy_energy():
    global money, energy_bought, workers
    calculate_energy_shortage()
    cost_for_energy = energy_shortage * energy_price

    if energy_shortage > 0:
        if money >= cost_for_energy:
            money -= cost_for_energy
            energy_bought = energy_shortage
        else:
            energy_bought = 0
            workers -= 1     
    else:
        #buy nothing if no shortage
        energy_bought = 0





# This part is to remove one plant and release its staff.
def remove_energy(source):
    global money, fossil_plants, solar_plants, nuclear_plants
    global assigned_untrained, assigned_trained
    if game_over:
        return
    if not plant_staff[source]:
        show_message("There is no plant of this type to remove.")
        return
    ordinary, trained = plant_staff[source].pop()
    assigned_untrained -= ordinary
    assigned_trained -= trained
    if source == "fossil":
        fossil_plants -= 1
        cost = fossil_cost
    elif source == "solar":
        solar_plants -= 1
        cost = solar_cost
    else:
        nuclear_plants -= 1
        cost = nuclear_cost
    money += cost * 0.25
#removed this bc it caused a bug 
#    update_environment()
    show_message(f"Removed {source} plant. Workers released; ${cost * 0.25:g} refunded.")

# This part is to display a short message without stopping the Pygame loop.
def show_message(text):
    global message, message_until
    message = text
    message_until = pygame.time.get_ticks() + 3000

def new_game():
    global season
    global money, workers, educated, environmental_score, turn
    global fossil_plants, solar_plants, nuclear_plants, assigned_untrained, assigned_trained
    global low_environment_turns, game_over, failure_message, trained_this_turn, show_rules
    global training_message, build_message, message
    money, workers, educated, environmental_score, turn = 200, 40, 10, 100, 1
    season = 0
    fossil_plants = solar_plants = nuclear_plants = 0
    assigned_untrained = assigned_trained = low_environment_turns = 0
    game_over = trained_this_turn = False
    failure_message = message = training_message = ""
    build_message = "Click a Build button to construct a plant."
    training_queue.clear()
    for staff in plant_staff.values():
        staff.clear()
    show_rules = True

def draw_text(text, x, y, font, color=BLACK):
    image = font.render(str(text), True, color)
    screen.blit(image, (x, y))

def draw_panel(x, y, width, height, title):
    pygame.draw.rect(screen, WHITE, (x, y, width, height), border_radius=14)
    pygame.draw.rect(screen, GRAY, (x, y, width, height), 1, border_radius=14)
    if title:
        draw_text(title, x + 18, y + 18, heading_font, DARK_GREEN)

def draw_stat(x, title, value, note, color=BLACK):
    draw_panel(x, 86, 294, 90, "")
    draw_text(title, x + 18, 98, label_font, MUTED)
    value_font = number_font if len(str(value)) < 18 else heading_font
    draw_text(value, x + 18, 120, value_font, color)
    draw_text(note, x + 18, 155, small_font, MUTED)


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
    label = rules_heading_font.render("CLOSE", True, WHITE)
    screen.blit(label, label.get_rect(center=rules_close_button.center))
    draw_text("Press Esc or close this tab to return to your current turn.",
              rules_tab.x + 26, rules_tab.bottom - 47, rules_font)


def draw_built_plants():
    buildings = []
    buildings.extend([fossil_image] * fossil_plants)
    buildings.extend([solar_image] * solar_plants)
    buildings.extend([nuclear_image] * nuclear_plants)
    start_x = 100
    start_y = 600
    spacing = 110
    max_per_row = 6
    for i, building in enumerate(buildings):
        column = i % max_per_row
        row = i // max_per_row
        x = start_x + column * spacing
        y = start_y - row * 110
        screen.blit(building, (x, y))

def draw_game():
    screen.fill(GAME_BACKGROUND)
    draw_text("SUSTAINABLE CITY", 28, 20, title_font)
    draw_text(f"Turn {turn:02}", 1160, 24, heading_font)
    draw_text("No turn limit", 1160, 52, label_font, MUTED)
    total = fossil_plants + solar_plants + nuclear_plants
    draw_stat(28, "CITY BUDGET", f"${money:,.2f}", f"Income ${workers * 0.5:.2f} / turn")
    supplied, demand = energy_supplied(), energy_demand()
    met = min(100, supplied / demand * 100) if demand else 100
    draw_stat(338, "ENERGY SUPPLY / DEMAND", f"{supplied:,} / {demand:,}", f"MWh  /  {met:.0f}% met")
    draw_stat(648, "ENVIRONMENT", f"{environmental_score:.1f} / 100",
              f"Polluting plants: {fossil_plants} / {total}", RED if environmental_score < 20 else DARK_GREEN)
    draw_stat(958, "OUR PEOPLE", f"{workers} workers", f"{educated} trained / {workers_in_training()} in training")

    # This part is to restore the three factory cards, using Vic's new images.
    draw_text("01  BUILD YOUR ENERGY MIX", 28, 194, button_font, DARK_GREEN)
    plant_info = [
        ("fossil", "Fossil plant", fossil_plants, fossil_cost, Fossil_supply, 5,
         "Affordable power. Polluting factory.", "2 ordinary or 1 trained worker"),
        ("solar", "Solar farm", solar_plants, solar_cost, Solar_supply, 10,
         "Clean power. Fixed output each turn.", "2 ordinary or 1 trained worker"),
        ("nuclear", "Nuclear plant", nuclear_plants, nuclear_cost, Nuclear_supply, 10,
         "Steady clean power. Needs trained staff.", "4 trained, or 2 trained + 4 ordinary"),
    ]
    for index, (source, name, count, cost, output, upkeep, description, staff) in enumerate(plant_info):
        x = 28 + index * 414
        draw_panel(x, 220, 396, 190, "")
        icon = factory_icons[source]
        screen.blit(icon, (x + 15 + (74 - icon.get_width()) // 2, 227))
        draw_text(name, x + 96, 238, heading_font)
        draw_text(f"{count} built", x + 96, 267, small_font, DARK_GREEN)
        draw_text(description, x + 16, 305, small_font, MUTED)
        draw_text(f"{output:,} MWh / ${upkeep} upkeep per turn", x + 16, 328, small_font)
        draw_text(staff, x + 16, 349, small_font, MUTED)
        draw_button(build_buttons[source], f"+ Build  ${cost}", GREEN)
        draw_button(remove_buttons[source], f"- Remove  +${cost * 0.25:g}", WHITE)

    # This part is to keep the unlabelled city picture left and training right.
    draw_panel(28, 426, 788, 310, "")
    picture_x = 28 + (788 - bg_image.get_width()) // 2
    picture_y = 426 + (310 - bg_image.get_height()) // 2
    screen.blit(bg_image, (picture_x, picture_y))
    screen.set_clip(pygame.Rect(26, 424, 786, 308))
    draw_built_plants()
    screen.set_clip(None)
    draw_panel(832, 426, 420, 310, "02  PEOPLE & TRAINING")
    draw_text(f"Free: {available_untrained_workers()} ordinary / {available_trained_workers()} trained", 850, 478, small_font, MUTED)
    for count, rect in training_buttons.items():
        draw_button(rect, str(count), GREEN if training_count == count else LIGHT_GRAY)
    draw_text("$2 per worker", 1050, 526, small_font, MUTED)
    reason = training_reason()
    draw_button(start_training_button, f"Train {training_count} / ${training_count * training_cost}", GRAY if reason else GREEN)
    draw_text("5 turns to finish. One batch per turn.", 850, 615, small_font, MUTED)
    draw_text("TRAINING QUEUE", 850, 642, label_font, MUTED)
    if not training_queue:
        draw_text("No workers in training.", 850, 669, small_font, MUTED)
    for index, batch in enumerate(training_queue):
        x, y = 850 + (index % 2) * 198, 663 + (index // 2) * 22
        draw_text(f"{batch['workers']} workers / {batch['turns_left']} turns left", x, y, small_font, DARK_GREEN)

    draw_button(rules_button, "Rules", WHITE)
    draw_button(new_game_button, "New city", WHITE)
    draw_button(end_turn_button, "End turn  >", GREEN)
    if message and pygame.time.get_ticks() < message_until and not show_rules and not game_over:
        pygame.draw.rect(screen, WHITE, (28, 744, 680, 44), border_radius=8)
        draw_rules_text(message, 40, 751, 656)
    if game_over:
        draw_game_over()
    elif show_rules:
        draw_rules_tab()
    pygame.display.flip()

# This part is to reuse a simple Pygame rectangle for extra buttons.
def draw_button(rect, text, color):
    pygame.draw.rect(screen, color, rect, border_radius=8)
    pygame.draw.rect(screen, GRAY, rect, 1, border_radius=8)
    ink = WHITE if color == GREEN else BLACK
    label = button_font.render(text, True, ink)
    screen.blit(label, label.get_rect(center=rect.center))

def draw_game_over():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 110))
    screen.blit(overlay, (0, 0))
    pygame.draw.rect(screen, WHITE, (300, 250, 600, 260), border_radius=12)
    draw_text("GAME OVER", 330, 280, rules_heading_font)
    draw_rules_text(failure_message, 330, 330, 540)
    draw_button(restart_button, "New game", GREEN)

# This part is to use Vic's original clicking structure.
def handle_click(pos):
    global show_rules, training_count
    if game_over:
        if restart_button.collidepoint(pos):
            new_game()
    elif show_rules:
        if (rules_x_button.collidepoint(pos) or rules_close_button.collidepoint(pos)
                or not rules_tab.collidepoint(pos)):
            show_rules = False
    elif rules_button.collidepoint(pos):
        show_rules = True
    elif new_game_button.collidepoint(pos):
        new_game()
    elif end_turn_button.collidepoint(pos):
        take_turn()
    elif start_training_button.collidepoint(pos):
        start_training()
        show_message(training_message)
    else:
        for source, rect in build_buttons.items():
            if rect.collidepoint(pos):
                build_energy(source)
                show_message(build_message)
        for source, rect in remove_buttons.items():
            if rect.collidepoint(pos):
                remove_energy(source)
        for count, rect in training_buttons.items():
            if rect.collidepoint(pos):
                training_count = count
if __name__ == "__main__":
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                show_rules = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                handle_click(event.pos)
        draw_game()
        clock.tick(60)
    pygame.quit()
