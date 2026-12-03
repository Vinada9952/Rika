import json

from rika.ui import bridge as gui_bridge


def send(payload):
    gui_bridge._handle_incoming(payload if isinstance(payload, str) else json.dumps(payload))


def test_accepts_known_variables():
    send({"variable": "text_input_text", "value": "bonjour"})
    assert gui_bridge.GUI.getInput() == "bonjour"
    assert gui_bridge.GUI.getInput() is None  # lu une seule fois
    send({"variable": "text_input_state", "value": "visible"})
    assert gui_bridge.GUI.getTextInputState() == "visible"
    send({"variable": "gui_ready", "value": True})
    assert gui_bridge.gui_ready is True


def test_ignores_unknown_variables_and_wrong_types():
    gui_bridge.text_input_text = None
    send({"variable": "AUDIO", "value": False})
    send({"variable": "text_input_text", "value": 123})
    send({"variable": "gui_ready", "value": "yes"})
    assert gui_bridge.GUI.getInput() is None


def test_ignores_garbage():
    for garbage in ("not json", "[1, 2]", "42", '{"value": 1}'):
        send(garbage)


def test_long_text_is_truncated():
    send({"variable": "text_input_text", "value": "x" * 50_000})
    assert len(gui_bridge.GUI.getInput()) == gui_bridge._MAX_TEXT_LENGTH


def test_send_without_gui_is_ignored():
    gui_bridge._running.clear()
    gui_bridge.sendDataSocket("x")
    assert gui_bridge._send_queue.empty()
