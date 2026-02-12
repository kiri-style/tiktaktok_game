
#####################################################
# Main class defining the state of the game         #
#####################################################
class state:
    # Constructor to initialize the game state
    def __init__(self, board=None, last_move=[-1, -1]):
        # Initialize the ultimate board if not provided
        self.board = board if board else [
            [['0'] * 3 for _ in range(3)] for _ in range(9)
        ]
        # Keep track of the last move made
        self.last_move = last_move
    # Method to determine the winner of the game
    def winner(self):
        # Initialize a 3x3 board to hold the winners of each smaller board
        big_case=[[0]*3]*3
        # Fill the big_case board with the winners of the smaller boards
        for col in range(3):
            for row in range(3):
                board_index = 3 * row + col
                big_case[col][row] = case_won(self.board[board_index])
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
        if self.board[board_index][row][col] == '0':
            self.board[board_index][row][col] = player
            self.last_move = (board_index, row, col)
        else:
            raise ValueError("Invalid move: Position already taken.")

    def undo_move(self, move):
        # Assuming move is a tuple of (board_index, row, col)
        board_index, row, col = move
        if self.board[board_index][row][col] != '0':
            self.board[board_index][row][col] = '0'
            self.last_move = [-1, -1]
        else:
            raise ValueError("Invalid undo: Position is already empty.")

    def get_possible_moves(self):
        list_of_moves = []
        target_board_index = self.last_move[0] % 3 * 3 + self.last_move[1]  # Calculate the target board index

        # If the last move was the first move or the targeted board is full or won, all empty cells are valid
        if self.last_move == [-1, -1] or self.is_case_full(target_board_index):
            for board_index, board in enumerate(self.board):
                if not self.is_board_full(board_index) and not self.case_won(board):
                    for row in range(3):
                        for col in range(3):
                            if board[row][col] == '0':
                                list_of_moves.append((board_index, row, col))
        else:
            # Otherwise, only add moves from the targeted board
            for row in range(3):
                for col in range(3):
                    if self.board[target_board_index][row][col] == '0':
                        list_of_moves.append((target_board_index, row, col))

        return list_of_moves
    def is_case_full(self,case_index):
        if case_won(self.board[case_index])!=0:
            return True
        else:
            for row in self.board[case_index]:
                if '0'in row:
                    return False
        return True
    def is_board_full(self):
        for case in self.board:
            if not case:
                return False
        return True

    def is_game_over(self):
        return self.winner() != 0 or self.is_full()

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
        return 0
