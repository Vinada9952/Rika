"""Raccourcis clavier globaux : `keyboard` sous Windows, `pynput` ailleurs.

La bibliothèque `keyboard` exige les droits root sous Linux, d'où le repli sur pynput.
"""
import sys

IS_WINDOWS = sys.platform.startswith("win")

_MODIFIERS = {
    "ctrl": "<ctrl>", "control": "<ctrl>", "alt": "<alt>", "shift": "<shift>",
    "win": "<cmd>", "windows": "<cmd>", "super": "<cmd>", "cmd": "<cmd>",
}

_listeners = []


def to_pynput(combo: str) -> str:
    """Convertit 'ctrl+alt+r' en '<ctrl>+<alt>+r' (format pynput)."""
    parts = [p.strip().lower() for p in combo.split("+") if p.strip()]
    if not parts:
        raise ValueError("raccourci clavier vide")
    out = []
    for part in parts:
        if part in _MODIFIERS:
            out.append(_MODIFIERS[part])
        elif len(part) == 1:
            out.append(part)
        else:
            out.append(f"<{part}>")  # touches nommées : f5, space, enter...
    return "+".join(out)


def add_hotkey(combo: str, callback) -> None:
    """Enregistre un raccourci global qui appelle `callback`."""
    if IS_WINDOWS:
        import keyboard
        keyboard.add_hotkey(combo, callback)
        return
    from pynput import keyboard as pynput_keyboard
    listener = pynput_keyboard.GlobalHotKeys({to_pynput(combo): callback})
    listener.daemon = True
    listener.start()
    _listeners.append(listener)  # garde une référence pour éviter le ramasse-miettes
