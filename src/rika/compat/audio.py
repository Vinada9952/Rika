"""PyAudio : pyaudiowpatch (WASAPI loopback) sous Windows, PyAudio ailleurs.

pyaudiowpatch est un fork de PyAudio avec la même API ; seule la capture du son
système (loopback) est propre à Windows.
"""
import ctypes
import sys


def _silence_alsa_errors() -> None:
    """Coupe les messages « ALSA lib ... » que PortAudio affiche à chaque sondage des périphériques.

    Ils sont sans gravité (cartes absentes de la configuration) mais noient la console.
    """
    if not sys.platform.startswith("linux"):
        return
    try:
        handler_type = ctypes.CFUNCTYPE(None, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p)
        asound = ctypes.cdll.LoadLibrary("libasound.so.2")
        # la référence doit rester vivante, sinon le ramasse-miettes la libère
        _silence_alsa_errors.handler = handler_type(lambda *args: None)
        asound.snd_lib_error_set_handler(_silence_alsa_errors.handler)
    except (OSError, AttributeError):
        pass  # libasound absent : rien à faire taire


_silence_alsa_errors()

try:
    import pyaudiowpatch  # noqa: F401
except ImportError:  # Linux / macOS
    import pyaudio as pyaudiowpatch  # noqa: F401

__all__ = ["pyaudiowpatch"]
