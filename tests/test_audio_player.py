import json
import sys
import textwrap
import time

import pytest

from rika import paths
from rika.audio.player import AudioPlayer

FAKE_SERVER = textwrap.dedent('''
    import json, sys
    for line in sys.stdin:
        cmd = json.loads(line)
        if cmd["cmd"] == "play":
            print(json.dumps({"event": "playing", "path": cmd["path"], "volume": cmd["volume"]}), flush=True)
            if cmd["path"].endswith("short.wav"):
                print("bruit parasite", flush=True)
                print(json.dumps({"event": "idle"}), flush=True)
        elif cmd["cmd"] in ("stop", "quit"):
            print(json.dumps({"event": "idle"}), flush=True)
            if cmd["cmd"] == "quit":
                break
''')


@pytest.fixture()
def player(tmp_path, monkeypatch):
    script = tmp_path / "fake_server.py"
    script.write_text(FAKE_SERVER, encoding="utf-8")
    monkeypatch.setattr(paths, "self_command", lambda *args: [sys.executable, str(script)])
    instance = AudioPlayer()
    yield instance
    instance.close()


def test_play_marks_busy_until_idle_event(player, tmp_path):
    sound = tmp_path / "short.wav"
    sound.write_bytes(b"x")
    player.play(str(sound), 0.5)
    player.wait_until_idle(timeout=5)
    assert not player.busy  # « idle » reçu malgré la ligne parasite


def test_busy_stays_until_stopped(player, tmp_path):
    sound = tmp_path / "long.mp3"
    sound.write_bytes(b"x")
    player.play(str(sound), 1)
    time.sleep(0.5)
    assert player.busy
    player.stop()
    player.wait_until_idle(timeout=5)
    assert not player.busy


def test_missing_file_is_refused(player, tmp_path):
    with pytest.raises(OSError):
        player.play(str(tmp_path / "absent.mp3"), 1)
    assert not player.busy


def test_wait_is_bounded(player, tmp_path):
    sound = tmp_path / "never_ends.mp3"
    sound.write_bytes(b"x")
    player.play(str(sound), 1)
    start = time.monotonic()
    player.wait_until_idle(timeout=0.5)
    assert 0.4 < time.monotonic() - start < 3 and player.busy


def test_unavailable_process_is_reported(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "self_command", lambda *args: ["/nonexistent/binary"])
    instance = AudioPlayer()
    assert instance.start() is False
    sound = tmp_path / "a.mp3"
    sound.write_bytes(b"x")
    with pytest.raises(OSError):
        instance.play(str(sound), 1)
    assert not instance.busy


def test_real_qt_server_answers_and_quits(tmp_path):
    """Le vrai serveur Qt Multimedia démarre, traite une lecture et s'arrête sur `quit`."""
    pytest.importorskip("PySide6.QtMultimedia", exc_type=ImportError)
    import os
    import subprocess

    env = {**os.environ, "QT_QPA_PLATFORM": "offscreen", "RIKA_HOME": os.environ["RIKA_HOME"]}
    process = subprocess.Popen(paths.self_command("audio"), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL, text=True, env=env)
    try:
        sound = paths.assets_dir() / "default" / "irinairinafomicheva-start-13691.mp3"
        process.stdin.write(json.dumps({"cmd": "play", "path": str(sound), "volume": 0.2}) + "\n")
        process.stdin.write(json.dumps({"cmd": "stop"}) + "\n")
        process.stdin.write(json.dumps({"cmd": "quit"}) + "\n")
        process.stdin.flush()
        out, _ = process.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        process.kill()
        pytest.fail("le serveur audio ne s'est pas arrêté")
    events = [json.loads(line)["event"] for line in out.splitlines() if line.startswith("{")]
    assert "idle" in events and process.returncode == 0


def test_crashing_server_is_not_restarted_in_a_loop(tmp_path, monkeypatch):
    crash = tmp_path / "crash.py"
    crash.write_text("import sys\nsys.exit(3)\n", encoding="utf-8")
    starts = []

    def command(*args):
        starts.append(1)
        return [sys.executable, str(crash)]

    monkeypatch.setattr(paths, "self_command", command)
    sound = tmp_path / "a.mp3"
    sound.write_bytes(b"x")
    instance = AudioPlayer()
    for _ in range(4):
        try:
            instance.play(str(sound), 1)
        except OSError:
            pass
        time.sleep(0.5)
    assert len(starts) == 1 and instance._failed
    assert not instance.busy
