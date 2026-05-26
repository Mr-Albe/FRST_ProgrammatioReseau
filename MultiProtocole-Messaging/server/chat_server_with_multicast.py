# serveur/chat_server_with_multicast.py

import socket
import threading
import time
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from commun.constantes import HOTE_SERVEUR, PORT_CHAT_TCP, TAILLE_MAX_MESSAGE, ENCODAGE

# Configuration réseau pour le Multicast (Spécifications 3.3)
ADRESSE_MULTICAST = "224.0.0.1"
PORT_MULTICAST = 6005             

class ServeurDeChatComplet:

    def __init__(self, hote, port):
        self.hote = hote
        self.port = port
        self.clients = []
        self.verrou_clients = threading.Lock()
        self.socket_serveur_tcp = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.execution_annonce = True

    def demarrer(self):
        # Initialisation du socket d'écoute TCP pour le Chat
        self.socket_serveur_tcp.bind((self.hote, self.port))
        self.socket_serveur_tcp.listen(5)

        print(f"==========================================================")
        print(f" SERVEUR CENTRAL - TCP CHAT & UDP MULTICAST ANNOUNCES")
        print(f"==========================================================")
        print(f"🔒 Serveur TCP de Chat actif sur {self.hote}:{self.port}")
        print(f"⏳ En attente de connexions clients...")

        #  Lancement du thread d'annonces de présence en Multicast
        thread_multicast = threading.Thread(target=self.diffuser_presence_multicast, daemon=True)
        thread_multicast.start()

        try:
            while True:
                connexion_client, adresse_client = self.socket_serveur_tcp.accept()
                print(f" Nouvelle connexion TCP établie avec {adresse_client}")

                with self.verrou_clients:
                    self.clients.append(connexion_client)

                thread_client = threading.Thread(
                    target=self.gerer_client,
                    args=(connexion_client, adresse_client)
                )
                thread_client.start()

        except KeyboardInterrupt:
            print("\n Signal d'arrêt détecté (Ctrl+C).")
            self.fermer()

    def diffuser_presence_multicast(self):
        """ Émet de manière cyclique un signal de présence toutes les 5 secondes """
        socket_mcast = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        
        # TTL = 1 pour restreindre les paquets au réseau local
        socket_mcast.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 1)
        
        print(f" Thread d'annonces Multicast lancé sur {ADRESSE_MULTICAST}:{PORT_MULTICAST}")
        
        while self.execution_annonce:
            try:
                message = "SERVEUR_DISPONIBLE"
                socket_mcast.sendto(message.encode(ENCODAGE), (ADRESSE_MULTICAST, PORT_MULTICAST))
            except Exception as e:
                print(f" Erreur lors de l'émission multicast : {e}")
            
            time.sleep(5)
            
        socket_mcast.close()
        print("📴 Fin de l'émission des annonces Multicast.")

    def gerer_client(self, socket_client, adresse_client):
        try:
            while True:
                donnees_recues = socket_client.recv(TAILLE_MAX_MESSAGE)
                if not donnees_recues:
                    print(f" Client {adresse_client} déconnecté proprement.")
                    break

                message = donnees_recues.decode(ENCODAGE)
                print(f" [{adresse_client}]: {message}")
                self.diffuser_message(message, socket_client)

        except (ConnectionResetError, BrokenPipeError):
            print(f"⚠️ Connexion perdue avec {adresse_client}")
        finally:
            socket_client.close()
            with self.verrou_clients:
                if socket_client in self.clients:
                    self.clients.remove(socket_client)

    def diffuser_message(self, message, socket_expediteur=None):
        message_bytes = message.encode(ENCODAGE)
        with self.verrou_clients:
            for client in self.clients:
                if socket_expediteur is not None and client is socket_expediteur:
                    continue
                try:
                    client.send(message_bytes)
                except:
                    pass

    def fermer(self):
        print("🚧 Fermeture globale du serveur en cours...")
        self.execution_annonce = False
        with self.verrou_clients:
            for client in self.clients:
                client.close()
            self.clients.clear()
        self.socket_serveur_tcp.close()
        print(" Serveur correctement éteint.")

if __name__ == "__main__":
    serveur = ServeurDeChatComplet(HOTE_SERVEUR, PORT_CHAT_TCP)
    serveur.demarrer()