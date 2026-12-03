import json
import subprocess

from rika.tools import charts


class FakeProcess:
    def __init__(self):
        self.written = ""
        self.stdin = self

    def write(self, text):
        self.written += text

    def close(self):
        pass


def test_chart_is_sent_to_a_dedicated_process(monkeypatch):
    fake = FakeProcess()
    seen = {}

    def popen(command, **kwargs):
        seen["command"], seen["kwargs"] = command, kwargs
        return fake

    monkeypatch.setattr(subprocess, "Popen", popen)
    message, error = charts.createChart("pieChart", "Fruits", {"a": 1, "b": 2}, "", "")
    assert not error and "pieChart" in message
    assert seen["command"][-1] == "chart" and seen["kwargs"]["stdin"] == subprocess.PIPE
    payload = json.loads(fake.written)
    assert payload["kind"] == "pieChart" and payload["data"] == {"a": 1, "b": 2} and len(payload["theme"]) == 3


def test_invalid_chart_is_refused_without_starting_a_process(monkeypatch):
    monkeypatch.setattr(subprocess, "Popen", lambda *a, **k: (_ for _ in ()).throw(AssertionError("lancé")))
    assert charts.createChart("pieChart", "x", {"a": 0}, "", "")[1] is True
    assert charts.createChart("lineChart", "x", {}, "", "")[1] is True
    message, error = charts.createChart("donut", "x", {"a": 1}, "", "")
    assert error and "donut" in message
