"""Logique de l'overlay sans fenêtre : protocole d'appel, animations, saisie."""
import pytest

from rika.ui.overlay.client import VALIDATORS, dispatch


class FakeApi:
    def __init__(self):
        self.calls = []

    def quitGUI(self):
        self.calls.append(("quitGUI",))

    def setInit(self, value):
        self.calls.append(("setInit", value))

    def setLoading(self, value):
        self.calls.append(("setLoading", value))

    def displayRika(self, value):
        self.calls.append(("displayRika", value))

    def setTextToDisplay(self, value):
        self.calls.append(("setTextToDisplay", value))

    def textInput(self, value):
        self.calls.append(("textInput", value))

    def secret(self):  # ne doit jamais être appelable depuis le réseau
        self.calls.append(("secret",))


def test_dispatch_calls_known_functions():
    api = FakeApi()
    assert dispatch({"function": "setInit", "args": True}, api)
    assert dispatch({"function": "setLoading", "args": 42.5}, api)
    assert dispatch({"function": "setTextToDisplay", "args": "salut"}, api)
    assert dispatch({"function": "setTextToDisplay", "args": -1}, api)
    assert dispatch({"function": "quitGUI", "args": None}, api)
    assert api.calls == [("setInit", True), ("setLoading", 42.5), ("setTextToDisplay", "salut"),
                         ("setTextToDisplay", -1), ("quitGUI",)]


@pytest.mark.parametrize("message", [
    {"function": "secret", "args": None},
    {"function": "__class__", "args": None},
    {"function": "setInit", "args": "oui"},
    {"function": "setLoading", "args": True},
    {"function": "setTextToDisplay", "args": 12},
    {"function": "quitGUI", "args": 1},
    {"args": True},
    {},
])
def test_dispatch_rejects_unknown_or_badly_typed_calls(message):
    api = FakeApi()
    assert not dispatch(message, api)
    assert api.calls == []


def test_every_validator_has_a_matching_api_method():
    assert all(hasattr(FakeApi, name) for name in VALIDATORS)


def test_text_input_state_machine_and_accents():
    from rika.ui.overlay.textinput import MAX_INPUT_CHARS, TextInput

    box = TextInput()
    try:
        assert box.state == "hidden" and box.get_text() is None
        box.set_visible(True)
        assert box.state == "idle" and box.visible
        box.input_text = "caf^e `a"
        box.apply_accents()
        assert box.input_text == "cafê à"
        box.submitted_text = "voilà"
        assert box.get_text() == "voilà" and box.get_text() is None
        box.paste("x" * (MAX_INPUT_CHARS * 2))
        assert len(box.input_text) == MAX_INPUT_CHARS
        box.paste(None)
        box.set_visible(False)
        assert box.state == "hidden"
    finally:
        box.stop()


def test_loading_bar_follows_target_then_retracts():
    pytest.importorskip("PySide6.QtGui", exc_type=ImportError)
    from rika.ui.overlay.sprites import LoadingBar

    bar = LoadingBar(1000, (0, 0), 1920, (3, 232, 252))
    for _ in range(60):
        bar.update(100, True)
    assert bar.current_percent == pytest.approx(100, abs=0.5)
    for _ in range(60):
        bar.update(100, False)
    assert bar.current_percent == pytest.approx(0, abs=0.5)


def test_rika_sprite_moves_toward_target_only_when_ready():
    pytest.importorskip("PySide6.QtGui", exc_type=ImportError)
    from PySide6.QtGui import QImage

    from rika.ui.overlay.sprites import Rika

    frames = [QImage(4, 4, QImage.Format_RGBA8888) for _ in range(30)]
    rika = Rika(frames, 1000, 800)
    rika.set_pos((10.0, 20.0))
    rika.set_size(100.0, 100.0)
    start = rika.current_pos
    rika.update(33, ready=False, display=True)
    assert rika.current_pos == start
    for _ in range(100):
        rika.update(33, ready=True, display=False)
    assert rika.current_pos[0] == pytest.approx(10.0, abs=0.5)
    assert rika.current_size[0] == pytest.approx(100.0, abs=0.5)
