# commun/constantes.py

# Adresse et port pour le chat TCP
HOTE_SERVEUR = "0.0.0.0"
PORT_CHAT_TCP = 5000

# Port pour le canal UDP de notifications
PORT_UDP_NOTIF = 6000

# Taille maximale des messages (en bytes)
TAILLE_MAX_MESSAGE = 4096

# Encodage utilisé pour convertir les chaînes en bytes et vice-versa
ENCODAGE = "utf-8"

# Préfixe pour les notifications UDP
PREFIXE_NOTIF = "NOTIF"

# Configuration reseau modifiee pour contourner les restrictions Windows
PORT_UDP_1 = 8001
PORT_UDP_2 = 8002
HOTE = "127.0.0.1"

# Configuration réseau pour le Multicast (Spécifications 3.3)
ADRESSE_MULTICAST = "224.0.0.1"
PORT_MULTICAST = 6005
