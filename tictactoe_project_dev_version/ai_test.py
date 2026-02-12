import pygame
import sys
import threading

import communication_utils as cu
import subprocess_utils as su
from ai_utils import *

# Constants
PLAYMODE_MOUSE = 0
PLAYMODE_OT = 1
GM_PVP = 0
GM_PVAI = 1
GM_AI_VS_AI = 2

def display_game(game):
    # Variables
    playmode = 0
    gamemode = 0
    connectivity = 0
    player_type = 'AI' # 'Local' | 'AI'
    opponent_type = 'TCP' # 'Local' | 'AI' | 'TCP'

    if len(sys.argv) > 1 :
        if sys.argv[1] == "X":
            print(f"You are : {sys.argv[1]}")
            sudo_player = "X"
        else:
            print(f"Hmmm, you are : {sys.argv[1]}")
            sudo_player = "O"
    else:
        sudo_player = "X"
        print("No command args, so you're the guest X")

    player='X'
    
    done = False
    ai_process = None
    mouse_pos = (0,0)
    dt = 0

    clock = pygame.time.Clock()
    pygame.init()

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

    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption(f"Player is : {sudo_player}")
    
    # Load images
    x_image = pygame.image.load("images/x-image.png")
    o_image = pygame.image.load("images/o-image.png")
    # Resize images to fit the grid cell
    x_image_small = pygame.transform.scale(x_image, (WIDTH, HEIGHT))
    o_image_small = pygame.transform.scale(o_image, (WIDTH, HEIGHT))
    # Resize images to cover an entire sub-board
    x_image_large = pygame.transform.scale(x_image, (WIDTH * 3 + MARGIN * 2, HEIGHT * 3 + MARGIN * 2))
    o_image_large = pygame.transform.scale(o_image, (WIDTH * 3 + MARGIN * 2, HEIGHT * 3 + MARGIN * 2))

    # ------ Networking options ------
    if opponent_type == 'TCP':
        player = "X"
        # Threads and shared data setup
        data_lock = threading.Lock()
        shared_data = {
            "username": "Sekai", 
            "move": None,
            "last_move": None, 
            "board_string": str(game.board), 
            "has_played_online": False,  
            "our_turn": True if sudo_player == "X" else False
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
        depth = 3 if player == "O" else 7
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



        # Set the screen background
        screen.fill((41,54,141))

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
        dt = clock.tick(60)
        # Update the display
        pygame.display.flip()

    # Quit Pygame when the game is over
    pygame.quit()


########################
#    Testing           #
########################

if __name__ == "__main__":
    game = state()
    display_game(game)



