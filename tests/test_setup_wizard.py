import json

from rika import setup_wizard
from rika.calibration import calibrate_call_names
from rika.jsonio import Json

REQUIRED_TOP_KEYS = {
    "assistant-name", "api", "call", "audio", "directories", "email", "server", "gui",
    "reset-protocol-name", "spotify-player",
}


def test_default_settings_have_every_key_the_code_reads():
    settings = setup_wizard.default_settings(api_key="k", user_name="n", user_email="e@x.fr")
    assert REQUIRED_TOP_KEYS <= settings.keys()
    json.dumps(settings)  # sérialisable
    assert settings["gui"]["communication-port"] == 6789
    assert settings["call"]["names"]


def test_apps_path_depends_on_platform():
    assert setup_wizard.apps_path_defaults("win32")["get-env"]
    linux = setup_wizard.apps_path_defaults("linux")
    assert "/usr/share/applications" in linux["normal"] and not linux["get-env"]
    assert "/Applications" in setup_wizard.apps_path_defaults("darwin")["normal"]


def test_create_data_files_never_overwrites(tmp_path):
    setup_wizard.create_data_files(tmp_path)
    contacts = tmp_path / "assets" / "contacts.json"
    Json.write([{"name": "Moi"}], str(contacts))
    written = setup_wizard.create_data_files(tmp_path)
    assert contacts not in written
    assert Json.read(str(contacts)) == [{"name": "Moi"}]
    setup_wizard.create_data_files(tmp_path, force=True)
    assert Json.read(str(contacts))[0]["name"] == "Exemple 1"


def test_non_interactive_setup_writes_private_settings(monkeypatch, tmp_path):
    monkeypatch.setenv("RIKA_HOME", str(tmp_path))
    code = setup_wizard.main(["--non-interactive", "--skip-tools", "--api-key", "abc", "--user-name", "Zoé"])
    assert code == 0
    settings = Json.read(str(tmp_path / "settings.json"))
    assert settings["api"]["api-key"] == "abc" and settings["email"]["user-email"]["name"] == "Zoé"
    # relancer sans --force conserve les réglages existants
    assert setup_wizard.main(["--non-interactive", "--skip-tools", "--api-key", "autre"]) == 0
    assert Json.read(str(tmp_path / "settings.json"))["api"]["api-key"] == "abc"


def test_calibration_ignores_errors_and_stops():
    answers = iter([-1, "Rika", "rika", -2, "Erika"] + ["rika"] * 10)
    names = calibrate_call_names(listener=lambda: next(answers), repetitions=3)
    assert names == ["rika", "erika"]


def test_calibration_gives_up_without_microphone():
    def broken():
        raise OSError("no mic")

    assert calibrate_call_names(listener=broken) == []
