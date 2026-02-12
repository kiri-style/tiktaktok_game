import random
import time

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

# TEST MINIMAX
def minimax(game, depth, alpha, beta, maximizing_player, sort_move=False):
    if depth == 0 or game.is_game_over():
        return evaluate(game), (-1, -1, -1)  # Return a dummy move

    if maximizing_player:
        max_eval = float('-inf')
        best_move_list = [[-1, -1, -1]]  # Initialize best_move to a dummy move
        possible_moves = game.get_possible_moves()
        
        # --- FEATURE ---
        if sort_move:
            # Move ordering - sort moves based on a heuristic
            sorted_moves = sorted(possible_moves, key=lambda move: move_heuristic(game,move, 'X'), reverse=True)
        else:
            sorted_moves = possible_moves

        for move in sorted_moves:
            try:
                game.perform_move(move, 'X')
                eval, _ = minimax(game, depth - 1, alpha, beta, False, sort_move)
                game.undo_move(move)
                if eval > max_eval:
                    max_eval = eval
                    best_move_list = [move]
                elif eval == max_eval:
                    best_move_list.append(move)
                if beta <= max_eval:
                    alpha = max(alpha, max_eval)
                    break
            except ValueError as e:
                print(f"Invalid move attempted: {move}. Error: {e}")
        return max_eval, random.choice(best_move_list)

    else:
        min_eval = float('inf')
        best_move_list = [[-1, -1, -1]]  # Initialize best_move to a dummy move
        possible_moves = game.get_possible_moves()

        # --- FEATURE ---
        if sort_move:
            # Move ordering - sort moves based on a heuristic
            sorted_moves = sorted(possible_moves, key=lambda move: move_heuristic(game,move, 'O'), reverse=False)
        else:
            sorted_moves = possible_moves

        for move in sorted_moves:
            try:
                game.perform_move(move, 'O')
                eval, _ = minimax(game, depth - 1, alpha, beta, True, sort_move)
                game.undo_move(move)
                if eval < min_eval:
                    min_eval = eval
                    best_move_list = [move]
                elif eval == min_eval:
                    best_move_list.append(move)
                if min_eval <= alpha:
                    beta = min(beta, min_eval)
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
def AI_move(game, player, depth=6, move_heuristic=False):
    if game.board==[[['0'] * 3 for _ in range(3)] for _ in range(9)]:
        return (4,1,1)
    if player == 'X':
        maximizing_player = True
    elif player == 'O':
        maximizing_player = False
    else:
        raise ValueError("Invalid player symbol: must be 'X' or 'O'")
    eval, move = minimax(game, depth, float('-inf'), float('inf'), maximizing_player, move_heuristic)
    print(player)
    print(eval)
    print(move)
    if move==[-1,-1,-1]:
        possible_moves=game.get_possible_moves()
        if possible_moves!=[]:
            move=random.choice(possible_moves)
        else:
            return [-1,-1,-1]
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