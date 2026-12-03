"""Serveur de synchronisation de la conversation entre appareils (`rika server`).

Optionnel : à activer en renseignant `server.url` dans settings.json. Par défaut il
n'écoute qu'en local ; pour l'exposer sur le réseau, définir RIKA_SERVER_HOST et un jeton
RIKA_SERVER_TOKEN (à reporter dans `server.token` des réglages).
"""
import hmac
import os
import threading

from flask import Flask, jsonify, request

MAX_BODY_BYTES = 2 * 1024 * 1024
MAX_MESSAGES = 5000
LOOPBACK_HOSTS = ("127.0.0.1", "localhost", "::1")


def create_app(token: "str | None" = None) -> Flask:
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = MAX_BODY_BYTES
    lock = threading.Lock()
    store = {"conversation": [{"role": "system", "name": "instructions", "content": ""}]}

    @app.before_request
    def check_token():
        if not token:
            return None
        header = request.headers.get("Authorization", "")
        if not hmac.compare_digest(header.encode(), f"Bearer {token}".encode()):
            return jsonify({"status": "unauthorized"}), 401
        return None

    @app.route("/setConversation", methods=["POST"])
    def set_conversation():
        data = request.get_json(silent=True)
        valid = (
            isinstance(data, list) and len(data) <= MAX_MESSAGES
            and all(isinstance(item, (dict, int)) for item in data)
        )
        if not valid:
            return jsonify({"status": "invalid"}), 400
        with lock:
            store["conversation"] = data
        return {"status": "succes"}, 200

    @app.route("/getConversation", methods=["GET"])
    def get_conversation():
        with lock:
            return jsonify(store["conversation"])

    return app


def main() -> int:
    host = os.environ.get("RIKA_SERVER_HOST", "127.0.0.1")
    port = int(os.environ.get("RIKA_SERVER_PORT", "5000"))
    token = os.environ.get("RIKA_SERVER_TOKEN") or None
    if host not in LOOPBACK_HOSTS and not token:
        print("Refus de démarrer : une écoute hors local exige RIKA_SERVER_TOKEN.")
        return 1
    create_app(token).run(host=host, port=port)
    return 0
