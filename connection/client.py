import socket

def client(ip, port):

        # Configuration de l'adresse IP et du port
        SERVER_IP = '192.168.1.100'  # Remplacez par l'adresse IP du Raspberry Pi serveur
        SERVER_PORT = 12345

        # Création du socket TCP
        client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        # Connexion au serveur
        client_socket.connect((SERVER_IP, SERVER_PORT))
        print("Connecté au serveur.")

        while True:
                # Envoi de données au serveur
                message = input("Entrez un message (ou 'exit' pour quitter) : ")
                if message.lower() == 'exit':
                            break
                client_socket.send(message.encode())

                # Fermer le socket
                client_socket.close()
                print("Connexion fermée.")

