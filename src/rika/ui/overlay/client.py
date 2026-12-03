"""Connexion de l'interface au cœur de Rika (socket locale authentifiée)."""
import json
import queue
import socket
import sys
import threading
import time

from rika.ui import protocol as gui_protocol

CONNECT_TIMEOUT = 180.0


def connect_to_rika(port: int, timeout: float = CONNECT_TIMEOUT) -> socket.socket:
    """Se connecte au cœur (avec réessais) et s'authentifie avec le jeton partagé."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        token = gui_protocol.read_token()
        if token:
            try:
                connection = socket.create_connection((gui_protocol.HOST, port), timeout=5)
                connection.sendall(gui_protocol.encode({"auth": token}))
                connection.settimeout(1.0)
                return connection
            except OSError:
                pass
        time.sleep(1)
    sys.exit("Impossible de se connecter à Rika (le cœur est-il démarré ?)")


def _is_number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


# nom de fonction -> validateur de l'argument ; tout le reste est ignoré
VALIDATORS = {
    "quitGUI": lambda a: a is None,
    "setInit": lambda a: isinstance(a, bool),
    "setLoading": _is_number,
    "displayRika": lambda a: isinstance(a, bool),
    "setTextToDisplay": lambda a: isinstance(a, str) or a in (-1, -2),
    "textInput": lambda a: isinstance(a, bool),
}


def dispatch(message: dict, api) -> bool:
    """Appelle la fonction demandée par le cœur si elle est connue et son argument valide."""
    name, args = message.get("function"), message.get("args")
    validator = VALIDATORS.get(name)
    if validator is None or not validator(args):
        return False
    function = getattr(api, name)
    function() if args is None else function(args)
    return True


class Client:
    def __init__(self, connection: socket.socket, api):
        self.connection = connection
        self.api = api
        self.running = threading.Event()
        self._outbox: "queue.Queue[dict | None]" = queue.Queue()

    def start(self) -> None:
        self.running.set()
        for target, name in ((self._send_loop, "RIKA-TX-GUI"), (self._receive_loop, "RIKA-RX-GUI")):
            threading.Thread(target=target, name=name, daemon=True).start()

    def send(self, message: dict) -> None:
        if self.running.is_set():
            self._outbox.put(message)

    def stop(self) -> None:
        self.running.clear()
        self._outbox.put(None)
        try:
            self.connection.close()
        except OSError:
            pass

    def _send_loop(self) -> None:
        while self.running.is_set():
            try:
                message = self._outbox.get(timeout=0.5)
            except queue.Empty:
                continue
            if message is None:
                break
            try:
                self.connection.sendall(gui_protocol.encode(message))
            except OSError:
                break

    def _receive_loop(self) -> None:
        buffer = gui_protocol.LineBuffer()
        try:
            while self.running.is_set():
                try:
                    data = self.connection.recv(4096)
                except socket.timeout:
                    continue
                if not data:
                    raise ConnectionResetError
                for line in buffer.feed(data):
                    try:
                        message = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if isinstance(message, dict):
                        dispatch(message, self.api)
        except (OSError, ValueError):
            pass
        # connexion perdue : l'interface se ferme avec le cœur
        self.running.clear()
        self.api.quitGUI()
