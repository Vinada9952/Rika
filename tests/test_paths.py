from pathlib import Path

from rika import paths


def test_home_dir_uses_environment(monkeypatch, tmp_path):
    monkeypatch.setenv("RIKA_HOME", str(tmp_path))
    assert paths.home_dir() == tmp_path.resolve()


def test_user_data_resolves_into_home(monkeypatch, tmp_path):
    monkeypatch.setenv("RIKA_HOME", str(tmp_path))
    assert paths.resolve("./cache/x.json") == tmp_path.resolve() / "cache" / "x.json"


def test_bundled_assets_resolve_into_assets_dir(monkeypatch, tmp_path):
    monkeypatch.setenv("RIKA_HOME", str(tmp_path))
    assert paths.resolve("./assets/default/s.mp3") == paths.assets_dir() / "default" / "s.mp3"
    assert paths.resolve("./assets/gui/f.otf") == paths.assets_dir() / "gui" / "f.otf"
    # les autres sous-dossiers d'assets restent des données utilisateur
    assert paths.resolve("./assets/contacts.json") == tmp_path.resolve() / "assets" / "contacts.json"


def test_absolute_path_is_unchanged(tmp_path):
    assert paths.resolve(str(tmp_path / "f")) == tmp_path / "f"


def test_resolve_str_keeps_trailing_slash(monkeypatch, tmp_path):
    monkeypatch.setenv("RIKA_HOME", str(tmp_path))
    assert paths.resolve_str("./cache/").endswith("/cache/")
    assert not paths.resolve_str("./cache/a.json").endswith("/")


def test_assets_dir_exists_in_repository():
    assert (paths.assets_dir() / "default").is_dir()


def test_self_command_not_compiled():
    command = paths.self_command("gui")
    assert command[-1] == "gui"
    assert Path(command[0]).name.startswith("python")
    assert Path(command[1]).name == "Rika.py" and Path(command[1]).is_file()
