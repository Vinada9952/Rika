from requests.exceptions import RequestException
from requests.exceptions import Timeout
import requests


def hasWifiAccess( url = "http://www.google.com", timeout = 3 ) -> bool:
    """
    Tente d'établir une connexion avec un serveur externe fiable (Google)
    pour déterminer si un accès Internet est disponible.
    
    Retourne True si la connexion réussit, False sinon.
    """
    # URL de test : On utilise une URL très stable.
    # HEAD est utilisé car il ne télécharge que l'en-tête (plus rapide que GET).

    try:
        # On fait une requête HEAD au lieu de GET pour optimiser la bande passante
        response = requests.head(url, timeout=timeout, allow_redirects=True)
        
        # Si la requête réussit (code de statut 200-399), l'Internet est fonctionnel.
        # On vérifie même si le code de statut est dans la plage "succès"
        if response.status_code < 400:
            # print("✅ Connexion réussie.")
            return True
        else:
            # print(f"❌ Échec de la connexion (Code {response.status_code}).")
            return False
             
    except ConnectionError:
        # Cette exception est levée si aucun réseau n'est détecté ou si le DNS échoue.
        # print("❌ Échec de la connexion réseau (Problème de câble, Wi-Fi, etc.).")
        return False
    except Timeout:
        # Cette exception est levée si le délai d'attente est dépassé.
        # print("⏳ Timeout de connexion (Le serveur ne répond pas à temps).")
        return False
    except RequestException as e:
        # Capture toutes les autres erreurs de la bibliothèque requests.
        # print(f"❌ Erreur réseau imprévue : {e}")
        return False

