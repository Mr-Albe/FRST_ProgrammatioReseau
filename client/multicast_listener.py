# client/multicast_listener.py

import socket
import struct
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from commun.constantes import ENCODAGE, TAILLE_MAX_MESSAGE

ADRESSE_MULTICAST = "224.0.0.1"
PORT_MULTICAST = 6005

def ecouter_annonces_multicast():
    # Création du socket UDP
    socket_ecoute = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    
    # Permet la réutilisation du port pour éviter les blocages
    socket_ecoute.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    #  FIX WINDOWS : Liaison impérative sur "0.0.0.0"
    socket_ecoute.bind(("0.0.0.0", PORT_MULTICAST))
    
    #  ADHÉSION AU GROUPE : Demande officielle d'abonnement au flux 224.0.0.1
    try:
        groupe = socket.inet_aton(ADRESSE_MULTICAST) + socket.inet_aton("0.0.0.0")
        socket_ecoute.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, groupe)
    except Exception as e:
        print(f"⚠️ Erreur lors de l'abonnement au groupe Multicast : {e}")
        return
    
    print(f" Écoute active sur le groupe Multicast {ADRESSE_MULTICAST} (Port {PORT_MULTICAST})...")
    print(" En attente des signaux de présence du serveur...")
    
    try:
        while True:
            # Réception du datagramme
            donnees, adresse_source = socket_ecoute.recvfrom(TAILLE_MAX_MESSAGE)
            message = donnees.decode(ENCODAGE)
            
            if message == "SERVEUR_DISPONIBLE":
                print(f"✨ [Détection] Serveur actif localisé à l'adresse IP : {adresse_source[0]}")
                
    except KeyboardInterrupt:
        print("\nArrêt du module de détection.")
    finally:
        socket_ecoute.close()

if __name__ == "__main__":
    ecouter_annonces_multicast()