"""Saisie de texte de l'overlay.

L'overlay ne prend jamais le focus (il laisse passer les clics et les touches) : les
frappes sont donc captées globalement avec pynput, et bloquées pour les autres
applications tant que la saisie est affichée. Le collage (Ctrl+V) est demandé au thread
Qt, seul autorisé à lire le presse-papiers.
"""
try:
    from pynput import keyboard
except ImportError:  # pas de serveur X / session Wayland : saisie globale indisponible
    keyboard = None

ACCENTS = {
    "^e": "ê", "`u": "ù", "¨i": "ï", "¨e": "ë", "¨a": "ä", "~n": "ñ",
    "^a": "â", "^i": "î", "^o": "ô", "^u": "û", "`a": "à",
}
# correspondance Maj + touche quand la saisie bloque le clavier (suppress=True)
SHIFT_MAP = {
    "1": "!", "2": "@", "3": "#", "4": "$", "5": "%", "6": "?", "7": "&", "8": "*",
    "9": "( ", "0": " )", "-": "_", "=": "+", "/": "\\", ";": ":", ".": '"', ",": "'",
}
SHIFT_KEYS = (keyboard.Key.shift, keyboard.Key.shift_r) if keyboard else ()
CTRL_KEYS = (keyboard.Key.ctrl, keyboard.Key.ctrl_l, keyboard.Key.ctrl_r) if keyboard else ()
MAX_INPUT_CHARS = 10_000


class TextInput:
    def __init__(self):
        self.submitted_text = ""
        self.input_text = ""
        self.visible = False
        self.state = "hidden"
        self.paste_requested = False
        self._listener = None
        self._start_listener(suppress=False)

    # ── clavier global ──────────────────────────────────────────────────────
    def _start_listener(self, suppress: bool) -> None:
        if keyboard is None:
            return  # saisie clavier indisponible sur cette session
        shift = [False]
        ctrl = [False]

        def append(text: str) -> None:
            if len(self.input_text) + len(text) <= MAX_INPUT_CHARS:
                self.input_text += text

        def on_press(key):
            if not self.visible:
                return
            if key in SHIFT_KEYS:
                shift[0] = True
                return
            if key in CTRL_KEYS:
                ctrl[0] = True
                return
            if key == keyboard.Key.backspace:
                self.input_text = self.input_text[:-1]
            elif key == keyboard.Key.enter:
                if shift[0]:
                    append("\n")
                else:
                    self.submitted_text, self.input_text = self.input_text, ""
            elif key == keyboard.Key.space:
                append(" ")
            else:
                char = getattr(key, "char", None)
                if not char:
                    return
                if ctrl[0] and char.lower() == "v":
                    self.paste_requested = True
                    return
                append(SHIFT_MAP.get(char, char.upper()) if shift[0] and suppress else char)

        def on_release(key):
            if key in SHIFT_KEYS:
                shift[0] = False
            if key in CTRL_KEYS:
                ctrl[0] = False

        self.stop()
        self._listener = keyboard.Listener(on_press=on_press, on_release=on_release, suppress=suppress)
        self._listener.start()

    def stop(self) -> None:
        if self._listener is not None and self._listener.is_alive():
            self._listener.stop()

    # ── état ────────────────────────────────────────────────────────────────
    def set_visible(self, value: bool) -> None:
        if value and self.state == "hidden":
            self.state, self.visible, self.input_text = "idle", True, ""
            self._start_listener(suppress=True)
        elif not value and self.state == "idle":
            self.state, self.visible = "hidden", False
            self._start_listener(suppress=False)

    def paste(self, clipboard_text) -> None:
        """Ajoute le texte du presse-papiers (appelé depuis le thread Qt)."""
        self.paste_requested = False
        if isinstance(clipboard_text, str) and clipboard_text:
            room = MAX_INPUT_CHARS - len(self.input_text)
            self.input_text += clipboard_text[:max(0, room)]

    def apply_accents(self) -> None:
        for raw, accent in ACCENTS.items():
            self.input_text = self.input_text.replace(raw, accent)
            self.submitted_text = self.submitted_text.replace(raw, accent)

    def get_text(self):
        """Texte validé depuis le dernier appel (une seule fois), ou None."""
        if self.submitted_text == "":
            return None
        text, self.submitted_text = self.submitted_text, ""
        return text
