"""Diagrammes Qt : `rika chart` lit un JSON sur l'entrée standard et affiche la fenêtre."""
import json
import sys

from rika.ui.charts.model import validate_chart_data


def run(payload: dict) -> int:
    """Affiche un diagramme et attend sa fermeture. `payload` : kind, title, data, x_title, y_title, theme."""
    from PySide6.QtWidgets import QApplication

    from rika.ui.charts.charts import build_chart
    from rika.ui.charts.window import ChartWindow

    validate_chart_data(payload["kind"], payload["data"])
    app = QApplication.instance() or QApplication(sys.argv[:1])
    chart = build_chart(
        payload["kind"], payload["title"], payload["data"],
        payload.get("x_title", ""), payload.get("y_title", ""), payload.get("theme", [3, 232, 252]),
    )
    window = ChartWindow(payload["title"], chart)
    window.show()
    window.activateWindow()
    return app.exec()


def main() -> int:
    """Point d'entrée de `rika chart` (JSON sur stdin)."""
    try:
        payload = json.load(sys.stdin)
        return run(payload)
    except (ValueError, KeyError, TypeError) as error:
        print(f"Diagramme invalide : {error}", file=sys.stderr)
        return 2
