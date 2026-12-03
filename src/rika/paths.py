"""Résolution des dossiers : données utilisateur (modifiables) et ressources embarquées (lecture seule).

Le code d'origine utilisait des chemins relatifs au dossier courant ("./cache", "./assets/..."),
ce qui est impossible une fois l'application installée dans un dossier protégé
(/opt, C:\\Program Files). Les chemins du fichier settings.json restent identiques ;
ils sont résolus ici :

* ``./assets/default/...`` et ``./assets/gui/...`` -> ressources embarquées ;
* tout le reste (cache, debug, contacts, conversation...) -> dossier utilisateur.
"""
import os
import sys
from functools import lru_cache
from pathlib import Path

APP_NAME = "Rika"

# Nuitka définit __compiled__ dans chaque module compilé
IS_COMPILED = "__compiled__" in globals()
IS_WINDOWS = sys.platform.startswith("win")

# Préfixes de settings.json qui désignent des ressources livrées avec l'application
_BUNDLED_PREFIXES = (("assets", "default"), ("assets", "gui"))


def _platform_home() -> Path:
    """Dossier de données par défaut selon la plateforme."""
    if IS_WINDOWS:
        base = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
        return Path(base) / APP_NAME
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / APP_NAME
    base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / APP_NAME.lower()


def home_dir() -> Path:
    """Dossier des données utilisateur (settings.json, cache, assets/protocols...).

    Ordre de priorité :
    1. variable d'environnement RIKA_HOME ;
    2. dossier courant s'il contient déjà un settings.json (mode portable, compatible
       avec l'ancienne installation) ;
    3. dossier standard de la plateforme.
    """
    env = os.environ.get("RIKA_HOME")
    if env:
        return Path(env).expanduser().resolve()
    cwd = Path.cwd()
    if (cwd / "settings.json").is_file():
        return cwd
    return _platform_home()


@lru_cache(maxsize=1)
def assets_dir() -> Path:
    """Dossier des ressources embarquées (sons, vidéos, police)."""
    here = Path(__file__).resolve().parent
    candidates = []
    env = os.environ.get("RIKA_ASSETS")
    if env:
        candidates.append(Path(env).expanduser())
    candidates += [
        here.parent / "assets",           # build Nuitka standalone : <dist>/assets
        here.parents[1] / "assets",       # dépôt (src/rika -> racine du dépôt)
        Path(sys.prefix) / "share" / "rika" / "assets",
        Path("/usr/share/rika/assets"),
        Path("/opt/rika/assets"),
    ]
    for candidate in candidates:
        if candidate.is_dir():
            return candidate
    return candidates[-4] if env is None else candidates[0]


def settings_path() -> Path:
    return home_dir() / "settings.json"


def resolve(path: "str | os.PathLike[str]") -> Path:
    """Convertit un chemin de settings.json en chemin absolu réel."""
    p = Path(path).expanduser()
    if p.is_absolute():
        return p
    normalized = Path(os.path.normpath(str(path)))
    parts = normalized.parts
    if parts[:2] in _BUNDLED_PREFIXES:
        return assets_dir().joinpath(*parts[1:])
    return home_dir() / normalized


def resolve_str(path: str) -> str:
    """Comme resolve() mais renvoie une chaîne, en gardant un éventuel '/' final.

    Le code historique concatène ces valeurs ("{CACHE_PATH}fichier.json"), le séparateur
    final doit donc être conservé.
    """
    result = resolve(path).as_posix()
    if str(path).endswith(("/", "\\")) and not result.endswith("/"):
        result += "/"
    return result


def ensure_dir(path: "str | os.PathLike[str]") -> Path:
    p = Path(path)
    p.mkdir(parents=True, exist_ok=True)
    return p


def downloads_dir() -> Path:
    return Path.home() / "Downloads"


def self_command(*args: str) -> list:
    """Commande pour relancer Rika lui-même (ex. `rika gui`), compilé ou non."""
    if IS_COMPILED:
        return [sys.executable, *args]
    here = Path(__file__).resolve()
    # Rika.py : à côté du paquet une fois installé (site-packages), ou à la racine du dépôt (src/rika)
    for base in (here.parents[1], here.parents[2]):
        launcher = base / "Rika.py"
        if launcher.is_file():
            return [sys.executable, str(launcher), *args]
    return [sys.executable, "-m", "Rika", *args]
