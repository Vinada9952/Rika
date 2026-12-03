import os
import stat

import pytest

from rika.ui import protocol as gui_protocol
from rika.ui.protocol import LineBuffer


def test_line_buffer_reassembles_split_messages():
    buffer = LineBuffer()
    assert buffer.feed(b'{"a": 1') == []
    assert buffer.feed(b'}\n{"b": 2}\n') == ['{"a": 1}', '{"b": 2}']


def test_line_buffer_skips_blank_lines():
    assert LineBuffer().feed(b"\n\nx\n\n") == ["x"]


def test_line_buffer_rejects_unbounded_line():
    with pytest.raises(ValueError):
        LineBuffer(max_bytes=16).feed(b"x" * 100)


def test_encode_is_one_line():
    data = gui_protocol.encode({"text": "a\nb"})
    assert data.endswith(b"\n") and data.count(b"\n") == 1
    assert gui_protocol.encode("raw\nline") == b"rawline\n"


def test_token_roundtrip_and_comparison():
    token = gui_protocol.create_token()
    assert gui_protocol.read_token() == token
    assert gui_protocol.token_matches(token, token)
    assert not gui_protocol.token_matches(token, "wrong")
    assert not gui_protocol.token_matches(token, None)
    assert not gui_protocol.token_matches("", "")


@pytest.mark.skipif(os.name != "posix", reason="permissions POSIX")
def test_token_file_is_private():
    gui_protocol.create_token()
    assert stat.S_IMODE(gui_protocol.token_file().stat().st_mode) == 0o600


def test_server_only_listens_locally():
    assert gui_protocol.HOST == "127.0.0.1"
