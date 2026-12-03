import os

import pytest

from rika import paths
from rika.tools import files


@pytest.fixture()
def downloads(tmp_path, monkeypatch):
    monkeypatch.setattr(paths, "downloads_dir", lambda: tmp_path)
    monkeypatch.setattr(files, "open_with_default_app", lambda path: None)
    return tmp_path


@pytest.mark.parametrize("name", ["../secret.txt", "..\\secret.txt", "/etc/passwd", "a/b.txt", "", "  ", "..", ".", "x\x00.txt"])
def test_unsafe_names_are_rejected(downloads, name):
    with pytest.raises(files.UnsafePathError):
        files.safe_download_path(name)


def test_symlink_escaping_directory_is_rejected(downloads, tmp_path_factory):
    outside = tmp_path_factory.mktemp("outside") / "secret.txt"
    outside.write_text("secret")
    try:
        os.symlink(outside, downloads / "link.txt")
    except (OSError, NotImplementedError):
        pytest.skip("liens symboliques indisponibles")
    with pytest.raises(files.UnsafePathError):
        files.safe_download_path("link.txt")
    assert files.getFileContent("link.txt")[0] == "Nom de fichier non autorisé"


def test_traversal_cannot_read_or_write_outside(downloads):
    assert files.getFileContent("../x.txt")[0] == "Nom de fichier non autorisé"
    assert files.modifyFileContent("../x.txt", "data")[1] is True
    assert files.saveFile("../x.txt", "data")[1] is True
    assert not (downloads.parent / "x.txt").exists()


def test_extension_is_checked(downloads):
    assert files.saveFile("tool.exe", "x") == ("Extension de fichier non autorisée", True)
    assert files.getFileContent("tool.exe")[1] is True


def test_save_read_modify_cycle(downloads):
    assert files.saveFile("note.txt", "hello") == ("Le fichier note.txt a bien été créé", False)
    assert files.getFileContent("note.txt") == ("hello", True)
    assert files.saveFile("note.txt", "again") == ("Le fichier note.txt existe déjà", True)
    assert files.modifyFileContent("note.txt", "bye")[1] is False
    assert (downloads / "note.txt").read_text(encoding="utf-8") == "bye"


def test_file_list_filters_extensions(downloads):
    (downloads / "a.txt").write_text("x")
    (downloads / "b.exe").write_text("x")
    (downloads / "c.PY").write_text("x")
    names, _ = files.getFileList()
    assert names == ["a.txt", "c.PY"]


def test_oversized_read_and_write_are_refused(downloads, monkeypatch):
    monkeypatch.setattr(files, "MAX_READ_BYTES", 10)
    (downloads / "big.txt").write_text("x" * 50)
    assert files.getFileContent("big.txt")[0] == "Fichier trop volumineux pour être lu"
    monkeypatch.setattr(files, "MAX_WRITE_CHARS", 5)
    assert files.saveFile("new.txt", "123456") == ("Contenu trop volumineux", True)
