import json
import os
import stat

import pytest

from rika.jsonio import Json


def test_roundtrip(tmp_path):
    target = tmp_path / "a" / "data.json"
    Json.write({"a": [1, 2], "é": "ü"}, str(target))
    assert Json.read(str(target)) == {"a": [1, 2], "é": "ü"}


def test_write_is_atomic_and_leaves_no_temp_file(tmp_path):
    target = tmp_path / "data.json"
    Json.write({"v": 1}, str(target))
    Json.write({"v": 2}, str(target))
    assert json.loads(target.read_text(encoding="utf-8")) == {"v": 2}
    assert [p.name for p in tmp_path.iterdir()] == ["data.json"]


def test_failed_write_keeps_previous_file(tmp_path):
    target = tmp_path / "data.json"
    Json.write({"v": 1}, str(target))

    class Boom:
        def __repr__(self):
            raise RuntimeError("boom")

    with pytest.raises(RuntimeError):
        Json.write({"x": Boom()}, str(target))
    assert Json.read(str(target)) == {"v": 1}
    assert [p.name for p in tmp_path.iterdir()] == ["data.json"]


@pytest.mark.skipif(os.name != "posix", reason="permissions POSIX")
def test_private_file_is_owner_only(tmp_path):
    target = tmp_path / "settings.json"
    Json.write({"k": "secret"}, str(target), private=True)
    assert stat.S_IMODE(target.stat().st_mode) == 0o600
