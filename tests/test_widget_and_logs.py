import pytest

from rika import logs
from rika.tools import widget


@pytest.mark.parametrize("package", ["requests", "numpy==1.26.4", "pygame>=2.5", "uvicorn[standard]", "a_b-c.d"])
def test_valid_packages_are_accepted(package):
    assert widget._PACKAGE_RE.match(package)


@pytest.mark.parametrize("package", [
    "requests; rm -rf /", "--index-url=http://evil", "-r req.txt", "a && b", "pkg\nother",
    "$(whoami)", "pkg @ http://evil/x.whl", "../local", "",
])
def test_malicious_packages_are_rejected(package):
    assert not widget._PACKAGE_RE.match(package)


def test_install_dependencies_filters_and_never_uses_a_shell(monkeypatch):
    calls = []
    monkeypatch.setattr(widget.subprocess, "run", lambda argv, **kw: calls.append((argv, kw)))
    widget.install_dependencies("python", ["requests", "x; reboot", 5, "--user"] + ["ok"] * 20)
    assert calls[0][0] == ["python", "-m", "pip", "install", "requests"]
    assert all(isinstance(argv, list) and "shell" not in kw for argv, kw in calls)
    assert len(calls) <= widget.MAX_DEPENDENCIES
    widget.install_dependencies("python", "not a list")  # ne plante pas


def test_log_is_bounded(monkeypatch, tmp_path):
    monkeypatch.setattr(logs, "DEBUG_PATH", str(tmp_path) + "/")
    monkeypatch.setattr(logs, "MAX_LOG_ENTRIES", 5)
    monkeypatch.setattr(logs, "logs", [])
    for i in range(20):
        logs.log("m", i, "info")
    assert len(logs.logs) == 5
    assert logs.logs[-1]["info"] == 19
