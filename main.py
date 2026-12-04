
import pygame

pygame.init()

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


def draw_game():
    screen.fill(GAME_BACKGROUND)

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

    draw_text("Facility", panel_x + 10, panel_y + 25, heading_font)
    draw_text("Workers", panel_x + 160, panel_y + 25, heading_font)
    draw_text("Energy", panel_x + 300, panel_y + 25, heading_font)

    draw_text("Fossil fuel plant", panel_x + 10, panel_y + 60, font)
    draw_text("Solar farm", panel_x + 10, panel_y + 100, font)
    draw_text("Nuclear plant", panel_x + 10, panel_y + 140, font)
    draw_text("Unassigned workers: 40", panel_x + 10, panel_y + 180, font)

    #for y in [280, 330, 380]:
        #pygame.draw.line(  screen, GRAY,  (55, y + 35), (570, y + 35), 1)

    # Training panel
    panel2_x = panel_x + panel_width + 20
    draw_panel(panel2_x, panel_y, panel_width, panel_height, "TRAINING & HIRING")

    draw_text("Workers to educate", panel2_x + 10, panel_y + 25, heading_font)
    draw_text("[-]   0   [+]", panel2_x + 160, panel_y + 25, heading_font)

    draw_text("Cost: $2 per worker", panel2_x + 10, panel_y + 60, font)
    draw_text("Duration: 5 turns", panel2_x + 10, panel_y + 100, font)

    draw_text("START TRAINING", panel2_x + 10, panel_y + 140, heading_font)

    draw_text("Training queue: empty", panel2_x + 10, panel_y + 180, font)

    # Game rules
    panel3_x = panel2_x + panel_width + 20
    pygame.draw.rect(screen, GAME_BACKGROUND, (45, 555, 1110, 175),
    border_radius=5 )
    # draw_text("Your energy infrastructure will appear here.", 65, 570, 
              #font, DARK_GREEN)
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

