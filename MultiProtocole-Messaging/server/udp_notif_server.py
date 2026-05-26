# serveur/udp_notif_server.py

import socket
import threading

import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from commun.constantes import HOTE_SERVEUR, PORT_UDP_NOTIF, TAILLE_MAX_MESSAGE, ENCODAGE, PREFIXE_NOTIF


# ============================================================
# CLASSE ServeurUDPNotifications
# ============================================================

class ServeurUDPNotifications:
    """
    Serveur UDP qui :
    1. Écoute les notifications envoyées par les clients
    2. Les affiche sur la console
    3. Les rediffuse à tous les clients UDP en écoute
    """

    def __init__(self, hote, port):
        self.hote = hote
        self.port = port

        # Liste des clients UDP qui veulent recevoir les notifications
        # Chaque client est représenté par son (adresse_ip, port)
        self.clients_udp = []

        # Verrou pour protéger la liste des clients (accès concurrents)
        self.verrou_clients = threading.Lock()

        # Création du socket UDP
        # SOCK_DGRAM = UDP (pas de connexion établie, envoi de datagrammes)
        self.socket_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

        # Option : permettre la réutilisation de l'adresse
        # Utile si on redémarre le serveur rapidement
        self.socket_udp.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    def demarrer(self):
        """
        Attache le socket UDP et commence à écouter.
        """
        # On attache le socket à l'adresse et au port
        self.socket_udp.bind((self.hote, self.port))
        print(f" Serveur UDP Notifications démarré sur {self.hote}:{self.port}")

        # On démarre un thread pour écouter (car recvfrom est bloquant)
        # Mais ici, on va écouter directement dans une boucle
        # (on pourrait mettre dans un thread si on veut paralléliser, mais ce serveur
        #  est prévu pour tourner dans son propre thread depuis l'extérieur)

        print(f" En écoute des notifications UDP...")

        try:
            while True:
                # recvfrom() est BLOQUANT : il attend qu'un datagramme arrive
                # Il retourne :
                #   - donnees : le contenu du message (bytes)
                #   - adresse_client : tuple (ip, port) de l'expéditeur
                donnees, adresse_client = self.socket_udp.recvfrom(TAILLE_MAX_MESSAGE)

                # On décode le message
                message = donnees.decode(ENCODAGE)

                print(f" [UDP] Notification reçue de {adresse_client}: {message}")

                # On vérifie si le message commence par "NOTIF"
                if message.startswith(PREFIXE_NOTIF):
                    # On extrait le texte après "NOTIF"
                    texte_notif = message[len(PREFIXE_NOTIF):].strip()

                    # On traite la notification
                    self.traiter_notification(texte_notif, adresse_client)
                else:
                    print(f" Message UDP ignoré (pas au format NOTIF): {message}")

        except KeyboardInterrupt:
            print("\n Arrêt du serveur UDP Notifications")
        finally:
            self.socket_udp.close()

    def traiter_notification(self, texte_notif, adresse_expediteur):
        """
        Traite une notification reçue.
        - Affiche un message formaté
        - Rediffuse à tous les clients UDP enregistrés
        """
        print(f" NOTIFICATION de {adresse_expediteur[0]}: {texte_notif}")

        # On enregistre automatiquement l'expéditeur comme client intéressé
        # (pour qu'il reçoive aussi les futures notifications)
        self.enregistrer_client(adresse_expediteur)

        # On prépare le message à rediffuser
        message_rediffuse = f" {adresse_expediteur[0]}: {texte_notif}"
        self.rediffuser_notification(message_rediffuse, adresse_expediteur)

    def enregistrer_client(self, adresse_client):
        """
        Ajoute un client UDP à la liste de diffusion.
        """
        with self.verrou_clients:
            if adresse_client not in self.clients_udp:
                self.clients_udp.append(adresse_client)
                print(f" Client UDP enregistré: {adresse_client}")

    def rediffuser_notification(self, message, adresse_expediteur=None):
        """
        Envoie une notification à tous les clients UDP enregistrés.

        - message : le texte à envoyer (déjà formaté)
        - adresse_expediteur : si fourni, on ne renvoie PAS à l'expéditeur
        """
        message_bytes = message.encode(ENCODAGE)

        with self.verrou_clients:
            for client in self.clients_udp:
                # On saute l'expéditeur si demandé
                if adresse_expediteur is not None and client == adresse_expediteur:
                    continue
                try:
                    # sendto() envoie un datagramme UDP à une adresse spécifique
                    self.socket_udp.sendto(message_bytes, client)
                    print(f" Rediffusé vers {client}")
                except Exception as e:
                    print(f" Erreur envoi vers {client}: {e}")


# ============================================================
# POUR TESTER INDÉPENDAMMENT
# ============================================================

def demarrer_serveur_udp_seul():
    """Fonction pour tester le serveur UDP seul (sans le serveur TCP)"""
    serveur = ServeurUDPNotifications(HOTE_SERVEUR, PORT_UDP_NOTIF)
    serveur.demarrer()


if __name__ == "__main__":
    demarrer_serveur_udp_seul()