"""Lancement de processus et ouverture de fichiers, indépendants de la plateforme."""
import os
import shlex
import subprocess
import sys
from pathlib import Path

IS_WINDOWS = sys.platform.startswith("win")


def spawn_detached(argv: list, *, show_output: bool = False) -> subprocess.Popen:
    """Lance un processus indépendant, sans shell.

    Sous Windows, DETACHED_PROCESS n'existe pas ailleurs : le code d'origine plantait
    sous Linux. Ici on utilise une nouvelle session POSIX à la place.
    """
    kwargs: dict = {}
    if IS_WINDOWS:
        kwargs["creationflags"] = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kwargs["start_new_session"] = True
    if not show_output:
        kwargs.update(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return subprocess.Popen([str(a) for a in argv], shell=False, **kwargs)


def split_command(command: str) -> list:
    """Découpe la commande d'un protocole.

    Convention historique de protocols.json : les arguments sont séparés par '|'
    (ex. "notepad|C:/a.txt"). Sans '|', la commande est découpée comme en shell.
    """
    if "|" in command:
        return [part for part in command.split("|") if part]
    return shlex.split(command, posix=not IS_WINDOWS)


def run_protocol_command(command: str) -> subprocess.Popen:
    """Exécute la commande d'un protocole défini par l'utilisateur dans protocols.json."""
    argv = split_command(command)
    if not argv:
        raise ValueError("commande de protocole vide")
    if IS_WINDOWS:
        # comportement historique (shell=True avec une liste) : passer par cmd pour les
        # commandes internes comme `start`
        argv = ["cmd", "/c", *argv]
    return spawn_detached(argv, show_output=True)


def open_with_default_app(path: "str | os.PathLike[str]") -> None:
    """Ouvre un fichier avec l'application par défaut (éditeur de texte pour .txt)."""
    path = str(Path(path))
    if IS_WINDOWS:
        os.startfile(path)  # noqa: S606 - chemin créé par l'application
    elif sys.platform == "darwin":
        spawn_detached(["open", path])
    else:
        spawn_detached(["xdg-open", path])


def clear_console() -> None:
    """Efface la console (remplace os.system('cls'), propre à Windows)."""
    if sys.stdout is not None and sys.stdout.isatty():
        print("\033[2J\033[H", end="", flush=True)


def find_python() -> "str | None":
    """Interpréteur Python utilisable pour exécuter des scripts externes (widgets).

    Une fois Rika compilé, sys.executable est le binaire de Rika et non Python.
    """
    import shutil
    if "__compiled__" not in globals():
        return sys.executable
    return shutil.which("python3") or shutil.which("python")
