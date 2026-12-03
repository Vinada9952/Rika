"""Communication avec le processus d'interface graphique (sockets TCP locales)."""
import json
import logging
import queue
import socket
import threading
import time

from rika import paths
from rika.ui import protocol as gui_protocol
from rika.compat.process import spawn_detached
from rika.config import GUI_AUTOSTART, GUI_ENABLED, GUI_PORT

logger = logging.getLogger(__name__)

# valeurs que l'interface peut modifier côté cœur, avec le type attendu
_ALLOWED_VARIABLES = {
    "text_input_text": (str, type(None)),
    "text_input_state": (str,),
    "gui_ready": (bool,),
}
_MAX_TEXT_LENGTH = 10_000

_server_socket = None
_client_socket = None
_gui_process = None
_running = threading.Event()
_send_queue: "queue.Queue[str | None]" = queue.Queue()
_threads: list = []

gui_ready = False
text_input_text = None
text_input_state = "hidden"


def _handle_incoming(line: str) -> None:
    """Traite un message de l'interface en ignorant tout ce qui n'est pas attendu."""
    global gui_ready, text_input_text, text_input_state
    try:
        data = json.loads(line)
    except json.JSONDecodeError:
        logger.warning("message GUI invalide ignoré")
        return
    if not isinstance(data, dict):
        return
    name = data.get("variable")
    value = data.get("value")
    if name not in _ALLOWED_VARIABLES or not isinstance(value, _ALLOWED_VARIABLES[name]):
        return
    if isinstance(value, str) and len(value) > _MAX_TEXT_LENGTH:
        value = value[:_MAX_TEXT_LENGTH]
    if name == "text_input_text":
        text_input_text = value
    elif name == "text_input_state":
        text_input_state = value
    elif name == "gui_ready":
        gui_ready = value


def _receive_loop(connection: socket.socket) -> None:
    buffer = gui_protocol.LineBuffer()
    while _running.is_set():
        try:
            data = connection.recv(4096)
        except socket.timeout:
            continue
        except OSError:
            break
        if not data:  # l'interface a fermé la connexion
            break
        try:
            lines = buffer.feed(data)
        except ValueError:
            logger.warning("message GUI trop long, connexion fermée")
            break
        for line in lines:
            _handle_incoming(line)
    _running.clear()


def _send_loop(connection: socket.socket) -> None:
    while _running.is_set():
        try:
            message = _send_queue.get(timeout=0.5)
        except queue.Empty:
            continue
        if message is None:
            break
        try:
            connection.sendall(gui_protocol.encode(message))
        except OSError:
            break
        time.sleep(0.001)
    _running.clear()


def _accept_authenticated(server: socket.socket, token: str, deadline: float):
    """Attend une connexion dont le premier message contient le bon jeton."""
    while time.monotonic() < deadline:
        server.settimeout(1.0)
        try:
            connection, _ = server.accept()
        except socket.timeout:
            continue
        connection.settimeout(5.0)
        try:
            buffer = gui_protocol.LineBuffer(4096)
            lines = []
            while not lines:
                data = connection.recv(1024)
                if not data:
                    break
                lines = buffer.feed(data)
            first = json.loads(lines[0]) if lines else {}
            if isinstance(first, dict) and gui_protocol.token_matches(token, first.get("auth")):
                connection.settimeout(1.0)
                return connection
        except (OSError, ValueError):
            pass
        logger.warning("connexion GUI refusée (jeton invalide)")
        connection.close()
    return None


def sendDataSocket(value) -> None:
    """Met un message en file d'envoi (ignoré si l'interface n'est pas connectée)."""
    if _running.is_set():
        _send_queue.put(str(value))


def quitSocket() -> None:
    _running.clear()
    _send_queue.put(None)


class GUI:
    @staticmethod
    def startGUI(timeout: float = 120.0) -> bool:
        """Démarre le serveur local, lance l'interface et attend qu'elle soit prête.

        Renvoie False (et Rika continue sans interface) si elle ne se connecte pas à temps.
        """
        global _server_socket, _client_socket, _gui_process
        if not GUI_ENABLED:
            return False
        token = gui_protocol.create_token()
        _server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        _server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        # uniquement en local : l'ancienne version écoutait sur toutes les interfaces
        _server_socket.bind((gui_protocol.HOST, GUI_PORT))
        _server_socket.listen(1)
        if GUI_AUTOSTART:
            _gui_process = spawn_detached(paths.self_command("gui"), show_output=True)
        connection = _accept_authenticated(_server_socket, token, time.monotonic() + timeout)
        if connection is None:
            print("Interface graphique indisponible, Rika continue sans elle.")
            return False
        _client_socket = connection
        _running.set()
        for target in (_send_loop, _receive_loop):
            thread = threading.Thread(
                target=target, args=(connection,), daemon=True,
                name="RIKA-TX-GUI" if target is _send_loop else "RIKA-RX-GUI",
            )
            thread.start()
            _threads.append(thread)
        deadline = time.monotonic() + timeout
        while not gui_ready and _running.is_set() and time.monotonic() < deadline:
            time.sleep(0.5)
        return gui_ready

    @staticmethod
    def quitGUI():
        sendDataSocket(json.dumps({"function": "quitGUI", "args": None}))
        time.sleep(0.2)  # laisse partir le message avant la fermeture
        quitSocket()
        for thread in _threads:
            thread.join(timeout=2)
        for sock in (_client_socket, _server_socket):
            if sock is not None:
                try:
                    sock.close()
                except OSError:
                    pass
        if _gui_process is not None and _gui_process.poll() is None:
            try:
                _gui_process.terminate()
            except OSError:
                pass

    @staticmethod
    def _call(function: str, args) -> None:
        sendDataSocket(json.dumps({"function": function, "args": args}))

    @staticmethod
    def setInit(state: bool):
        time.sleep(0.1)
        GUI._call("setInit", state)

    @staticmethod
    def setLoading(load):
        if load == 100:
            for _ in range(10):
                GUI._call("setLoading", int(load))
                time.sleep(0.1)
        else:
            GUI._call("setLoading", int(load))

    @staticmethod
    def displayRika(value):
        GUI._call("displayRika", value)

    @staticmethod
    def setTextToDisplay(value):
        GUI._call("setTextToDisplay", value)

    @staticmethod
    def textInput(value: bool):
        GUI._call("textInput", value)

    @staticmethod
    def getInput():
        global text_input_text
        tmp = text_input_text
        text_input_text = None
        return tmp

    @staticmethod
    def getTextInputState():
        return text_input_state
