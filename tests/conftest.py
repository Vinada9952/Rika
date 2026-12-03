"""Prépare un dossier de données temporaire AVANT l'import de rika.config (qui lit settings.json)."""
import os
import sys
import tempfile
import types
from pathlib import Path

_HOME = Path(tempfile.mkdtemp(prefix="rika-tests-"))
os.environ["RIKA_HOME"] = str(_HOME)
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

# bibliothèques système parfois absentes des machines de test (portaudio)
for _name in ("pyaudio",):
    try:
        __import__(_name)
    except ImportError:
        sys.modules[_name] = types.ModuleType(_name)
_pyaudio = sys.modules["pyaudio"]
if not hasattr(_pyaudio, "PyAudio"):
    _pyaudio.PyAudio = type("PyAudio", (), {})
    _pyaudio.paComplete, _pyaudio.paContinue, _pyaudio.paInt16 = 0, 1, 8

from rika import setup_wizard  # noqa: E402
from rika.jsonio import Json  # noqa: E402

setup_wizard.create_data_files(_HOME)
Json.write(
    setup_wizard.default_settings(api_key="test-key", user_name="Testeur", user_email="test@example.com"),
    str(_HOME / "settings.json"),
    private=True,
)
