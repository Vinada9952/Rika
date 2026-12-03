"""Overlay Qt de Rika (`rika gui`) : avatar animé, texte affiché et saisie clavier."""
import sys

from rika import paths
from rika.jsonio import Json


def run() -> int:
    from PySide6.QtWidgets import QApplication

    from rika.ui.overlay.client import Client, connect_to_rika
    from rika.ui.overlay.window import OverlayWindow

    settings = Json.read(str(paths.settings_path()))
    app = QApplication.instance() or QApplication(sys.argv[:1])
    app.setQuitOnLastWindowClosed(False)  # l'overlay ne se ferme que sur ordre du cœur
    window = OverlayWindow(settings)
    window.api.quit_requested.connect(app.quit)

    connection = connect_to_rika(settings["gui"]["communication-port"])
    client = Client(connection, window.api)
    window.send = client.send
    client.start()
    window.show()
    client.send({"variable": "gui_ready", "value": True})

    code = app.exec()
    window.text_input.stop()
    client.stop()
    return code
