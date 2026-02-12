import pygame
import sys
import threading
import game_utils
from game_utils import draw_text

import object_tracking as ot
import communication_utils as cu
import subprocess_utils as su
from ai_utils import *


# Initialize Pygame
pygame.init()
pygame.font.init()
# pygame.mixer.init()

# Constants
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BUTTON_COLOR = (100, 100, 255)
FONT_SIZE = 40

PLAYMODE_MOUSE = 0
PLAYMODE_OT = 1
GM_PVP = 0
GM_PVAI = 1
GM_AI_VS_AI = 2

# Set up the screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("STAR minimax CRUSHER")

# Giga global options
G_ai_depth = 6
G_ai_opt = False
G_volume = 0.5
G_playmode = 0
G_ai_opponent = 0 # 0 Player 1 AI
G_is_host = 0

# MUSIC
# music_intro = pygame.mixer.Sound('sounds/ot2_main_theme.mp3')
# music_battle = pygame.mixer.Sound('sounds/ot1_battle.mp3')
# music_epic = pygame.mixer.Sound('sounds/ot2_battle.mp3')
# music_click = pygame.mixer.Sound('sounds/click_sound.mp3')
# all_musics = [music_epic, music_intro, music_battle, music_click]

# Load images
bg_img = pygame.image.load("images/background_720p_mini_v2.png").convert_alpha()
bg_img2 = pygame.image.load("images/dark_background_720p.png").convert_alpha()
title_img = pygame.image.load("images/title.png").convert_alpha()
black_tree_img = pygame.image.load("images/black_tree.png").convert_alpha()
buttons_sheet = pygame.image.load("images/buttons.png").convert_alpha()
button_box = pygame.image.load("images/button_box1.png").convert_alpha()
button_box2 = pygame.image.load("images/button_box2.png").convert_alpha()
cat_sheet = pygame.image.load("images/space_cat.png").convert_alpha()
falling_star_sheet_1 = pygame.image.load("images/falling_star2.png").convert_alpha()
glowing_star_sheet = pygame.image.load("images/glowing_star.png").convert_alpha()
paw_cursor = pygame.image.load("images/paw_cursor.png").convert_alpha()

rock_planet = pygame.image.load("images/planet_1.png").convert_alpha()
pseudo_earth = pygame.image.load("images/planet_2.png").convert_alpha()
dark_moon = pygame.image.load("images/planet_3.png").convert_alpha()

x_image = pygame.image.load("images/x-image.png")
o_image = pygame.image.load("images/o-image.png")

tcp_star_eater = pygame.image.load("images/tcp_star_eater.png")
ai_star_eater = pygame.image.load("images/ai_star_eater.png")
spaceship = pygame.image.load("images/space_ship.png")

# Provisory
font = pygame.font.Font("fonts/joystix_monospace.otf", 20)
font_2 = pygame.font.Font("fonts/joystix_monospace.otf", 30)
clock = pygame.time.Clock()

pygame.mixer.music.load("sounds/ot2_battle.mp3")
pygame.mixer.music.play()
pygame.mixer.music.set_volume(0.1)

def main_menu():
    #Start music
    # for music in all_musics:
    #      music.set_volume(G_volume)
    # music_intro.set_volume(G_volume)
    # music_intro.play()
    
    action = False
    mouse_pos = (0, 0)
    dt = 0
    again = True

    ht_process = su.ht_subprocess()


    # Buttons setup !!
    play_button = game_utils.Button((0,0), buttons_sheet, 3, scale=4, hover_text="play", font=font, on_click=play_menu)
    hop_y = play_button.rect.h * 1.1 # vertical position reference
    
    common_x = SCREEN_WIDTH * 0.03
    common_y = SCREEN_HEIGHT // 2 - 3*(hop_y) # Should rename it "margin" or "padding"
    
    play_button.rect = play_button.rect.move(common_x, common_y)

    param_button = game_utils.Button((common_x,common_y + hop_y), buttons_sheet, 0, scale=4, hover_text="param", font=font, on_click=param_menu)
    network_button = game_utils.Button((common_x,common_y + 2*hop_y), buttons_sheet, 6, scale=4, hover_text="TCP", font=font)
    stat_button = game_utils.Button((common_x,common_y + 3*hop_y), buttons_sheet, 2, scale=4, hover_text="stats", font=font)
    bonus_button = game_utils.Button((common_x,common_y + 4*hop_y), buttons_sheet, 1, scale=4, hover_text="IDK", font=font)
    quit_button = game_utils.Button((common_x, common_y + 5*hop_y), buttons_sheet, 5, scale=4, hover_text="Bye...", font=font)
    all_buttons = [play_button, param_button, network_button, stat_button, bonus_button, quit_button]



    # Animas setup !!
    background = game_utils.Anima((SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2), bg_img, scale=10)
    title = game_utils.Anima((SCREEN_WIDTH//2, SCREEN_HEIGHT * 0.25), title_img, scale=4)
    black_tree = game_utils.Anima((SCREEN_WIDTH//2, SCREEN_HEIGHT), black_tree_img, scale=4)
    black_tree.rect = black_tree.rect.move(0, 0 - black_tree.rect.height // 5)
    bg_planet_1 = game_utils.Anima((0,0), dark_moon, alpha=128)
    bg_planet_2 = game_utils.Anima((0,0), pseudo_earth, alpha=128)
    bg_planet_1.rect.topleft = (100,100)
    bg_planet_2.rect.topleft = (800,360)
    bg_star = game_utils.Anima((1000,150), falling_star_sheet_1, 2, scale=7, alpha=200)
    ot_cursor = game_utils.Anima((0,0), paw_cursor, 1, scale=1, center=False)
    front_layer= [ot_cursor]
    all_animas = [background, bg_planet_1, bg_planet_2, black_tree, title, bg_star]
    #little_star = game_utils.Anima((SCREEN_WIDTH//2, SCREEN_HEIGHT//2), falling_star_sheet_1, 3, 0, scale=4)
    #little_star.animate()

    # Particles
    gl_stars = [game_utils.Particle((0,1280), (0,360), glowing_star_sheet, 4, alpha=128) for i in range(10)]

    # Groups
    button_group = pygame.sprite.Group()
    anima_group = pygame.sprite.Group()
    particle_group = pygame.sprite.Group()
    front_group = pygame.sprite.Group()

    button_group.add(*all_buttons)
    anima_group.add(*all_animas)
    particle_group.add(*gl_stars)
    front_group.add(*front_layer)

    clock = pygame.time.Clock()

    # Threads and shared data setup for hand tracking
    ot.ot_stop_event.clear()
    data_locks = [threading.Lock(), threading.Lock()]
    shared_output = {}
    shared_input = {}
    for i in range(len(all_buttons)):
        shared_input[i] = (1, all_buttons[i].rect.topleft)

    ot_thread = threading.Thread(target=ot.continuous_cursor, args=(shared_input, shared_output, data_locks, ht_process))
    ot_thread.daemon = True
    ot_thread.start()

    while again:
        #t_1 = time.time() # to compute a period (delta time) 1/FPS
        mouse_pos = pygame.mouse.get_pos()

        # Check for events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                again = False
                break
            elif event.type == pygame.MOUSEBUTTONDOWN:
                for button in all_buttons:
                    if button.rect.collidepoint(mouse_pos):
                        # music_click.play()
                        if button.get_text() == "Bye...":
                            again = False
                            break
                        elif button.get_text() == "param":
                            button.on_click(anima_ctx=[background])
                        elif button.on_click != None:
                            button.on_click(anima_ctx=[background, bg_planet_1, bg_planet_2])
                break
            

        # --- Draws and updates ---
        screen.fill(WHITE)

        anima_group.draw(screen)
        button_group.draw(screen)
        particle_group.draw(screen)

        button_group.update(screen, mouse_pos) # Needs to be here for the text to appear
        button_group.update(screen, ot_cursor.rect.topleft)
        anima_group.update(dt)
        particle_group.update(dt)

        front_group.update(dt)
        front_group.draw(screen)

        if dt > 0 :
            draw_text(f"FPS : {int(1/dt)}", font, WHITE, screen, 15, 15, False)
            draw_text(f"DT : {dt} s", font, WHITE, screen, 15, 30, False)

        # Thread content and stuff
        if data_locks[1].acquire(False):
            try:
                if len(shared_output) > 0:
                    if 'cursor_pos' in shared_output and shared_output["cursor_pos"] != (-1,-1):
                        opt_index = shared_output['cursor_pos'][1]
                        opt_value = shared_output['cursor_pos'][0]
                        if 'click' in shared_output:
                            if shared_output["click"]:
                                for button in all_buttons:
                                    if button.rect.collidepoint(ot_cursor.rect.topleft):
                                        if button.get_text() == "Bye...":
                                            again = False
                                            break
                                        elif button.get_text() == "param":
                                            button.on_click(anima_ctx=[background])
                                        elif button.on_click != None:
                                            button.on_click(anima_ctx=[background, bg_planet_1, bg_planet_2])
                            shared_output["click"] = False
       #                     if shared_output['click'] == True:
 
         #                       fake = pygame.event.Event(pygame.MOUSEBUTTONDOWN)
          #                      pygame.event.post(fake)
                            
                        draw_text(f"Data from thread : {[(key,shared_output[key]) for key in shared_output.keys()]}", font, WHITE, screen, 15, 60, False)
                    
                    if 'warp_pos' in shared_output:
                        ot_cursor.rect.topleft = shared_output['warp_pos']
                else:
                    draw_text(f"No data", font, WHITE, screen, 15, 60, False)
            finally:
                data_locks[1].release()

        pygame.display.flip()

        dt = clock.tick(60) / 1000 # delta time in seconds
        #dt = time.time() - t_1 # compute the delta time

    pygame.quit()
    sys.exit()

   

#########################
#       PLAY MENU       #
#########################

def play_menu(**kwargs):

    mouse_pos = (0,0)
    dt = 0
    again = True

    all_buttons = []
    all_animas = []
    all_particles = []
    button_boxes = []

    # Here I handle Animas, particles or whatever from a previous game function/state
    if 'button_ctx' in kwargs:
        all_buttons.append(kwargs['button_ctx'])
    if 'anima_ctx' in kwargs:
        all_animas.append(kwargs['anima_ctx'])
    if 'particle_ctx' in kwargs:
        all_particles.append(kwargs['particle_ctx'])

    # Buttons & Button_Boxes
    return_button = game_utils.Button((0,0), buttons_sheet, 4, scale=4, hover_text="return", font=font)
    ref_y = SCREEN_HEIGHT // 3
    choice1 = game_utils.ButtonBox((SCREEN_WIDTH // 2, ref_y), button_box, "Local game", font=font_2, scale=6)
    choice2 = game_utils.ButtonBox((SCREEN_WIDTH // 2, ref_y + choice1.rect.h *1.1), button_box, "AI is host", font=font_2, scale = 6)
    choice3 = game_utils.ButtonBox((SCREEN_WIDTH // 2, ref_y + 2*choice1.rect.h *1.1), button_box, "AI is guest", font=font_2, scale = 6)
    

    hop_y = return_button.rect.h * 1.1 # vertical position reference
    common_x = SCREEN_WIDTH * 0.03
    common_y = (SCREEN_HEIGHT // 2) - 3*(hop_y)

    return_button.rect = return_button.rect.move(common_x, common_y)
    all_buttons.append(return_button)
    button_boxes.extend([choice1, choice2, choice3])

    # Additional animas
    cat = game_utils.Anima((0,0), cat_sheet, 6, center=False, scale=3)
    cat.rect.y = SCREEN_HEIGHT - cat.rect.h
    cat.rect.x = SCREEN_WIDTH * 0.2
    cat.animate()
    all_animas.append(cat)

    # Groups
    button_group = pygame.sprite.Group()
    anima_group = pygame.sprite.Group()
    particle_group = pygame.sprite.Group()

    button_group.add(*all_buttons)
    button_group.add(*button_boxes)
    anima_group.add(*all_animas)
    particle_group.add(*all_particles)

    while again:
        mouse_pos = pygame.mouse.get_pos()

        # Check for events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                for button in all_buttons:
                    if button.rect.collidepoint(mouse_pos):
                        if button.get_text() == "return":
                            again = False
                        elif button.onclick != None:
                            button.on_click()
                for b_box in button_boxes:
                    if b_box.rect.collidepoint(mouse_pos):
                        if b_box.get_text() == "Local game":
                            display_game(G_playmode, 'Local', 'AI' if G_ai_opponent else 'Local')
                        elif b_box.get_text() == "AI is host":
                            display_game(G_playmode, 'AI', 'TCP')
                        elif b_box.get_text() == "AI is guest":
                            display_game(G_playmode, 'AI', 'TCP', True)
                        elif b_box.on_click != None:
                            b_box.on_click()
                break

        # --- Draws and updates ---
        screen.fill(WHITE)

        anima_group.draw(screen)
        button_group.draw(screen)
        particle_group.draw(screen)

        button_group.update(screen, mouse_pos) # Needs to be here for the text to appear
        anima_group.update(dt)
        particle_group.update(dt)

        if dt > 0 :
            draw_text(f"FPS : {int(1/dt)}", font, WHITE, screen, 15, 15, False)
            draw_text(f"DT : {dt} s", font, WHITE, screen, 15, 30, False)
            draw_text(f"Mouse pos: {mouse_pos}", font, WHITE, screen, 15, 45, False)

        pygame.display.update()
        dt = clock.tick(60) / 1000 # delta time in seconds

    
#########################
#       PARAM MENU       #
#########################

def param_menu(**kwargs):
    mouse_pos = (0,0)
    dt = 0
    again = True

    all_buttons = []
    all_animas = []
    all_particles = []
    button_boxes = []
    options = []
    front_layer = []

    # Here I handle Animas, particles or whatever from a previous game function/state
    if 'button_ctx' in kwargs:
        all_buttons.append(kwargs['button_ctx'])
    if 'anima_ctx' in kwargs:
        all_animas.append(kwargs['anima_ctx'])
    if 'particle_ctx' in kwargs:
        all_particles.append(kwargs['particle_ctx'])

    # Animas
    ot_cursor = game_utils.Anima((0,0), paw_cursor, 1, scale=1, center=False)
    front_layer= [ot_cursor]

    # Buttons
    return_button = game_utils.Button((0,0), buttons_sheet, 4, scale=4, hover_text="return", font=font)
    all_buttons.append(return_button)

    test_var1 = 0
    test_var2 = 0

    # options
    ref_x = SCREEN_WIDTH//4
    ref_y = SCREEN_HEIGHT//3

    opt_ai_sort = game_utils.Option((ref_x,ref_y-100), button_box2, G_ai_opt, 0, ["no","yes"], "AI sort", scale=5, font=font_2)
    opt_host = game_utils.Option((ref_x,ref_y), button_box2, G_is_host, 10, ["no","yes"], "Host", scale=5, font=font_2)
    opt_volume = game_utils.Option((ref_x,ref_y+100), button_box2, int(G_volume*10), 10, None, "Volume", scale=5, font=font_2)
    opt_ai_depth = game_utils.Option((ref_x,ref_y+200), button_box2, G_ai_depth, 7, None, "AI Depth", scale=5, font=font_2)
    opt_local = game_utils.Option((ref_x,ref_y+300), button_box2, G_ai_opponent, 0, ["AI", "Player"], "Local VS", scale=5, font=font_2)
    opt_playmode = game_utils.Option((ref_x,ref_y+400), button_box2, G_playmode, 0, ["Hand", "Mouse"], "playmode", scale=5, font=font_2)

    options = [opt_ai_sort, opt_host, opt_volume, opt_ai_depth, opt_local, opt_playmode]

    # Groups
    button_group = pygame.sprite.Group()
    option_group = pygame.sprite.Group()
    anima_group = pygame.sprite.Group()
    particle_group = pygame.sprite.Group()
    front_group = pygame.sprite.Group()

    button_group.add(*all_buttons)
    button_group.add(*button_boxes)
    option_group.add(*options)
    anima_group.add(*all_animas)
    particle_group.add(*all_particles)
    front_group.add(*front_layer)

    # Threads and shared data setup for hand tracking
    ot.ot_stop_event.clear()
    data_locks = [threading.Lock(), threading.Lock()]
    shared_output = {}
    shared_input = {}
    for i in range(len(options)):
        shared_input[i] = (options[i].var_max, options[i].rect.topleft)

    thread = threading.Thread(target=ot.continuous_cursor, args=(shared_input, shared_output, data_locks))
    thread.daemon = True
    thread.start()

    while again:
        mouse_pos = pygame.mouse.get_pos()

        # Check for events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                ot.ot_stop_event.set()
                thread.join()
                pygame.quit()
                sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                for button in all_buttons:
                    if button.rect.collidepoint(mouse_pos):
                        if button.get_text() == "return":
                            again = False
                        elif button.onclick != None:
                            button.on_click()
                for b_box in button_boxes:
                    if b_box.on_click != None:
                        b_box.on_click()
                break

        # --- Draws and updates ---
        screen.fill(WHITE)

        anima_group.draw(screen)
        button_group.draw(screen)
        option_group.draw(screen)
        particle_group.draw(screen)

        button_group.update(screen, mouse_pos) # Needs to be here for the text to appear
        option_group.update(screen, ot_cursor.rect.topleft)
        anima_group.update(dt)
        particle_group.update(dt)

        front_group.draw(screen)
        front_group.update(dt)

        provirect = pygame.rect.Rect(900,20,300,300)
        pygame.draw.rect(screen, BLACK, provirect, 5)


        if dt > 0 :
            draw_text(f"FPS : {int(1/dt)}", font, WHITE, screen, 15, 15, False)
            draw_text(f"DT : {dt} s", font, WHITE, screen, 15, 30, False)
            draw_text(f"Mouse pos: {mouse_pos}", font, WHITE, screen, 15, 45, False)

        # Thread content and stuff
        if data_locks[1].acquire(False):
            try:
                if len(shared_output) > 0:
                    if 'cursor_pos' in shared_output and shared_output["cursor_pos"] != (-1,-1):
                        opt_index = shared_output['cursor_pos'][1]
                        opt_value = shared_output['cursor_pos'][0]
                        options[opt_index].variable = opt_value
                        draw_text(f"Data from thread : {[(key,shared_output[key]) for key in shared_output.keys()]}", font, WHITE, screen, 15, 60, False)
                    
                    if 'warp_pos' in shared_output:
                        ot_cursor.rect.topleft = shared_output['warp_pos']
                else:
                    draw_text(f"No data", font, WHITE, screen, 15, 60, False)
            finally:
                data_locks[1].release()

        pygame.display.update()
        dt = clock.tick(120) / 1000 # delta time in seconds

    # We gracefully stop the thread
    ot.ot_stop_event.set()
    thread.join()

    # G_playmode = opt_playmode.variable
    # G_ai_depth = opt_ai_depth.variable
    # G_ai_opponent = opt_local.variable
    # G_is_host = opt_host.variable
    # G_volume = opt_volume.variable / 10

def display_game(playmode, player_type, opponent_type, is_guest=False):
    game = state()
    # Variables
    #player_type = 'AI' # 'Local' | 'AI'
    #opponent_type = 'TCP' # 'Local' | 'AI' | 'TCP'

    # if len(sys.argv) > 1 :
    #     if sys.argv[1] == "X":
    #         print(f"You are : {sys.argv[1]}")
    #         sudo_player = "X"
    #     else:
    #         print(f"Hmmm, you are : {sys.argv[1]}")
    #         sudo_player = "O"
    # else:
    #     sudo_player = "X"
    #     print("No command args, so you're the guest X")


    if is_guest :
        sudo_player = "O"
    else:
        sudo_player = "X"

    player = 'O'
    
    done = False
    ai_process = None
    mouse_pos = (0,0)
    dt = 0

    clock = pygame.time.Clock()

    # Define colors
    BLACK = (0, 0, 0)
    WHITE = (255, 255, 255)

    # Set up the game window and cell properties
    WINDOW_SIZE = (1280, 720)
    HEIGHT = 50
    WIDTH = 50
    MARGIN = 5
    PACE = 25
    BIG_RECT_MARGIN = 15
    REF_Y = WINDOW_SIZE[1] // 2 - (9*WIDTH+8*MARGIN + 2 * PACE) //2
    REF_X = WINDOW_SIZE[0] // 2 - (9*WIDTH+8*MARGIN + 2 * PACE) //2

    #screen = pygame.display.set_mode(WINDOW_SIZE)
    #pygame.display.set_caption(f"Player is : {sudo_player}")
    
    # Load images

    # Resize images to fit the grid cell
    x_image_small = pygame.transform.scale(x_image, (WIDTH, HEIGHT))
    o_image_small = pygame.transform.scale(o_image, (WIDTH, HEIGHT))
    # Resize images to cover an entire sub-board
    x_image_large = pygame.transform.scale(x_image, (WIDTH * 3 + MARGIN * 2, HEIGHT * 3 + MARGIN * 2))
    o_image_large = pygame.transform.scale(o_image, (WIDTH * 3 + MARGIN * 2, HEIGHT * 3 + MARGIN * 2))

    # Animas setup !!
    if opponent_type != "Local":
        opponent_image = tcp_star_eater if opponent_type == 'TCP' else ai_star_eater
        opponent_anima = game_utils.Anima((SCREEN_WIDTH *0.92, SCREEN_HEIGHT // 2), opponent_image, scale=6, alpha=200)
    else:
        opponent_image = spaceship
        opponent_anima = game_utils.Anima((SCREEN_WIDTH *0.88, SCREEN_HEIGHT // 2), opponent_image, scale=5, alpha=200)
    background = game_utils.Anima((SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2), bg_img2, scale=10)
    
    bg_planet_1 = game_utils.Anima((0,0), pseudo_earth, alpha=128)
    bg_planet_1.rect.topleft = (100,100)
    all_animas = [background, bg_planet_1, opponent_anima]
    
    # Buttons
    return_button = game_utils.Button((0,0), buttons_sheet, 4, scale=4, hover_text="return", font=font)
    all_buttons = [return_button]

    # Particles
    gl_stars = [game_utils.Particle((0,1280), (0,720), glowing_star_sheet, 4, alpha=128, anim_speed=2, scale=5) for i in range(10)]

    # Groups
    button_group = pygame.sprite.Group()
    anima_group = pygame.sprite.Group()
    particle_group = pygame.sprite.Group()

    button_group.add(*all_buttons)
    anima_group.add(*all_animas)
    particle_group.add(*gl_stars)

    # ------ Networking options ------
    if opponent_type == 'TCP':
        player = "O"
        # Threads and shared data setup
        data_lock = threading.Lock()
        shared_data = {
            "username": "Sekai", 
            "move": None,
            "last_move": None, 
            "board_string": str(game.board), 
            "has_played_online": False,  
            "our_turn": True if sudo_player == "O" else False
        }
        thread = threading.Thread(target=cu.online_handler, args=(shared_data, data_lock, shared_data["our_turn"]))
        thread.daemon = True
        thread.start() 

    # Main game loop
    while not done:
        has_played = False
        action = False
        move = None

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                done = True
            if event.type == pygame.MOUSEBUTTONDOWN:
                click_pos = pygame.mouse.get_pos()
                action = True

        # Manages the AI processes
        depth = 6 if player == "O" else 6
        sort_move = False if player == "O" else False
        if ((opponent_type == 'AI' and player != sudo_player) or (player_type == 'AI' and player == sudo_player)) and move is None:
            if ai_process is None:
                print("trying subprocess...")
                ai_process = su.ai_subprocess(game, player, depth, sort_move)
            else:
                test = su.monitor_ai_process(ai_process)
                if test is False:
                    print("still running")
                    #pass # Process is still running
                elif test == -1:
                    print("Failure in AI process !!!")
                    ai_process.terminate()
                    ai_process = None
                else:
                    move = (test[0], test[1], test[2])
                    print("I got : ", move)
                    if opponent_type != 'TCP': 
                        game.perform_move(move, player)
                        has_played = True
                        ai_process.terminate()
                        ai_process = None
                    else: # We need to handle the case where the opponent is a remote player
                        if data_lock.acquire():
                            try:
                                shared_data["move"] = move
                                #shared_data["last_move"] = game.move_order_list[-1] if len(game.move_order_list) > 0 else None
                            finally:
                                data_lock.release()



        # Draws and updates
        screen.fill(WHITE)

        anima_group.draw(screen)
        button_group.draw(screen)
        

        button_group.update(screen, mouse_pos) # Needs to be here for the text to appear
        anima_group.update(dt)
        particle_group.update(dt)
        particle_group.draw(screen)


        # Draw the grid
        for board_index, board in enumerate(game.board):
            board_winner = case_won(board)  # Get the winner for the current board
            board_top_left_x = ((3*(WIDTH+MARGIN) + PACE) * (board_index % 3)) + REF_X
            board_top_left_y = ((3*(HEIGHT+MARGIN) + PACE) * (board_index // 3)) + REF_Y

            # Draw were we can play
            if len(game.move_order_list) > 0 and board_index == (game.move_order_list[-1][1]*3 + game.move_order_list[-1][2]):
                if not (board_winner == "X" or board_winner == "O"):
                    provirect = pygame.Rect(board_top_left_x-BIG_RECT_MARGIN, board_top_left_y-BIG_RECT_MARGIN, WIDTH*3+MARGIN*2+BIG_RECT_MARGIN*2, WIDTH*3+MARGIN*2+BIG_RECT_MARGIN*2)
                    pygame.draw.rect(screen, (145,10,100), provirect, border_radius=20)
                else:
                    provirect = pygame.Rect(REF_X-BIG_RECT_MARGIN, REF_Y-BIG_RECT_MARGIN, WIDTH*9+MARGIN*8+PACE*2+BIG_RECT_MARGIN*2, HEIGHT*9+MARGIN*8+PACE*2+BIG_RECT_MARGIN*2)
                    pygame.draw.rect(screen, (145,10,100), provirect, 10, border_radius=20)
                
            # Draw the tiles
            if board_winner == 'X':
                screen.blit(x_image_large, (board_top_left_x, board_top_left_y))
            elif board_winner == 'O':
                screen.blit(o_image_large, (board_top_left_x, board_top_left_y))
            else:
                for row in range(3):
                    for col in range(3):
                        rect = pygame.Rect(((MARGIN + WIDTH) * col + board_top_left_x), ((MARGIN + HEIGHT) * row + board_top_left_y), WIDTH, HEIGHT)

                        # Draw empty cell taking mouse hovering into account
                        if rect.collidepoint(pygame.mouse.get_pos()) and playmode == PLAYMODE_MOUSE:
                            pygame.draw.rect(screen, (145,10,100), rect)
                        else:
                            pygame.draw.rect(screen, WHITE, rect, border_radius=5)

                        # Check if there were a correct attempt to play there
                        if playmode == PLAYMODE_MOUSE and (player_type == "Local" or opponent_type == "Local") and action and rect.collidepoint(click_pos):
                            if player != sudo_player and (opponent_type == 'AI' or opponent_type =='TCP'):
                                print("cannot play for opponent")
                            else:
                                if opponent_type != 'TCP': 
                                    try:
                                        game.perform_move([board_index, row, col], player)
                                        has_played = True
                                    except ValueError:
                                        print("invalid move you dummy")
                                        action = False
                                else:
                                    try:
                                        with data_lock:
                                            #shared_data["last_move"] = game.move_order_list[-1] if len(game.move_order_list) > 0 else None
                                            game.perform_move([board_index, row, col], player)
                                            game.undo_move((board_index, row, col))
                                            shared_data["move"] = (board_index, row, col)

                                    except ValueError:
                                        print("invalid move you dummy")
                                        action = False

                        # Blit the appropriate small image
                        if board[row][col] == 'X':
                            screen.blit(x_image_small, rect.topleft)
                        elif board[row][col] == 'O':
                            screen.blit(o_image_small, rect.topleft)



        if game.is_game_over():
            winner=game.winner()
            if winner=="X":
                print("Mario won")
            elif winner=="O":
                print("Luigi won")
            else:
                print("ex aequo")
            done = True

        # Manages turns logic (with/without TCP)
        if opponent_type == 'TCP':
            if not thread.is_alive() :
                print("Thread is dead... Connection lost")
                done = True
            if data_lock.acquire(False):
                try:
                    if shared_data["has_played_online"] == True:
                        game.perform_move(shared_data["move"], player)
                        shared_data["last_move"] = shared_data["move"]
                        shared_data["move"] = None
                        shared_data["board_string"] = str(game.board) # Check that thing
                        shared_data["has_played_online"] = False
                        shared_data["our_turn"] = False if player == sudo_player else True
                        has_played = True

                        if ai_process != None:
                            ai_process.terminate()
                            ai_process = None
                finally:
                    data_lock.release()
                    
        if has_played:
            if player == "X":
                player = "O"
            else:
                player = "X"
            has_played = False


        # Limit frame rate
        dt = clock.tick(60) / 1000
        # Update the display
        pygame.display.flip()

    # Quit Pygame when the game is over

if __name__ == "__main__":
    main_menu()
