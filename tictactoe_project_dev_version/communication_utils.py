import hashlib
import socket
import time
import pickle
import struct

# Khadim's stuff

from ai_module import case_won, state
import ast

# Constants for request types
REQ_PLAY = "UTTT/1.0 PLAY "
REQ_STATE_PLAY_ERR = "UTTT/1.0 404 STATE_PLAY"
REQ_NEW_STATE = "UTTT/1.0 NEW_STATE"
REQ_BAD_REQUEST = "UTTT/1.0 405 BAD_REQUEST\n"
REQ_END = "UTTT/1.0 END\n"
REQ_WIN = "UTTT/1.0 WIN"
REQ_FATAL_ERROR = "UTTT/1.0 406 FATAL_ERROR\n"
REQ_ACK = "UTTT/1.0 ACK\n"

RETRY_LIMIT = 5
RETRY_DELAY = 2  # seconds

# --- Modified stuff ---

def compute_hash(game_str):
    m = hashlib.sha3_224()
    byte_game_str = bytearray(game_str)
    m.update(byte_game_str)
    return m.hexdigest()

def recv_message(socket, verbose=True, buffer_size = 1024):
    """Helper function to obtain a readable string from a socket"""
    rcv_mess = socket.recv(buffer_size)
    if verbose:
        print(f"Received message : {rcv_mess}")
    return rcv_mess.decode()

def play_packet(position_str, state_hash):
    packet = f"UTTT/1.0 PLAY {position_str} {state_hash}\n"
    return packet

def state_err_packet(position_str, prev_state_hash):
    packet = f"UTTT/1.0 404 STATE_PLAY {position_str} {prev_state_hash}\n"
    return packet

def new_state_packet(state_hash):
    packet = f"UTTT/1.0 NEW_STATE {state_hash}\n"
    return packet

# Utility functions for packet handling (let's avoid pickle as it is not fully safe nor backward compatible)
def send_data(sock, data):
    serialized_data = pickle.dumps(data)
    data_length = struct.pack('>I', len(serialized_data))
    sock.sendall(data_length + serialized_data)

def recv_data(sock):
    data_length = sock.recv(4)
    if not data_length:
        return None
    data_length = struct.unpack('>I', data_length)[0]
    data = b''
    while len(data) < data_length:
        packet = sock.recv(data_length - len(data))
        if not packet:
            return None
        data += packet
    return pickle.loads(data)

def hash_state(state):
    m = hashlib.sha3_224()
    m.update(state.encode('utf-8'))
    return m.hexdigest()

def send_packet(sender, packet):
    sender.send(packet.encode())
    print("Packet sent : ", packet.encode())

# Packet creation functions

def win_packet(data):
    packet = f"UTTT/1.0 WIN {data}\n"
    return packet


def make_game_str(board_string, move, player):
    """Computes the string of the game state before and after the specified move. Input is a string,tuple to avoid referencing the board game and causing race conditions in threads"""
    game_str_bef = ""
    game_str_aft = ""
    true_board = ast.literal_eval(board_string)

    for board_index, board in enumerate(true_board):
        board_winner = case_won(board)  # Get the winner for the current board
            
        if board_winner == 'X':
            game_str_bef += "".join(["1" for i in range(9)])
            game_str_aft += "".join(["0" for i in range(9)])
            if board_index != 8 : game_str_bef += "-"

        elif board_winner == 'O':
            game_str_bef += "".join(["0" for i in range(9)])
            game_str_aft += "".join(["1" for i in range(9)])
            if board_index != 8 : game_str_bef += "-"
        else:
            for row in range(3):
                for col in range(3):
                    if board[row][col] == 'X':
                        game_str_bef += "1" 
                        game_str_aft += "1"
                    elif board[row][col] == 'O':
                        game_str_bef += "0" # update board string
                        game_str_aft += "0"
                    else:
                        game_str_bef += "."
                        if move == (board_index, row, col):
                            game_str_aft += player
                    if board_index != 8 and row == 2 and col == 2:
                        if board_index % 3 == 2:
                            game_str_bef += "/"
                            game_str_aft += "/"
                        else:
                            game_str_bef += "-"
                            game_str_aft += "-"

    return game_str_bef, game_str_aft

def online_handler(shared_data, data_lock, is_guest, port=5880):
    """A function that should be run by a thread to monitor the game connection with a guest/host"""
    loop = True
    move = None
    opponent_name = ""
    server_socket = None
    game_socket = None

    #hostname = socket.gethostname()
    server_ip = '172.20.10.12'

    print("Hello from TCP Thread !!!")

    # Accessing necessary informations from shared data before starting
    with data_lock:
        username = shared_data["username"]

    # Connection init
    # If we are the GUEST our_turn == True
    if is_guest:
        # Client init
        game_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        game_socket.connect((server_ip, port))
        print("Connected to the server :)")

        # CONNECTION sending and check
        snd_mess = f"UTTT/1.0 CONNECTION {username}\n"
        send_packet(game_socket, snd_mess)
        rcv_mess = recv_message(game_socket)
        if rcv_mess.split()[1] == "CONNECTION":
            opponent_name = rcv_mess.split()[2]
            print(f"Connection established with name : {opponent_name} :)")

        else:
            game_socket.send(REQ_BAD_REQUEST.encode())
            print("Server didn't send CONNEXION message but something else >:(")
            loop = False

    else:
        # Server init
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM, )
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) # To reuse the port
        server_socket.bind(('', port))
        server_socket.listen(1)

        game_socket, guest_addr = server_socket.accept()
        print(f"Connection established with addr : {guest_addr} :)))")

        # CONNECTION checking and aknowledging
        rcv_mess = recv_message(game_socket)
        if rcv_mess.split()[1] == "CONNECTION":
            opponent_name = rcv_mess.split()[2]
            snd_mess = f"UTTT/1.0 CONNECTION {username}\n"
            send_packet(game_socket, snd_mess)
            print("Connexion check done.")

        else:
            game_socket.send(REQ_BAD_REQUEST.encode())
            print("Guest didn't send CONNEXION message but something else >:(")
            loop = False

    # Updating the opponent name
    with data_lock:
        shared_data["opponent_name"] = opponent_name

    sudo_player = "X" if is_guest else "O"
    opponent_sign = "X" if sudo_player == "O" else "O"

    print("------------------------------------------------------")

    # --- Main loop ---
    while loop:
        with data_lock:
            our_turn = shared_data["our_turn"]
            played_already = shared_data["has_played_online"]
        if our_turn:
            # It is our turn to play !! Hooray !
            # Access the data lock to check if the player has played. Will loop on it until there is a move
            with data_lock:
                move = shared_data["move"] # MUST be a non mutable object (a 3-uplet here) otherwise race conditions could happen as I use 'move' later
                
            # If there is a valid move we brrrr
            if move != None and played_already is False:
                str_play_pos = str(move[0]) + str(3*move[1] + move[2])
                board_string = shared_data["board_string"]
                # We make a PLAY packet using the game string (representing the actual state)
                game_str_bef,game_str_aft = make_game_str(board_string, move, sudo_player)
                game_hash_before = hash_state(game_str_bef)
                game_hash_after = hash_state(game_str_aft)

                snd_mess = play_packet(str_play_pos, game_hash_before)
                send_packet(game_socket, snd_mess)

                # We expect to receive a NEW_STATE message
                rcv_mess = recv_message(game_socket)
                if rcv_mess.split()[1] == "NEW_STATE":
                    state_hash = rcv_mess.split()[2]
                    if game_hash_after == state_hash:
                        # If the hashes correspond, victory !
                        print("Hooray ! We can continue !")
                        send_packet(game_socket, REQ_ACK)

                        # Go on next turn !!
                        with data_lock:
                            shared_data["has_played_online"] = True
                        print("------------------------------------------------------")
                        # Don't forget to handle the timeout !
                    else:
                        print("Invalid state hash !!!")
                        print("hash aft: ",game_hash_before)
                        print("hash bef: ",game_hash_after)
                        loop = False # Ragequit
                        continue
                else:
                    game_socket.send(REQ_BAD_REQUEST.encode())
                    print("Server didn't send NEW_STATE message but something else >>>>:(")
                    print("hash aft: ",game_hash_before)
                    print("hash bef: ",game_hash_after)
                    loop = False

        elif not played_already:
            # It is not our turn to play, we check the moves and states
            # We expect to receive a PLAY message
            rcv_mess = recv_message(game_socket)
            if rcv_mess.split()[1] == "PLAY":
                op_move_str = rcv_mess.split()[2] # string representing the move of the opponent
                state_hash = rcv_mess.split()[3]
                op_move = (int(op_move_str[0]), int(op_move_str[1]) // 3, int(op_move_str[1]) % 3) # Move of the opponent in our game convention (board_nb, row, col)
                
                with data_lock:
                    board_string = shared_data["board_string"]
                    last_move = shared_data["last_move"]

                # Computing the hashes from the game board and the move
                game_str_bef, game_str_aft = make_game_str(board_string, op_move, opponent_sign)
                game_hash_before = hash_state(game_str_bef)
                game_hash_after = hash_state(game_str_aft)

                # Checking the move with a temporary game
                tmp_game = state(ast.literal_eval(board_string))
                tmp_game.move_order_list = [last_move] if last_move != None else []
                print("List check : ", tmp_game.move_order_list)
                print("Move check : ", op_move)
                try:
                    tmp_game.perform_move(op_move, opponent_sign)
                    # If there is no error at this point we can continue !
                    snd_mess = new_state_packet(game_hash_after)
                    send_packet(game_socket, snd_mess)
                except ValueError as e:
                    print(f"Error occured : {e}")
                    print("hash aft: ",game_hash_before)
                    print("hash bef: ",game_hash_after)
                    snd_mess = state_err_packet(op_move_str, game_hash_before)
                    send_packet(game_socket, snd_mess)
                    continue
                
                # We wait for the ACK message
                rcv_mess = recv_message(game_socket)
                if rcv_mess.split()[1] == "ACK":
                    print("Hooray !! We can continue !!")
                    # We go on the next turn
                    with data_lock:
                        shared_data["has_played_online"] = True
                        shared_data["move"] = op_move # We notify the move to the interface
                    print("------------------------------------------------------")
                else:
                    print("Fed up with errors >:(")
                    loop = False
                    continue
                
            else:
                game_socket.send(REQ_BAD_REQUEST.encode())
                print("Server didn't send PLAY message but something else >>>>>>>>:(")
                loop = False


    if server_socket != None:
        server_socket.close()
    game_socket.close()



