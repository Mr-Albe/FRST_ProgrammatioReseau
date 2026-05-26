# client/udp_notif_client.py

import socket
import threading
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from commun.constantes import PORT_UDP_NOTIF, TAILLE_MAX_MESSAGE, ENCODAGE, PREFIXE_NOTIF


# ============================================================
# CLASSE ClientUDPNotifications
# ============================================================

class ClientUDPNotifications:
    """
    Client UDP qui peut :
    1. Envoyer des notifications au serveur (ex: "NOTIF je suis là")
    2. Écouter les notifications rediffusées par le serveur
    """

    def __init__(self, serveur_ip="127.0.0.1", port=PORT_UDP_NOTIF):
        self.serveur_ip = serveur_ip
        self.port = port

        # Création du socket UDP
        self.socket_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

        # Pour écouter les réponses du serveur, on doit attacher un port local
        # On laisse le système choisir un port libre (bind avec port=0)
        self.socket_udp.bind(('0.0.0.0', 0))

        # Récupérer le port local attribué automatiquement
        self.port_local = self.socket_udp.getsockname()[1]
        print(f"📡 Client UDP prêt sur port local {self.port_local}")

        # Flag pour savoir si on écoute
        self.ecoute_active = True

    def envoyer_notification(self, texte):
        """
        Envoie une notification au serveur au format "NOTIF texte"
        """
        # Construction du message complet
        message = f"{PREFIXE_NOTIF} {texte}"
        message_bytes = message.encode(ENCODAGE)

        # Envoi au serveur (adresse du serveur UDP)
        self.socket_udp.sendto(message_bytes, (self.serveur_ip, self.port))
        print(f" Notification envoyée: {message}")

    def demarrer_ecoute(self):
        """
        Démarre un thread pour écouter les notifications du serveur
        """
        thread_ecoute = threading.Thread(target=self.ecouter, daemon=True)
        thread_ecoute.start()
        print(" En écoute des notifications du serveur...")

    def ecouter(self):
        """
        Boucle d'écoute : reçoit les notifications du serveur
        """
        try:
            while self.ecoute_active:
                # On met un timeout pour pouvoir vérifier régulièrement si on arrête
                self.socket_udp.settimeout(1.0)

                try:
                    donnees, adresse = self.socket_udp.recvfrom(TAILLE_MAX_MESSAGE)
                    message = donnees.decode(ENCODAGE)
                    print(f"\n [NOTIFICATION] {message}")
                    print("> ", end="", flush=True)  # Réafficher l'invite si nécessaire
                except socket.timeout:
                    # Timeout normal, on continue la boucle
                    continue
                except OSError:
                    # Socket fermé
                    break
        except Exception as e:
            print(f" Erreur écoute UDP: {e}")

    def fermer(self):
        """
        Ferme le socket UDP proprement
        """
        self.ecoute_active = False
        self.socket_udp.close()
        print(" Client UDP fermé")


# ============================================================
# MODE INTERACTIF
# ============================================================

def mode_interactif():
    """
    Mode interactif pour tester le client UDP
    """
    print("=== Client UDP Notifications ===")
    serveur_ip = input("IP du serveur (Enter pour 127.0.0.1): ").strip()
    if not serveur_ip:
        serveur_ip = "127.0.0.1"

    client = ClientUDPNotifications(serveur_ip)
    client.demarrer_ecoute()

    print("\nCommandes disponibles:")
    print("  NOTIF <message>  - Envoyer une notification")
    print("  /quit            - Quitter")
    print()

    try:
        while True:
            cmd = input("> ").strip()

            if cmd.lower() == "/quit":
                break

            if cmd.lower().startswith("notif "):
                # Extraire le texte après "notif "
                texte = cmd[6:].strip()
                if texte:
                    client.envoyer_notification(texte)
                else:
                    print(" Message vide")
            else:
                print(" Commande non reconnue. Utilisez 'NOTIF <message>'")

    except KeyboardInterrupt:
        print("\nInterruption")
    finally:
        client.fermer()


if __name__ == "__main__":
    mode_interactif()
