"""Serveur de lecture audio Qt (`rika audio`).

Lit des commandes JSON (une par ligne) sur l'entrée standard et répond par des événements
JSON sur la sortie standard. Qt Multimedia exige une boucle d'événements : elle vit dans ce
processus dédié, ce qui garde le cœur de Rika sans Qt.

Commandes : {"cmd": "play", "path": "...", "volume": 0.0-1.0}, {"cmd": "stop"}, {"cmd": "quit"}
Événements : {"event": "playing"}, {"event": "idle"}, {"event": "error", "message": "..."}
"""
import json
import sys
import threading


def _emit(event: dict) -> None:
    print(json.dumps(event), flush=True)


def main() -> int:
    from PySide6.QtCore import QCoreApplication, QObject, QUrl, Signal, Slot
    from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer

    class Server(QObject):
        command = Signal(str)  # émis depuis le thread de lecture de stdin

        def __init__(self):
            super().__init__()
            self.player = QMediaPlayer()
            self.output = QAudioOutput()
            self.player.setAudioOutput(self.output)
            self.player.mediaStatusChanged.connect(self._status_changed)
            self.player.playbackStateChanged.connect(self._state_changed)
            self.player.errorOccurred.connect(self._error)
            self.command.connect(self._handle)

        def _release(self) -> None:
            """Libère le fichier (sous Windows, un fichier lu ne peut pas être réécrit)."""
            self.player.stop()
            self.player.setSource(QUrl())

        def _status_changed(self, status) -> None:
            if status in (QMediaPlayer.MediaStatus.EndOfMedia, QMediaPlayer.MediaStatus.InvalidMedia):
                self._release()
                _emit({"event": "idle"})

        def _state_changed(self, state) -> None:
            if state == QMediaPlayer.PlaybackState.PlayingState:
                _emit({"event": "playing"})

        def _error(self, _error, message) -> None:
            _emit({"event": "error", "message": message})
            _emit({"event": "idle"})

        @Slot(str)
        def _handle(self, line: str) -> None:
            try:
                message = json.loads(line)
                name = message["cmd"]
            except (ValueError, KeyError, TypeError):
                return
            if name == "play":
                path, volume = message.get("path"), message.get("volume", 1.0)
                if not isinstance(path, str) or not isinstance(volume, (int, float)):
                    return
                self._release()
                self.output.setVolume(max(0.0, min(1.0, float(volume))))
                self.player.setSource(QUrl.fromLocalFile(path))
                self.player.play()
            elif name == "stop":
                self._release()
                _emit({"event": "idle"})
            elif name == "quit":
                self._release()
                QCoreApplication.quit()

    app = QCoreApplication(sys.argv[:1])
    server = Server()

    def read_stdin() -> None:
        for line in sys.stdin:
            server.command.emit(line)
        server.command.emit('{"cmd": "quit"}')  # le cœur est parti : on s'arrête aussi

    threading.Thread(target=read_stdin, daemon=True, name="RIKA-AUDIO-STDIN").start()
    return app.exec()
