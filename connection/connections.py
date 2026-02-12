import hashlib
import socket
import time
import pickle
import struct
import threading

# Request types
req_play = "UTTT/1.0 PLAY " #UTTT/1.0 PLAY [Position]"[A-J][1-9]" [State of play]\n
req_STATE_PLAY_err = "UTTT/1.0 404 STATE_PLAY" # UTTT/1.0 404 STATE_PLAY [Position] [previous state of play]\n
req_NEW_STATE = "UTTT/1.0 NEW_STATE" # UTTT/1.0 NEW_STATE [new state of play]\n
req_bad_request = "UTTT/1.0 405 BAD_REQUEST\n"
req_end = "UTTT/1.0 END\n"
req_win = "UTTT/1.0 Win" #UTTT/1.0 WIN [Player who wins]\n
req_fatal_error = "UTTT/1.0 406 FATAL_ERROR\n"
req_ACK=  "UTTT/1.0 ACK "#  UTTT/1.0 ACK [state of play]\n

RETRY_LIMIT = 5
RETRY_DELAY = 2  # seconds

def input_list(prompt):
    user_input = input(prompt)
    return user_input.split(',')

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
    for row in board.split("\n"):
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

def compute_hash(matrix):
    m = hashlib.sha3_224()
    flat_matrix = [item for sublist in matrix for item in sublist]
    byte_matrix = bytearray(flat_matrix)
    m.update(byte_matrix)
    return m.hexdigest()

def server(ip, port):
    try:
        IP = ip
        PORT = port

        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.bind((IP, PORT))
        server_socket.listen(1)

        print("Waiting for connection...")

        client_socket, client_address = server_socket.accept()
        print("Connection established with:", client_address)

        # Send UTTT Start Message
        start_message = f"UTTT/1.0 CONNECTION [Pseudo]\n"
        client_socket.send(start_message.encode())

        # Receive UTTT Start Message
        start_message = client_socket.recv(1024)
        print("Start Message received:", start_message.decode())
        
        while True:
            # Receive data from the client
            data = client_socket.recv(1024)
            if not data:
                print("Connection lost. Waiting for reconnection...")
                client_socket, client_address = server_socket.accept()
                print("Connection re-established with:", client_address)
                reconnection_message = f"UTTT/1.0 RECONNECTION [state of play]\n"
                client_socket.send(reconnection_message.encode())
            elif data.decode() == "UTTT/1.0 KEEP_ALIVE\n":
                print("Message received:", data.decode())
            else:
                print("Message received:", data.decode())
                
                # Process state of play and hash it
                state_of_play = input("Enter the state of play (multiline, X for 1st player, O for 2nd player, . for empty square, space for line parser):\n")
                matrix = convert_to_matrix(state_of_play)
                state_hash = compute_hash(matrix)
                print("State of play hash:", state_hash)

                # Send the state of play and its hash to the client
                send_data(client_socket, (state_of_play, state_hash))

                # Receive list L1 (state of play) from the client
                state_of_play, received_hash = recv_data(client_socket)
                if state_of_play is None:
                    break
                print("State of play received:", state_of_play)
                print("Received hash:", received_hash)
                
                # Verify the received state of play
                matrix = convert_to_matrix(state_of_play)
                computed_hash = compute_hash(matrix)
                if computed_hash == received_hash:
                    print("State of play hash is valid.")
                else:
                    print("State of play hash is invalid!")

                # Server sends a message to the client
                message = input("Enter a message to send to the client: ")
                choose(message, client_socket)

                # Receive list L3 (state of play) from the client
                state_of_play, received_hash = recv_data(client_socket)
                if state_of_play is None:
                    break
                print("State of play received:", state_of_play)
                print("Received hash:", received_hash)
                
                # Verify the received state of play
                matrix = convert_to_matrix(state_of_play)
                computed_hash = compute_hash(matrix)
                if computed_hash == received_hash:
                    print("State of play hash is valid.")
                else:
                    print("State of play hash is invalid!")

                # Send the list L4 (state of play) to the client
                state_of_play = input("Enter the state of play (multiline, X for 1st player, O for 2nd player, . for empty square, space for line parser):\n")
                matrix = convert_to_matrix(state_of_play)
                state_hash = compute_hash(matrix)
                print("State of play hash:", state_hash)
                send_data(client_socket, (state_of_play, state_hash))

        client_socket.close()
    except (socket.error, OSError) as e:
        print(f"Connection error: {e}.")
    finally:
        server_socket.close()



def client(ip, port):  # ip = str, port = int
    retry_count = 0
    while retry_count < RETRY_LIMIT:
        try:
            SERVER_IP = ip
            SERVER_PORT = port

            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_socket.connect((SERVER_IP, SERVER_PORT))
            print("Connected to the server.")

            # Receive UTTT Start Message
            start_message = client_socket.recv(1024)
            print("Start Message received:", start_message.decode())

            # Send UTTT Start Message
            start_message = f"UTTT/1.0 CONNECTION [Pseudo]\n"
            client_socket.send(start_message.encode())

            while True:
                message = input("Enter a message (or 'exit' to quit): ")
                if message.lower() == 'exit':
                    break

                else:
                    choose(message, client_socket)

                    # Receive the state of play and its hash from the server
                    state_of_play, state_hash = recv_data(client_socket)
                    if state_of_play is None:
                        break
                    print("State of play received:\n", state_of_play)
                    print("State of play hash received:", state_hash)

                    # Verify the state of play
                    matrix = convert_to_matrix(state_of_play)
                    computed_hash = compute_hash(matrix)
                    if computed_hash == state_hash:
                        print("State of play hash is valid.")
                    else:
                        print("State of play hash is invalid!")

                    # Send the list L1 (state of play) to the server
                    state_of_play = input("Enter the state of play (multiline, X for 1st player, O for 2nd player, . for empty square, space for line parser):\n")
                    matrix = convert_to_matrix(state_of_play)
                    state_hash = compute_hash(matrix)
                    print("State of play hash:", state_hash)
                    send_data(client_socket, (state_of_play, state_hash))

                    # Receive a message from the server
                    data = client_socket.recv(1024)
                    if not data:
                        break
                    print("Message from server:", data.decode())

                    # Send the list L3 (state of play) to the server
                    state_of_play = input("Enter the state of play (multiline, X for 1st player, O for 2nd player, . for empty square, space for line parser):\n")
                    matrix = convert_to_matrix(state_of_play)
                    state_hash = compute_hash(matrix)
                    print("State of play hash:", state_hash)
                    send_data(client_socket, (state_of_play, state_hash))

                    # Receive the list L4 (state of play) from the server
                    state_of_play, received_hash = recv_data(client_socket)
                    if state_of_play is None:
                        break
                    print("State of play received:", state_of_play)
                    print("Received hash:", received_hash)
                    
                    # Verify the received state of play
                    matrix = convert_to_matrix(state_of_play)
                    computed_hash = compute_hash(matrix)
                    if computed_hash == received_hash:
                        print("State of play hash is valid.")
                    else:
                        print("State of play hash is invalid!")

            client_socket.send(req_end.encode())
            client_socket.close()
            break  # Exit the loop if connection is successful
        except (socket.error, OSError) as e:
            print(f"Connection error: {e}. Retrying ({retry_count + 1}/{RETRY_LIMIT})...")
            retry_count += 1
            time.sleep(RETRY_DELAY)
            continue  # Retry the connection
        finally:
            try:
                client_socket.close()
            except:
                pass
    if retry_count >= RETRY_LIMIT:
        print("Failed to connect after multiple attempts. Exiting...")

def knowledge(sender, L):
    try:
        data= req_ACK + " ".join(L) + "\n"  # Joining the list elements into a single string
        send_data(sender, data)
        print("VERIFY packet sent:", data)
    except Exception as e:
        print("An error occurred while sending the VERIFY packet:", e)

def choose(message, sender):
    if message == "win":
        data = input("Enter who win: ")
        win(sender, data)
    elif message == "state_play":
        position = input("Enter position: ")
        p_state = input("Enter previous state: ")
        packet = state_err_packet(position, p_state)
        
        # Hash the state packet
        hashed_state = hash_state(packet)
        
        # Send the packet with its hash
        sender.send((packet + " " + hashed_state + "\n").encode())
        print("State play packet sent:", packet)
    elif message == "close":
        close(sender)
    elif message == "bad_request":
        bad_request(sender)
    elif message == "fatal_error":
        fatal_error(sender)
    elif message == "end":
        end(sender)
    else:
        position = input("Enter the position:")
        state = input("Enter the state: ")
        packet = play_packet(position, state)
        
        # Hash the play packet
        hashed_state = hash_state(packet)
        
        # Send the packet with its hash
        sender.send((packet + " " + hashed_state + "\n").encode())
        print("Play packet sent:", packet)


def win(socket, data):
    try:
        socket.send(win_packet(data).encode())
        print("Packet sent successfully.")
        # socket.send(req_end.encode())
    except Exception as e:
        print("An error occurred while sending the packet:", e)


def close(socket):
    try:
        socket.send(req_end.encode())
        socket.close()
        print("Connection closed.")
    except Exception as e:
        print("An error occurred while closing the connection:", e)

def cesar(text, key):
    text_crypted = ""
    for char in text:
        if char.isupper():
            text_crypted += chr((ord(char) + key - 65) % 26 + 65)
        elif char.islower():
            text_crypted += chr((ord(char) + key - 97) % 26 + 97)
        else:
            text_crypted += char
    return text_crypted

def cesar_inverse(text_crypted, key):
    text = ""
    for char in text_crypted:
        if char.isupper():
            text += chr((ord(char) - key - 65) % 26 + 65)
        elif char.islower():
            text += chr((ord(char) - key - 97) % 26 + 97)
        else:
            text += char
    return text

def play_packet(position, state):
    header = f"UTT/1.0 PLAY "
    position_str = "".join(position)  # Joining the list elements into a single string
    state_str = "".join(state)  # Joining the list elements into a single string
    packet = header + position_str + state_str + "\n"
    return packet


def state_err_packet(position, p_state):
    
    packet = req_STATE_PLAY_err + position + p_state +"\n"
    return packet
def new_state_packet(n_state):
    
    packet = req_NEW_STATE + n_state +"\n"
    return packet

def win_packet(data):
    packet = req_win + data +"\n"
    return packet

def bad_request(sender):
    print(req_bad_request)
    sender.send(req_bad_request.encode())

def state_play_err(sender,packet):
    print(packet)
    sender.send(packet.encode())

def new_state(sender,packet):
    print(packet)
    sender.send(packet.encode())

def end(sender):
    print(req_end)
    sender.send(req_end.encode())

def fatal_error(sender):
    print(req_fatal_error)
    sender.send(req_fatal_error.encode())

def request_end(socket):
    try:
        # Envoie de la demande de fin de connexion
        socket.send(req_end.encode())
        print("Request to end connection sent successfully.")
    except Exception as e:
        print("An error occurred while sending the request:", e)

def keep_alive(socket):
    
    try:
        while True:
            # Envoi du message KEEP_ALIVE
            socket.send("UTTT/1.0 KEEP_ALIVE\n".encode())
            print("KEEP_ALIVE message sent.")

            # Attendre 10 secondes avant d'envoyer le prochain message
            time.sleep(10)
    except Exception as e:
        print("An error occurred while sending the KEEP_ALIVE message:", e)


def retry_packet(sender, packet):
    print("Retrying packet:", packet)
    sender.send(packet.encode())

def log_error(error_message):
    print("Error:", error_message)

def hash_state(state):
    m = hashlib.sha3_224()
    m.update(state.encode('utf-8'))
    return m.hexdigest()

def verify_hash(state, received_hash):
    return hash_state(state) == received_hash


def reaction(sender, data):
    if data.startswith("UTTT/1.0 PLAY"):
        position = data.split()[2]  # Extract position from the message
        state = data.split()[3]     # Extract state from the message
        
        # Create a new state packet
        new_state_packet = play_packet(position, state)
        
        # Hash the new state
        hashed_state = hash_state(new_state_packet)
        
        # Send the new state packet with its hash
        packet_to_send = new_state_packet + " " + hashed_state + "\n"
        sender.send(packet_to_send.encode())
        print("New state packet sent:", new_state_packet)
        
    elif data.startswith("UTTT/1.0 NEW_STATE"):
        new_state = data.split()[2]  # Extract new state from the message
        received_hash = data.split()[3]  # Extract hash from the message
        
        # Verify the hash
        if verify_hash(new_state, received_hash):
            # Send an ACK response if the hash is valid
            ack_packet = req_ACK + new_state + "\n"
            sender.send(ack_packet.encode())
            print("ACK packet sent:", ack_packet)
        else:
            print("Hash verification failed.")
            fatal_error(sender)

    elif data.startswith("UTTT/1.0 405 BAD_REQUEST"):
        log_error("Bad request received.")
        # Retry sending the last packet
        retry_packet(sender, data)
        
    elif data.startswith("UTTT/1.0 404 STATE_PLAY"):
        log_error("Error detected again.")
        # Retry sending the last packet again
        retry_packet(sender, data)
        
    elif data.startswith("UTTT/1.0 406 FATAL_ERROR"):
        log_error("Fatal error detected.")
        # Implement future fatal error action here
        fatal_error(sender)
        
    else:
        choose(data, sender)
        print("Unrecognized message type.")







# Example usage:
# server('127.0.0.1', 5899)
# client('127.0.0.1', 5899)
