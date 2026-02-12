import pygame

pygame.init()
screen = pygame.display.set_mode((800, 600)) 

#background_image = pygame.image.load("C:/Users/hp/Downloads/arcade2.jpg")  # Load your background image file

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            quit()

    # Blit the background image onto the screen surface
    #screen.blit(background_image, (0, 0))

    # Update the display
    pygame.display.update()
