import pytest

from rika.compat import hotkeys
from rika.compat.process import split_command


@pytest.mark.parametrize("combo, expected", [
    ("ctrl+alt+r", "<ctrl>+<alt>+r"),
    ("Ctrl + Shift + F5", "<ctrl>+<shift>+<f5>"),
    ("win+space", "<cmd>+<space>"),
    ("r", "r"),
])
def test_to_pynput(combo, expected):
    assert hotkeys.to_pynput(combo) == expected


def test_to_pynput_rejects_empty():
    with pytest.raises(ValueError):
        hotkeys.to_pynput("  ")


def test_split_command_pipe_convention():
    assert split_command("notepad|C:/a b.txt") == ["notepad", "C:/a b.txt"]


def test_split_command_shell_like():
    assert split_command('curl "ASCII.live/rick"') == ["curl", "ASCII.live/rick"]


def test_split_command_never_uses_a_shell_string():
    # un ';' reste un simple argument : aucune interprétation par un shell
    assert split_command("echo hi;rm") == ["echo", "hi;rm"]
