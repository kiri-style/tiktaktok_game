import pygame
import sys

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BUTTON_COLOR = (100, 100, 255)
FONT_SIZE = 40

# Set up the screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Game Menu")

# Font setup
font = pygame.font.SysFont(None, FONT_SIZE)

def draw_text(text, font, color, surface, x, y):
    text_obj = font.render(text, True, color)
    text_rect = text_obj.get_rect()
    text_rect.center = (x, y)
    surface.blit(text_obj, text_rect)

def main_menu():
    while True:
        screen.fill(WHITE)
        draw_text("Welcome to Tic Tac Toe", font, BLACK, screen, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4)

        # Draw Play button
        play_button = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 - 50, 200, 100)
        pygame.draw.rect(screen, BUTTON_COLOR, play_button)
        draw_text("Play", font, WHITE, screen, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

        # Check for events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                if play_button.collidepoint(mouse_pos):
                    game_mode_selection()

        pygame.display.update()

def game_mode_selection():
    while True:
        screen.fill(WHITE)
        draw_text("Select Game Mode", font, BLACK, screen, SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4)

        # Draw buttons for game modes
        modes = ["Player vs Player", "Player vs AI", "AI vs AI"]
        button_y = SCREEN_HEIGHT // 2
        button_spacing = 100
        buttons = []
        for mode in modes:
            button_rect = pygame.Rect(SCREEN_WIDTH // 2 - 150, button_y, 300, 50)
            pygame.draw.rect(screen, BUTTON_COLOR, button_rect)
            draw_text(mode, font, WHITE, screen, SCREEN_WIDTH // 2, button_y + 25)
            buttons.append(button_rect)
            button_y += button_spacing

        # Check for events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                for i, button in enumerate(buttons):
                    if button.collidepoint(mouse_pos):
                        print("Selected game mode:", modes[i])
                        # Here you can initiate the corresponding game mode
                        return

        pygame.display.update()

if __name__ == "__main__":
    main_menu()
