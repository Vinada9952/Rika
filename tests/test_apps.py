from rika.system.apps import parse_desktop_entry

FIREFOX = """[Desktop Entry]
Type=Application
Name=Firefox
Exec=/usr/lib/firefox/firefox %u
"""


def test_parses_command_and_drops_field_codes():
    assert parse_desktop_entry(FIREFOX) == {"name": "Firefox", "path": "/usr/lib/firefox/firefox", "args": []}


def test_keeps_real_arguments_and_env_prefix():
    text = "[Desktop Entry]\nType=Application\nName=Edit\nExec=env GDK_BACKEND=x11 edit --new-window %F\n"
    assert parse_desktop_entry(text) == {"name": "Edit", "path": "edit", "args": ["--new-window"]}


def test_ignores_hidden_and_incomplete_entries():
    assert parse_desktop_entry("[Desktop Entry]\nType=Application\nName=X\nExec=x\nNoDisplay=true\n") is None
    assert parse_desktop_entry("[Desktop Entry]\nType=Link\nName=X\nExec=x\n") is None
    assert parse_desktop_entry("[Desktop Entry]\nType=Application\nName=X\n") is None
    assert parse_desktop_entry("") is None


def test_ignores_actions_sections():
    text = FIREFOX + "\n[Desktop Action new]\nName=Autre\nExec=other\n"
    assert parse_desktop_entry(text)["name"] == "Firefox"
