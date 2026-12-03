
import pygame

pygame.init()

# Window setup
WIDTH = 1200
HEIGHT = 800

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

    draw_text("Unassigned workers: 40", 60, 485, font)

    # Training panel
    draw_panel(620, 220, 540, 340, "TRAINING & HIRING")

    draw_text("Workers to educate", 645, 275, heading_font)
    draw_text("[-]   0   [+]", 900, 275, heading_font)

    draw_text("Cost: $2 per worker", 645, 325, font)
    draw_text("Duration: 5 turns", 645, 355, font)

    draw_text("START TRAINING", 790, 415, heading_font)

    draw_text("Training queue: empty", 645, 475, font)

    # Bottom panels
    draw_panel( 40, 585, 530, 155, "POPULATION RULES")

    draw_text("Lose 1 worker each turn", 60, 635, font)
    draw_text("Gain 1 worker each turn", 60, 665, font)
    draw_text("50% chance to gain 1 additional worker", 60, 695, small_font)

    draw_panel( 600, 585, 560, 155,  "END-OF-TURN SUMMARY")

    draw_text("Staffing check: —", 620, 635, font)
    draw_text("Energy check: —", 620, 665, font)
    draw_text("Income and expenses: —", 620, 695, font)

    # End turn button
    pygame.draw.rect( screen, GREEN, (40, 755, 250, 40), border_radius=8)

    draw_text("END TURN", 105, 762, heading_font)

    pygame.display.flip()


# Main game loop
running = True

while running:

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

    draw_game()

pygame.quit()

