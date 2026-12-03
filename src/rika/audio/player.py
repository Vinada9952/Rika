"""Lecteur audio du cœur de Rika : pilote le processus `rika audio` (Qt Multimedia)."""
import json
import os
import subprocess
import threading
import time

from rika import paths

WAIT_TIMEOUT = 300.0  # secondes : évite un blocage éternel si le lecteur ne répond plus


class AudioPlayer:
    def __init__(self):
        self._process = None
        self._lock = threading.Lock()
        self._busy = threading.Event()
        self._failed = False  # le serveur plante au démarrage : on n'insiste pas

    # ── processus ───────────────────────────────────────────────────────────
    def start(self) -> bool:
        """Démarre le processus de lecture (rien à faire s'il tourne déjà)."""
        with self._lock:
            if self._failed:
                return False
            if self._process is not None and self._process.poll() is None:
                return True
            try:
                self._process = subprocess.Popen(
                    paths.self_command("audio"), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                    text=True, encoding="utf-8", bufsize=1,
                )
            except OSError as error:
                print(f"Lecteur audio indisponible : {error}")
                self._process = None
                return False
            threading.Thread(target=self._read_events, args=(self._process,), daemon=True, name="RIKA-AUDIO-EVENTS").start()
            return True

    def _read_events(self, process) -> None:
        answered = False
        for line in process.stdout:
            try:
                event = json.loads(line)
            except ValueError:
                continue  # sortie parasite d'une bibliothèque
            answered = True
            if event.get("event") == "idle":
                self._busy.clear()
            elif event.get("event") == "error":
                print(f"Erreur audio : {event.get('message')}")
        self._busy.clear()  # le processus s'est arrêté
        if not answered and process.wait() != 0:
            self._failed = True
            print("Lecteur audio indisponible (voir l'erreur ci-dessus). "
                  "Si PySide6.QtMultimedia est introuvable, lancez : uv sync")

    def _send(self, command: dict) -> bool:
        if not self.start():
            return False
        try:
            self._process.stdin.write(json.dumps(command) + "\n")
            self._process.stdin.flush()
            return True
        except (OSError, ValueError):
            return False

    # ── lecture ─────────────────────────────────────────────────────────────
    def play(self, path: str, volume: float) -> None:
        """Lance la lecture d'un fichier (mp3, wav...) ; lève OSError si impossible."""
        if not os.path.isfile(path):
            raise OSError(f"fichier audio introuvable : {path}")
        self._busy.set()
        if not self._send({"cmd": "play", "path": os.path.abspath(path), "volume": volume}):
            self._busy.clear()
            raise OSError("lecteur audio indisponible")

    def stop(self) -> None:
        self._send({"cmd": "stop"})

    @property
    def busy(self) -> bool:
        return self._busy.is_set()

    def wait_until_idle(self, timeout: float = WAIT_TIMEOUT) -> None:
        deadline = time.monotonic() + timeout
        while self._busy.is_set() and time.monotonic() < deadline:
            time.sleep(0.1)

    def close(self) -> None:
        if self._process is not None and self._process.poll() is None:
            self._send({"cmd": "quit"})
            try:
                self._process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self._process.kill()


player = AudioPlayer()
