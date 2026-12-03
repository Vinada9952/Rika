"""Synchronisation optionnelle de la conversation avec le serveur Rika (voir rika.server)."""
import requests

from rika.config import GET_CONVERSATION, SERVER_TIMEOUT, SERVER_TOKEN, SERVER_URL, SET_CONVERSATION
from rika.logs import log


def _headers() -> dict:
    return {"Authorization": f"Bearer {SERVER_TOKEN}"} if SERVER_TOKEN else {}


def push_conversation(conversation) -> None:
    """Envoie la conversation au serveur ; un échec réseau ne doit jamais bloquer Rika."""
    if not SERVER_URL:
        return
    try:
        response = requests.post(
            f"{SERVER_URL}/{SET_CONVERSATION}", json=conversation,
            headers=_headers(), timeout=SERVER_TIMEOUT,
        )
        response.raise_for_status()
    except requests.RequestException as error:
        log("Conversation sync failed", str(error), "warning")


def pull_conversation():
    """Récupère la conversation du serveur, ou None si indisponible."""
    if not SERVER_URL:
        return None
    try:
        response = requests.get(
            f"{SERVER_URL}/{GET_CONVERSATION}", headers=_headers(), timeout=SERVER_TIMEOUT,
        )
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError) as error:
        log("Conversation sync failed", str(error), "warning")
        return None
    return data if isinstance(data, list) else None
