import socket

# Request types
req_play = "UTTT/1.0 PLAY [A-J][1-9]"
req_not_playable = "UTTT/1.0 404 NOT_PLAYABLE"  # Cancel the last packet and play again
req_bad_request = "UTTT/1.0 405 BAD_REQUEST"  # Play again
req_end = "UTTT/1.0 406 END"  # State agree
req_win = "UTTT/1.0 Win [0-3]"  # 0=no end state, 1=server, 2=client, 3=draw
req_fatal_error = "UTTT/1.0 407 FATAL_ERROR"  # Stop the game
req_STATE_PLAY = "UTTT/1.0 404 STATE_PLAY" # UTTT/1.0 404 STATE_PLAY [Position] [previous state of play]\n

# Main functions
def server(ip, port):  # ip = str, port = int
    # Configure the IP address and port
    IP = ip
    PORT = port

    # Create the TCP socket
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind((IP, PORT))
    server_socket.listen(1)

    print("Waiting for connection...")

    # Accept the incoming connection
    client_socket, client_address = server_socket.accept()
    print("Connection established with:", client_address)

    while True:
        # Receive data from the client
        data = client_socket.recv(1024)
        if not data:
            break

        print("Message received:", data.decode())

        message = input("Enter a message to send to the client: ")
        choose(message, client_socket)

    client_socket.close()
    server_socket.close()

def client(ip, port):  # ip = str, port = int
    # Configure the IP address and port
    SERVER_IP = ip
    SERVER_PORT = port

    # Create the TCP socket
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    # Connect to the server
    client_socket.connect((SERVER_IP, SERVER_PORT))
    print("Connected to the server.")

    while True:
        # Send data to the server
        message = input("Enter a message (or 'exit' to quit): ")
        if message.lower() == 'exit':
            break
        choose(message, client_socket)

        # Receive data from the server
        data = client_socket.recv(1024)
        if not data:
            break
        print("Message from server:", data.decode())

    client_socket.send(req_end.encode())
    client_socket.close()

# Sub functions


def cesar(text, key):
    """Encrypt the message"""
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
    """Decrypt the encrypted message"""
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
    header = f"UTTT/1.0 PLAY "
    position_str = "".join(position)  # Joining the list elements into a single string
    state_str = "".join(state)  # Joining the list elements into a single string
    packet = header + position_str #+ state_str + "\n"
    return packet

def bad_request(sender):
    print(req_bad_request)
    sender.send(req_bad_request.encode())

def not_playable(sender):
    print(req_not_playable)
    sender.send(req_not_playable.encode())

def fatal_error(sender):
    print(req_fatal_error)
    sender.send(req_fatal_error.encode())

def choose(message, sender):
    if message == "win":
        data = input("Enter who win: ")
        win(sender,data)
    # elif message == "win2_client":
    #     win2_client(sender)
    # elif message == "win1_server":
    #     win1_server(sender)
    # elif message == "win2_server":
    #     win2_server(sender)

    elif message == "state_play":
        position = input("Enter position: ")
        p_state = input("Enter previous state: ")
        packet=state_err_packet(position, p_state)
        state_play(sender)

    elif message == "close":
        close(sender)

    elif message == "bad_request":
        bad_request(sender)

    elif message == "fatal_error":
        fatal_error(sender)

    else:
        position = input("Enter the position:")
        state = input("Enter the state: ")
        packet = play_packet(position,state)
        sender.send(packet.encode())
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
def state_err_packet(position, p_state):
    
    packet = req_STATE_PLAY + position + p_state +"\n"
    return packet

def win_packet(data):
    packet = req_win + data +"\n"
    return packet
def state_play(sender,packet):
    print(packet)
    sender.send(packet.encode())
