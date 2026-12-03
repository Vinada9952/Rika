"""Modification interactive des réglages (`rika settings`)."""
import os
import webbrowser

from rika import paths
from rika.calibration import calibrate_call_names
from rika.jsonio import Json

MENU = """Quel paramètre voulez vous changer ?
1. Nom de l'agent
2. Email de l'agent
3. Clé API
4. Changer la voix
5. Changer le raccourcis clavier
6. Nom du protocol pour effacer la mémoire
7. Changer les paramètres de l'interface graphique
8. Quitter"""


def ask_int_in_range(prompt: str, low: int = 0, high: int = 255) -> int:
    while True:
        try:
            value = int(input(prompt))
        except ValueError:
            print("Valeur non accepté")
            continue
        if low <= value <= high:
            return value
        print("Valeur non accepté")


def edit_gui(settings: dict) -> None:
    red = ask_int_in_range("Quantité de rouge : ")
    green = ask_int_in_range("Quantité de vert : ")
    blue = ask_int_in_range("Quantité de bleu : ")
    while True:
        font = input("Police d'écriture : ")
        if os.path.exists(paths.resolve(font)):
            break
        print("Fichier introuvable")
    # met à jour sans perdre le port, les notifications, etc.
    settings["gui"]["color"] = [red, green, blue]
    settings["gui"]["font"] = font


def apply_choice(settings: dict, choice: str) -> bool:
    """Applique un choix du menu ; renvoie False pour quitter."""
    if choice == "1":
        settings["assistant-name"] = input("Nom de l'agent : ")
        names = calibrate_call_names()
        if names:
            settings["call"]["names"] = names
    elif choice == "2":
        settings["email"]["agent-email"]["email"] = input("Email de L'agent : ")
        settings["email"]["agent-email"]["pwd"] = input(
            "Mot de passe de l'agent pour l'email (https://myaccount.google.com/apppasswords) : ")
    elif choice == "3":
        settings["api"]["api-key"] = input("Clé API OmniRoute : ")
    elif choice == "4":
        webbrowser.open("https://tts.travisvn.com")
        settings["audio"]["voice"] = input("Nouvelle voix : ")
    elif choice == "5":
        settings["call"]["hotkey"] = input("Nouveau raccourcis clavier : ")
    elif choice == "6":
        settings["reset-protocol-name"] = input("Nouveau nom : ")
    elif choice == "7":
        edit_gui(settings)
    elif choice == "8":
        return False
    else:
        print("choix non valide")
    return True


def main() -> int:
    path = paths.settings_path()
    if not path.exists():
        print(f"Réglages introuvables ({path}). Lancez d'abord : rika setup")
        return 1
    settings = Json.read(str(path))
    while True:
        print(MENU)
        if not apply_choice(settings, input("> ")):
            break
    Json.write(settings, str(path), private=True)
    return 0
