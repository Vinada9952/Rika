"""Extrait de CHANGELOG.md la section d'une version, pour les notes de publication GitHub.

Usage : python setup/scripts/release_notes.py [version]   (défaut : version courante)
"""
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from get_version import read_version  # noqa: E402


def extract(changelog: str, version: str) -> str:
    """Renvoie le texte de la section `## vX.Y.Z` ; lève ValueError si elle est absente."""
    pattern = re.compile(rf"^## v{re.escape(version)}\b.*?$(.*?)(?=^## v|\Z)", re.M | re.S)
    match = pattern.search(changelog)
    if not match or not match.group(1).strip():
        raise ValueError(f"aucune note pour la version {version} dans CHANGELOG.md")
    return f"## v{version}\n{match.group(1).rstrip()}\n"


if __name__ == "__main__":
    wanted = sys.argv[1].lstrip("v") if len(sys.argv) > 1 else read_version()
    try:
        print(extract((ROOT / "CHANGELOG.md").read_text(encoding="utf-8"), wanted), end="")
    except ValueError as error:
        sys.exit(str(error))
