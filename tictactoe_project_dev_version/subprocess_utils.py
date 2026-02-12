import subprocess
import ast
import os

# First try of using subprocessing for game calculations
def test_subprocess_move(shared_data, data_lock):
    # Define the PyPy interpreter path and the script we want to run with arguments
    pypy_interpreter = '/home/masterkah/Downloads/tictactoe_projet/pypy3.10-v7.3.16-linux64/pypy'
    script_to_run = 'ai_utils.py'
    board = "[[['0', 'X', 'O'], ['O', '0', 'X'], ['0', 'O', 'O']], [['O', '0', '0'], ['0', '0', '0'], ['X', '0', '0']], [['0', '0', '0'], ['X', '0', '0'], ['O', 'X', '0']], [['0', 'O', '0'], ['0', 'O', '0'], ['O', '0', 'X']], [['X', '0', '0'], ['0', 'X', '0'], ['0', 'O', 'X']], [['X', '0', '0'], ['0', '0', '0'], ['0', '0', 'O']], [['X', '0', 'O'], ['X', 'O', '0'], ['0', '0', '0']], [['O', '0', 'X'], ['0', '0', 'O'], ['0', 'X', '0']], [['X', '0', '0'], ['X', '0', '0'], ['X', '0', 'O']]]"
    last_moves = "[(4, 1, 1), (4, 2, 1), (7, 0, 2), (2, 2, 0), (6, 1, 0), (3, 0, 1), (1, 2, 0), (6, 0, 2), (2, 2, 1), (7, 1, 2), (5, 0, 0), (0, 1, 0), (3, 2, 2), (8, 2, 2), (8, 2, 0), (6, 1, 1), (4, 0, 0), (0, 0, 2), (2, 1, 0), (3, 2, 0), (6, 0, 0), (0, 2, 1), (7, 2, 1), (7, 0, 0), (0, 0, 1), (1, 0, 0), (0, 1, 2), (5, 2, 2), (8, 0, 0), (0, 2, 2), (8, 1, 0), (3, 1, 1), (4, 2, 2)]"
    cur_player = "O"
    ai_depth = "7"
        
    arguments = [board, last_moves, cur_player, ai_depth]

    # Combine the PyPy interpreter, script, and arguments into a single command
    command = [pypy_interpreter, script_to_run] + arguments

    # Run the subprocess with the specified command
    result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)

    # Capture the output and errors, if any
    output = result.stdout
    errors = result.stderr

    # Check the return code to see if the subprocess ran successfully
    if result.returncode == 0:
        print('Subprocess finished successfully.')
        print('Output:', output)
        str_move = output.strip().split("\n")[-1] # We get the last line of stdout
        with data_lock:
            shared_data["result"] = ast.literal_eval(str_move)
    else:
        print('Subprocess finished with errors.')
        print('Errors:', errors)
        with data_lock:
            shared_data["result"] = None

def ai_subprocess(game, player, ai_depth, move_heuristic):
    """Creates and return a subprocess that runs the AI on a given game state"""
# Define the PyPy interpreter path and the script we want to run with arguments
    pypy_interpreter = 'python3'
    script_to_run = 'ai_utils.py'

    board = str(game.board)
    last_moves = str(game.move_order_list)
    cur_player = player
    depth = str(ai_depth)
    enable_heuristic = str(move_heuristic)
        
    arguments = [board, last_moves, cur_player, depth, enable_heuristic]

    # Combine the PyPy interpreter, script, and arguments into a single command
    command = [pypy_interpreter, script_to_run] + arguments

    # Run the subprocess with the specified command
    result = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    print("success")
    return result

def monitor_ai_process(process):
    """Check if the ai process is still running and handle its outputs (reads the output to prevent the buffer from filling up) """
    if process.poll() is None:
        print("AI still running...")
        stdout, stderr = process.communicate() # THAT -FRKIN- LINE MISSING COST ME 2HOURS AUZZVFZFJZFZDFSKJFDKJVHDFKJVHKFDH
        return False # Process is still running
    else:
        stdout, stderr = process.communicate()

        # Check the return code to see if the subprocess ran successfully
        if process.returncode == 0:
            print('AI subprocess finished successfully.')
            print('Output:', stdout)
            str_move = str(stdout).strip().split("\n")[-1] # We get the last line of stdout
            return ast.literal_eval(str_move)
        else:
            print('AI subprocess finished with errors.')
            print('Errors:', stderr)
            return -1
        


# Hand tracking
def monitor_ht_subprocess(process):
    if process.poll() is None:
        try:
            data = process.stdout.readline()
            return data.split()
        except:
            return -2
    else:
        stdout, stderr = process.communicate()
        
        # Check the return code to see if the subprocess ran successfully
        if process.returncode == 0:
            print('Hand tracking subprocess finished successfully.')
            print('Output:', stdout)
            return 0
        else:
            print('Hand tracking finished with errors.')
            print('Errors:', stderr)
            return -1

        

def ht_subprocess():
    file_name = 'hand_tracking_utils.py'
    command = ["python3",file_name]
    result = subprocess.Popen(command,stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    fd = result.stdout.fileno()
    os.set_blocking(fd, False)
    return result