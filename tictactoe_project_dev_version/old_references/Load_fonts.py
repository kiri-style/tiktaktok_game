import pygame
import sys

# Initialize Pygame
pygame.init()

# Set up the screen
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Font Demo")

# Load a custom font from a font file
custom_font = pygame.font.Font("your_font_file.ttf", 48)  # Replace "your_font_file.ttf" with the path to your font file

# Main game loop
while True:
    screen.fill((255, 255, 255))  # Fill the screen with white

    # Render text using the custom font
    text_surface = custom_font.render("Hello, Pygame!", True, (0, 0, 0))  # Render text with antialiasing and black color

    # Blit the text surface onto the screen
    screen.blit(text_surface, (200, 200))

    # Check for events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    pygame.display.flip()  # Update the display
