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
fossil_image = resize_building(fossil_image, 75)
solar_image = resize_building(solar_image, 75)
nuclear_image = resize_building(nuclear_image, 75)
factory_icons = {
    "fossil": resize_building(fossil_image, 65),
    "solar": resize_building(solar_image, 65),
    "nuclear": resize_building(nuclear_image, 65),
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
# This part is to keep the difficulty values together for easy adjustments.
starting_money = 400
income_per_worker = 1.0
fossil_upkeep = 3
solar_upkeep = 2
nuclear_upkeep = 5
pollution_rate = 0.025

money = starting_money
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
training_cost = 1
training_duration = 3
training_queue = []
trained_this_turn = False
low_environment_turns = 0
game_over = False
failure_message = ""
message = ""
message_until = 0
plant_staff = {"fossil": [], "solar": [], "nuclear": []}
training_message = "Choose 1, 2 or 4 workers, then click START TRAINING."

# This part is to draw the next event interval using the agreed 15% / 60% / 25% split.
def random_event_interval():
    roll = random.random()
    if roll < 0.15:
        return random.randint(1, 4)
    if roll < 0.75:
        return random.randint(5, 8)
    return random.randint(9, 10)

# This part is to store incidents separately from the factory's normal operating staff.
factory_incidents = []
event_notices = []
event_turns_left = random_event_interval()
show_incidents = False
selected_incident = 0
earthquake_until = 0
plant_names = {"fossil": "Fossil plant", "solar": "Solar farm", "nuclear": "Nuclear plant"}
incidents_button = pygame.Rect(992, 20, 148, 38)
notice_close_button = pygame.Rect(500, 460, 280, 40)
notice_repair_button = pygame.Rect(330, 460, 295, 40)
notice_ignore_button = pygame.Rect(655, 460, 295, 40)
repair_button = pygame.Rect(330, 445, 330, 38)
incident_previous_button = pygame.Rect(330, 510, 100, 32)
incident_next_button = pygame.Rect(442, 510, 100, 32)
incident_close_button = pygame.Rect(820, 510, 130, 32)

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
    ("GOAL", f"Meet demand, earn money and limit pollution. No turn limit. Start: ${starting_money}; 40 workers, including 10 trained."),
    ("PLANTS", f"Fossil: ${fossil_cost}, {Fossil_supply:,} MWh, ${fossil_upkeep} upkeep per turn; this is the polluting type. Solar: ${solar_cost}, {Solar_supply:,} MWh, ${solar_upkeep} upkeep. Nuclear: ${nuclear_cost}, {Nuclear_supply:,} MWh, ${nuclear_upkeep} upkeep. Solar and nuclear are clean in this game."),
    ("STAFF", "Fossil / solar: 2 untrained or 1 trained. Nuclear: 4 trained, or 2 trained + 4 untrained. Choose staff when building solar or nuclear. Removal returns staff and 25% of build cost."),
    ("TRAINING", f"Choose 1, 2 or 4 workers. Training costs ${training_cost} each and takes {training_duration} End Turn clicks. One batch per turn. Trainees cannot work. Graduates become trained workers within the same total workforce."),
    ("SCORE", f"Environment changes each turn. No fossil plants: +5 points. Fossil share up to 15%: +2 to +4. Above 15%: lose fossil percentage x {pollution_rate:g} points. Each nuclear leak subtracts another 5 points."),
    ("END TURN", f"Income = ${income_per_worker:.2f} x total workers, minus plant upkeep and energy purchases. Only End Turn advances time. Money below $0, or a score below 20 for five consecutive turns, ends the game. Click New game to restart."),
    ("INCIDENTS", "Disasters destroy one plant. Faults need 5 idle workers for 1 turn; unrepaired plants disappear after 3 turns. Nuclear leaks cost 5 environment points per turn. Use Incidents to manage repairs."),
]

# this makes the buttons for building
build_buttons = {
    "fossil": pygame.Rect(44, 371, 116, 30),
    "solar": pygame.Rect(458, 371, 116, 30),
    "nuclear": pygame.Rect(872, 371, 116, 30),
}
remove_buttons = {
    "fossil": pygame.Rect(168, 371, 116, 30),
    "solar": pygame.Rect(582, 371, 116, 30),
    "nuclear": pygame.Rect(996, 371, 116, 30),
}
# This part is to open repairs directly from the matching factory card.
card_repair_buttons = {
    "fossil": pygame.Rect(292, 371, 116, 30),
    "solar": pygame.Rect(706, 371, 116, 30),
    "nuclear": pygame.Rect(1120, 371, 116, 30),
}

# This part is to store the worker choices as (untrained, trained).
pending_build = None
staff_options = {"solar": [(2, 0), (0, 1)], "nuclear": [(0, 4), (4, 2)]}
staff_buttons = [pygame.Rect(350, 365, 580, 44), pygame.Rect(350, 425, 580, 44)]
staff_cancel_button = pygame.Rect(520, 490, 240, 32)

# This part is to count all workers who are currently in training.
def workers_in_training():
    return sum(batch["workers"] for batch in training_queue)

# This part is to count untrained workers who are available for training.
def available_untrained_workers():
    repair_workers = sum(item["crew"][0] for item in factory_incidents if item["crew"])
    return max(0, workers - educated - workers_in_training() - assigned_untrained - repair_workers)

# this is to count the trained workers
def available_trained_workers():
    repair_workers = sum(item["crew"][1] for item in factory_incidents if item["crew"])
    return max(0, educated - assigned_trained - repair_workers)

# This part is to check free workers, excluding trainees, plant staff and repair crews.
def enough_staff(untrained, trained):
    return (available_untrained_workers() >= untrained
            and available_trained_workers() >= trained)

# This part is to protect factory staff, trainees and repair crews when idle workers leave.
def lose_idle_worker():
    global workers, educated
    if available_untrained_workers() > 0:
        workers -= 1
    elif available_trained_workers() > 0:
        workers -= 1
        educated -= 1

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

# This part is to graduate workers after the selected training duration.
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
    offline = {source: sum(item["source"] == source for item in factory_incidents)
               for source in plant_staff}
    return (
        (fossil_plants - offline["fossil"]) * Fossil_supply
        + (solar_plants - offline["solar"]) * Solar_supply
        + (nuclear_plants - offline["nuclear"]) * Nuclear_supply
    )

# This part is to queue Pygame notices so simultaneous events never hide each other.
def add_event_notice(title, text, incident=None):
    global earthquake_until
    event_notices.append((title, text, incident))
    if title == "Earthquake":
        earthquake_until = pygame.time.get_ticks() + 900

# This part is to remove the exact factory, release its staff and stop its incident.
def delete_factory(source, index):
    global fossil_plants, solar_plants, nuclear_plants, assigned_untrained, assigned_trained
    ordinary, trained = plant_staff[source].pop(index)
    assigned_untrained -= ordinary
    assigned_trained -= trained
    if source == "fossil":
        fossil_plants -= 1
    elif source == "solar":
        solar_plants -= 1
    else:
        nuclear_plants -= 1
    for item in factory_incidents[:]:
        if item["source"] == source:
            if item["index"] == index:
                factory_incidents.remove(item)
            elif item["index"] > index:
                item["index"] -= 1

# This part is to reserve five idle workers for exactly one End Turn.
def start_factory_repair(item):
    if game_over or item["crew"]:
        return
    if available_untrained_workers() + available_trained_workers() < 5:
        add_event_notice("Not enough idle workers", "5 idle workers are needed for repairs.")
        return
    ordinary = min(5, available_untrained_workers())
    item["crew"] = (ordinary, 5 - ordinary)
    add_event_notice("Repairs started", f"{plant_names[item['source']]}: 5 workers assigned. Ready next End Turn.")

# This part is to finish repairs first, then count unrepaired turns and destroy overdue plants.
def settle_factory_incidents():
    leak_damage = 0
    # Work backwards so deleting one plant does not move an unprocessed plant's index.
    for item in sorted(factory_incidents[:], key=lambda item: item["index"], reverse=True):
        name = plant_names[item["source"]]
        if item["crew"]:
            factory_incidents.remove(item)
            add_event_notice("Repairs completed", f"{name} repaired. 5 workers returned.")
            continue
        if item["source"] == "nuclear":
            leak_damage += 5
        item["waited"] += 1
        if item["waited"] >= 3:
            source, index = item["source"], item["index"]
            delete_factory(source, index)
            add_event_notice("Factory lost", f"{name} lost after 3 unrepaired turns. Staff released; no refund.")
    return leak_damage

# This part is to choose disasters and factory incidents with equal probability.
def trigger_factory_event():
    plants = [(source, i) for source in plant_staff for i in range(len(plant_staff[source]))]
    if not plants:
        return
    healthy = {source: [i for i in range(len(plant_staff[source]))
                       if not any(item["source"] == source and item["index"] == i
                                  for item in factory_incidents)]
               for source in plant_staff}
    available_types = [source for source in healthy if healthy[source]]
    # An already broken plant cannot receive a second simultaneous equipment fault.
    if random.random() < 0.5:
        disaster = random.choice(["Earthquake", "Flood"])
        source, index = random.choice(plants)
        delete_factory(source, index)
        add_event_notice(disaster, f"{plant_names[source]} destroyed. Staff released; no refund.")
    else:
        if not available_types:
            return
        # Choose the factory TYPE first, so all three types have equal chances when present.
        source = random.choice(available_types)
        index = random.choice(healthy[source])
        incident = {"source": source, "index": index, "waited": 0, "crew": None}
        factory_incidents.append(incident)
        title = "Nuclear leak" if source == "nuclear" else "Equipment failure"
        detail = " Leak: -5 environment/turn." if source == "nuclear" else ""
        add_event_notice(title, f"{plant_names[source]} is offline.{detail} Repair: 5 workers, 1 turn. Lost after 3 unrepaired turns.", incident)

# This part is to count completed turns, then draw a fresh interval after each event.
def advance_factory_event_timer():
    global event_turns_left
    event_turns_left -= 1
    if event_turns_left <= 0:
        trigger_factory_event()
        event_turns_left = random_event_interval()


# This part is to update training and start the next turn when End Turn is clicked.
def take_turn():
    global season
    global turn, trained_this_turn, training_message, money
    global low_environment_turns, game_over, failure_message
    if game_over or event_notices or show_incidents or pending_build:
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

    lose_idle_worker()

#chance to lose 1 more depending on score 

    if workers > 0 and random.random() < chance_lose_extra_worker:
        lose_idle_worker()


    buy_energy()
    
    # This part is to use the difficulty values for income and plant upkeep.
    income = income_per_worker * workers
    maintenance_cost = fossil_plants * fossil_upkeep + solar_plants * solar_upkeep + nuclear_plants * nuclear_upkeep
    money += income - maintenance_cost
    graduated = update_training()
    if graduated:
        training_message = f"{graduated} workers graduated and can work this turn."
        show_message(training_message)
    else:
        training_message = ""
    # Repairs stay offline for the settled turn, then finish before the next turn begins.
    leak_damage = settle_factory_incidents()
    update_environment(leak_damage)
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
        advance_factory_event_timer()

#this builds the infrastructure (updated to account for the demand for both workers and money not just )
def build_energy(source, staff=None):
    global money
    global fossil_plants, solar_plants, nuclear_plants
    global assigned_trained, assigned_untrained
    global build_message, pending_build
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
    elif source in staff_options:
        cost = solar_cost if source == "solar" else nuclear_cost
        if money < cost:
            build_message = "Not enough money!"
            return
        # This part is to ask the player before spending money or assigning workers.
        if staff is None:
            if any(enough_staff(u, t) for u, t in staff_options[source]):
                pending_build = source
            else:
                build_message = "Not enough available workers!"
            return
        untrained, trained = staff
        if staff not in staff_options[source] or not enough_staff(untrained, trained):
            build_message = "Not enough available workers!"
            return
        assigned_untrained += untrained
        assigned_trained += trained
        money -= cost
        if source == "solar":
            solar_plants += 1
        else:
            nuclear_plants += 1
        pending_build = None
        build_message = f"Built {source}: {untrained} untrained + {trained} trained workers."
    # This part is to remember staff so removal can return the exact workers.
    plant_staff[source].append((assigned_untrained - staff_before[0],
                                assigned_trained - staff_before[1]))


#updated environmental score

def update_environment(leak_damage=0):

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
            change = -(fossil_percent * pollution_rate)

    environmental_score = round(max(0.0, min(100.0, current_score + change - leak_damage)), 1)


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
            lose_idle_worker()
    else:
        #buy nothing if no shortage
        energy_bought = 0


# This part is to remove one plant and release its staff.
def remove_energy(source):
    global money
    if game_over:
        return
    if not plant_staff[source]:
        show_message("There is no plant of this type to remove.")
        return
    delete_factory(source, len(plant_staff[source]) - 1)
    if source == "fossil":
        cost = fossil_cost
    elif source == "solar":
        cost = solar_cost
    else:
        cost = nuclear_cost
    money += cost * 0.25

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
    global training_message, build_message, message, pending_build
    global event_turns_left, show_incidents, selected_incident, earthquake_until
    factory_incidents.clear()
    event_notices.clear()
    event_turns_left = random_event_interval()
    show_incidents = False
    selected_incident = 0
    earthquake_until = 0
    money, workers, educated, environmental_score, turn = starting_money, 40, 10, 100, 1
    season = 0
    fossil_plants = solar_plants = nuclear_plants = 0
    assigned_untrained = assigned_trained = low_environment_turns = 0
    game_over = trained_this_turn = False
    failure_message = message = training_message = ""
    build_message = "Click a Build button to construct a plant."
    training_queue.clear()
    pending_build = None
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
        y = draw_rules_text(text, rules_tab.x + 26, y + 26, rules_tab.width - 52) + 8
    pygame.draw.rect(screen, GREEN, rules_close_button, border_radius=6)
    label = rules_heading_font.render("CLOSE", True, WHITE)
    screen.blit(label, label.get_rect(center=rules_close_button.center))
    draw_text("Press Esc or close this tab to return to your current turn.",
              rules_tab.x + 26, rules_tab.bottom - 47, rules_font)


def draw_built_plants():
    buildings = []
    for source, image in [("fossil", fossil_image), ("solar", solar_image), ("nuclear", nuclear_image)]:
        for index in range(len(plant_staff[source])):
            buildings.append((source, index, image))
    start_x = 140
    start_y = 650
    spacing = 100
    max_per_row = 5
    for i, (source, index, building) in enumerate(buildings):
        column = i % max_per_row
        row = i // max_per_row
        x = start_x + column * spacing
        y = start_y - row * 60
        # This part is to flash only the individual factory that has a fault.
        faulty = any(item["source"] == source and item["index"] == index for item in factory_incidents)
        if faulty and (pygame.time.get_ticks() // 450) % 2:
            building = building.copy()
            building.set_alpha(80)
        screen.blit(building, (x, y))

# This part is to show a blinking round status badge without hiding its text.
def draw_repair_badge(source, x):
    needs_repair = any(item["source"] == source and not item["crew"] for item in factory_incidents)
    color = RED if needs_repair else GREEN
    bright = (pygame.time.get_ticks() // 450) % 2 == 0
    background = (250, 230, 226) if needs_repair else (226, 240, 230)
    if bright:
        background = color
    pygame.draw.circle(screen, background, (x + 340, 262), 35)
    words = ("Needs", "repair") if needs_repair else ("In", "repair")
    for word, y in zip(words, (253, 270)):
        label = label_font.render(word, True, WHITE if bright else color)
        screen.blit(label, label.get_rect(center=(x + 340, y)))

def draw_game():
    screen.fill(GAME_BACKGROUND)
    draw_text("SUSTAINABLE CITY", 28, 20, title_font)
    draw_button(incidents_button, f"Incidents ({len(factory_incidents)})", RED if factory_incidents else WHITE)
    draw_text(f"Turn {turn:02}", 1160, 24, heading_font)
    draw_text("No turn limit", 1160, 52, label_font, MUTED)
    total = fossil_plants + solar_plants + nuclear_plants
    draw_stat(28, "CITY BUDGET", f"${money:,.2f}", f"Income ${workers * income_per_worker:.2f} / turn")
    supplied, demand = energy_supplied(), energy_demand()
    met = min(100, supplied / demand * 100) if demand else 100
    draw_stat(338, "ENERGY SUPPLY / DEMAND", f"{supplied:,} / {demand:,}", f"MWh  /  {met:.0f}% met")
    draw_stat(648, "ENVIRONMENT", f"{environmental_score:.1f} / 100",
              f"Polluting plants: {fossil_plants} / {total}", RED if environmental_score < 20 else DARK_GREEN)
    repair_total = sum(sum(item["crew"]) for item in factory_incidents if item["crew"])
    draw_stat(958, "OUR PEOPLE", f"{workers} workers", f"{educated} trained / {workers_in_training()} training / {repair_total} repairs")

    # This part is to restore the three factory cards, using Vic's new images.
    draw_text("01  BUILD YOUR ENERGY MIX", 28, 194, button_font, DARK_GREEN)
    plant_info = [
        ("fossil", "Fossil plant", fossil_plants, fossil_cost, Fossil_supply, fossil_upkeep,
         "Affordable power. Polluting factory.", "2 ordinary or 1 trained worker"),
        ("solar", "Solar farm", solar_plants, solar_cost, Solar_supply, solar_upkeep,
         "Clean power. Fixed output each turn.", "2 ordinary or 1 trained worker"),
        ("nuclear", "Nuclear plant", nuclear_plants, nuclear_cost, Nuclear_supply, nuclear_upkeep,
         "Steady clean power. Needs trained staff.", "4 trained, or 2 trained + 4 ordinary"),
    ]
    for index, (source, name, count, cost, output, upkeep, description, staff) in enumerate(plant_info):
        x = 28 + index * 414
        draw_panel(x, 220, 396, 190, "")
        icon = factory_icons[source]
        offline = sum(item["source"] == source for item in factory_incidents)
        if offline and (pygame.time.get_ticks() // 450) % 2:
            icon = icon.copy()
            icon.set_alpha(80)
        screen.blit(icon, (x + 15 + (74 - icon.get_width()) // 2, 227))
        draw_text(name, x + 96, 238, heading_font)
        draw_text(f"{count} built / {offline} offline", x + 96, 267, small_font, RED if offline else DARK_GREEN)
        if offline:
            draw_repair_badge(source, x)
        draw_text(description, x + 16, 305, small_font, MUTED)
        draw_text(f"{output:,} MWh / ${upkeep} upkeep per turn", x + 16, 328, small_font)
        draw_text(staff, x + 16, 349, small_font, MUTED)
        draw_button(build_buttons[source], f"+ Build  ${cost}", GREEN)
        draw_button(remove_buttons[source], f"- Remove  +${cost * 0.25:g}", WHITE)
        needs_repair = any(item["source"] == source and not item["crew"] for item in factory_incidents)
        label = "Repairing" if offline and not needs_repair else "Repair"
        draw_button(card_repair_buttons[source], label, RED if needs_repair else GRAY)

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
    draw_text(f"${training_cost} per worker", 1050, 526, small_font, MUTED)
    reason = training_reason()
    draw_button(start_training_button, f"Train {training_count} / ${training_count * training_cost}", GRAY if reason else GREEN)
    draw_text(f"{training_duration} turns to finish. One batch per turn.", 850, 615, small_font, MUTED)
    draw_text("TRAINING QUEUE", 850, 642, label_font, MUTED)
    # This part is to animate the live trainee count; only End Turn advances training.
    if training_queue:
        dots = "." * (1 + (pygame.time.get_ticks() // 350) % 3)
        draw_text(f"{workers_in_training()} workers training{dots}", 1030, 640, small_font, GREEN)
    if not training_queue:
        draw_text("No workers in training.", 850, 669, small_font, MUTED)
    for index, batch in enumerate(training_queue):
        x, y = 850 + (index % 2) * 198, 663 + (index // 2) * 22
        draw_text(f"{batch['workers']} workers / {batch['turns_left']} turns left", x, y, small_font, DARK_GREEN)

    draw_button(rules_button, "Rules", WHITE)
    draw_button(new_game_button, "New city", WHITE)
    draw_button(end_turn_button, "End turn  >", GREEN)
    if message and pygame.time.get_ticks() < message_until and not show_rules and not game_over and not event_notices and not show_incidents:
        pygame.draw.rect(screen, WHITE, (28, 744, 680, 44), border_radius=8)
        draw_rules_text(message, 40, 751, 656)
    # This part is to shake the city briefly, using time rather than gameplay random draws.
    if pygame.time.get_ticks() < earthquake_until:
        offsets = [(-6, 0), (5, 3), (-4, -3), (6, 1), (-3, 2), (3, -2)]
        offset = offsets[(pygame.time.get_ticks() // 45) % len(offsets)]
        frame = screen.copy()
        screen.fill(GAME_BACKGROUND)
        screen.blit(frame, offset)
    if game_over:
        draw_game_over()
    elif show_rules:
        draw_rules_tab()
    elif show_incidents:
        draw_incidents_tab()
    elif pending_build:
        draw_staff_popup()
    # Notices are drawn last, including factory losses on the same turn as Game Over.
    if event_notices:
        draw_event_notice()
    pygame.display.flip()

# This part is to reuse a simple Pygame rectangle for extra buttons.
def draw_button(rect, text, color):
    pygame.draw.rect(screen, color, rect, border_radius=8)
    pygame.draw.rect(screen, GRAY, rect, 1, border_radius=8)
    ink = WHITE if color in (GREEN, RED) else BLACK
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

# This part is to draw the worker-choice popup using only Pygame.
def draw_staff_popup():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 110))
    screen.blit(overlay, (0, 0))
    draw_panel(320, 240, 640, 300, "Choose workers: " + pending_build.title())
    cost = solar_cost if pending_build == "solar" else nuclear_cost
    draw_text(f"Build cost: ${cost}. Choose one staffing option.", 350, 292, font)
    draw_text(f"Available: {available_untrained_workers()} untrained / {available_trained_workers()} trained",
              350, 321, font)
    for (untrained, trained), rect in zip(staff_options[pending_build], staff_buttons):
        allowed = enough_staff(untrained, trained)
        text = f"{untrained} untrained + {trained} trained"
        if not allowed:
            text += " (not enough workers)"
        draw_button(rect, text, GREEN if allowed else GRAY)
    draw_button(staff_cancel_button, "Cancel / Esc", WHITE)

# This part is to display each queued event in a normal Pygame popup.
def draw_event_notice():
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 110))
    screen.blit(overlay, (0, 0))
    title, text, incident = event_notices[0]
    draw_panel(300, 240, 680, 300, "")
    label = title_font.render(title, True, RED)
    screen.blit(label, label.get_rect(center=(WIDTH // 2, 282)))
    draw_rules_text(text, 330, 330, 620)
    # This part is to offer a direct choice for the exact factory named in this notice.
    if incident in factory_incidents and not incident["crew"] and not game_over:
        free = available_untrained_workers() + available_trained_workers()
        draw_button(notice_repair_button, "Repair now", RED if free >= 5 else GRAY)
        draw_button(notice_ignore_button, "Ignore for now", WHITE)
        if free < 5:
            draw_text(f"Needs 5 idle workers; {free} available.", 330, 415, small_font, RED)
    else:
        draw_button(notice_close_button, "Continue / Esc", GREEN)

# This part is to let the player inspect every faulty plant and send a repair crew.
def draw_incidents_tab():
    global selected_incident
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 110))
    screen.blit(overlay, (0, 0))
    draw_panel(300, 220, 680, 360, "")
    title = "Factory incidents"
    if factory_incidents:
        selected_incident %= len(factory_incidents)
        title = "Nuclear leak" if factory_incidents[selected_incident]["source"] == "nuclear" else "Equipment failure"
    label = title_font.render(title, True, RED)
    screen.blit(label, label.get_rect(center=(WIDTH // 2, 258)))
    if factory_incidents:
        selected_incident %= len(factory_incidents)
        item = factory_incidents[selected_incident]
        draw_text(f"{selected_incident + 1} / {len(factory_incidents)}", 850, 247, small_font, MUTED)
        draw_text(f"{plant_names[item['source']]} #{item['index'] + 1}", 330, 285, heading_font)
        if item["crew"]:
            text = "5 workers repairing. Ready next End Turn."
        else:
            text = f"Unrepaired: {item['waited']} / 3 turns. Optional repair: 5 workers, 1 turn."
            if item["source"] == "nuclear":
                text += " Leak: -5 environment/turn."
        draw_rules_text(text, 330, 328, 620)
        free = available_untrained_workers() + available_trained_workers()
        draw_text(f"Idle workers: {free}", 330, 411, small_font, MUTED)
        allowed = not item["crew"] and free >= 5
        draw_button(repair_button, "Repairing: 1 turn" if item["crew"] else "Send 5 workers", GREEN if allowed else GRAY)
        if len(factory_incidents) > 1:
            draw_button(incident_previous_button, "Previous", WHITE)
            draw_button(incident_next_button, "Next", WHITE)
    else:
        draw_text("No repairs needed.", 330, 320, font)
    draw_button(incident_close_button, "Close / Esc", WHITE)

# This part is to use Vic's original clicking structure.
def handle_click(pos):
    global show_rules, training_count, show_incidents, selected_incident, pending_build
    if event_notices:
        incident = event_notices[0][2]
        if incident in factory_incidents and not incident["crew"] and not game_over:
            if notice_ignore_button.collidepoint(pos):
                event_notices.pop(0)
            elif notice_repair_button.collidepoint(pos):
                if available_untrained_workers() + available_trained_workers() >= 5:
                    event_notices.pop(0)
                    start_factory_repair(incident)
        elif notice_close_button.collidepoint(pos):
            event_notices.pop(0)
    elif game_over:
        if restart_button.collidepoint(pos):
            new_game()
    elif show_rules:
        if (rules_x_button.collidepoint(pos) or rules_close_button.collidepoint(pos)
                or not rules_tab.collidepoint(pos)):
            show_rules = False
    elif show_incidents:
        if incident_close_button.collidepoint(pos):
            show_incidents = False
        elif factory_incidents:
            selected_incident %= len(factory_incidents)
            if incident_previous_button.collidepoint(pos):
                selected_incident = (selected_incident - 1) % len(factory_incidents)
            elif incident_next_button.collidepoint(pos):
                selected_incident = (selected_incident + 1) % len(factory_incidents)
            elif repair_button.collidepoint(pos):
                start_factory_repair(factory_incidents[selected_incident])
    # This part is to block other buttons until the player chooses or cancels.
    elif pending_build:
        if staff_cancel_button.collidepoint(pos):
            pending_build = None
        else:
            for staff, rect in zip(staff_options[pending_build], staff_buttons):
                if rect.collidepoint(pos) and enough_staff(*staff):
                    build_energy(pending_build, staff)
                    show_message(build_message)
                    break
    elif incidents_button.collidepoint(pos):
        show_incidents = True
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
        for source, rect in card_repair_buttons.items():
            if rect.collidepoint(pos):
                # The player chooses the plant first, then confirms Send 5 workers in the popup.
                choices = [i for i, item in enumerate(factory_incidents)
                           if item["source"] == source and not item["crew"]]
                if choices:
                    selected_incident = choices[0]
                    show_incidents = True
                return
        for source, rect in build_buttons.items():
            if rect.collidepoint(pos):
                build_energy(source)
                if not pending_build:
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
                if event_notices:
                    event_notices.pop(0)
                else:
                    show_rules = False
                    show_incidents = False
                    pending_build = None
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                handle_click(event.pos)
        draw_game()
        clock.tick(60)
    pygame.quit()
