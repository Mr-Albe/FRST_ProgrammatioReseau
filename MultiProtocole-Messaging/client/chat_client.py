# client/chat_client.py

import socket
import threading
import sys
import os

# Pour importer les constantes
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from commun.constantes import PORT_CHAT_TCP, TAILLE_MAX_MESSAGE, ENCODAGE


# ============================================================
# CLASSE ClientDeChat
# ============================================================

class ClientDeChat:

    def __init__(self, hote_serveur="127.0.0.1", port=PORT_CHAT_TCP):
        """
        hote_serveur : l'adresse IP du serveur (127.0.0.1 = localhost)
        port : le port TCP du serveur
        """
        self.hote_serveur = hote_serveur
        self.port = port

        # Socket du client (pour communiquer avec le serveur)
        self.socket_client = None

        # Flag pour savoir si on est connecté
        self.connecte = False

    def connecter(self):
        """
        Se connecte au serveur TCP.
        """
        try:
            # Création du socket TCP
            self.socket_client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

            # Connexion au serveur
            self.socket_client.connect((self.hote_serveur, self.port))

            self.connecte = True
            print(f" Connecté au serveur {self.hote_serveur}:{self.port}")

            # On démarre un thread pour recevoir les messages EN PARALLÈLE
            # Pendant que l'utilisateur tape son message, ce thread écoute le serveur
            thread_reception = threading.Thread(target=self.recevoir_messages, daemon=True)
            thread_reception.start()

            # Boucle principale : envoi des messages
            self.boucle_envoi()

        except ConnectionRefusedError:
            print(f"  Impossible de se connecter au serveur {self.hote_serveur}:{self.port}")
            print("   Vérifiez que le serveur est démarré.")
        except Exception as e:
            print(f" Erreur : {e}")
        finally:
            self.deconnecter()

    def recevoir_messages(self):
        """
        Tourne en boucle pour recevoir les messages du serveur.
        S'exécute dans un thread séparé.
        """
        try:
            while self.connecte:
                # On reçoit les données du serveur
                donnees = self.socket_client.recv(TAILLE_MAX_MESSAGE)
                if not donnees:
                    # Connexion fermée par le serveur
                    print("\n🔌 Déconnecté par le serveur.")
                    break

                # Décode et affiche le message
                message = donnees.decode(ENCODAGE)
                print(f"\n{message}")
                print("> ", end="", flush=True)  # Réaffiche l'invite

        except (ConnectionResetError, BrokenPipeError):
            print("\n Connexion perdue avec le serveur.")
        except Exception as e:
            print(f"\n Erreur réception : {e}")
        finally:
            self.connecte = False

    def boucle_envoi(self):
        """
        Boucle principale : lit l'entrée utilisateur et envoie au serveur.
        """
        print("\n Mode chat démarré. Tapez vos messages.")
        print("   Tapez '/quit' pour quitter.\n")

        while self.connecte:
            try:
                # input() attend que l'utilisateur tape quelque chose
                message = input("> ")

                # Commande de déconnexion
                if message.strip().lower() == "/quit":
                    print("Déconnexion demandée...")
                    break

                # Message vide ? On ignore
                if not message.strip():
                    continue

                # Envoi au serveur (encodé en bytes)
                self.socket_client.send(message.encode(ENCODAGE))

            except (BrokenPipeError, ConnectionResetError):
                print("Connexion rompue.")
                break
            except KeyboardInterrupt:
                print("\nInterruption demandée.")
                break

    def deconnecter(self):
        """
        Ferme proprement la connexion.
        """
        self.connecte = False
        if self.socket_client:
            try:
                self.socket_client.shutdown(socket.SHUT_RDWR)
            except:
                pass
            self.socket_client.close()
        print(" Déconnecté.")


# ============================================================
# POINT D'ENTRÉE
# ============================================================

if __name__ == "__main__":
    # Demander l'adresse du serveur à l'utilisateur
    adresse = input("Adresse du serveur (Enter pour 127.0.0.1) : ").strip()
    if not adresse:
        adresse = "127.0.0.1"

    client = ClientDeChat(hote_serveur=adresse)
    client.connecter()
