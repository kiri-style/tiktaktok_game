import socket


def server(ip,port):
        # Configuration de l'adresse IP et du port
        IP = ip  # '0.0.0.0' écoute sur toutes les interfaces disponibles
        PORT = port

        # Création du socket TCP
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_socket.bind((IP, PORT))
        server_socket.listen(1)

        print("En attente de connexion...")

        # Accepter la connexion entrante
        client_socket, client_address = server_socket.accept()
        print("Connexion établie avec:", client_address)

        while True:
            # Recevoir des données du client
                data = client_socket.recv(1024)
                if not data:
                            break
                print("Message reçu:", data.decode())

                # Fermer les sockets
                client_socket.close()
                server_socket.close()
                print("Connexion fermée.")

