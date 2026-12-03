"""Protocole entre le cœur de Rika et l'interface graphique.

Messages JSON, un par ligne, sur une socket TCP locale. La première ligne envoyée par
l'interface est un jeton d'authentification : sans lui, n'importe quel programme local
pourrait se connecter et injecter du texte comme s'il venait de l'utilisateur.
"""
import hmac
import json
import os
import secrets
from pathlib import Path

from rika import paths

# Taille maximale d'un message (protège contre un flux sans fin de retour à la ligne)
MAX_LINE_BYTES = 1_048_576
HOST = "127.0.0.1"


class LineBuffer:
    """Découpe un flux d'octets en lignes complètes (recv() peut couper un message)."""

    def __init__(self, max_bytes: int = MAX_LINE_BYTES):
        self._buffer = bytearray()
        self._max_bytes = max_bytes

    def feed(self, data: bytes) -> list:
        self._buffer += data
        lines = []
        while True:
            index = self._buffer.find(b"\n")
            if index < 0:
                break
            raw = bytes(self._buffer[:index])
            del self._buffer[:index + 1]
            if raw.strip():
                lines.append(raw.decode("utf-8", errors="replace"))
        if len(self._buffer) > self._max_bytes:
            self._buffer.clear()
            raise ValueError("message trop long")
        return lines


def encode(message) -> bytes:
    """Sérialise un message (dict ou chaîne JSON déjà prête) avec son retour à la ligne."""
    text = message if isinstance(message, str) else json.dumps(message, ensure_ascii=False)
    text = text.replace("\r", "").replace("\n", "")
    return text.encode("utf-8") + b"\n"


def token_file() -> Path:
    return paths.home_dir() / "runtime" / "gui.token"


def create_token() -> str:
    """Génère un jeton et l'écrit dans un fichier lisible uniquement par l'utilisateur."""
    token = secrets.token_urlsafe(32)
    path = token_file()
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(token)
    return token


def read_token():
    try:
        return token_file().read_text(encoding="utf-8").strip() or None
    except OSError:
        return None


def token_matches(expected: str, received) -> bool:
    if not isinstance(received, str) or not expected:
        return False
    return hmac.compare_digest(expected.encode("utf-8"), received.encode("utf-8"))
