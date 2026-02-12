import socket
import time
import pickle

# Request types
req_play = "UTTT/1.0 PLAY [A-J][1-9]"
req_not_playable = "UTTT/1.0 404 NOT_PLAYABLE"  # Cancel the last packet and play again
req_bad_request = "UTTT/1.0 405 BAD_REQUEST"  # Play again
req_end = "UTTT/1.0 406 END"  # State agree
req_win = "UTTT/1.0 Win [0-3]"  # 0=no end state, 1=server, 2=client, 3=draw
req_fatal_error = "UTTT/1.0 407 FATAL_ERROR"  # Stop the game

# Reconnection constants
RETRY_LIMIT = 5
RETRY_DELAY = 2  # seconds

# Placeholder lists
L = ['Server list']
L1 = ['Client list 1']
L3 = ['Client list 3']
L4 = ['Server list 4']

# Main functions
def server(ip, port):  # ip = str, port = int
    while True:
        try:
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

                # Send the list L to the client
                knowledge(client_socket, L)

                # Receive list L1 from the client
                data = client_socket.recv(1024)
                if not data:
                    break
                print("List L1 received:", pickle.loads(data))

                # Now server sends a message to the client
                message = input("Enter a message to send to the client: ")
                choose(message, client_socket)

                # Receive list L3 from the client
                data = client_socket.recv(1024)
                if not data:
                    break
                print("List L3 received:", pickle.loads(data))

                # Send the list L4 to the client
                knowledge(client_socket, L4)

            client_socket.close()
        except (socket.error, OSError) as e:
            print(f"Connection error: {e}. Reconnecting...")
            time.sleep(RETRY_DELAY)
            continue  # Retry the connection
        finally:
            server_socket.close()

def client(ip, port):  # ip = str, port = int
    retry_count = 0
    while retry_count < RETRY_LIMIT:
        try:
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

                # Receive the list L from the server
                data = client_socket.recv(1024)
                if not data:
                    break
                print("List L received:", pickle.loads(data))

                # Send the list L1 to the server
                knowledge(client_socket, L1)

                # Receive data (a message) from the server
                data = client_socket.recv(1024)
                if not data:
                    break
                print("Message from server:", data.decode())

                # Send the list L3 to the server
                knowledge(client_socket, L3)

                # Receive the list L4 from the server
                data = client_socket.recv(1024)
                if not data:
                    break
                print("List L4 received:", pickle.loads(data))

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

# Sub functions
def win1_client(sender):
    """The server has detected the win, so the client checks this"""
    try:
        sender.send(req_win.encode())
        print("Packet sent successfully.")
    except Exception as e:
        print("An error occurred while sending the packet:", e)

def win2_client(sender):
    """The client has detected the win"""
    try:
        sender.send(req_win.encode())
        print("Packet sent successfully.")
    except Exception as e:
        print("An error occurred while sending the packet:", e)

def win1_server(sender):
    """In scenario 1, the server has detected the win"""
    try:
        sender.send(req_win.encode())
        print("Packet sent successfully.")
    except Exception as e:
        print("An error occurred while sending the packet:", e)

def win2_server(sender):
    """In scenario 2, the client declares that the server has won, so the server checks"""
    try:
        sender.send(req_end.encode())
        print("Connection closed.")
    except Exception as e:
        print("An error occurred while receiving the packet:", e)

def close_client(sender):
    """In scenario 2, the client closes at the end"""
    sender.send(req_end.encode())
    print("Connection closed.")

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

def play_packet(data):
    """Create play packets {UTT/1.0 PLAY [A-J][1-9]}"""
    header = "UTTT/1.0 PLAY "
    packet = header + data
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

def knowledge(sender, L):
    """Send a VERIFY packet with a list L"""
    try:
        packet = "UTTT/1.0 VERIFY ".encode() + pickle.dumps(L)
        sender.send(packet)
        print("VERIFY packet sent:", L)
    except Exception as e:
        print("An error occurred while sending the VERIFY packet:", e)

def choose(message, sender):
    if message == "win1_client":
        win1_client(sender)
    elif message == "win2_client":
        win2_client(sender)
    elif message == "win1_server":
        win1_server(sender)
    elif message == "win2_server":
        win2_server(sender)
    elif message == "not_playable":
        not_playable(sender)
    elif message == "bad_request":
        bad_request(sender)
    elif message == "fatal_error":
        fatal_error(sender)
    elif message.startswith("knowledge "):
        # Extract the list L from the message
        try:
            L = eval(message[len("knowledge "):])
            knowledge(sender, L)
        except Exception as e:
            print("Error processing knowledge command:", e)
    else:
        # Treat the message as data for play_packet
        packet = play_packet(message)
        sender.send(packet.encode())
        print("Play packet sent:", packet)

