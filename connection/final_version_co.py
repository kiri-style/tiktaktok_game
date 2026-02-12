import hashlib
import socket
import time
import pickle
import struct
from itertools import product
import string

# Constants for request types
REQ_PLAY = "UTTT/1.0 PLAY "
REQ_STATE_PLAY_ERR = "UTTT/1.0 404 STATE_PLAY"
REQ_NEW_STATE = "UTTT/1.0 NEW_STATE"
REQ_BAD_REQUEST = "UTTT/1.0 405 BAD_REQUEST\n"
REQ_END = "UTTT/1.0 END\n"
REQ_WIN = "UTTT/1.0 WIN"
REQ_FATAL_ERROR = "UTTT/1.0 406 FATAL_ERROR\n"
REQ_ACK = "UTTT/1.0 ACK "

RETRY_LIMIT = 5
RETRY_DELAY = 2  # seconds

# Utility functions for packet handling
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

def convert_to_matrix(board):
    matrix = []
    for row in board.split("/"):
        matrix_row = []
        for char in row:
            if char == 'X':
                matrix_row.append(1)
            elif char == 'O':
                matrix_row.append(0)
            elif char == '.':
                matrix_row.append(-1)
            elif char == ' ':
                matrix_row.append(-2)
        if matrix_row:
            matrix.append(matrix_row)
    return matrix

def convert_matrix_to_string(matrix):
    result = []
    
    for square in matrix:
        square_string = []
        for line in square:
            line_string = ''.join(str(element) if element in [0, 1] else '.' for element in line)
            square_string.append(line_string)
        result.append('-'.join(square_string))
    
    return '/'.join(result)

def compute_hash(matrix_str):
    m = hashlib.sha3_224()
    flat_matrix = [item for sublist in matrix_str for item in sublist]
    byte_matrix = bytearray(flat_matrix)
    m.update(byte_matrix)
    return m.hexdigest()

def naive_inverse_hash(target_hash, length=89, char_set=string.printable):#length of the string= (9*3+2)*3+2
    # Generate all possible strings with the given character set and length
    for candidate in product(char_set, repeat=length):
        candidate_str = ''.join(candidate)
        if compute_hash(candidate_str) == target_hash:
            return candidate_str
    return None

def hash_state(state):
    m = hashlib.sha3_224()
    m.update(state.encode('utf-8'))
    return m.hexdigest()

def verify_hash(state, received_hash):# on s'en saire pas
    return hash_state(state) == received_hash

def verify_new_state(state):

    x=0


# Packet creation functions
def play_packet(position, state):
    header = f"UTTT/1.0 PLAY {position} "
    hashed_state = hash_state(state)
    packet = header + hashed_state + "\n"
    return packet

def state_err_packet(position, p_state):
    header = f"UTTT/1.0 404 STATE_PLAY {position} "
    hashed_state = hash_state(p_state)
    packet = header + hashed_state + "\n"
    return packet

def new_state_packet(n_state):
    header = f"UTTT/1.0 NEW_STATE "
    hashed_state = hash_state(n_state)
    packet = header + hashed_state + "\n"
    return packet

def win_packet(data):
    packet = f"UTTT/1.0 WIN {data}\n"
    return packet

def send_packet(sender, packet):
    sender.send(packet.encode())
    print("Packet sent:", packet.strip())

# Server and client functions
def server(ip, port):
    try:
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.bind((ip, port))
        server_socket.listen(1)

        print("Waiting for connection...")

        client_socket, client_address = server_socket.accept()
        print("Connection established with:", client_address)

        start_message = "UTTT/1.0 CONNECTION [Pseudo]\n"
        client_socket.send(start_message.encode())

        while True:
            data = client_socket.recv(1024)
            if not data:
                print("Connection lost. Waiting for reconnection...")
                client_socket, client_address = server_socket.accept()
                print("Connection re-established with:", client_address)
                reconnection_message = "UTTT/1.0 RECONNECTION [state of play]\n"
                client_socket.send(reconnection_message.encode())
            elif data.decode() == "UTTT/1.0 KEEP_ALIVE\n":
                print("KEEP_ALIVE message received")
            else:
                message = data.decode().strip()
                print("Message received:", message)
                
                if message.startswith(REQ_PLAY):
                    position, received_hash = message.split()[2], message.split()[3]
                    state_of_play = input("Enter the state of play:\n")
                    if verify_hash(state_of_play, received_hash):
                        print("Hash verified. Sending response...")
                        response_packet = play_packet(position, state_of_play)
                        send_packet(client_socket, response_packet)
                    else:
                        print("Invalid hash received!")
                        send_packet(client_socket, REQ_FATAL_ERROR)
                else:
                    choose(message, client_socket)

        client_socket.close()
    except (socket.error, OSError) as e:
        print(f"Connection error: {e}.")
    finally:
        server_socket.close()

def client(ip, port):
    retry_count = 0
    while retry_count < RETRY_LIMIT:
        try:
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_socket.connect((ip, port))
            print("Connected to the server.")

            start_message = client_socket.recv(1024)
            print("Start Message received:", start_message.decode())

            start_message = "UTTT/1.0 CONNECTION [Pseudo]\n"
            client_socket.send(start_message.encode())

            while True:
                message = input("Enter a message (or 'exit' to quit): ")
                if message.lower() == 'exit':
                    break

                choose(message, client_socket)

                state_of_play, state_hash = recv_data(client_socket)
                if state_of_play is None:
                    break
                print("State of play received:\n", state_of_play)
                print("State of play hash received:", state_hash)

                matrix = convert_to_matrix(state_of_play)
                computed_hash = compute_hash(matrix)
                if computed_hash == state_hash:
                    print("State of play hash is valid.")
                else:
                    print("State of play hash is invalid!")

                state_of_play = input("Enter the state of play:\n")
                send_data(client_socket, (state_of_play, state_hash))

            client_socket.send(REQ_END.encode())
            client_socket.close()
            break
        except (socket.error, OSError) as e:
            print(f"Connection error: {e}. Retrying ({retry_count + 1}/{RETRY_LIMIT})...")
            retry_count += 1
            time.sleep(RETRY_DELAY)
        finally:
            try:
                client_socket.close()
            except:
                pass
    if retry_count >= RETRY_LIMIT:
        print("Failed to connect after multiple attempts. Exiting...")

def reaction(sender, data):
    if data.startswith("UTTT/1.0 PLAY"):
        position = data.split()[2]
        state = data.split()[3]
        
        # Ici, vous pouvez ajouter votre logique pour décider du prochain coup,
        # mais pour l'exemple, nous renverrons simplement le même coup que celui reçu.
        next_move = position
        
        # Créer un nouveau packet avec le même coup et le même état de jeu
        new_state_packet = new_state_packet(state)
        
        # Envoyer le nouveau packet au destinataire
        send_packet(sender, new_state_packet)
        
    elif data.startswith("UTTT/1.0 NEW_STATE"):
        received_hash = data.split()[2]  # Correction de la position du hachage reçu
        # Votre logique pour vérifier l'intégrité du nouvel état de jeu avec le hachage reçu
        if verify_new_state(received_hash):
            ack_packet = REQ_ACK + "\n"
            send_packet(sender, ack_packet)
        else:
            send_packet(sender, REQ_FATAL_ERROR)
    elif data.startswith("UTTT/1.0 WIN"):
        winner = data.split()[2]
        if winner == "HOST":
            print("You won!")
        elif winner == "GUEST":
            print("You lost!")
        else:
            print("It's a draw!")
        send_packet(sender, REQ_END)
    elif data.startswith("UTTT/1.0 END"):
        print("Game ended.")




def choose(message, sender):
    if message == "win":
        data = input("Enter who win: ")
        send_packet(sender, win_packet(data))
    elif message == "state_play":
        position = input("Enter position: ")
        p_state = input("Enter previous state: ")
        send_packet(sender, state_err_packet(position, p_state))
    elif message == "close":
        send_packet(sender, REQ_END)
    elif message == "bad_request":
        send_packet(sender, REQ_BAD_REQUEST)
    elif message == "fatal_error":
        send_packet(sender, REQ_FATAL_ERROR)
    elif message == "end":
        send_packet(sender, REQ_END)
    else:
        position = input("Enter the position:")
        state = input("Enter the state: ")
        send_packet(sender, play_packet(position, state))

        # Votre logique pour terminer le jeu ou effectuer d'autres actions nécessaires
    # Ajoutez d'autres cas de traitement des messages entrants selon les besoins de votre IA
