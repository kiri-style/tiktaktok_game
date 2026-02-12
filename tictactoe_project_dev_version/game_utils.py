import pygame
import random

# --- Constants ---
NB_OF_BUTTONS = 7 # Number of buttons in the buttons' sprite sheet
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
PARAM_MARGIN = 15
OPT_CASE_WIDTH = 200

# --- Utility functions ---
def draw_text(text, font, color, surface, x, y, middle = True):
    """A function to draw text easily"""
    text_obj = font.render(text, False, color)
    text_rect = text_obj.get_rect()
    if middle:
        text_rect.center = (x, y)
    else:
        text_rect.topleft = (x, y)
        text_rect.centery = y
    surface.blit(text_obj, text_rect)

def select_frame(sprite_sheet, frame_nb, frame_amount, scale=5, alpha=255):
    """ A function to select an image from an horizontal spritesheet"""
    sheet_size = sprite_sheet.get_size()
    width = sheet_size[0] // frame_amount
    height = sheet_size[1]
    inner_rect = pygame.Rect((width * frame_nb, 0), (width, height))
    unscaled_img = sprite_sheet.subsurface(inner_rect)
    # To check later as I don't want it to create useless surfaces
    result = pygame.transform.scale(unscaled_img, (width * scale, height * scale))
    if alpha != 255:
        result.set_alpha(alpha)
    return result

# --- Classes ---
class Button(pygame.sprite.Sprite):
    """A class for creating handmade fancy buttons !"""
    def __init__(self, position, sprite_sheet, img_nb=0, scale=5, hover_text="default", font=None, on_click=None):
        super().__init__()

        self.image = select_frame(sprite_sheet, img_nb, NB_OF_BUTTONS, scale)
        self.rect = self.image.get_rect(topleft=position)
        self.font = font
        self.hover_text = hover_text
        self.on_click = on_click

    def on_hover(self, screen, mouse_pos):
        """A method to handle hovering effects"""
        if self.rect.collidepoint(mouse_pos):
            self.image.set_alpha(128)
            if self.hover_text != "" and self.font != None:

                # Draw the hovering text using a text object
                text_obj = self.font.render(self.hover_text, False, WHITE)
                text_rect = text_obj.get_rect()

                x_text = int(self.rect.left + self.rect.w * 1.1)
                y_text = self.rect.center[1] - text_rect.h // 2

                text_rect.topleft = (x_text, y_text)
                screen.blit(text_obj, text_rect)
        else:
            self.image.set_alpha(255)

    def get_text(self):
        return self.hover_text

    def update(self, screen, mouse_pos):
        self.on_hover(screen, mouse_pos)


class ButtonBox(pygame.sprite.Sprite):
    def __init__(self, position, sprite_sheet, text="", scale=5, font=None, on_click=None):
        super().__init__()
        self.image = select_frame(sprite_sheet, 0, 1, scale)
        self.rect = self.image.get_rect(center=position)
        self.font = font
        self.text = text
        self.text_color = BLACK
        self.on_click = on_click

    def on_hover(self, mouse_pos):
        """A method to handle hovering effects"""
        if self.rect.collidepoint(mouse_pos):
            self.image.set_alpha(200)
            self.text_color = WHITE
        else:
            self.image.set_alpha(255)
            self.text_color = BLACK

    def get_text(self):
        return self.text

    def update(self, screen, mouse_pos):
        self.on_hover(mouse_pos)
        if self.text != "" and self.font != None:
            draw_text(self.text, self.font, self.text_color, screen, self.rect.centerx, self.rect.centery)


class Option(ButtonBox):
    def __init__(self, position, sprite_sheet, variable, var_max, tag_list = None, text="", scale=5, font=None):
        super().__init__(position, sprite_sheet, text, scale, font, on_click=None)
        self.variable = variable
        self.var_max = var_max if tag_list == None else len(tag_list)
        self.tag_list = tag_list

    def update(self, screen, mouse_pos):
        self.on_hover(mouse_pos)
        if self.text != "" and self.font != None:
            draw_text(self.text, self.font, self.text_color, screen, self.rect.centerx, self.rect.centery)
        
        # Draw the level bar
        if self.tag_list == None:
            provirect = pygame.rect.Rect(self.rect.topright[0] + 15, self.rect.centery-self.rect.h//6, 300, self.rect.h//3)
            pygame.draw.rect(screen, BLACK, provirect, border_radius=15)
            for i in range(self.variable):
                if i == 0:
                    br = [15,0,15,0]
                elif i == self.var_max-1:
                    br = [0,15,0,15]
                else:
                    br = [0,0,0,0]
                pygame.draw.rect(screen, (255,200-(200//self.var_max)*i,66), (provirect.left + (300/self.var_max)* i + 5, provirect.y, (300/self.var_max)-5, provirect.h), 0, -1, br[0], br[1], br[2], br[3])
            pygame.draw.rect(screen, BLACK, provirect, 5, border_radius=15)
        else:
            provirect = pygame.rect.Rect(self.rect.topright[0] + 15, self.rect.centery-self.rect.h*0.4, 300, self.rect.h*0.8)
            for i,tag in enumerate(self.tag_list):
                draw_color = (29,153,29) if i == self.variable else BLACK
                bg_rect = pygame.rect.Rect(provirect.left + i*OPT_CASE_WIDTH, provirect.top, OPT_CASE_WIDTH, provirect.h)
                pygame.draw.rect(screen, draw_color, bg_rect)
                draw_text(tag, self.font, WHITE, screen, bg_rect.centerx, bg_rect.centery, middle=True)
                



class Anima(pygame.sprite.Sprite):
    """A class for game objects with animations"""
    def __init__(self, position, sprite_sheet, frame_amount=1, current_frame=0, scale=5, alpha=255, center=True, anim_speed=10, wait_delay=0):
        super().__init__()

        self.sprite_sheet = sprite_sheet
        self.image = select_frame(self.sprite_sheet, current_frame, frame_amount, scale, alpha)
        if center:
            self.rect = self.image.get_rect(center=position)
        else:
            self.rect = self.image.get_rect(topleft=position)

        self.current_frame = current_frame
        self.frame_amount = frame_amount
        self.scale = scale
        self.alpha_level = alpha
        self.is_animated = False
        self.anim_speed = anim_speed
        self.timer = 0
        self.wait_delay = wait_delay
    
    def update(self, dt):
        if self.is_animated and not self.is_waiting():
            self.current_frame += self.anim_speed * dt
            if self.current_frame > self.frame_amount:
                self.current_frame = 0
                self.wait(random.randint(500,3000))
            self.image = select_frame(self.sprite_sheet, int(self.current_frame), self.frame_amount, self.scale)
            #self.fall(dt)

    def animate(self):
        self.is_animated = True

    def fall(self, dt):
        self.rect = self.rect.move(-1000*dt,1000*dt)
        if self.rect.left <= 0:
            self.rect.topleft = (750, 0)

    def wait(self, duration):
        self.timer = pygame.time.get_ticks()
        self.wait_delay = duration

    def is_waiting(self):
        current_time = pygame.time.get_ticks()
        if self.wait_delay == 0 or current_time - self.timer > self.wait_delay:
            return False
        else: return True

class Particle(Anima):
    """A class to make particles that move randomly within some bounds"""
    def __init__(self, x_bounds, y_bounds, sprite_sheet, frame_amount, current_frame=0, scale=3, alpha=255, anim_speed=7):
        super().__init__((0, 0), sprite_sheet, frame_amount, current_frame, scale, alpha)
        
        self.x_bounds = x_bounds
        self.y_bounds = y_bounds
        self.timer = 0
        self.wait_delay = 0
        self.anim_speed = anim_speed
        self.animate()
    
    def update(self, dt):
        if self.is_animated and not self.is_waiting():
            self.current_frame += self.anim_speed * dt
            if self.current_frame >= self.frame_amount:
                self.current_frame = 0
                self.random_warp(self.x_bounds, self.y_bounds)
                self.wait(random.randint(0, 1500))
            self.image = select_frame(self.sprite_sheet, int(self.current_frame), self.frame_amount, self.scale, self.alpha_level)
        else: self.image.set_alpha(0)

    def random_warp(self, x_bounds, y_bounds):
        """Modifies the particle's image rect for it to have a different position"""
        self.rect.topleft = (random.randint(x_bounds[0], x_bounds[1]), random.randint(y_bounds[0], y_bounds[1]))

class Rotati(Anima):
    """A class to make particles that move randomly within some bounds"""
    def __init__(self, pos_start, pos_end, sprite_sheet, frame_amount, current_frame=0, scale=3, alpha=255, ):
        super().__init__(pos_start, sprite_sheet, frame_amount, current_frame, scale, alpha)
        
        self.x_bounds = pos_start
        self.y_bounds = pos_end
        self.timer = 0
        self.wait_delay = 0
        self.animate()
    
    def update(self, dt):
        if self.is_animated and not self.is_waiting():
            self.current_frame += 7 * dt
            if self.current_frame >= self.frame_amount:
                self.current_frame = 0
                self.random_warp(self.x_bounds, self.y_bounds)
                self.wait(random.randint(0, 1500))
            self.image = select_frame(self.sprite_sheet, int(self.current_frame), self.frame_amount, self.scale, self.alpha_level)
        else: self.image.set_alpha(0)

    def random_warp(self, x_bounds, y_bounds):
        """Modifies the particle's image rect for it to have a different position"""
        self.rect.topleft = (random.randint(x_bounds[0], x_bounds[1]), random.randint(y_bounds[0], y_bounds[1]))

