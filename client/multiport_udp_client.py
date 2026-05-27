# client/multiport_udp_client.py

import socket

HOTE = "127.0.0.1"
PORT_BASE_UDP = 8001
PREFIXE_NOTIF = "NOTIF"
ENCODAGE = "utf-8"


def envoyer_notification_udp():
    print("==========================================================")
    print("   CLIENT DE NOTIFICATION UDP (TEST MULTIPLEXAGE 3.4)   ")
    print("==========================================================")
    
    print("Selectionnez le type de notification :")
    print(f"1. Standard (Port {PORT_BASE_UDP})")
    print(f"2. Urgent (Port {PORT_BASE_UDP + 1})")
    choix = input("Votre choix (1 ou 2) : ").strip()
    
    if choix == "2":
        port_cible = PORT_BASE_UDP + 1
        prefixe = f"{PREFIXE_NOTIF}_URGENT "
    else:
        port_cible = PORT_BASE_UDP
        prefixe = f"{PREFIXE_NOTIF}_STANDARD "

    message_input = input("Entrez votre message de notification : ").strip()
    if not message_input:
        print("Message vide. Annulation.")
        return

    message_complet = prefixe + message_input

    sock_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    try:
        sock_udp.sendto(message_complet.encode(ENCODAGE), (HOTE, port_cible))
        print(f"Notification envoyee avec succes sur le port {port_cible}")
    except Exception as e:
        print(f"Erreur lors de l'envoi : {e}")
    finally:
        sock_udp.close()


if __name__ == "__main__":
    envoyer_notification_udp()