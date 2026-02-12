
import sys
import ast
import time
from ai_module import *


# A process to run the AI code on a specific board with a specific player and move order
def ai_execution():

    if len(sys.argv) > 1:
        start_time = time.time()

        # Iterate over each argument
        for index, arg in enumerate(sys.argv[1:], start=1):
            print(f"Argument {index}: {arg}")

        board = ast.literal_eval(sys.argv[1])
        move_order_list = ast.literal_eval(sys.argv[2])
        player = sys.argv[3]
        depth = ast.literal_eval(sys.argv[4])
        sort_move = ast.literal_eval(sys.argv[5])
        
        game = state(board)
        game.move_order_list = move_order_list

        try:
            move = AI_move(game, player, depth, sort_move)
        except:
            sys.exit(-1)
        exec_time = time.time() - start_time
        print(f"Execution time : {exec_time}")
        print(move) # Useful for other parts of the program
    else:
        print("No arguments provided on ai_execution() handler process.")
        sys.exit(-1)
     
if __name__ == "__main__":
    ai_execution()