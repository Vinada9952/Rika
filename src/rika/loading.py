"""Barre de progression du démarrage (console + écran de chargement de l'interface)."""
from rika.ui.bridge import GUI

_total = 1
_done = 0


def start(total: int) -> None:
    """Initialise la progression avec le nombre d'étapes prévues."""
    global _total, _done
    _total = max(1, total)
    _done = 0


def step() -> None:
    """Avance d'une étape et met à jour la console et l'interface."""
    global _done
    _done = min(_done + 1, _total)
    percentage = _done * 100 / _total
    bar = "[" + "#" * int(percentage) + "." * (100 - int(percentage)) + "]"
    GUI.setLoading(percentage)
    print(bar, f"{_done}/{_total}", end="\r")
    if _done == _total:
        print("\n")
        GUI.setInit(False)
