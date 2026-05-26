# server/multiport_udp_server_select.py

import socket
import select

# Configuration reseau modifiee pour contourner les restrictions Windows
PORT_UDP_1 = 8001  # Canal Notifications Standard 
PORT_UDP_2 = 8002  # Canal Notifications Urgentes 
HOTE = "127.0.0.1"
TAILLE_MAX_MESSAGE = 4096
ENCODAGE = "utf-8"

def demarrer_serveur_udp_select():
    # 1. Configuration du Premier Socket UDP (Port 8001)
    sock_udp_1 = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock_udp_1.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock_udp_1.bind((HOTE, PORT_UDP_1))
    sock_udp_1.setblocking(False)

    # 2. Configuration du Deuxieme Socket UDP (Port 8002)
    sock_udp_2 = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock_udp_2.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock_udp_2.bind((HOTE, PORT_UDP_2))
    sock_udp_2.setblocking(False)

    print("==========================================================")
    print("   SERVEUR MULTI-PORT UDP NON BLOQUANT (SELECT.SELECT)   ")
    print("==========================================================")
    print(f"Socket UDP 1 actif sur le port : {PORT_UDP_1} (Standard)")
    print(f"Socket UDP 2 actif sur le port : {PORT_UDP_2} (Urgent)")
    print("Surveillance synchrone des deux sockets en cours...")

    liste_sockets = [sock_udp_1, sock_udp_2]

    try:
        while True:
            sockets_prets, _, _ = select.select(liste_sockets, [], [])

            for sock in sockets_prets:
                donnees, adresse_client = sock.recvfrom(TAILLE_MAX_MESSAGE)
                message = donnees.decode(ENCODAGE)

                if sock is sock_udp_1:
                    print(f"[Port {PORT_UDP_1} - Standard] Recu de {adresse_client} : {message}")
                elif sock is sock_udp_2:
                    print(f"[Port {PORT_UDP_2} - Urgent] Recu de {adresse_client} : {message}")

    except KeyboardInterrupt:
        print("\nArret du serveur Multi-port UDP demande.")
    finally:
        sock_udp_1.close()
        sock_udp_2.close()
        print("Sockets fermes. Serveur eteint.")

if __name__ == "__main__":
    demarrer_serveur_udp_select()