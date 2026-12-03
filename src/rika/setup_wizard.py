"""Installation et initialisation de Rika (`rika setup`).

Crée les dossiers et fichiers de base dans le dossier utilisateur, vérifie les outils
externes (ffmpeg, OmniRoute) puis génère settings.json. Les fichiers déjà présents ne sont
jamais écrasés sans --force.
"""
import argparse
import shutil
import subprocess
import sys

from rika import paths
from rika.calibration import calibrate_call_names
from rika.jsonio import Json
from rika.mailconfig import NO_EMAIL

DEFAULT_ASSISTANT_NAME = "Rika"
DEFAULT_CALL_NAMES = [
    "ikea", "reka", "rica", "richard", "fréquence", "rika", "précaire", "érika", "erika",
    "requin", "rita", "ricardo", "carte", "ria", "récarme", "Grécia", "cartes", "réca",
    "réka", "reca", "regarde", "rik", "recap", "riga", "richelieu", "robert", "ricard", "lucas",
]


def apps_path_defaults(platform: str = sys.platform) -> dict:
    """Dossiers où chercher les applications installées, selon la plateforme."""
    if platform.startswith("win"):
        return {
            "get-env": [
                {"key": "ProgramFiles", "default": "C:/Program Files"},
                {"key": "ProgramFiles(x86)", "default": "C:/Program Files (x86)"},
            ],
            "expand-user": ["~/AppData/Local", "~/AppData/Roaming", "~/Desktop", "~/Documents"],
            "normal": [],
        }
    if platform == "darwin":
        return {"get-env": [], "expand-user": [], "normal": ["/Applications", "~/Applications"]}
    return {
        "get-env": [],
        "expand-user": [],
        "normal": [
            "/usr/share/applications",
            "/var/lib/flatpak/exports/share/applications",
            "~/.local/share/applications",
            "~/.local/share/flatpak/exports/share/applications",
        ],
    }


def default_settings(
    *, api_key: str, user_name: str, user_email: str,
    assistant_name: str = DEFAULT_ASSISTANT_NAME, call_names: "list | None" = None,
    agent_email: str = NO_EMAIL, agent_pwd: str = NO_EMAIL, user_pwd: str = NO_EMAIL,
    spotify_id: "str | None" = None, spotify_secret: "str | None" = None,
    platform: str = sys.platform,
) -> dict:
    """Construit le contenu complet de settings.json (mêmes clés que l'ancien setup.py)."""
    return {
        "assistant-name": assistant_name,
        "api": {"api-key": api_key, "max-api-retries": 10},
        "call": {"names": call_names or list(DEFAULT_CALL_NAMES), "hotkey": "ctrl+alt+r"},
        "audio": {
            "audio": True,
            "audio-duration-threshold": 15,
            "voice": "fr-CA-SylvieNeural",
            "listen-time-limit": 20,
            "confirmation-sound": "./assets/default/rescopicsound-ui-alert-menu-modern-interface-confirm-small-230482.mp3",
            "voice-volume": 1,
        },
        "directories": {
            "cache": {
                "screenshots": "./cache/screenshots/",
                "cache": "./cache/",
                "webcam": "./cache/captured.jpg",
                "log": "./cache/log.json",
            },
            "debug": "./debug/",
            "assets": {
                "protocols": "./assets/protocols/protocols.json",
                "contacts": "./assets/contacts.json",
                "playlists": "./assets/playlists.json",
                "usernote": "./assets/usernote.txt",
                "conversation": "./assets/conversation.json",
            },
            "apps-path": apps_path_defaults(platform),
        },
        "email": {
            "smtp": {"server": "smtp.gmail.com", "port": 587},
            "user-email": {"name": user_name, "email": user_email, "pwd": user_pwd},
            "agent-email": {"email": agent_email, "pwd": agent_pwd},
        },
        "server": {"url": None, "set-conversation": "setConversation", "get-conversation": "getConversation", "token": None},
        "gui": {
            "color": [3, 232, 252],
            "font": "./assets/gui/Nasalization Rg.otf",
            "communication-port": 6789,
            "notifications": True,
            "autostart": True,
            "enabled": True,
        },
        "reset-protocol-name": "Mémoire Saturée",
        "spotify-player": {
            "client-id": spotify_id,
            "client-secret": spotify_secret,
            "default-device": "Computer",
            "available-devices": ["Computer", "Smartphone", "Speaker", "Tablet"],
            "default-spotify-volume": 70,
        },
    }


def default_data_files() -> dict:
    """Fichiers de départ (chemin relatif au dossier utilisateur -> contenu JSON)."""
    return {
        "assets/protocols/protocols.json": [
            {"name": "Rick", "command": "curl ASCII.live/rick", "description": "Un petit rickroll"}
        ],
        "assets/contacts.json": [
            {"name": "Exemple 1", "email": "exemple1@gmail.com", "phone": [123, 456, 7890], "relation": "cousin", "language": "Français"},
            {"name": "Exemple 2", "email": "exemple2@gmail.com", "phone": None, "relation": "ami", "language": "English"},
        ],
        "assets/conversation.json": [0, 0],
        "assets/playlists.json": [
            {"name": "my mcdonalds order", "type": "playlist", "description": "Some funny playlist"}
        ],
    }


def create_data_files(home=None, force: bool = False) -> list:
    """Crée dossiers et fichiers de départ ; renvoie la liste des fichiers écrits."""
    home = home or paths.home_dir()
    for folder in ("cache/screenshots", "assets/protocols", "debug", "runtime"):
        (home / folder).mkdir(parents=True, exist_ok=True)
    written = []
    for relative, content in default_data_files().items():
        target = home / relative
        if force or not target.exists():
            Json.write(content, str(target))
            written.append(target)
    note = home / "assets" / "usernote.txt"
    if force or not note.exists():
        note.write_text("", encoding="utf-8")
        written.append(note)
    return written


def ensure_ffmpeg() -> bool:
    """Vérifie ffmpeg (requis par la lecture audio) et l'installe sous Windows si possible."""
    if shutil.which("ffmpeg"):
        return True
    if sys.platform.startswith("win") and shutil.which("winget"):
        print("Installation de ffmpeg avec winget...")
        subprocess.run(["winget", "install", "ffmpeg"], check=False)
        return shutil.which("ffmpeg") is not None
    print("ffmpeg est introuvable : installez-le avec votre gestionnaire de paquets "
          "(ex. `sudo apt install ffmpeg` ou `sudo dnf install ffmpeg`).")
    return False


def ensure_omniroute(interactive: bool = True) -> bool:
    """Vérifie OmniRoute (routeur de modèles) et propose de l'installer avec npm."""
    if shutil.which("omniroute"):
        return True
    npm = shutil.which("npm")
    if npm and interactive and ask_yes_no("OmniRoute est absent. L'installer avec npm ? (o/n) : "):
        subprocess.run([npm, "install", "-g", "omniroute"], check=False)
        return shutil.which("omniroute") is not None
    print("Installez OmniRoute avec : npm install -g omniroute")
    return False


def ask_yes_no(prompt: str) -> bool:
    while True:
        answer = input(prompt).strip().lower()
        if answer in ("o", "n"):
            return answer == "o"
        print("choix invalide")


def run_interactive(force: bool = False) -> dict:
    """Pose les questions et renvoie le dictionnaire de réglages."""
    api_key = input("Clé API omniroute (vous pouvez la configurer en lançant omniroute https://github.com/diegosouzapw/OmniRoute) : ")
    name = input("Votre nom : ")
    user = input("Votre email : ")

    assistant_name, call_names = DEFAULT_ASSISTANT_NAME, None
    if ask_yes_no("Voulez vous modifier le nom de l'agent ? (o/n) : "):
        assistant_name = input("Nom de l'agent : ")
        call_names = calibrate_call_names() or None

    agent_email = agent_pwd = user_pwd = NO_EMAIL
    if ask_yes_no("Voulez vous mettre un email pour l'agent ? (o/n) : "):
        agent_email = input("Email de L'agent : ")
        agent_pwd = input("Mot de passe de l'agent pour l'email (https://myaccount.google.com/apppasswords) : ")
        user_pwd = input("Mot de passe de votre email pour l'agent (https://myaccount.google.com/apppasswords) : ")

    spotify_id = spotify_secret = None
    if ask_yes_no("Voulez vous autoriser l'accès à spotify ? (o/n) : "):
        spotify_id = input("client ID (https://developer.spotify.com/dashboard) : ")
        spotify_secret = input("client secret (https://developer.spotify.com/dashboard) : ")

    return default_settings(
        api_key=api_key, user_name=name, user_email=user, assistant_name=assistant_name,
        call_names=call_names, agent_email=agent_email, agent_pwd=agent_pwd, user_pwd=user_pwd,
        spotify_id=spotify_id, spotify_secret=spotify_secret,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="rika setup", description="Installe et initialise Rika")
    parser.add_argument("--force", action="store_true", help="écrase les réglages et fichiers existants")
    parser.add_argument("--non-interactive", action="store_true", help="n'écrit que les valeurs passées en options")
    parser.add_argument("--api-key", default="", help="clé API OmniRoute (mode non interactif)")
    parser.add_argument("--user-name", default="", help="votre nom (mode non interactif)")
    parser.add_argument("--user-email", default="", help="votre email (mode non interactif)")
    parser.add_argument("--skip-tools", action="store_true", help="ne vérifie pas ffmpeg ni OmniRoute")
    return parser


def main(argv: "list | None" = None) -> int:
    args = build_parser().parse_args(argv)
    home = paths.home_dir()
    print(f"Dossier de données : {home}")
    create_data_files(home, force=args.force)

    if not args.skip_tools:
        ensure_ffmpeg()
        ensure_omniroute(interactive=not args.non_interactive)

    target = paths.settings_path()
    if target.exists() and not args.force:
        print(f"{target} existe déjà : conservé (utilisez --force pour le régénérer).")
        return 0
    if args.non_interactive:
        settings = default_settings(api_key=args.api_key, user_name=args.user_name, user_email=args.user_email)
    else:
        settings = run_interactive()
    # réglages privés : contiennent clés API et mots de passe
    Json.write(settings, str(target), private=True)
    print(f"Réglages écrits dans {target}\nLancez maintenant : rika")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
