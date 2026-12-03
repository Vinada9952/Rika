"""Détection des applications installées.

* Windows : exécutables .exe trouvés dans les dossiers de settings.json ;
* Linux   : lanceurs .desktop (standard freedesktop) ;
* macOS   : bundles .app.
"""
import glob
import os
import shlex
import sys

from rika.config import SEARCH_DIRS


def _get_apps_windows() -> list[dict]:
    search_dirs = SEARCH_DIRS

    seen = set()
    apps = []

    for d in search_dirs:
        if not d or not os.path.isdir(d):
            continue
        for exe in glob.glob(os.path.join(d, "**", "*.exe"), recursive=True):
            name = os.path.splitext(os.path.basename(exe))[0]
            if name in seen:
                continue
            seen.add(name)
            apps.append({"name": name, "path": exe})

    return sorted(apps, key=lambda x: x["name"].lower())


def parse_desktop_entry(text: str) -> dict | None:
    """Extrait nom et commande d'un fichier .desktop ; None si l'entrée n'est pas lançable."""
    entry: dict = {}
    in_section = False
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("["):
            in_section = line == "[Desktop Entry]"
            continue
        if in_section and "=" in line and not line.startswith("#"):
            key, _, value = line.partition("=")
            entry.setdefault(key.strip(), value.strip())
    if entry.get("Type") != "Application" or entry.get("NoDisplay") == "true" or entry.get("Hidden") == "true":
        return None
    name, command = entry.get("Name"), entry.get("Exec")
    if not name or not command:
        return None
    try:
        argv = shlex.split(command)
    except ValueError:
        return None
    # codes de champ freedesktop (%u, %F...) : sans objet ici
    argv = [a for a in argv if not (len(a) == 2 and a.startswith("%"))]
    # préfixe `env VAR=valeur commande`
    if argv and argv[0] == "env":
        argv = [a for a in argv[1:] if "=" not in a]
    if not argv:
        return None
    return {"name": name, "path": argv[0], "args": argv[1:]}


def _get_apps_linux() -> list[dict]:
    seen = set()
    apps = []
    for d in SEARCH_DIRS:
        if not d or not os.path.isdir(d):
            continue
        for desktop in glob.glob(os.path.join(d, "**", "*.desktop"), recursive=True):
            try:
                with open(desktop, encoding="utf-8", errors="replace") as handle:
                    app = parse_desktop_entry(handle.read())
            except OSError:
                continue
            if app is None or app["name"] in seen:
                continue
            seen.add(app["name"])
            apps.append(app)
    return sorted(apps, key=lambda x: x["name"].lower())


def _get_apps_macos() -> list[dict]:
    apps = []
    for d in SEARCH_DIRS:
        if not d or not os.path.isdir(d):
            continue
        for bundle in sorted(glob.glob(os.path.join(d, "*.app"))):
            name = os.path.splitext(os.path.basename(bundle))[0]
            apps.append({"name": name, "path": "open", "args": ["-a", bundle]})
    return apps


def getAllApps() -> list[dict]:
    """
    Retourne la liste de toutes les applications installées sur l'ordinateur.
    Compatible Windows, macOS et Linux.

    Returns:
        list[dict]: Liste de dicts avec les clés 'name', 'path' et éventuellement 'args'.
    """
    if sys.platform.startswith("win"):
        return _get_apps_windows()
    if sys.platform == "darwin":
        return _get_apps_macos()
    return _get_apps_linux()
