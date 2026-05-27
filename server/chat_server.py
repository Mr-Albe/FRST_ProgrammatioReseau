# serveur/chat_server.py

import socket
import threading

# On importe les constantes depuis le fichier qu'on a créé
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from server.udp_notif_server import ServeurUDPNotifications
from commun.constantes import HOTE_SERVEUR, PORT_CHAT_TCP, TAILLE_MAX_MESSAGE, ENCODAGE, PORT_UDP_NOTIF


# ============================================================
# CLASSE ServeurDeChat
# ============================================================
# La classe qui va gérer tout le comportement du serveur.
# On va l'utiliser pour :
#   - écouter les nouveaux clients
#   - stocker tous les clients connectés
#   - envoyer un message à tous les clients


class ServeurDeChat:

    def __init__(self, hote, port):
        """
        Le constructeur : s'exécute automatiquement quand on crée le serveur.

        - hote : l'adresse sur laquelle écouter (ex: "0.0.0.0")
        - port : le numéro de port TCP (ex: 5000)
        """
        self.hote = hote
        self.port = port

        # Pour le serveur UDP
        self.serveur_udp = None

        # Une liste qui contiendra tous les clients connectés.
        # Chaque client est représenté par un objet "socket" (le canal de communication).
        self.clients = []

        # Un verrou ("lock") pour protéger l'accès à la liste des clients.
        # Car plusieurs threads (clients) peuvent essayer
        # d'ajouter ou supprimer des clients en même temps.
        # Sans verrou, on peut avoir des "collisions" qui cassent le programme.
        self.verrou_clients = threading.Lock()

        # On crée le socket principal du serveur.
        # socket.AF_INET  = on utilise IPv4
        # socket.SOCK_STREAM = on utilise TCP (fiable, connecté)
        self.socket_serveur = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    # Ajouter une méthode pour démarrer le serveur UDP :
    def demarrer_serveur_udp(self):
        """Démarre le serveur UDP de notifications dans un thread séparé"""
        self.serveur_udp = ServeurUDPNotifications(self.hote, PORT_UDP_NOTIF)
        thread_udp = threading.Thread(target=self.serveur_udp.demarrer, daemon=True)
        thread_udp.start()
        print(" Lancement du Serveur UDP de notifications (dans un thread)")

    def demarrer(self):
        """
        Cette méthode lance le serveur :
          - attache le socket à l'adresse et port
          - écoute les connexions entrantes
        """

        # D'abord démarrer le serveur UDP
        self.demarrer_serveur_udp()

        # bind() attache le socket à une adresse et un port.
        # Le serveur "écoute" maintenant à cette adresse.
        self.socket_serveur.bind((self.hote, self.port))

        # listen() met le serveur en mode "attente de connexions".
        # Le paramètre 5 est le nombre maximum de connexions en attente.
        self.socket_serveur.listen(5)

        print(f"Serveur TCP démarré sur {self.hote}:{self.port}")
        print(f"En attente de connexions...")

        try:
            while True:
                # accept() est bloquant : il attend qu'un client se connecte.
                # Quand un client se connecte, accept() renvoie deux choses :
                #   - connexion_client : un NOUVEAU socket pour parler à ce client
                #   - adresse_client : l'adresse IP et le port du client
                connexion_client, adresse_client = self.socket_serveur.accept()

                print(f" Nouvelle connexion de {adresse_client}")

                # On verrouille la liste des clients pour l'ajout en sécurité
                with self.verrou_clients:
                    self.clients.append(connexion_client)

                # On crée un thread (un "sous-programme qui tourne en parallèle")
                # pour gérer ce client. Comme ça, le serveur peut continuer
                # à accepter d'autres clients pendant qu'il discute avec celui-ci.
                thread_client = threading.Thread(
                    target=self.gerer_client,
                    args=(connexion_client, adresse_client)
                )
                # On démarre le thread
                thread_client.start()

        except KeyboardInterrupt:
            # Si l'utilisateur fait Ctrl+C, on ferme proprement
            print("\n Arrêt du serveur demandé...")
            self.fermer()

    def gerer_client(self, socket_client, adresse_client):
        """
        Cette fonction tourne dans un thread DÉDIÉ à un client.
        Elle écoute les messages envoyés par ce client et les diffuse.
        """
        try:
            while True:
                # On reçoit les données du client.
                # recv() lit au maximum TAILLE_MAX_MESSAGE bytes.
                # Si le client ferme la connexion, recv() renvoie b"" (bytes vide).
                donnees_recues = socket_client.recv(TAILLE_MAX_MESSAGE)

                if not donnees_recues:
                    # Connexion fermée par le client
                    print(f"Client {adresse_client} déconnecté")
                    break

                # On décode les bytes en chaîne UTF-8
                message = donnees_recues.decode(ENCODAGE)
                print(f"Message de {adresse_client} : {message}")

                # On diffuse ce message à TOUS les clients (sauf l'émetteur)
                # Pour l'instant, on diffuse à tout le monde (y compris l'émetteur)
                self.diffuser_message(message, socket_client)

        except (ConnectionResetError, BrokenPipeError):
            print(f"Connexion perdue avec {adresse_client}")
        finally:
            socket_client.close()
            with self.verrou_clients:
                if socket_client in self.clients:
                    self.clients.remove(socket_client)
            print(f"Nettoyage terminé pour {adresse_client}")

    def diffuser_message(self, message, socket_expediteur=None):
        """
        Envoie un message à TOUS les clients connectés.

        - message : le texte à envoyer
        - socket_expediteur : optionnel, si on veut ne PAS envoyer à l'émetteur
        """
        # On encode le message en bytes (utf-8)
        message_bytes = message.encode(ENCODAGE)

        # On prend le verrou pour parcourir la liste des clients en sécurité
        with self.verrou_clients:
            for client in self.clients:
                # Si on a un expéditeur et que c'est ce client, on saute
                if socket_expediteur is not None and client is socket_expediteur:
                    continue
                try:
                    client.send(message_bytes)
                except (BrokenPipeError, ConnectionResetError):
                    # Si l'envoi échoue, on ignore
                    pass

    def fermer(self):
        """
        Ferme proprement le serveur : ferme tous les sockets clients.
        """
        print("Fermeture du serveur...")
        with self.verrou_clients:
            for client in self.clients:
                client.close()
            self.clients.clear()
        self.socket_serveur.close()
        print(" Serveur fermé")


# ============================================================
# POINT D'ENTRÉE PRINCIPAL
# ============================================================

if __name__ == "__main__":
    # On crée une instance du serveur
    serveur = ServeurDeChat(HOTE_SERVEUR, PORT_CHAT_TCP)
    # On le démarre
    serveur.demarrer()
