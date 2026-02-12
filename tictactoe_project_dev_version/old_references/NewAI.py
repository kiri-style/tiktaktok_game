import pygame
import random
import os
import time
from copy import deepcopy


#####################################################
# Main class defining the state of the game         #
#####################################################
class state:
    # Constructor to initialize the game state
    def __init__(self, board=None):
        # Initialize the ultimate board if not provided
        self.board = board if board else [
            [['0'] * 3 for _ in range(3)] for _ in range(9)
        ]
        # Keep track of the last move made
        self.move_order_list = []
    # Method to determine the winner of the game
    def winner(self):
        # Initialize a 3x3 board to hold the winners of each smaller board
        big_case = [['0' for _ in range(3)] for _ in range(3)]

        # Fill the big_case board with the winners of the smaller boards
        for col in range(3):
            for row in range(3):
                board_index = 3 * row + col
                winner = case_won(self.board[board_index])
                # Make sure we only set X or O, not 0
                big_case[row][col] = winner

        # Check the big_case for an overall winner
        return case_won(big_case)

    def simple_evaluate(self):
        """
        A simple evaluation function to evaluate the game state
        """
        win=self.winner()
        if win=='X':
            return 1
        elif win=='O':
            return -1
        else:
            return 0
    # Method to perform a move on the board
    def perform_move(self, move, player):
        # Assuming move is a tuple of (board_index, row, col)
        board_index, row, col = move
        if [board_index,row,col] in self.get_possible_moves():
            self.board[board_index][row][col] = player
            self.move_order_list.append((board_index, row, col))
        else:
            raise ValueError("Invalid move")
    def undo_move(self, move):
        # Assuming move is a tuple of (board_index, row, col)
        board_index, row, col = move
        if self.board[board_index][row][col] != '0':
            self.board[board_index][row][col] = '0'
            self.move_order_list.pop()
        else:
            raise ValueError("Invalid undo: Position is already empty.")

    def get_possible_moves(self):
        list_of_moves = []
        # Calculate the target board index based on the last move
        if self.move_order_list == []:
            for board in range(9):
                for row in range(3):
                    for col in range(3):
                        list_of_moves.append([board,row,col])
            return list_of_moves
        else:
            last_move=self.move_order_list[-1]
            target_board_index = (last_move[1]) * 3 + (last_move[2])
            if self.is_case_full(target_board_index):
                # If targeted board is full or won, player can choose any board
                for board in range(9):
                    if not self.is_case_full(board):
                        for row in range(3):
                            for col in range(3):
                                if self.board[board][row][col]=="0":
                                    list_of_moves.append([board,row,col])
                return list_of_moves
            else:
                # Otherwise, player must play in the targeted board
                # Add available moves from the targeted boards
                    for row in range(3):
                        for col in range(3):
                            if self.board[target_board_index][row][col] == '0':
                                list_of_moves.append([target_board_index, row, col])
                    return list_of_moves
    def is_case_full(self,case_index):
        if case_won(self.board[case_index])!="0":
            return True
        else:
            for row in self.board[case_index]:
                if '0'in row:
                    return False
        return True
    def is_board_full(self):
        for case_index in range(9):
            if not self.is_case_full(case_index):
                return False
        return True

    def is_game_over(self):
        return self.winner() != "0" or self.is_board_full()




####################################################################
# Function to determine if a single 3x3 board (case) has been won  #
####################################################################

def case_won(case):
    for i in range(3):
        # Check each row for a winner
        if case[i][0]=='X' and case[i][1]=='X' and case[i][2]=='X':
            return 'X'
        elif case[i][0]=='O' and case[i][1]=='O' and case[i][2]=='O':
            return 'O'
        # Check each column for a winner
        elif case[0][i]=='X' and case[1][i]=='X' and case[2][i]=='X':
            return 'X'
        elif case[0][i]=='O' and case[1][i]=='O' and case[2][i]=='O':
            return 'O'
    # Check both diagonals for a winner
    if case[0][0]=='X' and case[1][1]=='X' and case[2][2]=='X':
        return 'X'
    elif case[0][0]=='O' and case[1][1]=='O' and case[2][2]=='O':
        return 'O'
    elif case[0][2]=='X' and case[1][1]=='X' and case[2][0]=='X':
        return 'X'
    elif case[0][2]=='O' and case[1][1]=='O' and case[2][0]=='O':
        return 'O'
    # If no winner, return 0 indicating the case is not won yet or it's a draw
    else:
        return '0'

##################################################
#  Functions defining the minmaxing ai           #
##################################################


def minimax(game, depth, alpha, beta, maximizing_player):
    if depth == 0 or game.is_game_over():
        return evaluate(game), (-1, -1, -1)  # Return a dummy move

    if maximizing_player:
        max_eval = float('-inf')
        best_move_list = [[-1, -1, -1]]  # Initialize best_move to a dummy move
        possible_moves = game.get_possible_moves()
        
        # Move ordering - sort moves based on a heuristic
        sorted_moves = sorted(possible_moves, key=lambda move: move_heuristic(game,move, 'X'), reverse=True)
        for move in sorted_moves:
            try:
                game.perform_move(move, 'X')
                eval, _ = minimax(game, depth - 1, alpha, beta, False)
                game.undo_move(move)
                if eval > max_eval:
                    max_eval = eval
                    best_move_list = [move]
                elif eval == max_eval:
                    best_move_list.append(move)
                alpha = max(alpha, eval)
                if beta <= alpha:
                    break
            except ValueError as e:
                print(f"Invalid move attempted: {move}. Error: {e}")
        return max_eval, random.choice(best_move_list)

    else:
        min_eval = float('inf')
        best_move_list = [[-1, -1, -1]]  # Initialize best_move to a dummy move
        possible_moves = game.get_possible_moves()

        # Move ordering - sort moves based on a heuristic
        sorted_moves = sorted(possible_moves, key=lambda move: move_heuristic(game,move, 'O'), reverse=False)

        for move in sorted_moves:
            try:
                game.perform_move(move, 'O')
                eval, _ = minimax(game, depth - 1, alpha, beta, True)
                game.undo_move(move)
                if eval < min_eval:
                    min_eval = eval
                    best_move_list = [move]
                elif eval == min_eval:
                    best_move_list.append(move)
                beta = min(beta, eval)
                if beta <= alpha:
                    break
            except ValueError as e:
                print(f"Invalid move attempted: {move}. Error: {e}")
        return min_eval, random.choice(best_move_list)


def move_heuristic(game_state, move, player):
    score = 0
    board_index, row, col = move  # move is now a tuple (board_index, row, col)
    
    # Simulate the move
    #board_copy = game_state.get_board_copy()
    #temp_state = state(board_copy)
    #temp_state = deepcopy(game_state)  # Create a deep copy to simulate the move without affecting the original game state
    temp_state = game_state
    temp_state.perform_move(move, player)
    
    # Check if this move wins the small board
    if case_won(temp_state.board[board_index]) == player:
        score += 1000  # High score for winning a small board

    # Center and corner positions in a small board are strategically important
    if (row, col) == (1, 1):  # Center position
        score += 100
    elif (row, col) in [(0, 0), (0, 2), (2, 0), (2, 2)]:  # Corners
        score += 50

    # Undo the move to not affect the game state
    temp_state.undo_move(move)

    # Additional strategic considerations can be directly included here if needed, based on the game's state

    return score

# Function to initiate the minimax algorithm and return the best move
def AI_move(game, player, depth=7):
    start_time = time.time()
    print(game.board)
    if game.board==[[['0'] * 3 for _ in range(3)] for _ in range(9)]:
        return (4,1,1)
    if player == 'X':
        maximizing_player = True
    elif player == 'O':
        maximizing_player = False
    else:
        raise ValueError("Invalid player symbol: must be 'X' or 'O'")
    eval, move = minimax(game, depth, float('-inf'), float('inf'), maximizing_player)
    print(player)
    print(eval)
    print(move)
    print(game.move_order_list)
    if move==[-1,-1,-1]:
        possible_moves=game.get_possible_moves()
        if possible_moves!=[]:
            move=random.choice(possible_moves)
        else:
            return [-1,-1,-1]
    exec_time = time.time() - start_time
    print(f"Move time : {exec_time}")
    return move

def evaluate(game):
    score=0
    big_board = [['0' for _ in range(3)] for _ in range(3)]

    # Fill the big_case board with the winners of the smaller boards and 'F' if no one can play in it without a winner, this save computiing power later
    for col in range(3):
        for row in range(3):
            board_index = 3 * row + col
            winner = case_won(game.board[board_index])
            if winner=='X':# gaining a small board gain 100 points
                score+=100
            elif winner=='O':
                score-=100
            score+=evaluate_case(game.board[board_index])
            big_board[row][col] = winner
            if winner=='0' and game.is_case_full(board_index):
                big_board[row][col]='F'
    
    if case_won(big_board)=='X': # winning for X give 100 billion point
        score+=10**11
    elif case_won(big_board)=='O': # winning for O remove 100 billion point
        score-=10**11

    if big_board[1][1]=='X': # gaining the center small board gain an additional 100 points
        score+=100
    elif big_board[1][1]=='O':
        score-=100
    corner=[big_board[0][0],big_board[2][0],big_board[0][2],big_board[2][2]]
    score+=corner.count('X')*30# gaining a corner small board gain an additional 30 points
    score-=corner.count('O')*30
    # code to find if two small boards in a row can be completed
    # starting by making lists of all rows, lines and diagonals
    diagonal=[]
    diagonal.append([big_board[0][0],big_board[1][1],big_board[2][2]])
    diagonal.append([big_board[0][2],big_board[1][1],big_board[2][0]])
    row=[]
    for i in range(3):
        row.append([big_board[0][i],big_board[1][i],big_board[2][i]])
    for i in big_board:
        score+=line_score(i,200,150)
    for i in diagonal:
        score+=line_score(i,200,150)
    for i in row:
        score+=line_score(i,200,150)
    return score

def evaluate_case(case):
    score=0
    diagonal=[]
    diagonal.append([case[0][0],case[1][1],case[2][2]])
    diagonal.append([case[0][2],case[1][1],case[2][0]])
    row=[]
    for i in range(3):
        row.append([case[0][i],case[1][i],case[2][i]])
    for i in case:
        score+=line_score(i,5,20)
    for i in diagonal:
        score+=line_score(i,5,20)
    for i in row:
        score+=line_score(i,5,20)
    return score

def line_score(line,complete_line_value,stop_line_value): # A line that can be completed is worth 200 points
    score=0
    if  line.count('X')==2 and line.count('0')==1:
        score+=complete_line_value
    elif line.count('O')==2 and line.count('0')==1:
        score-=complete_line_value
    elif line.count('O')==2 and line.count('X')==1:
        score+=stop_line_value
    elif line.count('X')==2 and line.count('O')==1:
        score-=stop_line_value
    return score






#########################################################
#   Function to receive a move from an online player    #
#########################################################

def online_move(game,player):
    pass # to be implemented

########################################################
#   Function to receive a move from a local player     #
########################################################
def local_move(game,player):
    pass # to be implemented

##################################
#  Main game display function    #
##################################

def menu():
    # Menu still need a proper display and select function
    game_choice=2 # the game choice should be between 0 and 2
    starting_player=0 # the starting player should be 0 or 1
    # choice 0 is Player Vs Player
    if game_choice==0:
        if starting_player==0:
            turn1=local_move
            turn2=online_move
        elif starting_player==1:
            turn1=online_move
            turn2=local_move
    # choice 1 is player vs AI
    elif game_choice==1:
        if starting_player==0:
            turn1=local_move
            turn2=AI_move
        elif starting_player==1:
            turn1=AI_move
            turn2=local_move
    # choice 2 is AI vs AI
    elif game_choice==2:
        turn1=AI_move
        turn2=AI_move
    return turn1,turn2

def display_game(game, x_image_path='x-image.png', o_image_path='o-image.png'):
    # Initialize pygame
    pygame.init()
    # Define colors
    BLACK = (0, 0, 0)
    WHITE = (255, 255, 255)

    # Define grid dimensions and cell properties
    amtrow = 9
    amtcol = 9
    HEIGHT = 75
    WIDTH = 75
    MARGIN = 5
    SUBBOARD_THICKNESS = 10  # Thickness for the sub-board dividing lines

    # Determine the directory of the current script
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # Define image paths relative to the current script directory
    x_image_path = os.path.join(current_dir, 'x-image.png')
    o_image_path = os.path.join(current_dir, 'o-image.png')
    # Load images
    x_image = pygame.image.load(x_image_path)
    o_image = pygame.image.load(o_image_path)
    # Resize images to fit the grid cell
    x_image_small = pygame.transform.scale(x_image, (WIDTH, HEIGHT))
    o_image_small = pygame.transform.scale(o_image, (WIDTH, HEIGHT))
    # Resize images to cover an entire sub-board
    x_image_large = pygame.transform.scale(x_image, (WIDTH * 3 + MARGIN * 2, HEIGHT * 3 + MARGIN * 2))
    o_image_large = pygame.transform.scale(o_image, (WIDTH * 3 + MARGIN * 2, HEIGHT * 3 + MARGIN * 2))
    # Set up the game window
    WINDOW_SIZE = [((WIDTH + MARGIN) * amtrow) + MARGIN, ((HEIGHT + MARGIN) * amtcol) + MARGIN]
    screen = pygame.display.set_mode(WINDOW_SIZE)
    pygame.display.set_caption("Ultimate Tic Tac Toe")
    # Main game loop
    done = False
    displaying_result=False
    clock = pygame.time.Clock()
    # Menu
    turn1,turn2=menu()
    player="X"
    while not done:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                done = True
        # Set the screen background
        screen.fill(BLACK)
        # Draw the grid
        for board_index, board in enumerate(game.board):
            board_winner = case_won(board)  # Get the winner for the current board
            board_top_left_x = ((WIDTH + MARGIN) * (board_index % 3) * 3) + MARGIN
            board_top_left_y = ((HEIGHT + MARGIN) * (board_index // 3) * 3) + MARGIN
            if board_winner == 'X':
                screen.blit(x_image_large, (board_top_left_x, board_top_left_y))
            elif board_winner == 'O':
                screen.blit(o_image_large, (board_top_left_x, board_top_left_y))
            else:
                for row in range(3):
                    for col in range(3):
                        cell_x = (board_index % 3) * 3 + col
                        cell_y = (board_index // 3) * 3 + row
                        rect = pygame.Rect(((MARGIN + WIDTH) * cell_x) + MARGIN,
                                           ((MARGIN + HEIGHT) * cell_y) + MARGIN,
                                           WIDTH,
                                           HEIGHT)
                        # Draw empty cell with white background
                        pygame.draw.rect(screen, WHITE, rect)
                        # Blit the appropriate small image
                        if board[row][col] == 'X':
                            screen.blit(x_image_small, rect.topleft)
                        elif board[row][col] == 'O':
                            screen.blit(o_image_small, rect.topleft)
                        
        # Draw thicker lines for the sub-boards # For some reason one line is thicker than the other, this needs to be fixed. I also think a custom image could take the place of the lines
        for i in range(1, 3):  # There are two vertical and two horizontal lines to draw
            # Vertical lines
            start_pos_vert = (i * (3 * WIDTH + 2 * MARGIN) + (i - 1) * SUBBOARD_THICKNESS, 0)
            end_pos_vert = (start_pos_vert[0], WINDOW_SIZE[1])
            pygame.draw.line(screen, BLACK, start_pos_vert, end_pos_vert, SUBBOARD_THICKNESS)

            # Horizontal lines
            start_pos_horiz = (0, i * (3 * HEIGHT + 2 * MARGIN) + (i - 1) * SUBBOARD_THICKNESS)
            end_pos_horiz = (WINDOW_SIZE[0], start_pos_horiz[1])
            pygame.draw.line(screen, BLACK, start_pos_horiz, end_pos_horiz, SUBBOARD_THICKNESS)
        if game.is_game_over():
            winner=game.winner()
            if winner=="X":
                print("Mario won")
            elif winner=="O":
                print("Luigi won")
            else:
                print("ex aequo")
            displaying_result=True
        if not displaying_result:
            if player=="X":
                move=turn1(game,"X")
                game.perform_move(move,"X")
                #time.sleep(2) #implemented for testing, to be deleted in the final version
                player="O"
            elif player=="O":
                move=turn2(game,"O")
                game.perform_move(move,"O")
                #time.sleep(2) #implemented for testing, to be deleted in the final version
                player="X"
        # Limit frame rate
        clock.tick(60)
        # Update the display
        pygame.display.flip()
    # Quit Pygame when the game is over
    pygame.quit()

########################
#    Testing           #
########################
# Example usage:

game_state = state()
display_game(game_state)