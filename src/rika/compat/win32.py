"""Modules pywin32, ou substituts explicites hors Windows.

Le code historique utilise win32gui & co pour la transparence et le presse-papier.
Hors Windows ces fonctions sont inutilisables : on expose un objet qui échoue avec
un message clair au lieu de faire planter l'import de tout le programme.
"""
import sys

IS_WINDOWS = sys.platform.startswith("win")


class _WindowsOnly:
    def __init__(self, name: str):
        self._name = name

    def __getattr__(self, attr: str):
        raise OSError(f"{self._name}.{attr} est disponible uniquement sous Windows")


if IS_WINDOWS:
    import win32api
    import win32clipboard
    import win32con
    import win32gui
    import win32ui
else:
    win32api = _WindowsOnly("win32api")
    win32clipboard = _WindowsOnly("win32clipboard")
    win32con = _WindowsOnly("win32con")
    win32gui = _WindowsOnly("win32gui")
    win32ui = _WindowsOnly("win32ui")

__all__ = ["IS_WINDOWS", "win32api", "win32clipboard", "win32con", "win32gui", "win32ui"]
